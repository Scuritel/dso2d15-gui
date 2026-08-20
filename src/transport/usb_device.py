import glob
import logging
import os
import time
from typing import Optional

logger = logging.getLogger("DSO2D15.USB")


class USBDevice:
  """Manages low-level USB TMC file descriptor communication."""

  def __init__(self, device_path: Optional[str] = None):
    self.device_path = device_path
    self.fd: Optional[int] = None

  def find_device(self) -> Optional[str]:
    """Scans for available /dev/usbtmc* devices."""
    devices = sorted(glob.glob("/dev/usbtmc*"))
    if devices:
      self.device_path = devices[0]
      return self.device_path
    return None

  def open(self) -> bool:
    """Opens the USB TMC device file descriptor."""
    if not self.device_path:
      if not self.find_device():
        return False

    try:
      logger.info("Opening USB TMC device: %s", self.device_path)
      self.fd = os.open(self.device_path, os.O_RDWR)
      logger.info("Successfully opened file descriptor: %d", self.fd)
      return True
    except Exception as e:
      logger.exception("Failed to open %s: %s", self.device_path, e)
      self.fd = None
      return False

  def is_connected(self) -> bool:
    """Checks if the device descriptor is active."""
    return self.fd is not None

  def write(self, cmd: str) -> bool:
    """Writes a single SCPI command string followed by newline."""
    if self.fd is None:
      return False
    try:
      cmd_bytes = f"{cmd.strip()}\n".encode("ascii")
      os.write(self.fd, cmd_bytes)
      logger.debug("Wrote command: %s", cmd.strip())
      return True
    except Exception as e:
      logger.error("USB write error for '%s': %s", cmd, e)
      return False

  def read(self, max_bytes: int = 65536) -> bytes:
    """Reads raw bytes from the USB TMC file descriptor."""
    if self.fd is None:
      return b""
    try:
      res = os.read(self.fd, max_bytes)
      logger.debug("Read %d bytes", len(res))
      return res
    except Exception as e:
      logger.warning("USB read error: %s", e)
      return b""

  def query(self, cmd: str, max_bytes: int = 65536) -> bytes:
    """Sends a query command and reads the response."""
    if not self.write(cmd):
      return b""
    return self.read(max_bytes)

  def query_ascii(self, cmd: str, max_bytes: int = 1024) -> str:
    """Sends a query command and returns a stripped ASCII string."""
    raw = self.query(cmd, max_bytes)
    return raw.decode("ascii", errors="ignore").strip()

  def unlock_front_panel(self):
    """Sends key lock release and local mode commands."""
    if self.fd is not None:
      try:
        logger.info("Unlocking front panel and restoring local control...")
        self.write(":SYSTem:LOCKed OFF")
        self.write(":KEY:LOCK OFF")
        self.write(":SYST:LOC")
      except Exception as e:
        logger.debug("Unlock exception: %s", e)

  def close(self):
    """Safely unlocks front panel and closes USB file descriptor."""
    if self.fd is not None:
      try:
        self.unlock_front_panel()
        os.close(self.fd)
        logger.info("Closed USB device descriptor.")
      except Exception as e:
        logger.debug("Error while closing USB device: %s", e)
      self.fd = None
