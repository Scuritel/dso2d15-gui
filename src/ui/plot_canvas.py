import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np


class ScopePlotCanvas:
  """Embeds an oscilloscope-style Matplotlib plot inside Tkinter."""

  def __init__(self, parent: tk.Widget):
    self.fig, self.ax = plt.subplots(figsize=(8, 5))
    self.fig.patch.set_facecolor("#181818")
    self.ax.set_facecolor("#0a0a0a")
    self.ax.grid(True, color="#252525", linestyle="--", linewidth=0.8)
    self.ax.tick_params(colors="#888888", labelsize=9)
    self.ax.set_ylabel("Divisions", color="#aaaaaa")
    self.ax.set_xlabel("Sample Points", color="#aaaaaa")
    self.ax.set_ylim(-4.5, 4.5)

    (self.line_ch1,) = self.ax.plot(
        [], [], label="CH1", color="#fdd835", linewidth=1.4
    )
    (self.line_ch2,) = self.ax.plot(
        [], [], label="CH2", color="#00e5ff", linewidth=1.4
    )
    self.ax.legend(
        loc="upper right",
        facecolor="#181818",
        edgecolor="#333333",
        labelcolor="white",
    )

    self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
    self.widget = self.canvas.get_tk_widget()
    self.widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

  def update_data(self, ch1_data: np.ndarray, ch2_data: np.ndarray):
    """Updates line data and requests an idle redraw."""
    if len(ch1_data) == 0:
      return

    time_axis = np.arange(len(ch1_data))
    self.line_ch1.set_data(time_axis, ch1_data)
    self.line_ch2.set_data(time_axis, ch2_data)

    self.ax.set_xlim(0, len(time_axis) - 1)
    self.canvas.draw_idle()

  def save_figure(self, file_path: str):
    """Saves high-resolution figure image."""
    self.fig.savefig(file_path, dpi=300, facecolor=self.fig.get_facecolor())
