from typing import Any, Dict, Optional
from PyQt6 import QtCore, QtGui, QtWidgets


class ScopeControlPanel(QtWidgets.QWidget):
  """Side Control Panel with Tabs for Channels, Timebase, Trigger, Math/FFT, and DDS."""

  # Signals
  command_requested = QtCore.pyqtSignal(str, str)
  math_toggled = QtCore.pyqtSignal(bool, str, str, str)  # (enabled, operator, fft_window, fft_unit)
  trigger_level_changed = QtCore.pyqtSignal(float)
  scale_changed = QtCore.pyqtSignal(float, float, float)  # (ch1_scale_v, ch2_scale_v, timebase_sec)

  def __init__(self, parent=None):
    super().__init__(parent)
    self.setFixedWidth(300)

    self.ch1_scale_v = 0.05
    self.ch2_scale_v = 1.0
    self.timebase_sec = 0.02

    main_layout = QtWidgets.QVBoxLayout(self)
    main_layout.setContentsMargins(4, 4, 4, 4)

    self.tabs = QtWidgets.QTabWidget()
    main_layout.addWidget(self.tabs)

    self._build_channels_tab()
    self._build_timebase_tab()
    self._build_trigger_tab()
    self._build_math_tab()
    self._build_dds_tab()

  def _build_channels_tab(self):
    tab = QtWidgets.QWidget()
    layout = QtWidgets.QVBoxLayout(tab)
    layout.setSpacing(10)

    # CH1 Group
    self.grp_ch1 = QtWidgets.QGroupBox("Channel 1 (Yellow)")
    self.grp_ch1.setStyleSheet("QGroupBox { font-weight: bold; color: #FFD600; }")
    l_ch1 = QtWidgets.QFormLayout(self.grp_ch1)

    self.chk_ch1_enable = QtWidgets.QCheckBox("Enable Channel 1")
    self.chk_ch1_enable.setChecked(True)
    self.chk_ch1_enable.toggled.connect(self._on_ch1_enable_toggled)
    l_ch1.addRow(self.chk_ch1_enable)

    self.cmb_ch1_scale = QtWidgets.QComboBox()
    self.cmb_ch1_scale.addItems([
        "500 µV", "1 mV", "2 mV", "5 mV", "10 mV", "20 mV", "50 mV",
        "100 mV", "200 mV", "500 mV", "1.0 V", "2.0 V", "5.0 V", "10.0 V"
    ])
    self.cmb_ch1_scale.setCurrentText("50 mV")
    self.cmb_ch1_scale.currentTextChanged.connect(self._on_ch1_scale_changed)
    l_ch1.addRow("Scale:", self.cmb_ch1_scale)

    self.cmb_ch1_coup = QtWidgets.QComboBox()
    self.cmb_ch1_coup.addItems(["DC", "AC", "GND"])
    self.cmb_ch1_coup.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":CHANnel1:COUPling {v}", f"CH1 Coupling: {v}")
    )
    l_ch1.addRow("Coupling:", self.cmb_ch1_coup)

    self.cmb_ch1_probe = QtWidgets.QComboBox()
    self.cmb_ch1_probe.addItems(["X1", "X10", "X50", "X100", "X500", "X1000"])
    self.cmb_ch1_probe.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":CHANnel1:PROBe {v[1:]}", f"CH1 Probe: {v}")
    )
    l_ch1.addRow("Probe:", self.cmb_ch1_probe)

    layout.addWidget(self.grp_ch1)

    # CH2 Group
    self.grp_ch2 = QtWidgets.QGroupBox("Channel 2 (Cyan)")
    self.grp_ch2.setStyleSheet("QGroupBox { font-weight: bold; color: #00E5FF; }")
    l_ch2 = QtWidgets.QFormLayout(self.grp_ch2)

    self.chk_ch2_enable = QtWidgets.QCheckBox("Enable Channel 2")
    self.chk_ch2_enable.setChecked(False)
    self.chk_ch2_enable.toggled.connect(self._on_ch2_enable_toggled)
    l_ch2.addRow(self.chk_ch2_enable)

    self.cmb_ch2_scale = QtWidgets.QComboBox()
    self.cmb_ch2_scale.addItems([
        "500 µV", "1 mV", "2 mV", "5 mV", "10 mV", "20 mV", "50 mV",
        "100 mV", "200 mV", "500 mV", "1.0 V", "2.0 V", "5.0 V", "10.0 V"
    ])
    self.cmb_ch2_scale.setCurrentText("1.0 V")
    self.cmb_ch2_scale.currentTextChanged.connect(self._on_ch2_scale_changed)
    l_ch2.addRow("Scale:", self.cmb_ch2_scale)

    self.cmb_ch2_coup = QtWidgets.QComboBox()
    self.cmb_ch2_coup.addItems(["DC", "AC", "GND"])
    self.cmb_ch2_coup.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":CHANnel2:COUPling {v}", f"CH2 Coupling: {v}")
    )
    l_ch2.addRow("Coupling:", self.cmb_ch2_coup)

    self.cmb_ch2_probe = QtWidgets.QComboBox()
    self.cmb_ch2_probe.addItems(["X1", "X10", "X50", "X100", "X500", "X1000"])
    self.cmb_ch2_probe.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":CHANnel2:PROBe {v[1:]}", f"CH2 Probe: {v}")
    )
    l_ch2.addRow("Probe:", self.cmb_ch2_probe)

    layout.addWidget(self.grp_ch2)
    layout.addStretch()
    self.tabs.addTab(tab, "Vertical")

    self._set_ch2_controls_enabled(False)

  def _build_timebase_tab(self):
    tab = QtWidgets.QWidget()
    layout = QtWidgets.QFormLayout(tab)

    self.cmb_time_scale = QtWidgets.QComboBox()
    self.cmb_time_scale.addItems([
        "5 ns (200 MHz/div)", "10 ns (100 MHz/div)", "20 ns (50 MHz/div)", "50 ns (20 MHz/div)",
        "100 ns (10 MHz/div)", "200 ns (5 MHz/div)", "500 ns (2 MHz/div)",
        "1 µs (1 MHz/div)", "2 µs (500 kHz/div)", "5 µs (200 kHz/div)", "10 µs (100 kHz/div)",
        "20 µs (50 kHz/div)", "50 µs (20 kHz/div)", "100 µs (10 kHz/div)", "200 µs (5 kHz/div)",
        "500 µs (2 kHz/div)", "1 ms (1 kHz/div)", "2 ms (500 Hz/div)", "5 ms (200 Hz/div)",
        "10 ms (100 Hz/div)", "20 ms (50 Hz/div)", "50 ms (20 Hz/div)", "100 ms (10 Hz/div)",
        "200 ms (5 Hz/div)", "500 ms (2 Hz/div)", "1 s (1 Hz/div)", "2 s (0.5 Hz/div)", "5 s (0.2 Hz/div)",
        "10 s (0.1 Hz/div)", "20 s (0.05 Hz/div)", "50 s (0.02 Hz/div)", "100 s (0.01 Hz/div)"
    ])
    self.cmb_time_scale.setCurrentText("20 ms (50 Hz/div)")
    self.cmb_time_scale.currentTextChanged.connect(self._on_time_scale_changed)
    layout.addRow("Timebase:", self.cmb_time_scale)

    self.cmb_acq_type = QtWidgets.QComboBox()
    self.cmb_acq_type.addItems(["NORMal", "AVERages", "PEAK", "HRESolution"])
    self.cmb_acq_type.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":ACQuire:TYPE {v}", f"Acquisition: {v}")
    )
    layout.addRow("Acquisition:", self.cmb_acq_type)

    self.cmb_mem_depth = QtWidgets.QComboBox()
    self.cmb_mem_depth.addItems(["4K", "40K", "80K"])
    self.cmb_mem_depth.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":ACQuire:POINts {v}", f"Memory Depth: {v}")
    )
    layout.addRow("Memory Depth:", self.cmb_mem_depth)

    self.tabs.addTab(tab, "Horizontal")

  def _build_trigger_tab(self):
    tab = QtWidgets.QWidget()
    layout = QtWidgets.QFormLayout(tab)

    self.cmb_trig_mode = QtWidgets.QComboBox()
    self.cmb_trig_mode.addItems(["EDGE", "PULSe", "TV", "SLOPe", "TIMeout", "WINdow"])
    self.cmb_trig_mode.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":TRIGger:MODE {v}", f"Trigger Type: {v}")
    )
    layout.addRow("Mode:", self.cmb_trig_mode)

    self.cmb_trig_sweep = QtWidgets.QComboBox()
    self.cmb_trig_sweep.addItems(["AUTO", "NORMal", "SINGle"])
    self.cmb_trig_sweep.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":TRIGger:SWEep {v}", f"Trigger Sweep: {v}")
    )
    layout.addRow("Sweep:", self.cmb_trig_sweep)

    self.cmb_trig_src = QtWidgets.QComboBox()
    self.cmb_trig_src.addItems(["CHANnel1", "CHANnel2"])
    self.cmb_trig_src.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":TRIGger:EDGe:SOURce {v}", f"Trigger Source: {v}")
    )
    layout.addRow("Source:", self.cmb_trig_src)

    self.cmb_trig_slope = QtWidgets.QComboBox()
    self.cmb_trig_slope.addItems(["RISIng", "FALLing", "EITHer"])
    self.cmb_trig_slope.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":TRIGger:EDGe:SLOPe {v}", f"Trigger Slope: {v}")
    )
    layout.addRow("Slope:", self.cmb_trig_slope)

    self.spn_trig_level = QtWidgets.QDoubleSpinBox()
    self.spn_trig_level.setRange(-50.0, 50.0)
    self.spn_trig_level.setSingleStep(0.01)
    self.spn_trig_level.setDecimals(3)
    self.spn_trig_level.setSuffix(" V")
    self.spn_trig_level.setValue(0.016)
    self.spn_trig_level.valueChanged.connect(self._on_trig_level_changed)
    layout.addRow("Level:", self.spn_trig_level)

    self.tabs.addTab(tab, "Trigger")

  def _build_math_tab(self):
    tab = QtWidgets.QWidget()
    layout = QtWidgets.QVBoxLayout(tab)

    grp_math = QtWidgets.QGroupBox("Math & FFT Channel (Magenta)")
    grp_math.setStyleSheet("QGroupBox { font-weight: bold; color: #E040FB; }")
    l_math = QtWidgets.QFormLayout(grp_math)

    self.chk_math_enable = QtWidgets.QCheckBox("Enable Math Trace")
    self.chk_math_enable.setChecked(False)
    self.chk_math_enable.toggled.connect(self._emit_math_state)
    l_math.addRow(self.chk_math_enable)

    self.cmb_math_op = QtWidgets.QComboBox()
    self.cmb_math_op.addItems([
        "FFT (CH1 Spectrum)", "CH1 + CH2", "CH1 - CH2", "CH1 * CH2", "CH1 / CH2",
        "Invert (-CH1)", "2 * CH1"
    ])
    self.cmb_math_op.currentTextChanged.connect(self._emit_math_state)
    l_math.addRow("Operator:", self.cmb_math_op)

    self.cmb_fft_win = QtWidgets.QComboBox()
    self.cmb_fft_win.addItems(["HANNing", "HAMMing", "BLACkman", "RECTangle", "FLATtop"])
    self.cmb_fft_win.currentTextChanged.connect(self._emit_math_state)
    l_math.addRow("FFT Window:", self.cmb_fft_win)

    self.cmb_fft_unit = QtWidgets.QComboBox()
    self.cmb_fft_unit.addItems(["DB (dBV)", "VRMS"])
    self.cmb_fft_unit.currentTextChanged.connect(self._emit_math_state)
    l_math.addRow("FFT Unit:", self.cmb_fft_unit)

    layout.addWidget(grp_math)
    layout.addStretch()
    self.tabs.addTab(tab, "Math / FFT")

  def _build_dds_tab(self):
    tab = QtWidgets.QWidget()
    layout = QtWidgets.QFormLayout(tab)

    self.chk_dds_on = QtWidgets.QCheckBox("DDS Output ON")
    self.chk_dds_on.setChecked(False)
    self.chk_dds_on.toggled.connect(
        lambda on: self.command_requested.emit(f":DDS:SWITch {'ON' if on else 'OFF'}", f"DDS Output: {'ON' if on else 'OFF'}")
    )
    layout.addRow(self.chk_dds_on)

    self.cmb_dds_type = QtWidgets.QComboBox()
    self.cmb_dds_type.addItems(["SINE", "SQUAre", "RAMP", "EXP", "NOISe", "DC"])
    self.cmb_dds_type.currentTextChanged.connect(
        lambda v: self.command_requested.emit(f":DDS:TYPE {v}", f"DDS Waveform: {v}")
    )
    layout.addRow("Waveform:", self.cmb_dds_type)

    self.spn_dds_freq = QtWidgets.QDoubleSpinBox()
    self.spn_dds_freq.setRange(1.0, 25000000.0)
    self.spn_dds_freq.setValue(1000.0)
    self.spn_dds_freq.setSuffix(" Hz")
    self.spn_dds_freq.valueChanged.connect(
        lambda v: self.command_requested.emit(f":DDS:FREQ {v:.0f}", f"DDS Frequency: {v:.0f}Hz")
    )
    layout.addRow("Frequency:", self.spn_dds_freq)

    self.spn_dds_amp = QtWidgets.QDoubleSpinBox()
    self.spn_dds_amp.setRange(0.0, 7.0)
    self.spn_dds_amp.setValue(1.5)
    self.spn_dds_amp.setSuffix(" Vpp")
    self.spn_dds_amp.valueChanged.connect(
        lambda v: self.command_requested.emit(f":DDS:AMP {v:.2f}", f"DDS Amplitude: {v:.2f}V")
    )
    layout.addRow("Amplitude:", self.spn_dds_amp)

    self.tabs.addTab(tab, "DDS Gen")

  def sync_hardware_state(self, settings: Dict[str, Any]):
    """Synchronizes ALL UI controls with hardware state queried from the scope without loops."""
    # 1. Channels Enable
    ch1_on = settings.get("ch1_on", True)
    ch2_on = settings.get("ch2_on", False)
    self.update_channel_states(ch1_on, ch2_on)

    # 2. CH1 Scale
    ch1_scale_v = settings.get("ch1_scale_v")
    if ch1_scale_v is not None:
      self.ch1_scale_v = ch1_scale_v
      self._select_scale_item(self.cmb_ch1_scale, ch1_scale_v)

    # 3. CH2 Scale
    ch2_scale_v = settings.get("ch2_scale_v")
    if ch2_scale_v is not None:
      self.ch2_scale_v = ch2_scale_v
      self._select_scale_item(self.cmb_ch2_scale, ch2_scale_v)

    # 4. CH1 & CH2 Coupling
    ch1_coup = settings.get("ch1_coup")
    if ch1_coup:
      self._select_combo_text(self.cmb_ch1_coup, ch1_coup)
    ch2_coup = settings.get("ch2_coup")
    if ch2_coup:
      self._select_combo_text(self.cmb_ch2_coup, ch2_coup)

    # 5. CH1 & CH2 Probe
    ch1_prob = settings.get("ch1_prob")
    if ch1_prob:
      self._select_probe_item(self.cmb_ch1_probe, ch1_prob)
    ch2_prob = settings.get("ch2_prob")
    if ch2_prob:
      self._select_probe_item(self.cmb_ch2_probe, ch2_prob)

    # 6. Timebase Scale
    timebase_sec = settings.get("timebase_sec")
    if timebase_sec is not None:
      self.timebase_sec = timebase_sec
      self._select_timebase_item(self.cmb_time_scale, timebase_sec)

    # 7. Acquisition Mode & Depth
    acq_type = settings.get("acq_type")
    if acq_type:
      self._select_combo_text(self.cmb_acq_type, acq_type)
    mem_depth = settings.get("mem_depth")
    if mem_depth:
      self._select_combo_text(self.cmb_mem_depth, mem_depth)

    # 8. Trigger Controls
    trig_mode = settings.get("trig_mode")
    if trig_mode:
      self._select_combo_text(self.cmb_trig_mode, trig_mode)
    trig_swe = settings.get("trig_swe")
    if trig_swe:
      self._select_combo_text(self.cmb_trig_sweep, trig_swe)
    trig_src = settings.get("trig_src")
    if trig_src:
      self._select_combo_text(self.cmb_trig_src, trig_src)
    trig_slope = settings.get("trig_slope")
    if trig_slope:
      self._select_combo_text(self.cmb_trig_slope, trig_slope)
    trig_level = settings.get("trig_level")
    if trig_level is not None:
      self.spn_trig_level.blockSignals(True)
      self.spn_trig_level.setValue(trig_level)
      self.spn_trig_level.blockSignals(False)

    # 9. Math & FFT State Sync
    math_disp = settings.get("math_disp")
    if math_disp is not None:
      is_math_on = (math_disp.upper() in ("ON", "1"))
      self.chk_math_enable.blockSignals(True)
      self.chk_math_enable.setChecked(is_math_on)
      self.chk_math_enable.blockSignals(False)

    math_oper = settings.get("math_oper")
    if math_oper:
      self._select_math_oper(math_oper)

    fft_win = settings.get("math_fft_wind")
    if fft_win:
      self._select_combo_text(self.cmb_fft_win, fft_win)

    fft_unit = settings.get("math_fft_unit")
    if fft_unit:
      self._select_combo_text(self.cmb_fft_unit, fft_unit)

    # 10. DDS Signal Generator Sync
    dds_swit = settings.get("dds_swit")
    if dds_swit is not None:
      is_dds_on = (dds_swit.upper() in ("ON", "1"))
      self.chk_dds_on.blockSignals(True)
      self.chk_dds_on.setChecked(is_dds_on)
      self.chk_dds_on.blockSignals(False)

    dds_type = settings.get("dds_type")
    if dds_type:
      self._select_combo_text(self.cmb_dds_type, dds_type)

    dds_freq = settings.get("dds_freq")
    if dds_freq is not None:
      self.spn_dds_freq.blockSignals(True)
      self.spn_dds_freq.setValue(dds_freq)
      self.spn_dds_freq.blockSignals(False)

    dds_amp = settings.get("dds_amp")
    if dds_amp is not None:
      self.spn_dds_amp.blockSignals(True)
      self.spn_dds_amp.setValue(dds_amp)
      self.spn_dds_amp.blockSignals(False)

  def _select_math_oper(self, oper: str):
    self.cmb_math_op.blockSignals(True)
    op_clean = oper.upper().strip()
    if "FFT" in op_clean:
      self._select_combo_text(self.cmb_math_op, "FFT")
    elif "ADD" in op_clean or "+" in op_clean:
      self._select_combo_text(self.cmb_math_op, "CH1 + CH2")
    elif "SUB" in op_clean or "-" in op_clean:
      self._select_combo_text(self.cmb_math_op, "CH1 - CH2")
    elif "MULT" in op_clean or "*" in op_clean:
      self._select_combo_text(self.cmb_math_op, "CH1 * CH2")
    elif "DIV" in op_clean or "/" in op_clean:
      self._select_combo_text(self.cmb_math_op, "CH1 / CH2")
    self.cmb_math_op.blockSignals(False)

  def _select_combo_text(self, combo: QtWidgets.QComboBox, target_text: str):
    combo.blockSignals(True)
    target_clean = target_text.upper().strip()
    for i in range(combo.count()):
      item_text = combo.itemText(i).upper().strip()
      if item_text.startswith(target_clean) or target_clean.startswith(item_text) or target_clean in item_text:
        combo.setCurrentIndex(i)
        break
    combo.blockSignals(False)

  def _select_scale_item(self, combo: QtWidgets.QComboBox, scale_val: float):
    combo.blockSignals(True)
    val_map = {
        0.0005: "500 µV", 0.001: "1 mV", 0.002: "2 mV", 0.005: "5 mV",
        0.01: "10 mV", 0.02: "20 mV", 0.05: "50 mV", 0.1: "100 mV",
        0.2: "200 mV", 0.5: "500 mV", 1.0: "1.0 V", 2.0: "2.0 V",
        5.0: "5.0 V", 10.0: "10.0 V"
    }
    closest_key = min(val_map.keys(), key=lambda k: abs(k - scale_val))
    target_str = val_map[closest_key]
    idx = combo.findText(target_str)
    if idx >= 0:
      combo.setCurrentIndex(idx)
    combo.blockSignals(False)

  def _select_probe_item(self, combo: QtWidgets.QComboBox, probe_str: str):
    combo.blockSignals(True)
    try:
      prob_num = int(float(probe_str))
      target = f"X{prob_num}"
      idx = combo.findText(target)
      if idx >= 0:
        combo.setCurrentIndex(idx)
    except Exception:
      pass
    combo.blockSignals(False)

  def _select_timebase_item(self, combo: QtWidgets.QComboBox, tim_val: float):
    combo.blockSignals(True)
    val_map = {
        5e-9: "5 ns", 1e-8: "10 ns", 2e-8: "20 ns", 5e-8: "50 ns",
        1e-7: "100 ns", 2e-7: "200 ns", 5e-7: "500 ns",
        1e-6: "1 µs", 2e-6: "2 µs", 5e-6: "5 µs", 1e-5: "10 µs",
        2e-5: "20 µs", 5e-5: "50 µs", 1e-4: "100 µs", 2e-4: "200 µs",
        5e-4: "500 µs", 1e-3: "1 ms", 2e-3: "2 ms", 5e-3: "5 ms",
        1e-2: "10 ms", 2e-2: "20 ms", 5e-2: "50 ms", 1e-1: "100 ms",
        2e-1: "200 ms", 5e-1: "500 ms", 1.0: "1 s", 2.0: "2 s", 5.0: "5 s",
        10.0: "10 s", 20.0: "20 s", 50.0: "50 s", 100.0: "100 s"
    }
    closest_key = min(val_map.keys(), key=lambda k: abs(k - tim_val))
    prefix = val_map[closest_key]
    for i in range(combo.count()):
      if combo.itemText(i).startswith(prefix):
        combo.setCurrentIndex(i)
        break
    combo.blockSignals(False)

  def _emit_math_state(self):
    enabled = self.chk_math_enable.isChecked()
    op_text = self.cmb_math_op.currentText()
    win_text = self.cmb_fft_win.currentText()
    unit_text = self.cmb_fft_unit.currentText()
    self.math_toggled.emit(enabled, op_text, win_text, unit_text)

    if enabled:
      self.command_requested.emit(":MATH:DISPlay ON", "Scope Hardware Math: ON")
      if "FFT" in op_text:
        self.command_requested.emit(":MATH:OPERator FFT", "Math Operator: FFT")
      elif "+" in op_text:
        self.command_requested.emit(":MATH:OPERator ADD", "Math Operator: ADD")
      elif "-" in op_text:
        self.command_requested.emit(":MATH:OPERator SUBTract", "Math Operator: SUB")
      elif "*" in op_text:
        self.command_requested.emit(":MATH:OPERator MULTiply", "Math Operator: MULT")
      elif "/" in op_text:
        self.command_requested.emit(":MATH:OPERator DIVision", "Math Operator: DIV")
    else:
      self.command_requested.emit(":MATH:DISPlay OFF", "Scope Hardware Math: OFF")

  def _on_trig_level_changed(self, v: float):
    self.trigger_level_changed.emit(v)
    self.command_requested.emit(f":TRIGger:EDGe:LEVel {v:.3f}", f"Trigger Level: {v:.3f}V")

  def _on_ch1_enable_toggled(self, enabled: bool):
    self.cmb_ch1_scale.setEnabled(enabled)
    self.cmb_ch1_coup.setEnabled(enabled)
    self.cmb_ch1_probe.setEnabled(enabled)
    self.command_requested.emit(
        f":CHANnel1:DISPlay {'ON' if enabled else 'OFF'}",
        f"CH1 Display: {'ON' if enabled else 'OFF'}",
    )

  def _on_ch2_enable_toggled(self, enabled: bool):
    self._set_ch2_controls_enabled(enabled)
    self.command_requested.emit(
        f":CHANnel2:DISPlay {'ON' if enabled else 'OFF'}",
        f"CH2 Display: {'ON' if enabled else 'OFF'}",
    )

  def _set_ch2_controls_enabled(self, enabled: bool):
    self.cmb_ch2_scale.setEnabled(enabled)
    self.cmb_ch2_coup.setEnabled(enabled)
    self.cmb_ch2_probe.setEnabled(enabled)

  def update_channel_states(self, ch1_on: bool, ch2_on: bool):
    self.chk_ch1_enable.blockSignals(True)
    self.chk_ch1_enable.setChecked(ch1_on)
    self.cmb_ch1_scale.setEnabled(ch1_on)
    self.cmb_ch1_coup.setEnabled(ch1_on)
    self.cmb_ch1_probe.setEnabled(ch1_on)
    self.chk_ch1_enable.blockSignals(False)

    self.chk_ch2_enable.blockSignals(True)
    self.chk_ch2_enable.setChecked(ch2_on)
    self._set_ch2_controls_enabled(ch2_on)
    self.chk_ch2_enable.blockSignals(False)

  def _on_ch1_scale_changed(self, text: str):
    val_map = {
        "500 µV": 0.0005, "1 mV": 0.001, "2 mV": 0.002, "5 mV": 0.005,
        "10 mV": 0.01, "20 mV": 0.02, "50 mV": 0.05, "100 mV": 0.1,
        "200 mV": 0.2, "500 mV": 0.5, "1.0 V": 1.0, "2.0 V": 2.0,
        "5.0 V": 5.0, "10.0 V": 10.0
    }
    if text in val_map:
      self.ch1_scale_v = val_map[text]
      self.scale_changed.emit(self.ch1_scale_v, self.ch2_scale_v, self.timebase_sec)
      self.command_requested.emit(f":CHANnel1:SCALe {val_map[text]}", f"CH1 Scale: {text}/div")

  def _on_ch2_scale_changed(self, text: str):
    val_map = {
        "500 µV": 0.0005, "1 mV": 0.001, "2 mV": 0.002, "5 mV": 0.005,
        "10 mV": 0.01, "20 mV": 0.02, "50 mV": 0.05, "100 mV": 0.1,
        "200 mV": 0.2, "500 mV": 0.5, "1.0 V": 1.0, "2.0 V": 2.0,
        "5.0 V": 5.0, "10.0 V": 10.0
    }
    if text in val_map:
      self.ch2_scale_v = val_map[text]
      self.scale_changed.emit(self.ch1_scale_v, self.ch2_scale_v, self.timebase_sec)
      self.command_requested.emit(f":CHANnel2:SCALe {val_map[text]}", f"CH2 Scale: {text}/div")

  def _on_time_scale_changed(self, text: str):
    val_map = {
        "5 ns": 5e-9, "10 ns": 1e-8, "20 ns": 2e-8, "50 ns": 5e-8,
        "100 ns": 1e-7, "200 ns": 2e-7, "500 ns": 5e-7,
        "1 µs": 1e-6, "2 µs": 2e-6, "5 µs": 5e-6, "10 µs": 1e-5,
        "20 µs": 2e-5, "50 µs": 5e-5, "100 µs": 1e-4, "200 µs": 2e-4,
        "500 µs": 5e-4, "1 ms": 1e-3, "2 ms": 2e-3, "5 ms": 5e-3,
        "10 ms": 1e-2, "20 ms": 2e-2, "50 ms": 5e-2, "100 ms": 1e-1,
        "200 ms": 2e-1, "500 ms": 5e-1, "1 s": 1.0, "2 s": 2.0, "5 s": 5.0,
        "10 s": 10.0, "20 s": 20.0, "50 s": 50.0, "100 s": 100.0
    }
    for key, val in val_map.items():
      if text.startswith(key):
        self.timebase_sec = val
        self.scale_changed.emit(self.ch1_scale_v, self.ch2_scale_v, self.timebase_sec)
        self.command_requested.emit(f":TIMebase:SCALe {val}", f"Timebase: {key}/div")
        break
