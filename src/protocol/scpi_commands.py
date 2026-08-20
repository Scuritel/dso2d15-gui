"""SCPI Command Definitions for Hantek DSO2000 / DSO2D20 Series.

Based on official DSO2D20 Programming Guide.
"""

# 3.1 General Commands
CLS = "*CLS"
IDN_QUERY = "*IDN?"
RST = "*RST"

# 3.15 AutoScale / AutoSet
AUTOSCALE = ":AUToscale"

# 3.16 Acquisition Running Control
RUN_ON = ":RUNing ON"
RUN_OFF = ":RUNing OFF"

# 3.17 Single Sequence Trigger
SINGLE = ":SINGle"

# 3.13 System Commands
SYSTEM_GAM_QUERY = ":SYSTem:GAM?"
SYSTEM_RAM_QUERY = ":SYSTem:RAM?"
SYSTEM_PON_LATEST = ":SYSTem:PON LATest"
SYSTEM_PON_DEFAULT = ":SYSTem:PON DEFault"
SYSTEM_PON_QUERY = ":SYSTem:PON?"
SYSTEM_LANG_QUERY = ":SYSTem:LANGuage?"
SYSTEM_LOCK_ON = ":SYSTem:LOCKed ON"
SYSTEM_LOCK_OFF = ":SYSTem:LOCKed OFF"
SYSTEM_LOCK_QUERY = ":SYSTem:LOCKed?"

# 3.2 Channel Commands Builders
def ch_display(ch: int, enable: bool) -> str:
  return f":CHANnel{ch}:DISPlay {'ON' if enable else 'OFF'}"

def ch_display_query(ch: int) -> str:
  return f":CHANnel{ch}:DISPlay?"

def ch_coupling(ch: int, mode: str) -> str:
  return f":CHANnel{ch}:COUPling {mode.upper()}"

def ch_coupling_query(ch: int) -> str:
  return f":CHANnel{ch}:COUPling?"

def ch_scale(ch: int, volts_per_div: float) -> str:
  return f":CHANnel{ch}:SCALe {volts_per_div:.4e}"

def ch_scale_query(ch: int) -> str:
  return f":CHANnel{ch}:SCALe?"

def ch_offset(ch: int, offset_volts: float) -> str:
  return f":CHANnel{ch}:OFFSet {offset_volts:.4e}"

def ch_offset_query(ch: int) -> str:
  return f":CHANnel{ch}:OFFSet?"

def ch_probe(ch: int, atten: str) -> str:
  return f":CHANnel{ch}:PROBe {atten.upper()}"

def ch_probe_query(ch: int) -> str:
  return f":CHANnel{ch}:PROBe?"

def ch_bwlimit(ch: int, limit: str) -> str:
  return f":CHANnel{ch}:BWLimit {limit.upper()}"

def ch_bwlimit_query(ch: int) -> str:
  return f":CHANnel{ch}:BWLimit?"

# 3.3 Timebase Commands Builders
def timebase_scale(seconds_per_div: float) -> str:
  return f":TIMebase:SCALe {seconds_per_div:.6e}"

TIMEBASE_SCALE_QUERY = ":TIMebase:SCALe?"

def timebase_pos(pos_seconds: float) -> str:
  return f":TIMebase:POSition {pos_seconds:.6e}"

TIMEBASE_POS_QUERY = ":TIMebase:POSition?"
TIMEBASE_MODE_QUERY = ":TIMebase:MODE?"

# 3.4 Acquire Commands
ACQUIRE_SRATE_QUERY = ":ACQuire:SRATe?"
ACQUIRE_TYPE_QUERY = ":ACQuire:TYPE?"
ACQUIRE_POINTS_QUERY = ":ACQuire:POINts?"

# 3.5 Trigger Commands
TRIGGER_STAT_QUERY = ":TRIGger:STATus?"
TRIGGER_SWEEP_QUERY = ":TRIGger:SWEep?"
TRIGGER_FORCE = ":TRIGger:FORCe"

def trigger_sweep(sweep: str) -> str:
  return f":TRIGger:SWEep {sweep.upper()}"

# 3.8 Waveform Data Query
def wav_data_all(source: str = "Channel1") -> str:
  return f":WAVeform:DATA:ALL? {source}"
