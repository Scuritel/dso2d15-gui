import logging
import struct
from typing import Any, Dict, Optional, Tuple
import numpy as np

logger = logging.getLogger("DSO2D15.Parser")


def parse_waveform_packet(raw: bytes) -> Optional[Tuple[Dict[str, Any], np.ndarray]]:
  """Parses a complete IEEE 488.2 binary waveform packet (Section 3.8.1).

  Packet Format:
    data[0..1]: "#9"
    data[2..10]: Length of current data packet in bytes (ASCII)
    data[11..19]: Total byte length of data volume (ASCII)
    data[20..28]: Uploaded data byte length (ASCII)
    data[29]: Operation status ('1'=running, '0'=stopped)
    data[30]: Trigger status
    data[31..34]: CH1 offset in microvolts (int32, Little-Endian)
    data[35..38]: CH2 offset in microvolts (int32, Little-Endian)
    data[47..53]: CH1 vertical range (ASCII string)
    data[54..60]: CH2 vertical range (ASCII string)
    data[75]: Channel enable status
    data[79..87]: Sampling rate (ASCII string)
    data[94..101]: Horizontal offset in picoseconds (int64, Little-Endian)
    data[103..110]: Pre-trigger duration in picoseconds (int64, Little-Endian)
    data[128..end]: ADC sample points (int8 / uint8)

  Returns:
    (metadata_dict, raw_sample_array) or None if invalid.
  """
  if not raw or len(raw) < 130:
    return None

  if not raw.startswith(b"#9"):
    return None

  header_prefix_len = 11  # '#9' + 9 length characters
  payload = raw[header_prefix_len:]

  if len(payload) < 128:
    return None

  meta: Dict[str, Any] = {}

  try:
    meta["op_status"] = chr(raw[29]) if len(raw) > 29 else "1"
    meta["trig_status"] = chr(raw[30]) if len(raw) > 30 else ""
    meta["ch1_offset_uv"] = struct.unpack("<i", raw[31:35])[0] if len(raw) >= 35 else 0
    meta["ch2_offset_uv"] = struct.unpack("<i", raw[35:39])[0] if len(raw) >= 39 else 0
    meta["ch1_range_str"] = raw[47:54].decode("ascii", errors="ignore").strip() if len(raw) >= 54 else ""
    meta["ch2_range_str"] = raw[54:61].decode("ascii", errors="ignore").strip() if len(raw) >= 61 else ""
    meta["channel_enable"] = raw[75] if len(raw) > 75 else 0
    meta["sample_rate_str"] = raw[79:88].decode("ascii", errors="ignore").strip() if len(raw) >= 88 else ""

    # Offset 18 within payload (Byte 29 in raw) is where sample stream starts for DSO2000
    sample_bytes = payload[18:] if len(payload) > 18 else payload
    samples = np.frombuffer(sample_bytes, dtype=np.int8)

    return meta, samples

  except Exception as e:
    logger.exception("Error parsing waveform packet: %s", e)
    return None
