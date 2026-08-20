import atexit
from datetime import datetime
import logging
import os
import queue
import signal
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np

from src.dsp.waveform import convert_samples_to_divisions, export_waveform_csv, format_scale
from src.protocol import scpi_commands as scpi
from src.protocol.parser import parse_waveform_packet
from src.transport.usb_device import USBDevice
from src.ui.plot_canvas import ScopePlotCanvas

logger = logging.getLogger("DSO2D15.UI")


class DSOApp:
  """Main Application Controller and UI Window."""

  def __init__(self, root: tk.Tk):
    self.root = root
    self.root.title("Hantek DSO2000 - Oscilloscope Controller & Waveform Viewer")
    self.root.geometry("1050x750")
    self.root.configure(bg="#1e1e1e")

    self.usb = USBDevice()
    self.is_running = True

    # State variables
    self.is_streaming = tk.BooleanVar(master=self.root, value=False)
    self.current_ch1 = np.array([], dtype=np.float32)
    self.current_ch2 = np.array([], dtype=np.float32)

    # Thread-safe queues
    self.cmd_queue = queue.Queue()  # UI -> Worker
    self.gui_queue = queue.Queue()  # Worker -> UI

    # FPS calculation
    self.fps_frame_count = 0
    self.fps_last_time = time.time()
    self.last_waveform_time = 0.0

    self._build_ui()

    # Start main-thread polling loop (every 25ms = 40 FPS)
    self.root.after(25, self._poll_gui_updates)

    # Start background USB worker thread
    self.worker_thread = threading.Thread(
        target=self._usb_worker, name="USBWorker", daemon=True
    )
    self.worker_thread.start()

    # Cleanup and exit bindings
    atexit.register(self._emergency_cleanup)
    signal.signal(signal.SIGINT, self._sig_handler)
    signal.signal(signal.SIGTERM, self._sig_handler)
    self.root.protocol("WM_DELETE_WINDOW", self._on_close)

  def _build_ui(self):
    # Top Toolbar
    toolbar = tk.Frame(self.root, pady=8, padx=10, bg="#2d2d2d")
    toolbar.pack(side=tk.TOP, fill=tk.X)

    # Acquisition buttons
    self.btn_run = tk.Button(
        toolbar,
        text="▶ Run",
        bg="#2e7d32",
        activebackground="#388e3c",
        fg="white",
        activeforeground="white",
        font=("Arial", 10, "bold"),
        width=8,
        command=self.cmd_run,
    )
    self.btn_run.pack(side=tk.LEFT, padx=3)

    self.btn_stop = tk.Button(
        toolbar,
        text="⏸ Stop",
        bg="#c62828",
        activebackground="#d32f2f",
        fg="white",
        activeforeground="white",
        font=("Arial", 10, "bold"),
        width=8,
        command=self.cmd_stop,
    )
    self.btn_stop.pack(side=tk.LEFT, padx=3)

    self.btn_single = tk.Button(
        toolbar,
        text="⚡ Single",
        bg="#ef6c00",
        activebackground="#f57c00",
        fg="white",
        activeforeground="white",
        font=("Arial", 10, "bold"),
        width=8,
        command=self.cmd_single,
    )
    self.btn_single.pack(side=tk.LEFT, padx=3)

    self.btn_auto = tk.Button(
        toolbar,
        text="🪄 AutoSet",
        bg="#00695c",
        activebackground="#00796b",
        fg="white",
        activeforeground="white",
        font=("Arial", 10, "bold"),
        width=10,
        command=self.cmd_autoset,
    )
    self.btn_auto.pack(side=tk.LEFT, padx=3)

    # Streaming checkbox & Capture button
    self.chk_stream = tk.Checkbutton(
        toolbar,
        text="🔄 Live Stream",
        variable=self.is_streaming,
        bg="#2d2d2d",
        fg="#e0e0e0",
        activebackground="#2d2d2d",
        activeforeground="#ffffff",
        selectcolor="#1e1e1e",
        font=("Arial", 10),
        command=self.cmd_toggle_stream,
    )
    self.chk_stream.pack(side=tk.LEFT, padx=6)

    self.btn_capture = tk.Button(
        toolbar,
        text="📥 Capture Frame",
        bg="#0277bd",
        activebackground="#0288d1",
        fg="white",
        activeforeground="white",
        font=("Arial", 10, "bold"),
        width=14,
        command=self.cmd_capture_frame,
    )
    self.btn_capture.pack(side=tk.LEFT, padx=3)

    # Export buttons
    self.btn_save_png = tk.Button(
        toolbar,
        text="📷 Save Plot",
        bg="#455a64",
        activebackground="#546e7a",
        fg="white",
        activeforeground="white",
        font=("Arial", 10),
        width=10,
        command=self.save_plot,
    )
    self.btn_save_png.pack(side=tk.RIGHT, padx=3)

    self.btn_save_csv = tk.Button(
        toolbar,
        text="💾 Save CSV",
        bg="#1565c0",
        activebackground="#1976d2",
        fg="white",
        activeforeground="white",
        font=("Arial", 10),
        width=10,
        command=self.save_csv,
    )
    self.btn_save_csv.pack(side=tk.RIGHT, padx=3)

    # Scope Info Banner
    info_frame = tk.Frame(self.root, bg="#212121", pady=6, padx=10)
    info_frame.pack(side=tk.TOP, fill=tk.X)

    self.lbl_device = tk.Label(
        info_frame,
        text="Device: Searching for /dev/usbtmc0...",
        fg="#e0e0e0",
        bg="#212121",
        font=("Arial", 9),
    )
    self.lbl_device.pack(side=tk.LEFT, padx=6)

    self.lbl_trig = tk.Label(
        info_frame,
        text="Trigger: ---",
        fg="#ffb74d",
        bg="#212121",
        font=("Arial", 9, "bold"),
    )
    self.lbl_trig.pack(side=tk.LEFT, padx=10)

    self.lbl_ch1_info = tk.Label(
        info_frame,
        text="CH1: ---",
        fg="#fdd835",
        bg="#212121",
        font=("Arial", 9, "bold"),
    )
    self.lbl_ch1_info.pack(side=tk.LEFT, padx=10)

    self.lbl_ch2_info = tk.Label(
        info_frame,
        text="CH2: ---",
        fg="#00e5ff",
        bg="#212121",
        font=("Arial", 9, "bold"),
    )
    self.lbl_ch2_info.pack(side=tk.LEFT, padx=10)

    self.lbl_time_info = tk.Label(
        info_frame,
        text="Timebase: ---",
        fg="#b0bec5",
        bg="#212121",
        font=("Arial", 9),
    )
    self.lbl_time_info.pack(side=tk.LEFT, padx=10)

    # Live Green FPS Counter
    self.lbl_fps = tk.Label(
        info_frame,
        text="FPS: 0.0",
        fg="#00e676",
        bg="#212121",
        font=("Arial", 9, "bold"),
    )
    self.lbl_fps.pack(side=tk.RIGHT, padx=10)

    # Status Bar
    self.status_var = tk.StringVar(value="Searching for /dev/usbtmc0...")
    status_bar = tk.Label(
        self.root,
        textvariable=self.status_var,
        bd=1,
        relief=tk.SUNKEN,
        anchor=tk.W,
        bg="#121212",
        fg="#b0bec5",
        padx=6,
        font=("Arial", 9),
    )
    status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # Matplotlib Plot Canvas
    self.plot = ScopePlotCanvas(self.root)

  # Periodic GUI polling dispatcher running on Main UI Thread
  def _poll_gui_updates(self):
    while not self.gui_queue.empty():
      try:
        msg_type, data = self.gui_queue.get_nowait()
        if msg_type == "STATUS":
          self.status_var.set(data)
        elif msg_type == "INFO":
          dev_str, trig_str, ch1_str, ch2_str, tim_str = data
          if dev_str:
            self.lbl_device.config(text=dev_str)
          if trig_str:
            self.lbl_trig.config(text=f"Trigger: {trig_str}")
            if "TD" in trig_str or "TRIG" in trig_str:
              self.lbl_trig.config(fg="#00e676")  # Green
            elif "READY" in trig_str or "WAIT" in trig_str:
              self.lbl_trig.config(fg="#ffd600")  # Yellow
            elif "STOP" in trig_str:
              self.lbl_trig.config(fg="#ff5252")  # Red
          if ch1_str:
            self.lbl_ch1_info.config(text=f"CH1: {ch1_str}")
          if ch2_str:
            self.lbl_ch2_info.config(text=f"CH2: {ch2_str}")
          if tim_str:
            self.lbl_time_info.config(text=f"Timebase: {tim_str}")
        elif msg_type == "WAVEFORM":
          ch1_div, ch2_div = data
          self._on_waveform_received(ch1_div, ch2_div)
      except queue.Empty:
        break

    if time.time() - self.last_waveform_time > 1.2:
      self.lbl_fps.config(text="FPS: 0.0")

    if self.is_running:
      self.root.after(25, self._poll_gui_updates)

  def _on_waveform_received(self, ch1_div: np.ndarray, ch2_div: np.ndarray):
    now = time.time()
    self.last_waveform_time = now
    self.fps_frame_count += 1
    dt = now - self.fps_last_time
    if dt >= 0.5:
      fps = self.fps_frame_count / dt
      self.lbl_fps.config(text=f"FPS: {fps:.1f}")
      self.fps_frame_count = 0
      self.fps_last_time = now

    self.current_ch1 = ch1_div
    self.current_ch2 = ch2_div
    self.plot.update_data(self.current_ch1, self.current_ch2)

  # UI Callbacks
  def cmd_run(self):
    logger.info("UI requested: :RUNing ON")
    self.cmd_queue.put(("CMD", scpi.RUN_ON, "Oscilloscope running (:RUNing ON)"))
    self.is_streaming.set(True)
    self.status_var.set("Scope: RUNing ON (Live Streaming)")

  def cmd_stop(self):
    logger.info("UI requested: :RUNing OFF")
    self.cmd_queue.put(("CMD", scpi.RUN_OFF, "Oscilloscope stopped (:RUNing OFF)"))
    self.is_streaming.set(False)
    self.status_var.set("Scope: STOPPED (:RUNing OFF)")
    self.lbl_fps.config(text="FPS: 0.0")

  def cmd_single(self):
    logger.info("UI requested: :SINGle")
    self.is_streaming.set(False)
    self.cmd_queue.put(("CMD", scpi.SINGLE, "Scope armed for single trigger (:SINGle)"))
    self.cmd_queue.put(("CAPTURE", None, "Captured SINGLE waveform event"))
    self.status_var.set("Armed scope for Single Trigger (:SINGle)...")

  def cmd_autoset(self):
    logger.info("UI requested: :AUToscale")
    self.cmd_queue.put(("CMD", scpi.AUTOSCALE, "Executed AutoSet (:AUToscale)"))
    self.status_var.set("Executed AutoSet (:AUToscale)...")

  def cmd_toggle_stream(self):
    streaming = self.is_streaming.get()
    logger.info("UI toggled stream: %s", streaming)
    if streaming:
      self.status_var.set("Live streaming enabled (Maximum FPS)")
    else:
      self.status_var.set("Live stream paused.")
      self.lbl_fps.config(text="FPS: 0.0")

  def cmd_capture_frame(self):
    logger.info("UI requested: CAPTURE FRAME")
    self.cmd_queue.put(("CAPTURE", None, "Captured waveform frame"))
    self.status_var.set("Capturing waveform frame from scope...")

  # Background USB Worker Loop
  def _usb_worker(self):
    logger.info("USB Worker thread started")

    # Connection loop
    while self.is_running and not self.usb.is_connected():
      if not self.usb.open():
        self.gui_queue.put(("STATUS", "Searching for /dev/usbtmc* device..."))
        time.sleep(1.0)
        continue

      self._worker_read_info()
      self.gui_queue.put(("STATUS", f"Connected: {self.usb.device_path}"))

    # Main worker loop
    last_info_time = 0.0
    while self.is_running and self.usb.is_connected():
      try:
        # A. Process command queue
        while not self.cmd_queue.empty():
          try:
            action, payload, msg = self.cmd_queue.get_nowait()
            if action == "CMD":
              for subcmd in payload.split("\n"):
                if subcmd.strip():
                  self.usb.write(subcmd.strip())
              self._worker_read_info()
              if msg:
                self.gui_queue.put(("STATUS", msg))
            elif action == "CAPTURE":
              self._worker_fetch_waveform()
              self._worker_read_info()
              if msg:
                self.gui_queue.put(("STATUS", msg))
          except queue.Empty:
            break

        # B. Live stream
        now = time.time()
        if self.is_streaming.get():
          self._worker_fetch_waveform()
          if now - last_info_time > 2.0:
            self._worker_read_info()
            last_info_time = now
        else:
          if now - last_info_time > 1.0:
            self._worker_read_info()
            last_info_time = now
          time.sleep(0.04)

      except Exception as e:
        logger.exception("Exception in worker loop: %s", e)
        self.gui_queue.put(("STATUS", f"Worker error: {e}"))
        time.sleep(0.1)

    self._emergency_cleanup()

  def _worker_read_info(self):
    """Queries device identification, trigger state, channel scale, and timebase."""
    idn = self.usb.query_ascii(scpi.IDN_QUERY, max_bytes=256)
    dev_str = ""
    if idn:
      dev_short = idn.split(",")[1].strip() if "," in idn else idn[:25]
      dev_str = f"Device: {dev_short} [{self.usb.device_path}]"

    stat = self.usb.query_ascii(scpi.TRIGGER_STAT_QUERY, max_bytes=64)
    swe = self.usb.query_ascii(scpi.TRIGGER_SWEEP_QUERY, max_bytes=64)

    if stat == "TRIGed":
      trig_label = f"TD (Triggered) [{swe}]" if swe else "TD (Triggered)"
    elif stat == "NOTRIG":
      trig_label = f"READY (Waiting) [{swe}]" if swe else "READY (Waiting)"
    elif stat:
      trig_label = f"{stat} [{swe}]" if swe else stat
    else:
      trig_label = swe if swe else "---"

    ch1_sc = self.usb.query_ascii(scpi.ch_scale_query(1), max_bytes=64)
    ch1_fmt = format_scale(ch1_sc, "V/div") if ch1_sc else ""

    ch2_sc = self.usb.query_ascii(scpi.ch_scale_query(2), max_bytes=64)
    ch2_fmt = format_scale(ch2_sc, "V/div") if ch2_sc else ""

    tim_sc = self.usb.query_ascii(scpi.TIMEBASE_SCALE_QUERY, max_bytes=64)
    tim_fmt = format_scale(tim_sc, "s/div") if tim_sc else ""

    self.gui_queue.put(("INFO", (dev_str, trig_label, ch1_fmt, ch2_fmt, tim_fmt)))

  def _worker_fetch_waveform(self):
    """Fetches waveform samples from the scope."""
    raw = self.usb.query(scpi.wav_data_all("Channel1"), max_bytes=65536)
    parsed = parse_waveform_packet(raw)
    if parsed is not None:
      _, samples = parsed
      if len(samples) > 0:
        div_data = convert_samples_to_divisions(samples)
        self.gui_queue.put(("WAVEFORM", (div_data, np.zeros_like(div_data))))

  # Export Handlers
  def save_csv(self):
    if len(self.current_ch1) == 0:
      messagebox.showwarning("No Data", "No waveform data collected yet. Capture a frame first.")
      return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")],
        initialfile=f"scope_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
    )
    if not file_path:
      return

    if export_waveform_csv(file_path, self.current_ch1, self.current_ch2):
      self.status_var.set(f"Saved CSV: {os.path.basename(file_path)}")

  def save_plot(self):
    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG Image", "*.png"), ("PDF File", "*.pdf")],
        initialfile=f"scope_plot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
    )
    if not file_path:
      return

    self.plot.save_figure(file_path)
    logger.info("Saved plot image: %s", file_path)
    self.status_var.set(f"Saved Image: {os.path.basename(file_path)}")

  def _sig_handler(self, sig, frame):
    logger.info("Signal %s received, cleaning up...", sig)
    self._emergency_cleanup()
    sys.exit(0)

  def _emergency_cleanup(self):
    self.usb.close()

  def _on_close(self):
    logger.info("Window close event received")
    self.is_running = False
    self.is_streaming.set(False)
    self._emergency_cleanup()
    self.root.destroy()
