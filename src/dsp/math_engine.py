import numpy as np
from typing import Dict, Optional, Tuple


class MathEngine:
  """Real-time DSP Math and FFT computation engine."""

  @staticmethod
  def compute_math_trace(
      ch1_v: np.ndarray,
      ch2_v: np.ndarray,
      operator: str = "CH1 + CH2",
  ) -> np.ndarray:
    """Computes algebraic operations between channels in physical Volts."""
    if len(ch1_v) == 0:
      return np.array([], dtype=np.float32)

    if len(ch2_v) != len(ch1_v):
      ch2_v = np.zeros_like(ch1_v)

    op = operator.upper().strip()
    if "INVERT" in op or "-CH1" in op:
      return -ch1_v
    elif "2 * CH1" in op or "2*CH1" in op:
      return 2.0 * ch1_v
    elif "-" in op or "SUB" in op:
      return ch1_v - ch2_v
    elif "*" in op or "MULT" in op:
      return ch1_v * ch2_v
    elif "/" in op or "DIV" in op:
      safe_ch2 = np.where(np.abs(ch2_v) < 1e-5, 1e-5, ch2_v)
      return np.clip(ch1_v / safe_ch2, -100.0, 100.0)
    else:  # Default: CH1 + CH2
      return ch1_v + ch2_v

  @staticmethod
  def compute_fft(
      samples_v: np.ndarray,
      sample_rate_hz: float = 1e6,
      window_name: str = "HANNing",
      unit: str = "DB",
  ) -> Tuple[np.ndarray, np.ndarray]:
    """Computes FFT spectrum from waveform voltage array.

    Returns:
      (freq_axis_hz, magnitude_spectrum)
    """
    n = len(samples_v)
    if n < 32:
      return np.array([], dtype=np.float32), np.array([], dtype=np.float32)

    win_upper = window_name.upper()
    if "HANN" in win_upper:
      window = np.hanning(n)
    elif "HAMM" in win_upper:
      window = np.hamming(n)
    elif "BLAC" in win_upper:
      window = np.blackman(n)
    elif "FLAT" in win_upper:
      window = np.ones(n)
    else:
      window = np.ones(n)

    # Remove DC component for clearer spectrum view
    ac_signal = (samples_v - np.mean(samples_v)) * window
    fft_complex = np.fft.rfft(ac_signal)
    freqs = np.fft.rfftfreq(n, d=1.0 / max(sample_rate_hz, 1.0))

    mag = np.abs(fft_complex) * 2.0 / n

    if "DB" in unit.upper():
      # dB relative to 1V RMS
      safe_mag = np.where(mag < 1e-7, 1e-7, mag)
      spec_db = 20.0 * np.log10(safe_mag)
      # Scale dB into visually pleasant range matching voltage axis
      return freqs.astype(np.float32), spec_db.astype(np.float32)
    else:
      vrms = mag / np.sqrt(2.0)
      return freqs.astype(np.float32), vrms.astype(np.float32)

  @staticmethod
  def compute_signal_metrics(
      volts: np.ndarray,
      timebase_sec: float = 1e-3,
  ) -> Dict[str, float]:
    """Computes instantaneous waveform metrics from physical voltage array."""
    if len(volts) < 16:
      return {}

    vmax = float(np.max(volts))
    vmin = float(np.min(volts))
    vpp = vmax - vmin
    vavg = float(np.mean(volts))
    vrms = float(np.sqrt(np.mean(volts**2)))

    # Zero-crossing frequency detection
    centered = volts - vavg
    zero_crossings = np.where(np.diff(np.signbit(centered)))[0]
    freq = 0.0
    period = 0.0

    if len(zero_crossings) >= 2:
      # 12 horizontal divisions across display
      total_time = 12.0 * timebase_sec
      sec_per_sample = total_time / max(len(volts), 1)
      avg_period_samples = np.mean(np.diff(zero_crossings)) * 2.0
      period = float(avg_period_samples * sec_per_sample)
      if period > 1e-9:
        freq = float(1.0 / period)

    return {
        "Vmax": vmax,
        "Vmin": vmin,
        "Vpp": vpp,
        "Vavg": vavg,
        "Vrms": vrms,
        "Freq": freq,
        "Period": period,
    }
