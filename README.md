# Hantek DSO2D15 Linux GUI

A lightweight, non-blocking controller and waveform monitor for the **Hantek DSO2D15 / DSO2000 series** digital storage oscilloscopes on Linux.

Communicates directly with `/dev/usbtmc0` using standard SCPI commands while keeping the oscilloscope's physical front panel and screen running smoothly.

---

## Features

- **Responsive Control**: All buttons interact through a background command queue with zero UI lag or freezing.
- **Physical Screen Protection**: Immediately sends `:KEY:LOCK OFF` / `:SYST:LOC` after queries to ensure the physical LCD display and hardware knobs remain unlocked and fluid.
- **Trigger Controls**:
  - `▶ Run`: Starts continuous oscilloscope acquisition.
  - `⏸ Stop`: Freezes oscilloscope acquisition.
  - `⚡ Single`: Arms single-sequence trigger mode.
- **Waveform Acquisition**:
  - `📥 Capture Frame`: Fetches a single waveform frame snapshot on demand.
  - `🔄 Live Stream`: Optional live streaming checkbox (~2 FPS gentle polling).
- **Front Panel Unlock**:
  - `🔓 Unlock Panel`: Manually releases the remote keypad lock.
- **Data Export**:
  - `💾 Save CSV`: Exports raw waveform sample data (`Sample_Index`, `CH1_Div`, `CH2_Div`).
  - `📷 Save Plot`: Exports high-resolution 300 DPI images (`.png` / `.pdf`).

---

## Permissions Setup (udev)

To access `/dev/usbtmc0` without root:

```bash
# Temporary permission fix:
sudo chmod 666 /dev/usbtmc*

# Permanent udev rule:
echo 'SUBSYSTEM=="usbtmc", MODE="0666", GROUP="plugdev"' | sudo tee /etc/udev/rules.d/99-usbtmc.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

---

## Running the Application

```bash
uv run python main.py
```
or
```bash
python3 main.py
```
