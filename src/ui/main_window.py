import atexit
from datetime import datetime
import logging
import os
import queue
import signal
import sys
import threading
import time
from typing import Any, Dict
from PyQt6 import QtCore, QtGui, QtWidgets
import numpy as np

from src.dsp.math_engine import MathEngine
from src.dsp.waveform import convert_samples_to_divisions, export_waveform_csv, format_scale
from src.protocol import scpi_commands as scpi
from src.protocol.parser import parse_waveform_packet
from src.transport.usb_device import USBDevice
from src.ui.control_panel import ScopeControlPanel
from src.ui.qt_plot_canvas import MathPlotWidget, ScopePlotWidget
from src.ui.theme import MODERN_DARK_QSS

logger = logging.getLogger("DSO2D15.MainWindow")


class ScopeWorker(QtCore.QObject):
  """Background worker handling high-speed USB TMC queries and complete bidirectional state audit."""

  sig_waveform = QtCore.pyqtSignal(np.ndarray, np.ndarray, bool, bool)
  sig_info = QtCore.pyqtSignal(dict)
  sig_measurements = QtCore.pyqtSignal(str, str, str, str)
  sig_status = QtCore.pyqtSignal(str)

  def __init__(self, usb: USBDevice, cmd_queue: queue.Queue):
    super().__init__()
    self.usb = usb
    self.cmd_queue = cmd_queue
    self.is_running = True
    self.is_streaming = False
    self.ch1_enabled = True
    self.ch2_enabled = False

  def run(self):
    logger.info("USB Worker loop started in QThread")

    while self.is_running and not self.usb.is_connected():
      if not self.usb.open():
        self.sig_status.emit("Searching for /dev/usbtmc* device...")
        time.sleep(1.0)
        continue

      self._read_device_info()
      self.sig_status.emit(f"Connected: {self.usb.device_path}")

    last_info_time = 0.0
    last_meas_time = 0.0
    while self.is_running and self.usb.is_connected():
      try:
        while not self.cmd_queue.empty():
          try:
            action, payload, msg = self.cmd_queue.get_nowait()
            if action == "CMD":
              for subcmd in payload.split("\n"):
                if subcmd.strip():
                  self.usb.write(subcmd.strip())
              self._read_device_info()
              if msg:
                self.sig_status.emit(msg)
            elif action == "CAPTURE":
              self._fetch_waveform()
              self._read_device_info()
              if msg:
                self.sig_status.emit(msg)
          except queue.Empty:
            break

        now = time.time()
        if self.is_streaming:
          self._fetch_waveform()
          if now - last_info_time > 2.0:
            self._read_device_info()
            last_info_time = now
        else:
          if now - last_info_time > 1.0:
            self._read_device_info()
            last_info_time = now
          time.sleep(0.04)

        if now - last_meas_time > 1.5 and self.ch1_enabled:
          self._query_measurements()
          last_meas_time = now

      except Exception as e:
        logger.exception("Exception in worker loop: %s", e)
        self.sig_status.emit(f"Worker error: {e}")
        time.sleep(0.1)

    self.usb.close()

  def _read_device_info(self):
    """Exhaustively queries every changeable instrument setting."""
    settings: Dict[str, Any] = {}

    # 1. Identity & Lock
    idn = self.usb.query_ascii(scpi.IDN_QUERY, max_bytes=256)
    if idn:
      dev_short = idn.split(",")[1].strip() if "," in idn else idn[:25]
      settings["dev_str"] = f"Device: {dev_short} [{self.usb.device_path}]"
    settings["lock_state"] = self.usb.query_ascii(scpi.SYSTEM_LOCK_QUERY, max_bytes=32)

    # 2. Trigger
    stat = self.usb.query_ascii(scpi.TRIGGER_STAT_QUERY, max_bytes=64)
    swe = self.usb.query_ascii(scpi.TRIGGER_SWEEP_QUERY, max_bytes=64)
    settings["trig_stat"] = stat
    settings["trig_swe"] = swe

    if stat == "TRIGed":
      settings["trig_label"] = f"TD (Triggered) [{swe}]" if swe else "TD (Triggered)"
    elif stat == "NOTRIG":
      settings["trig_label"] = f"READY (Waiting) [{swe}]" if swe else "READY (Waiting)"
    elif stat:
      settings["trig_label"] = f"{stat} [{swe}]" if swe else stat
    else:
      settings["trig_label"] = swe if swe else "---"

    settings["trig_mode"] = self.usb.query_ascii(":TRIGger:MODE?", max_bytes=32)
    settings["trig_src"] = self.usb.query_ascii(":TRIGger:EDGe:SOURce?", max_bytes=32)
    settings["trig_slope"] = self.usb.query_ascii(":TRIGger:EDGe:SLOPe?", max_bytes=32)
    trig_lev_raw = self.usb.query_ascii(":TRIGger:EDGe:LEVel?", max_bytes=32)
    try:
      settings["trig_level"] = float(trig_lev_raw)
    except Exception:
      pass

    # 3. Channels 1 & 2
    ch1_disp = self.usb.query_ascii(scpi.ch_display_query(1), max_bytes=16)
    ch2_disp = self.usb.query_ascii(scpi.ch_display_query(2), max_bytes=16)
    self.ch1_enabled = (ch1_disp == "1" or ch1_disp.upper() == "ON")
    self.ch2_enabled = (ch2_disp == "1" or ch2_disp.upper() == "ON")
    settings["ch1_on"] = self.ch1_enabled
    settings["ch2_on"] = self.ch2_enabled

    ch1_sc = self.usb.query_ascii(scpi.ch_scale_query(1), max_bytes=64)
    try:
      settings["ch1_scale_v"] = float(ch1_sc)
    except Exception:
      pass
    settings["ch1_fmt"] = format_scale(ch1_sc, "V/div") if (ch1_sc and self.ch1_enabled) else "OFF"

    ch2_sc = self.usb.query_ascii(scpi.ch_scale_query(2), max_bytes=64)
    try:
      settings["ch2_scale_v"] = float(ch2_sc)
    except Exception:
      pass
    settings["ch2_fmt"] = format_scale(ch2_sc, "V/div") if (ch2_sc and self.ch2_enabled) else "OFF"

    settings["ch1_coup"] = self.usb.query_ascii(":CHANnel1:COUPling?", max_bytes=32)
    settings["ch2_coup"] = self.usb.query_ascii(":CHANnel2:COUPling?", max_bytes=32)
    settings["ch1_prob"] = self.usb.query_ascii(":CHANnel1:PROBe?", max_bytes=32)
    settings["ch2_prob"] = self.usb.query_ascii(":CHANnel2:PROBe?", max_bytes=32)

    # 4. Timebase & Acquisition
    tim_sc = self.usb.query_ascii(scpi.TIMEBASE_SCALE_QUERY, max_bytes=64)
    try:
      settings["timebase_sec"] = float(tim_sc)
    except Exception:
      pass
    settings["tim_fmt"] = format_scale(tim_sc, "s/div") if tim_sc else ""

    srate_raw = self.usb.query_ascii(scpi.ACQUIRE_SRATE_QUERY, max_bytes=64)
    settings["srate_fmt"] = format_scale(srate_raw, "Sa/s") if srate_raw else ""
    try:
      settings["sample_rate_hz"] = float(srate_raw)
    except Exception:
      pass

    settings["acq_type"] = self.usb.query_ascii(":ACQuire:TYPE?", max_bytes=32)
    settings["mem_depth"] = self.usb.query_ascii(":ACQuire:POINts?", max_bytes=32)

    # 5. Math / FFT Subsystem Queries
    settings["math_disp"] = self.usb.query_ascii(":MATH:DISPlay?", max_bytes=32)
    settings["math_oper"] = self.usb.query_ascii(":MATH:OPERator?", max_bytes=32)
    settings["math_fft_wind"] = self.usb.query_ascii(":MATH:FFT:WINDow?", max_bytes=32)
    settings["math_fft_unit"] = self.usb.query_ascii(":MATH:FFT:UNIT?", max_bytes=32)
    settings["math_fft_sour"] = self.usb.query_ascii(":MATH:FFT:SOURce?", max_bytes=32)

    # 6. DDS Generator Queries
    settings["dds_swit"] = self.usb.query_ascii(":DDS:SWITch?", max_bytes=32)
    settings["dds_type"] = self.usb.query_ascii(":DDS:TYPE?", max_bytes=32)
    dds_freq_raw = self.usb.query_ascii(":DDS:FREQuency?", max_bytes=32)
    try:
      settings["dds_freq"] = float(dds_freq_raw)
    except Exception:
      pass
    dds_amp_raw = self.usb.query_ascii(":DDS:AMPLitude?", max_bytes=32)
    try:
      settings["dds_amp"] = float(dds_amp_raw)
    except Exception:
      pass

    self.sig_info.emit(settings)

  def _query_measurements(self):
    try:
      vpp_raw = self.usb.query_ascii(":MEASure:CHANnel1:ITEM? VPP", max_bytes=32)
      freq_raw = self.usb.query_ascii(":MEASure:CHANnel1:ITEM? FREQuency", max_bytes=32)
      rms_raw = self.usb.query_ascii(":MEASure:CHANnel1:ITEM? RMS", max_bytes=32)
      vavg_raw = self.usb.query_ascii(":MEASure:CHANnel1:ITEM? VAVG", max_bytes=32)

      vpp_str = format_scale(vpp_raw, "V") if (vpp_raw and vpp_raw != "0") else "---"
      freq_str = format_scale(freq_raw, "Hz") if (freq_raw and freq_raw != "0") else "---"
      rms_str = format_scale(rms_raw, "V") if (rms_raw and rms_raw != "0") else "---"
      vavg_str = format_scale(vavg_raw, "V") if (vavg_raw and vavg_raw != "0") else "---"

      self.sig_measurements.emit(vpp_str, freq_str, rms_str, vavg_str)
    except Exception:
      pass

  def _fetch_waveform(self):
    raw = self.usb.query(scpi.wav_data_all("Channel1"), max_bytes=65536)
    parsed = parse_waveform_packet(raw)
    if parsed is not None:
      _, samples = parsed
      if len(samples) > 0:
        div_data = convert_samples_to_divisions(samples)
        self.sig_waveform.emit(
            div_data, np.zeros_like(div_data), self.ch1_enabled, self.ch2_enabled
        )


class MainWindow(QtWidgets.QMainWindow):
  """Modern Oscilloscope Workstation with Full Bidirectional State Synchronization."""

  def __init__(self):
    super().__init__()
    self.setWindowTitle("Hantek DSO2000 — Digital Oscilloscope Workstation")
    self.resize(1240, 840)
    self.setStyleSheet(MODERN_DARK_QSS)

    self.usb = USBDevice()
    self.cmd_queue = queue.Queue()

    self.fps_count = 0
    self.fps_last_time = time.time()
    self.last_waveform_time = 0.0

    # Waveform Buffers
    self.current_ch1_div = np.array([], dtype=np.float32)
    self.current_ch2_div = np.array([], dtype=np.float32)
    self.current_ch1_v = np.array([], dtype=np.float32)
    self.current_ch2_v = np.array([], dtype=np.float32)

    self.ch1_volts_scale = 0.05
    self.ch2_volts_scale = 1.0
    self.timebase_sec = 0.02
    self.sample_rate_hz = 12500.0
    self.ch1_on = True
    self.ch2_on = False

    # Math State
    self.math_enabled = True
    self.math_op = "FFT (CH1 Spectrum)"
    self.fft_window = "HANNing"
    self.fft_unit = "DB"

    self.is_keypad_locked = True

    self._build_ui()
    self._start_worker()

    self.fps_timer = QtCore.QTimer(self)
    self.fps_timer.timeout.connect(self._check_fps_timeout)
    self.fps_timer.start(500)

    atexit.register(self.usb.close)
    signal.signal(signal.SIGINT, self._sig_handler)
    signal.signal(signal.SIGTERM, self._sig_handler)

  def _build_ui(self):
    central_widget = QtWidgets.QWidget()
    self.setCentralWidget(central_widget)
    main_layout = QtWidgets.QVBoxLayout(central_widget)
    main_layout.setContentsMargins(0, 0, 0, 0)
    main_layout.setSpacing(0)

    # 1. Main Workspace Display Tabs & Side Control Panel
    self.display_tabs = QtWidgets.QTabWidget()

    # Tab 1: Scope Traces
    self.scope_plot = ScopePlotWidget()
    self.display_tabs.addTab(self.scope_plot, "📈  Oscilloscope (CH1 / CH2)")

    # Tab 2: Dedicated Math & FFT Spectrum
    self.math_plot = MathPlotWidget()
    self.display_tabs.addTab(self.math_plot, "🟣  Math & FFT Spectrum")

    # Tab 3: Split View
    split_widget = QtWidgets.QWidget()
    split_layout = QtWidgets.QVBoxLayout(split_widget)
    split_layout.setContentsMargins(0, 0, 0, 0)
    split_layout.setSpacing(4)
    self.split_scope = ScopePlotWidget()
    self.split_math = MathPlotWidget()
    split_layout.addWidget(self.split_scope, stretch=1)
    split_layout.addWidget(self.split_math, stretch=1)
    self.display_tabs.addTab(split_widget, "📊  Split View")

    self.control_panel = ScopeControlPanel()
    self.control_panel.command_requested.connect(self._on_control_command)
    self.control_panel.math_toggled.connect(self._on_math_config_changed)
    self.control_panel.trigger_level_changed.connect(self._on_trigger_level_changed)
    self.control_panel.scale_changed.connect(self._on_scales_changed)

    # 2. Top Toolbar & Banner
    self._build_toolbar()
    self._build_info_banner(main_layout)

    # 3. Workspace Layout
    workspace = QtWidgets.QWidget()
    ws_layout = QtWidgets.QHBoxLayout(workspace)
    ws_layout.setContentsMargins(8, 8, 8, 8)
    ws_layout.setSpacing(8)

    left_col = QtWidgets.QWidget()
    left_layout = QtWidgets.QVBoxLayout(left_col)
    left_layout.setContentsMargins(0, 0, 0, 0)
    left_layout.setSpacing(6)

    left_layout.addWidget(self.display_tabs, stretch=1)
    self._build_measurement_bar(left_layout)

    ws_layout.addWidget(left_col, stretch=1)
    ws_layout.addWidget(self.control_panel, stretch=0)

    main_layout.addWidget(workspace, stretch=1)

    self.statusBar = QtWidgets.QStatusBar()
    self.setStatusBar(self.statusBar)
    self.statusBar.showMessage("Searching for /dev/usbtmc0...")

  def _build_toolbar(self):
    toolbar = self.addToolBar("Main Controls")
    toolbar.setMovable(False)

    self.btn_run = QtWidgets.QPushButton("▶  Run")
    self.btn_run.setObjectName("btnRun")
    self.btn_run.clicked.connect(self.cmd_run)
    toolbar.addWidget(self.btn_run)

    self.btn_stop = QtWidgets.QPushButton("⏸  Stop")
    self.btn_stop.setObjectName("btnStop")
    self.btn_stop.clicked.connect(self.cmd_stop)
    toolbar.addWidget(self.btn_stop)

    self.btn_single = QtWidgets.QPushButton("⚡  Single")
    self.btn_single.setObjectName("btnSingle")
    self.btn_single.clicked.connect(self.cmd_single)
    toolbar.addWidget(self.btn_single)

    self.btn_auto = QtWidgets.QPushButton("🪄  AutoSet")
    self.btn_auto.setObjectName("btnAuto")
    self.btn_auto.clicked.connect(self.cmd_autoset)
    toolbar.addWidget(self.btn_auto)

    toolbar.addSeparator()

    self.chk_stream = QtWidgets.QCheckBox("🔄  Live Stream")
    self.chk_stream.toggled.connect(self.cmd_toggle_stream)
    toolbar.addWidget(self.chk_stream)

    self.btn_capture = QtWidgets.QPushButton("📥  Capture Frame")
    self.btn_capture.setObjectName("btnCapture")
    self.btn_capture.clicked.connect(self.cmd_capture)
    toolbar.addWidget(self.btn_capture)

    toolbar.addSeparator()

    self.btn_lock = QtWidgets.QPushButton("🔓  Unlock Panel")
    self.btn_lock.clicked.connect(self.cmd_toggle_lock)
    toolbar.addWidget(self.btn_lock)

    spacer = QtWidgets.QWidget()
    spacer.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Preferred)
    toolbar.addWidget(spacer)

    self.btn_save_png = QtWidgets.QPushButton("📷  Save Plot")
    self.btn_save_png.clicked.connect(self.save_plot)
    toolbar.addWidget(self.btn_save_png)

    self.btn_save_csv = QtWidgets.QPushButton("💾  Save CSV")
    self.btn_save_csv.clicked.connect(self.save_csv)
    toolbar.addWidget(self.btn_save_csv)

  def _build_info_banner(self, parent_layout):
    banner = QtWidgets.QFrame()
    banner.setObjectName("bannerFrame")
    l = QtWidgets.QHBoxLayout(banner)
    l.setContentsMargins(12, 6, 12, 6)
    l.setSpacing(10)

    self.lbl_device = QtWidgets.QLabel("Device: Searching...")
    self.lbl_device.setObjectName("badgeLabel")
    l.addWidget(self.lbl_device)

    self.lbl_trig = QtWidgets.QLabel("Trigger: ---")
    self.lbl_trig.setObjectName("badgeLabel")
    l.addWidget(self.lbl_trig)

    self.lbl_ch1 = QtWidgets.QLabel("CH1: ---")
    self.lbl_ch1.setObjectName("badgeLabel")
    self.lbl_ch1.setStyleSheet("color: #FFD600; font-weight: bold;")
    l.addWidget(self.lbl_ch1)

    self.lbl_ch2 = QtWidgets.QLabel("CH2: OFF")
    self.lbl_ch2.setObjectName("badgeLabel")
    self.lbl_ch2.setStyleSheet("color: #666a78; font-weight: bold;")
    l.addWidget(self.lbl_ch2)

    self.lbl_math = QtWidgets.QLabel("MATH: OFF")
    self.lbl_math.setObjectName("badgeLabel")
    self.lbl_math.setStyleSheet("color: #666a78; font-weight: bold;")
    l.addWidget(self.lbl_math)

    self.lbl_timebase = QtWidgets.QLabel("Timebase: ---")
    self.lbl_timebase.setObjectName("badgeLabel")
    l.addWidget(self.lbl_timebase)

    self.lbl_srate = QtWidgets.QLabel("Sampling: ---")
    self.lbl_srate.setObjectName("badgeLabel")
    l.addWidget(self.lbl_srate)

    l.addStretch()

    self.lbl_fps = QtWidgets.QLabel("FPS: 0.0")
    self.lbl_fps.setObjectName("fpsBadge")
    l.addWidget(self.lbl_fps)

    parent_layout.addWidget(banner)

  def _build_measurement_bar(self, parent_layout):
    m_frame = QtWidgets.QFrame()
    m_frame.setObjectName("cardFrame")
    m_layout = QtWidgets.QHBoxLayout(m_frame)
    m_layout.setContentsMargins(8, 4, 8, 4)
    m_layout.setSpacing(16)

    title = QtWidgets.QLabel("Live Measurements:")
    title.setStyleSheet("color: #FFD600; font-weight: bold; font-size: 11px;")
    m_layout.addWidget(title)

    self.lbl_m_vpp = QtWidgets.QLabel("Vpp: ---")
    self.lbl_m_vpp.setStyleSheet("font-size: 11px; color: #e1e3e6;")
    m_layout.addWidget(self.lbl_m_vpp)

    self.lbl_m_freq = QtWidgets.QLabel("Freq: ---")
    self.lbl_m_freq.setStyleSheet("font-size: 11px; color: #e1e3e6;")
    m_layout.addWidget(self.lbl_m_freq)

    self.lbl_m_rms = QtWidgets.QLabel("Vrms: ---")
    self.lbl_m_rms.setStyleSheet("font-size: 11px; color: #e1e3e6;")
    m_layout.addWidget(self.lbl_m_rms)

    self.lbl_m_vavg = QtWidgets.QLabel("Vavg: ---")
    self.lbl_m_vavg.setStyleSheet("font-size: 11px; color: #e1e3e6;")
    m_layout.addWidget(self.lbl_m_vavg)

    self.lbl_m_vmax = QtWidgets.QLabel("Vmax: ---")
    self.lbl_m_vmax.setStyleSheet("font-size: 11px; color: #e1e3e6;")
    m_layout.addWidget(self.lbl_m_vmax)

    self.lbl_m_vmin = QtWidgets.QLabel("Vmin: ---")
    self.lbl_m_vmin.setStyleSheet("font-size: 11px; color: #e1e3e6;")
    m_layout.addWidget(self.lbl_m_vmin)

    m_layout.addStretch()
    parent_layout.addWidget(m_frame)

  def _start_worker(self):
    self.worker_thread = QtCore.QThread()
    self.worker = ScopeWorker(self.usb, self.cmd_queue)
    self.worker.moveToThread(self.worker_thread)

    self.worker_thread.started.connect(self.worker.run)
    self.worker.sig_waveform.connect(self._on_waveform_received)
    self.worker.sig_info.connect(self._on_info_received)
    self.worker.sig_measurements.connect(self._on_measurements_received)
    self.worker.sig_status.connect(self.statusBar.showMessage)

    self.worker_thread.start()

  @QtCore.pyqtSlot(np.ndarray, np.ndarray, bool, bool)
  def _on_waveform_received(self, ch1_div: np.ndarray, ch2_div: np.ndarray, ch1_on: bool, ch2_on: bool):
    now = time.time()
    self.last_waveform_time = now
    self.fps_count += 1
    dt = now - self.fps_last_time
    if dt >= 0.5:
      fps = self.fps_count / dt
      self.lbl_fps.setText(f"FPS: {fps:.1f}")
      self.fps_count = 0
      self.fps_last_time = now

    self.ch1_on = ch1_on
    self.ch2_on = ch2_on
    self.current_ch1_div = ch1_div
    self.current_ch2_div = ch2_div

    self.current_ch1_v = ch1_div * self.ch1_volts_scale
    self.current_ch2_v = ch2_div * self.ch2_volts_scale

    self._recalculate_and_render()

  def _recalculate_and_render(self):
    self.scope_plot.update_waveforms(
        self.current_ch1_v, self.current_ch2_v, self.ch1_on, self.ch2_on,
        self.timebase_sec, self.ch1_volts_scale
    )
    self.split_scope.update_waveforms(
        self.current_ch1_v, self.current_ch2_v, self.ch1_on, self.ch2_on,
        self.timebase_sec, self.ch1_volts_scale
    )

    if len(self.current_ch1_v) > 0:
      if "FFT" in self.math_op.upper():
        freqs, fft_mag = MathEngine.compute_fft(
            self.current_ch1_v, self.sample_rate_hz, self.fft_window, self.fft_unit
        )
        self.math_plot.update_math_display(freqs, fft_mag, is_fft=True, operator_name="FFT (CH1)", unit_name="dBV" if "DB" in self.fft_unit else "Vrms")
        self.split_math.update_math_display(freqs, fft_mag, is_fft=True, operator_name="FFT (CH1)", unit_name="dBV" if "DB" in self.fft_unit else "Vrms")
      else:
        math_v = MathEngine.compute_math_trace(self.current_ch1_v, self.current_ch2_v, self.math_op)
        t_half = 6.0 * self.timebase_sec
        time_axis = np.linspace(-t_half, t_half, len(math_v), dtype=np.float32)
        self.math_plot.update_math_display(time_axis, math_v, is_fft=False, operator_name=self.math_op, unit_name="V")
        self.split_math.update_math_display(time_axis, math_v, is_fft=False, operator_name=self.math_op, unit_name="V")

    if self.ch1_on and len(self.current_ch1_v) > 0:
      metrics = MathEngine.compute_signal_metrics(self.current_ch1_v, self.timebase_sec)
      if metrics:
        self.lbl_m_vpp.setText(f"Vpp: {metrics['Vpp']:.2f}V")
        self.lbl_m_rms.setText(f"Vrms: {metrics['Vrms']:.2f}V")
        self.lbl_m_vavg.setText(f"Vavg: {metrics['Vavg']:+.2f}V")
        self.lbl_m_vmax.setText(f"Vmax: {metrics['Vmax']:+.2f}V")
        self.lbl_m_vmin.setText(f"Vmin: {metrics['Vmin']:+.2f}V")
        if metrics["Freq"] > 0:
          self.lbl_m_freq.setText(f"Freq: {format_scale(str(metrics['Freq']), 'Hz')}")

  @QtCore.pyqtSlot(dict)
  def _on_info_received(self, settings: Dict[str, Any]):
    dev_str = settings.get("dev_str", "")
    trig_label = settings.get("trig_label", "")
    ch1_fmt = settings.get("ch1_fmt", "")
    ch2_fmt = settings.get("ch2_fmt", "")
    tim_fmt = settings.get("tim_fmt", "")
    srate_fmt = settings.get("srate_fmt", "")
    ch1_on = settings.get("ch1_on", True)
    ch2_on = settings.get("ch2_on", False)
    lock_str = settings.get("lock_state", "")

    if "ch1_scale_v" in settings and settings["ch1_scale_v"]:
      self.ch1_volts_scale = settings["ch1_scale_v"]
    if "ch2_scale_v" in settings and settings["ch2_scale_v"]:
      self.ch2_volts_scale = settings["ch2_scale_v"]
    if "timebase_sec" in settings and settings["timebase_sec"]:
      self.timebase_sec = settings["timebase_sec"]
    if "sample_rate_hz" in settings and settings["sample_rate_hz"]:
      self.sample_rate_hz = settings["sample_rate_hz"]

    self.ch1_on = ch1_on
    self.ch2_on = ch2_on

    # Math State Sync from hardware
    math_disp = settings.get("math_disp")
    if math_disp is not None:
      self.math_enabled = (math_disp.upper() in ("ON", "1"))

    math_oper = settings.get("math_oper")
    if math_oper:
      op_u = math_oper.upper().strip()
      if "FFT" in op_u:
        self.math_op = "FFT (CH1 Spectrum)"
      elif "ADD" in op_u:
        self.math_op = "CH1 + CH2"
      elif "SUB" in op_u:
        self.math_op = "CH1 - CH2"
      elif "MULT" in op_u:
        self.math_op = "CH1 * CH2"
      elif "DIV" in op_u:
        self.math_op = "CH1 / CH2"

    if "math_fft_wind" in settings and settings["math_fft_wind"]:
      self.fft_window = settings["math_fft_wind"]
    if "math_fft_unit" in settings and settings["math_fft_unit"]:
      self.fft_unit = settings["math_fft_unit"]

    if dev_str:
      self.lbl_device.setText(dev_str)
    if trig_label:
      self.lbl_trig.setText(f"Trigger: {trig_label}")
      if "TD" in trig_label or "TRIG" in trig_label:
        self.lbl_trig.setObjectName("statusTrigTD")
      elif "READY" in trig_label or "WAIT" in trig_label:
        self.lbl_trig.setObjectName("statusTrigReady")
      elif "STOP" in trig_label:
        self.lbl_trig.setObjectName("statusTrigStop")
      self.lbl_trig.setStyle(self.lbl_trig.style())

    if ch1_on and ch1_fmt != "OFF":
      self.lbl_ch1.setText(f"CH1: {ch1_fmt}")
      self.lbl_ch1.setStyleSheet("color: #FFD600; font-weight: bold;")
    else:
      self.lbl_ch1.setText("CH1: OFF")
      self.lbl_ch1.setStyleSheet("color: #666a78; font-weight: bold;")

    if ch2_on and ch2_fmt != "OFF":
      self.lbl_ch2.setText(f"CH2: {ch2_fmt}")
      self.lbl_ch2.setStyleSheet("color: #00E5FF; font-weight: bold;")
    else:
      self.lbl_ch2.setText("CH2: OFF")
      self.lbl_ch2.setStyleSheet("color: #666a78; font-weight: bold;")

    if self.math_enabled:
      self.lbl_math.setText(f"MATH: {self.math_op}")
      self.lbl_math.setStyleSheet("color: #E040FB; font-weight: bold;")
    else:
      self.lbl_math.setText("MATH: OFF")
      self.lbl_math.setStyleSheet("color: #666a78; font-weight: bold;")

    if tim_fmt:
      self.lbl_timebase.setText(f"Timebase: {tim_fmt}")
    if srate_fmt:
      self.lbl_srate.setText(f"Sampling: {srate_fmt}")

    # Synchronize all UI widgets
    self.control_panel.sync_hardware_state(settings)

    if "OFF" in lock_str.upper():
      self.is_keypad_locked = False
      self.btn_lock.setText("🔒  Lock Panel")
    else:
      self.is_keypad_locked = True
      self.btn_lock.setText("🔓  Unlock Panel")

    if "trig_level" in settings:
      self.scope_plot.set_trigger_level(settings["trig_level"])
      self.split_scope.set_trigger_level(settings["trig_level"])

  @QtCore.pyqtSlot(str, str, str, str)
  def _on_measurements_received(self, vpp: str, freq: str, rms: str, vavg: str):
    if vpp != "---":
      self.lbl_m_vpp.setText(f"Vpp: {vpp}")
    if freq != "---":
      self.lbl_m_freq.setText(f"Freq: {freq}")
    if rms != "---":
      self.lbl_m_rms.setText(f"Vrms: {rms}")
    if vavg != "---":
      self.lbl_m_vavg.setText(f"Vavg: {vavg}")

  def _on_math_config_changed(self, enabled: bool, operator: str, fft_window: str, fft_unit: str):
    self.math_enabled = enabled
    self.math_op = operator
    self.fft_window = fft_window
    self.fft_unit = fft_unit

    if enabled:
      self.lbl_math.setText(f"MATH: {operator}")
      self.lbl_math.setStyleSheet("color: #E040FB; font-weight: bold;")
      if self.display_tabs.currentIndex() == 0:
        self.display_tabs.setCurrentIndex(1)
    else:
      self.lbl_math.setText("MATH: OFF")
      self.lbl_math.setStyleSheet("color: #666a78; font-weight: bold;")

    self._recalculate_and_render()

  def _on_scales_changed(self, ch1_v: float, ch2_v: float, tim_s: float):
    self.ch1_volts_scale = ch1_v
    self.ch2_volts_scale = ch2_v
    self.timebase_sec = tim_s

    if len(self.current_ch1_div) > 0:
      self.current_ch1_v = self.current_ch1_div * self.ch1_volts_scale
      self.current_ch2_v = self.current_ch2_div * self.ch2_volts_scale

    self._recalculate_and_render()

  def _on_trigger_level_changed(self, level_volts: float):
    self.scope_plot.set_trigger_level(level_volts)
    self.split_scope.set_trigger_level(level_volts)

  def _check_fps_timeout(self):
    if time.time() - self.last_waveform_time > 1.2:
      self.lbl_fps.setText("FPS: 0.0")

  # UI Action Callbacks
  def cmd_run(self):
    self.cmd_queue.put(("CMD", scpi.RUN_ON, "Oscilloscope running (:RUNing ON)"))
    self.worker.is_streaming = True
    self.chk_stream.blockSignals(True)
    self.chk_stream.setChecked(True)
    self.chk_stream.blockSignals(False)
    self.statusBar.showMessage("Scope: RUNing ON (Live Streaming)")

  def cmd_stop(self):
    self.cmd_queue.put(("CMD", scpi.RUN_OFF, "Oscilloscope stopped (:RUNing OFF)"))
    self.worker.is_streaming = False
    self.chk_stream.blockSignals(True)
    self.chk_stream.setChecked(False)
    self.chk_stream.blockSignals(False)
    self.statusBar.showMessage("Scope: STOPPED (:RUNing OFF)")
    self.lbl_fps.setText("FPS: 0.0")

  def cmd_single(self):
    self.worker.is_streaming = False
    self.chk_stream.blockSignals(True)
    self.chk_stream.setChecked(False)
    self.chk_stream.blockSignals(False)
    self.cmd_queue.put(("CMD", scpi.SINGLE, "Scope armed for single trigger (:SINGle)"))
    self.cmd_queue.put(("CAPTURE", None, "Captured SINGLE waveform event"))
    self.statusBar.showMessage("Armed scope for Single Trigger (:SINGle)...")

  def cmd_autoset(self):
    self.cmd_queue.put(("CMD", scpi.AUTOSCALE, "Executed AutoSet (:AUToscale)"))
    self.statusBar.showMessage("Executed AutoSet (:AUToscale)...")

  def cmd_capture(self):
    self.cmd_queue.put(("CAPTURE", None, "Captured waveform frame"))
    self.statusBar.showMessage("Capturing waveform frame from scope...")

  def cmd_toggle_stream(self, enabled: bool):
    self.worker.is_streaming = enabled
    if enabled:
      self.statusBar.showMessage("Live streaming enabled (Hardware accelerated 60 FPS)")
    else:
      self.statusBar.showMessage("Live stream paused.")
      self.lbl_fps.setText("FPS: 0.0")

  def cmd_toggle_lock(self):
    if self.is_keypad_locked:
      self.cmd_queue.put((
          "CMD",
          ":SYSTem:LOCKed OFF\n:KEY:LOCK OFF\n:SYST:LOC",
          "Unlocked oscilloscope front-panel keypad",
      ))
      self.is_keypad_locked = False
      self.btn_lock.setText("🔒  Lock Panel")
    else:
      self.cmd_queue.put((
          "CMD",
          ":SYSTem:LOCKed ON",
          "Locked oscilloscope front-panel keypad",
      ))
      self.is_keypad_locked = True
      self.btn_lock.setText("🔓  Unlock Panel")

  def _on_control_command(self, cmd_str: str, status_msg: str):
    logger.info("Control panel command: %s", cmd_str)
    self.cmd_queue.put(("CMD", cmd_str, status_msg))

  def save_csv(self):
    if len(self.current_ch1_div) == 0:
      QtWidgets.QMessageBox.warning(self, "No Data", "No waveform data collected yet. Capture a frame first.")
      return

    file_path, _ = QtWidgets.QFileDialog.getSaveFileName(
        self,
        "Save Waveform CSV",
        f"scope_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        "CSV Files (*.csv)",
    )
    if file_path:
      if export_waveform_csv(file_path, self.current_ch1_div, self.current_ch2_div):
        self.statusBar.showMessage(f"Saved CSV: {os.path.basename(file_path)}")

  def save_plot(self):
    file_path, _ = QtWidgets.QFileDialog.getSaveFileName(
        self,
        "Save Plot Screenshot",
        f"scope_plot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
        "PNG Image (*.png);;JPEG Image (*.jpg);;BMP Image (*.bmp)",
    )
    if file_path:
      current_w = self.display_tabs.currentWidget()
      if current_w:
        pixmap = current_w.grab()
        pixmap.save(file_path)
        self.statusBar.showMessage(f"Saved Image: {os.path.basename(file_path)}")

  def _sig_handler(self, sig, frame):
    self._emergency_cleanup()
    sys.exit(0)

  def _emergency_cleanup(self):
    if hasattr(self, "worker"):
      self.worker.is_running = False
    if hasattr(self, "worker_thread"):
      self.worker_thread.quit()
      self.worker_thread.wait(500)
    self.usb.close()

  def closeEvent(self, event: QtGui.QCloseEvent):
    self._emergency_cleanup()
    event.accept()
