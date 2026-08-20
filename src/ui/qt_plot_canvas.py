from typing import Optional, Tuple
from PyQt6 import QtCore, QtGui, QtWidgets
import numpy as np
import pyqtgraph as pg


class ScopePlotWidget(QtWidgets.QWidget):
  """Time-domain hardware-accelerated Oscilloscope screen for CH1 & CH2 traces."""

  def __init__(self, parent=None):
    super().__init__(parent)

    pg.setConfigOption("background", "#08090b")
    pg.setConfigOption("foreground", "#8c909e")
    pg.setConfigOptions(antialias=True)

    layout = QtWidgets.QVBoxLayout(self)
    layout.setContentsMargins(0, 0, 0, 0)

    self.plot_widget = pg.PlotWidget()
    self.plot_widget.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.NoContextMenu)
    layout.addWidget(self.plot_widget)

    self.plot_item = self.plot_widget.getPlotItem()
    self.plot_item.setMenuEnabled(False)
    self.plot_item.setMouseEnabled(x=False, y=False)
    self.plot_item.hideButtons()

    self.plot_item.showGrid(x=True, y=True, alpha=0.3)
    self.plot_item.setLabel("left", "Voltage", units="V")
    self.plot_item.setLabel("bottom", "Time", units="s")

    # Trace Curves
    pen_ch1 = pg.mkPen(color="#FFD600", width=1.8)  # Yellow
    pen_ch2 = pg.mkPen(color="#00E5FF", width=1.8)  # Cyan

    self.curve_ch1 = self.plot_item.plot(name="CH1", pen=pen_ch1)
    self.curve_ch2 = self.plot_item.plot(name="CH2", pen=pen_ch2)

    # Trigger Level Line
    self.trig_line = pg.InfiniteLine(
        angle=0,
        movable=False,
        pen=pg.mkPen("#FF9100", width=1.2, style=QtCore.Qt.PenStyle.DashDotLine),
        label="T: {value:.2f}V",
        labelOpts={"position": 0.95, "color": "#FF9100", "fill": "#16181dcc"},
    )
    self.plot_item.addItem(self.trig_line, ignoreBounds=True)

    # Crosshair lines
    self.v_line = pg.InfiniteLine(
        angle=90,
        movable=False,
        pen=pg.mkPen("#4a5060", style=QtCore.Qt.PenStyle.DashLine),
    )
    self.h_line = pg.InfiniteLine(
        angle=0,
        movable=False,
        pen=pg.mkPen("#4a5060", style=QtCore.Qt.PenStyle.DashLine),
    )
    self.plot_item.addItem(self.v_line, ignoreBounds=True)
    self.plot_item.addItem(self.h_line, ignoreBounds=True)

    self.cursor_text = pg.TextItem(
        text="", color="#e1e3e6", anchor=(0, 1), fill=pg.mkBrush("#14161bcc")
    )
    self.plot_item.addItem(self.cursor_text, ignoreBounds=True)

    self.proxy = pg.SignalProxy(
        self.plot_widget.scene().sigMouseMoved,
        rateLimit=60,
        slot=self._on_mouse_moved,
    )

    self.time_axis_sec = np.array([], dtype=np.float32)
    self.current_ch1_v = np.array([], dtype=np.float32)
    self.current_ch2_v = np.array([], dtype=np.float32)

    self.ch1_scale_v = 0.1
    self.timebase_sec = 5e-3
    self.ch1_enabled = True
    self.ch2_enabled = False

    self.set_display_ranges(0.1, 5e-3)

  def set_display_ranges(self, volts_per_div: float, timebase_sec: float):
    self.ch1_scale_v = max(volts_per_div, 1e-4)
    self.timebase_sec = max(timebase_sec, 1e-9)

    v_limit = 4.0 * self.ch1_scale_v
    self.plot_item.setYRange(-v_limit, v_limit, padding=0.0)

    t_limit = 6.0 * self.timebase_sec
    self.plot_item.setXRange(-t_limit, t_limit, padding=0.0)

  def set_trigger_level(self, level_volts: float):
    self.trig_line.setValue(level_volts)

  def update_waveforms(
      self,
      ch1_v: np.ndarray,
      ch2_v: np.ndarray,
      ch1_on: bool = True,
      ch2_on: bool = False,
      timebase_sec: float = 5e-3,
      volts_per_div: float = 0.1,
  ):
    self.ch1_enabled = ch1_on
    self.ch2_enabled = ch2_on

    if len(ch1_v) == 0 and len(ch2_v) == 0:
      return

    n_points = len(ch1_v) if len(ch1_v) > 0 else len(ch2_v)
    self.set_display_ranges(volts_per_div, timebase_sec)

    t_half = 6.0 * self.timebase_sec
    self.time_axis_sec = np.linspace(-t_half, t_half, n_points, dtype=np.float32)

    self.current_ch1_v = ch1_v
    self.current_ch2_v = ch2_v

    if ch1_on and len(ch1_v) > 0:
      self.curve_ch1.setData(self.time_axis_sec, self.current_ch1_v)
    else:
      self.curve_ch1.clear()

    if ch2_on and len(ch2_v) > 0:
      self.curve_ch2.setData(self.time_axis_sec, self.current_ch2_v)
    else:
      self.curve_ch2.clear()

  def _format_time_si(self, t_sec: float) -> str:
    abs_t = abs(t_sec)
    sign = "-" if t_sec < 0 else "+"
    if abs_t >= 1.0:
      return f"{sign}{abs_t:.2f} s"
    elif abs_t >= 1e-3:
      return f"{sign}{abs_t*1e3:.2f} ms"
    elif abs_t >= 1e-6:
      return f"{sign}{abs_t*1e6:.2f} µs"
    elif abs_t >= 1e-9:
      return f"{sign}{abs_t*1e9:.1f} ns"
    else:
      return f"{t_sec:.2e} s"

  def _format_volt_si(self, v_val: float) -> str:
    abs_v = abs(v_val)
    sign = "-" if v_val < 0 else "+"
    if abs_v >= 1.0:
      return f"{sign}{abs_v:.2f} V"
    elif abs_v >= 1e-3:
      return f"{sign}{abs_v*1e3:.1f} mV"
    else:
      return f"{v_val:.3f} V"

  def _on_mouse_moved(self, evt):
    pos = evt[0]
    if self.plot_widget.sceneBoundingRect().contains(pos):
      mouse_point = self.plot_item.vb.mapSceneToView(pos)
      t_val = mouse_point.x()
      v_val = mouse_point.y()
      self.v_line.setPos(t_val)
      self.h_line.setPos(v_val)

      t_half = 6.0 * self.timebase_sec
      n_pts = len(self.current_ch1_v)
      if n_pts > 0 and 2.0 * t_half > 0:
        norm_pos = (t_val + t_half) / (2.0 * t_half)
        idx = int(np.clip(round(norm_pos * (n_pts - 1)), 0, n_pts - 1))
      else:
        idx = -1

      readout = f"Time: {self._format_time_si(t_val)} | Level: {self._format_volt_si(v_val)}"
      if self.ch1_enabled and 0 <= idx < len(self.current_ch1_v):
        readout += f" | CH1: {self._format_volt_si(self.current_ch1_v[idx])}"
      if self.ch2_enabled and 0 <= idx < len(self.current_ch2_v):
        readout += f" | CH2: {self._format_volt_si(self.current_ch2_v[idx])}"

      self.cursor_text.setText(readout)
      self.cursor_text.setPos(t_val, v_val)

  def export_image(self, file_path: str):
    """Exports screenshot of the plot widget natively via Qt."""
    pixmap = self.plot_widget.grab()
    pixmap.save(file_path)


class MathPlotWidget(QtWidgets.QWidget):
  """Dedicated Hardware-Accelerated Math & FFT Spectrum Analyzer Screen."""

  def __init__(self, parent=None):
    super().__init__(parent)

    layout = QtWidgets.QVBoxLayout(self)
    layout.setContentsMargins(0, 0, 0, 0)

    self.plot_widget = pg.PlotWidget()
    self.plot_widget.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.NoContextMenu)
    layout.addWidget(self.plot_widget)

    self.plot_item = self.plot_widget.getPlotItem()
    self.plot_item.setMenuEnabled(False)
    self.plot_item.setMouseEnabled(x=False, y=False)
    self.plot_item.hideButtons()

    self.plot_item.showGrid(x=True, y=True, alpha=0.3)

    # Math Curve (Vibrant Magenta)
    pen_math = pg.mkPen(color="#E040FB", width=2.0)
    self.curve_math = self.plot_item.plot(name="MATH", pen=pen_math)

    # Peak Marker Text
    self.peak_label = pg.TextItem(text="", color="#00E5FF", anchor=(0.5, 1.2), fill=pg.mkBrush("#16181dcc"))
    self.plot_item.addItem(self.peak_label, ignoreBounds=True)

    # Crosshair
    self.v_line = pg.InfiniteLine(angle=90, movable=False, pen=pg.mkPen("#7a4090", style=QtCore.Qt.PenStyle.DashLine))
    self.h_line = pg.InfiniteLine(angle=0, movable=False, pen=pg.mkPen("#7a4090", style=QtCore.Qt.PenStyle.DashLine))
    self.plot_item.addItem(self.v_line, ignoreBounds=True)
    self.plot_item.addItem(self.h_line, ignoreBounds=True)

    self.cursor_text = pg.TextItem(text="", color="#e1e3e6", anchor=(0, 1), fill=pg.mkBrush("#14161bcc"))
    self.plot_item.addItem(self.cursor_text, ignoreBounds=True)

    self.proxy = pg.SignalProxy(
        self.plot_widget.scene().sigMouseMoved,
        rateLimit=60,
        slot=self._on_mouse_moved,
    )

    self.is_fft_mode = False
    self.x_data = np.array([], dtype=np.float32)
    self.y_data = np.array([], dtype=np.float32)

  def update_math_display(
      self,
      x_axis: np.ndarray,
      y_math: np.ndarray,
      is_fft: bool = False,
      operator_name: str = "MATH",
      unit_name: str = "V",
  ):
    """Updates dedicated Math/FFT plot."""
    self.is_fft_mode = is_fft
    self.x_data = x_axis
    self.y_data = y_math

    if len(y_math) == 0:
      self.curve_math.clear()
      self.peak_label.setText("")
      return

    if is_fft:
      self.plot_item.setLabel("bottom", "Frequency", units="Hz")
      self.plot_item.setLabel("left", "Magnitude", units=unit_name)
      if len(x_axis) > 0:
        self.plot_item.setXRange(0, float(np.max(x_axis)), padding=0.02)
        y_min = float(np.min(y_math))
        y_max = float(np.max(y_math))
        self.plot_item.setYRange(y_min - 5, y_max + 10, padding=0.05)

        # Track Peak Harmonic
        peak_idx = int(np.argmax(y_math))
        peak_f = x_axis[peak_idx]
        peak_p = y_math[peak_idx]
        self.peak_label.setText(f"Peak: {self._format_freq_si(peak_f)} ({peak_p:.1f} {unit_name})")
        self.peak_label.setPos(peak_f, peak_p)
    else:
      self.plot_item.setLabel("bottom", "Time", units="s")
      self.plot_item.setLabel("left", operator_name, units="V")
      self.peak_label.setText("")
      if len(x_axis) > 0:
        self.plot_item.setXRange(float(np.min(x_axis)), float(np.max(x_axis)), padding=0.0)
        y_abs = max(float(np.max(np.abs(y_math))), 0.1)
        self.plot_item.setYRange(-y_abs * 1.2, y_abs * 1.2, padding=0.0)

    self.curve_math.setData(x_axis, y_math)

  def _format_freq_si(self, f_hz: float) -> str:
    if f_hz >= 1e6:
      return f"{f_hz/1e6:.3f} MHz"
    elif f_hz >= 1e3:
      return f"{f_hz/1e3:.2f} kHz"
    else:
      return f"{f_hz:.1f} Hz"

  def _on_mouse_moved(self, evt):
    pos = evt[0]
    if self.plot_widget.sceneBoundingRect().contains(pos):
      mouse_point = self.plot_item.vb.mapSceneToView(pos)
      x_val = mouse_point.x()
      y_val = mouse_point.y()
      self.v_line.setPos(x_val)
      self.h_line.setPos(y_val)

      if self.is_fft_mode:
        readout = f"Freq: {self._format_freq_si(x_val)} | Mag: {y_val:+.1f} dBV"
      else:
        readout = f"Time: {x_val*1e3:+.2f} ms | Math: {y_val:+.3f} V"

      self.cursor_text.setText(readout)
      self.cursor_text.setPos(x_val, y_val)

  def export_image(self, file_path: str):
    """Exports screenshot of the math plot widget natively via Qt."""
    pixmap = self.plot_widget.grab()
    pixmap.save(file_path)
