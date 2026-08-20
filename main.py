import logging
import os
import sys
from PyQt6 import QtWidgets
from src.ui.main_window import MainWindow

# Configure logging
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dso2d15_gui.log")
logging.basicConfig(
    filename=LOG_FILE,
    filemode="w",
    format="%(asctime)s [%(levelname)s] (%(threadName)s) %(message)s",
    level=logging.DEBUG,
)
logger = logging.getLogger("DSO2D15")

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
logger.addHandler(console_handler)


def main():
  logger.info("================ Modern PyQt6 Application Started ================")
  app = QtWidgets.QApplication(sys.argv)
  app.setApplicationName("Hantek DSO2000 Workstation")
  window = MainWindow()
  window.show()
  sys.exit(app.exec())


if __name__ == "__main__":
  main()
