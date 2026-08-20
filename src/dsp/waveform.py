import csv
import logging
from typing import Tuple
import numpy as np

logger = logging.getLogger("DSO2D15.DSP")


def format_scale(val_str: str, unit: str = "V") -> str:
  """Formats scientific scale strings (e.g. 1.000e-01 -> 100 mV)."""
  try:
    val = float(val_str)
    if val >= 1.0:
      return f"{val:.2f}".rstrip("0").rstrip(".") + f" {unit}"
    elif val >= 1e-3:
      return f"{val*1e3:.2f}".rstrip("0").rstrip(".") + f" m{unit}"
    elif val >= 1e-6:
      return f"{val*1e6:.2f}".rstrip("0").rstrip(".") + f" µ{unit}"
    elif val >= 1e-9:
      return f"{val*1e9:.2f}".rstrip("0").rstrip(".") + f" n{unit}"
    else:
      return f"{val} {unit}"
  except Exception:
    return val_str


def convert_samples_to_divisions(samples: np.ndarray) -> np.ndarray:
  """Converts signed int8 ADC sample bytes into oscilloscope screen divisions.

  Hantek ADC uses 25 counts per division, centered at 0 div (signed int8).
  """
  if len(samples) == 0:
    return np.array([], dtype=np.float32)
  return samples.astype(np.float32) / 25.0


def export_waveform_csv(file_path: str, ch1_div: np.ndarray, ch2_div: np.ndarray) -> bool:
  """Exports channel division waveform arrays into a CSV file."""
  try:
    with open(file_path, "w", newline="") as f:
      writer = csv.writer(f)
      writer.writerow(["Sample_Index", "CH1_Div", "CH2_Div"])
      for idx, (v1, v2) in enumerate(zip(ch1_div, ch2_div)):
        writer.writerow([idx, f"{v1:.4f}", f"{v2:.4f}"])
    logger.info("Successfully exported CSV: %s", file_path)
    return True
  except Exception as e:
    logger.exception("Failed to export CSV to %s: %s", file_path, e)
    return False
