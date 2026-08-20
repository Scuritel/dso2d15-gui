# Hantek DSO2000 / DSO2D20 Series SCPI Programming Guide Reference

Complete, exhaustive reference manual documenting every command subsystem, parameter, and packet structure from the official *Hantek DSO2D20 Series Digital Oscilloscope Programming Guide*.

---

# Table of Contents
1. [Document Overview & Scope Models](#1-document-overview)
2. [SCPI Command Syntax & Conventions](#2-scpi-command-syntax--conventions)
3. [Command System](#3-command-system)
   - [3.1 General Commands (*CLS, *IDN?, *RST)](#31-general-commands)
   - [3.2 :CHANnel<n> Commands](#32-channeln-commands)
   - [3.3 :TIMebase Commands](#33-timebase-commands)
   - [3.4 :ACQuire Commands](#34-acquire-commands)
   - [3.5 :TRIGger Commands](#35-trigger-commands)
     - [3.5.1–3.5.5 General Trigger Controls](#351--355-general-trigger-controls)
     - [3.5.6–3.5.8 Edge Trigger (:TRIG:EDGe)](#356--358-edge-trigger)
     - [3.5.9–3.5.13 Pulse Width Trigger (:TRIG:PULSe)](#359--3513-pulse-width-trigger)
     - [3.5.14–3.5.18 Video / TV Trigger (:TRIG:TV)](#3514--3518-video--tv-trigger)
     - [3.5.19–3.5.24 Slope Trigger (:TRIG:SLOPe)](#3519--3524-slope-trigger)
     - [3.5.25–3.5.28 Timeout Trigger (:TRIG:TIMeout)](#3525--3528-timeout-trigger)
     - [3.5.29–3.5.31 Window Trigger (:TRIG:WINDOw)](#3529--3531-window-trigger)
     - [3.5.32–3.5.34 Pattern Trigger (:TRIG:PATTern)](#3532--3534-pattern-trigger)
     - [3.5.35–3.5.39 Interval Trigger (:TRIG:INTERVAl)](#3535--3539-interval-trigger)
     - [3.5.40–3.5.45 Underthrow / Runt Trigger (:TRIG:UNDER_Am)](#3540--3545-underthrow--runt-trigger)
     - [3.5.46–3.5.52 UART Trigger (:TRIG:UART)](#3546--3552-uart-trigger)
     - [3.5.53–3.5.59 LIN Bus Trigger (:TRIG:LIN)](#3553--3559-lin-bus-trigger)
     - [3.5.60–3.5.66 CAN Bus Trigger (:TRIG:CAN)](#3560--3566-can-bus-trigger)
     - [3.5.67–3.5.74 SPI Bus Trigger (:TRIG:SPI)](#3567--3574-spi-bus-trigger)
     - [3.5.75–3.5.81 I2C Bus Trigger (:TRIG:IIC)](#3575--3581-i2c-bus-trigger)
   - [3.6 :CALibrate Commands](#36-calibrate-commands)
   - [3.7 :MATH Commands (Algebraic & FFT)](#37-math-commands)
   - [3.8 Waveform Data Subsystem (:WAVeform)](#38-waveform-data-subsystem)
   - [3.9 :DISPlay Commands](#39-display-commands)
   - [3.10 :CURSor Commands (Manual & Tracking)](#310-cursor-commands)
   - [3.11 :MEASure Commands (All 30 Parameters & Gate)](#311-measure-commands)
   - [3.12 :MASK Pass/Fail Testing Commands](#312-mask-commands)
   - [3.13 :SYSTem Commands](#313-system-commands)
   - [3.14 [:SOURce] / :DDS Function Generator Commands](#314-source--dds-commands)
   - [3.15 :AUToscale](#315-autoscale)
   - [3.16 :RUNing](#316-runing)
   - [3.17 :SINGle](#317-single)
   - [3.18 :BUS Protocol Decoding Commands](#318-bus-protocol-decoding-commands)
     - [3.18.1–3.18.5 CAN Decoding](#3181--3185-buscan-decoding)
     - [3.18.6–3.18.10 I2C Decoding](#3186--31810-busiic-decoding)
     - [3.18.11–3.18.15 LIN Decoding](#31811--31815-buslin-decoding)
     - [3.18.16–3.18.25 RS232 / UART Decoding](#31816--31825-busrs232-decoding)
     - [3.18.26–3.18.39 SPI Decoding](#31826--31839-busspi-decoding)

---

# 1. Document Overview

### Applicable Models
| Model | Channels | Max Real-Time Sampling Rate | Bandwidth | Built-in Signal Generator (DDS) |
| :--- | :--- | :--- | :--- | :--- |
| **DSO2C20** | 2 | 2 GSa/s (1 GSa/s dual) | 200 MHz | No |
| **DSO2C35** | 2 | 2 GSa/s (1 GSa/s dual) | 350 MHz | No |
| **DSO2C50** | 2 | 2 GSa/s (1 GSa/s dual) | 500 MHz | No |
| **DSO2D20** | 2 | 2 GSa/s (1 GSa/s dual) | 200 MHz | 1 Channel (25 MHz) |
| **DSO2D35** | 2 | 2 GSa/s (1 GSa/s dual) | 350 MHz | 1 Channel (25 MHz) |
| **DSO2D50** | 2 | 2 GSa/s (1 GSa/s dual) | 500 MHz | 1 Channel (25 MHz) |
| *(DSO2C10 / DSO2C15 / DSO2D10 / DSO2D15)* | 2 | 1 GSa/s | 100/150 MHz | 1 Channel (D-models) |

---

# 2. SCPI Command Syntax & Conventions

### 2.1 Syntax Rules
- Command lines start with an optional leading colon (`:`).
- Hierarchy levels are separated by colons (e.g. `:ACQuire:TYPE`).
- Parameters are separated from command keywords by a space. Multiple parameters are separated by commas.
- Queries end with a question mark (`?`).
- Case-insensitive. Uppercase characters indicate required short abbreviations (e.g. `:DISPlay:GBRightness?` $\rightarrow$ `:DISP:GBR?`).

### 2.2 Parameter Types
1. **Bool**: `{{1|ON}|{0|OFF}}`. Query returns `1` or `0` (or `ON`/`OFF`).
2. **Discrete**: Specific enumerated keywords (e.g. `NORMal|AVERages|PEAK|HRESolution`).
3. **Integer (NR1)**: Whole numbers without decimal points (e.g. `0` to `100`).
4. **Real (NR2/NR3)**: Decimal or scientific notation values (e.g. `0.001` or `1.000e-03`).
5. **ASCII String**: Alphanumeric characters.

---

# 3. Command System

## 3.1 General Commands

### 3.1.1 `*CLS`
- **Description**: Clears all event registers and the error queue.
- **Syntax**: `*CLS`
- **Example**: `*CLS`

### 3.1.2 `*IDN?`
- **Description**: Queries the instrument identity string.
- **Syntax**: `*IDN?`
- **Return Format**: `HANTEK,<model>,<serial_number>,<software_version>`
- **Example**: `*IDN?` $\rightarrow$ `HANTEK, DSO2D15, CN5621029107869, 3.0.1(250509.00)`

### 3.1.3 `*RST`
- **Description**: Restores the instrument to factory default settings.
- **Syntax**: `*RST`

---

## 3.2 :CHANnel<n> Commands
*Applies to `<n>` $\in \{1, 2\}$.*

### 3.2.1 `:CHANnel<n>:BWLimit`
- **Description**: Sets or queries bandwidth limit.
- **Syntax**: `:CHANnel<n>:BWLimit <type>` | `:CHANnel<n>:BWLimit?`
- **Parameters**: `OFF`, `20M`, `100M`, `200M`, `350M`
- **Default**: `OFF`
- **Example**: `:CHANnel1:BWLimit 20M` | Query $\rightarrow$ `20M`

### 3.2.2 `:CHANnel<n>:COUPling`
- **Description**: Sets or queries input coupling mode.
- **Syntax**: `:CHANnel<n>:COUPling <coupling>` | `:CHANnel<n>:COUPling?`
- **Parameters**: `AC`, `DC`, `GND`
- **Default**: `DC`
- **Example**: `:CHANnel1:COUPling AC` | Query $\rightarrow$ `AC`

### 3.2.3 `:CHANnel<n>:DISPlay`
- **Description**: Enables/disables channel display.
- **Syntax**: `:CHANnel<n>:DISPlay <bool>` | `:CHANnel<n>:DISPlay?`
- **Parameters**: `{{1|ON}|{0|OFF}}`
- **Default**: `CH1: ON`, `CH2: OFF`
- **Example**: `:CHANnel1:DISPlay ON` | Query $\rightarrow$ `1`

### 3.2.4 `:CHANnel<n>:INVert`
- **Description**: Enables/disables vertical waveform invert.
- **Syntax**: `:CHANnel<n>:INVert <bool>` | `:CHANnel<n>:INVert?`
- **Parameters**: `{{1|ON}|{0|OFF}}`
- **Default**: `OFF`

### 3.2.5 `:CHANnel<n>:OFFSet`
- **Description**: Sets or queries channel vertical offset voltage in Volts.
- **Syntax**: `:CHANnel<n>:OFFSet <offset>` | `:CHANnel<n>:OFFSet?`
- **Parameters**: Real voltage (e.g. `-1.0` to `+1.0` at low ranges, up to $\pm 30\,\text{V}$ at high ranges).
- **Default**: `0.0V`
- **Example**: `:CHANnel1:OFFSet 0.01` | Query $\rightarrow$ `1.000e-02`

### 3.2.6 `:CHANnel<n>:SCALe`
- **Description**: Sets or queries channel vertical scale in Volts/division.
- **Syntax**: `:CHANnel<n>:SCALe <scale>` | `:CHANnel<n>:SCALe?`
- **Parameters**: $500\,\mu\text{V/div}$ to $10\,\text{V/div}$ (at $1\times$ probe ratio) in 1-2-5 steps.
- **Default**: `1.0V`
- **Example**: `:CHANnel1:SCALe 0.1` | Query $\rightarrow$ `1.000e-01`

### 3.2.7 `:CHANnel<n>:VERNier`
- **Description**: Turns fine vertical adjustment on or off.
- **Syntax**: `:CHANnel<n>:VERNier <bool>` | `:CHANnel<n>:VERNier?`
- **Parameters**: `{{1|ON}|{0|OFF}}`
- **Default**: `OFF`

### 3.2.8 `:CHANnel<n>:PROBe`
- **Description**: Sets or queries probe attenuation factor.
- **Syntax**: `:CHANnel<n>:PROBe <atten>` | `:CHANnel<n>:PROBe?`
- **Parameters**: `X1`, `X10`, `X50`, `X100`, `X500`, `X1000`
- **Default**: `1` (X1)
- **Example**: `:CHANnel1:PROBe 10` | Query $\rightarrow$ `1.000000 e+01`

### 3.2.9 `:CHANnel<n>:UNITs`
- **Description**: Sets or queries channel amplitude unit.
- **Syntax**: `:CHANnel<n>:UNITs <unit>` | `:CHANnel<n>:UNITs?`
- **Parameters**: `VOLT`, `AMPere`, `WATT`, `U`
- **Default**: `VOLT`

---

## 3.3 :TIMebase Commands

### 3.3.1 `:TIMebase:WINDow:ENABle`
- **Description**: Enables/disables dual-window delayed horizontal zoom.
- **Syntax**: `:TIMebase:WINDow:ENABle <bool>` | `:TIMebase:WINDow:ENABle?`
- **Parameters**: `{{1|ON}|{0|OFF}}`
- **Default**: `OFF`

### 3.3.2 `:TIMebase:WINDow:POSition`
- **Description**: Sets or queries the horizontal position of zoomed view in seconds.
- **Syntax**: `:TIMebase:WINDow:POSition <pos>` | `:TIMebase:WINDow:POSition?`

### 3.3.3 `:TIMebase:WINDow:SCALe`
- **Description**: Sets or queries zoomed view horizontal timebase scale in s/div.
- **Syntax**: `:TIMebase:WINDow:SCALe <scale>` | `:TIMebase:WINDow:SCALe?`

### 3.3.4 `:TIMebase:POSition`
- **Description**: Sets or queries the main horizontal trigger delay offset in seconds.
- **Syntax**: `:TIMebase:POSition <pos>` | `:TIMebase:POSition?`
- **Example**: `:TIMebase:POSition 0.0002` | Query $\rightarrow$ `2.000000e-04`

### 3.3.5 `:TIMebase:SCALe`
- **Description**: Sets or queries main horizontal timebase scale in seconds/division.
- **Syntax**: `:TIMebase:SCALe <scale>` | `:TIMebase:SCALe?`
- **Parameters**: $5\,\text{ns/div}$ to $1000\,\text{s/div}$ in 1-2-5 steps.
- **Example**: `:TIMebase:SCALe 0.005` | Query $\rightarrow$ `5.000000e-03`

### 3.3.6 `:TIMebase:RANGe`
- **Description**: Sets or queries full-screen horizontal time ($12 \times \text{Scale}$).
- **Syntax**: `:TIMebase:RANGe <range>` | `:TIMebase:RANGe?`

### 3.3.7 `:TIMebase:MODE`
- **Description**: Sets or queries horizontal timebase mode.
- **Syntax**: `:TIMebase:MODE <mode>` | `:TIMebase:MODE?`
- **Parameters**: `MAIN` (YT), `XY`, `ROLL`
- **Default**: `MAIN`

---

## 3.4 :ACQuire Commands

### 3.4.1 `:ACQuire:POINts`
- **Description**: Sets or queries internal sample memory depth.
- **Syntax**: `:ACQuire:POINts <depth>` | `:ACQuire:POINts?`
- **Parameters**: `4K` (4000), `40K` (40000), `80K` (80000)
- **Default**: `4K`

### 3.4.2 `:ACQuire:TYPE`
- **Description**: Sets or queries acquisition sampling method.
- **Syntax**: `:ACQuire:TYPE <type>` | `:ACQuire:TYPE?`
- **Parameters**: `NORMal`, `AVERages`, `PEAK`, `HRESolution`
- **Default**: `NORMal`

### 3.4.3 `:ACQuire:SRATe?`
- **Description**: Queries current real-time sample rate in Sa/s.
- **Syntax**: `:ACQuire:SRATe?`
- **Example**: Query $\rightarrow$ `1.250e+06` (1.25 MSa/s)

### 3.4.4 `:ACQuire:COUNt`
- **Description**: Sets or queries average count in `AVERages` mode.
- **Syntax**: `:ACQuire:COUNt <count>` | `:ACQuire:COUNt?`
- **Parameters**: `4`, `8`, `16`, `32`, `64`, `128`
- **Default**: `4`

---

## 3.5 :TRIGger Commands

### 3.5.1–3.5.5 General Trigger Controls

#### 3.5.1 `:TRIGger:MODE`
- **Syntax**: `:TRIGger:MODE <mode>` | `:TRIGger:MODE?`
- **Parameters**: `EDGE`, `PULSe`, `TV`, `SLOPe`, `TIMeout`, `WINdow`, `PATTern`, `INTerval`, `UNDerthrow`, `UART`, `LIN`, `CAN`, `SPI`, `IIC`
- **Default**: `EDGE`

#### 3.5.2 `:TRIGger:STATus?`
- **Syntax**: `:TRIGger:STATus?`
- **Return Format**: `TRIGed`, `NOTRIG`

#### 3.5.3 `:TRIGger:SWEep`
- **Syntax**: `:TRIGger:SWEep <sweep>` | `:TRIGger:SWEep?`
- **Parameters**: `AUTO`, `NORMal`, `SINGle`
- **Default**: `AUTO`

#### 3.5.4 `:TRIGger:HOLDoff`
- **Syntax**: `:TRIGger:HOLDoff <time>` | `:TRIGger:HOLDoff?`
- **Parameters**: $16\,\text{ns}$ to $10\,\text{s}$ (Default: $1\,\mu\text{s}$)

#### 3.5.5 `:TRIGger:FORCe`
- **Syntax**: `:TRIGger:FORCe`
- **Description**: Forces an immediate acquisition cycle even if trigger condition is unmet.

---

### 3.5.6–3.5.8 Edge Trigger
- **3.5.6 `:TRIGger:EDGe:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.7 `:TRIGger:EDGe:SLOPe <slope>`**: `RISIng`, `FALLing`, `EITHer`
- **3.5.8 `:TRIGger:EDGe:LEVel <level>`**: Voltage threshold in Volts (e.g. `0.16` $\rightarrow$ $160\,\text{mV}$)

---

### 3.5.9–3.5.13 Pulse Width Trigger
- **3.5.9 `:TRIGger:PULSe:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.10 `:TRIGger:PULSe:POLarity <polarity>`**: `POSItive`, `NEGAtive`
- **3.5.11 `:TRIGger:PULSe:WHEN <condition>`**: `EQUAl`, `NEQUal`, `GREAt`, `LESS`
- **3.5.12 `:TRIGger:PULSe:WIDTh <time>`**: Pulse duration $8\,\text{ns}$ to $10\,\text{s}$ (Default: $20\,\text{ns}$)
- **3.5.13 `:TRIGger:PULSe:LEVel <level>`**: Voltage threshold in Volts

---

### 3.5.14–3.5.18 Video / TV Trigger
- **3.5.14 `:TRIGger:TV:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.15 `:TRIGger:TV:POLarity <pol>`**: `POSitive`, `NEGative`
- **3.5.16 `:TRIGger:TV:MODE <mode>`**: `SCANLine`, `LINE`, `ODDField`, `EVENfield`, `ALINes`
- **3.5.17 `:TRIGger:TV:LINE <line>`**: NTSC: 1–525, PAL: 1–625
- **3.5.18 `:TRIGger:TV:STANdard <standard>`**: `NTSC`, `PAL`

---

### 3.5.19–3.5.24 Slope Trigger
- **3.5.19 `:TRIGger:SLOPe:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.20 `:TRIGger:SLOPe:POLarity <pol>`**: `POSItive`, `NEGAtive`
- **3.5.21 `:TRIGger:SLOPe:WHEN <condition>`**: `EQUAl`, `NEQUal`, `GREAt`, `LESS`
- **3.5.22 `:TRIGger:SLOPe:WIDTH <time>`**: $8\,\text{ns}$ to $10\,\text{s}$
- **3.5.23 `:TRIGger:SLOPe:ALEVel <upper_level>`**: Upper threshold voltage ($V_A$)
- **3.5.24 `:TRIGger:SLOPe:BLEVel <lower_level>`**: Lower threshold voltage ($V_B$)

---

### 3.5.25–3.5.28 Timeout Trigger
- **3.5.25 `:TRIGger:TIMeout:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.26 `:TRIGger:TIMeout:LEVel <level>`**: Voltage threshold in Volts
- **3.5.27 `:TRIGger:TIMeout:WIDth <time>`**: Timeout duration $8\,\text{ns}$ to $10\,\text{s}$ (Default: $200\,\text{ns}$)
- **3.5.28 `:TRIGger:TIMeout:POLarity <pol>`**: `POSitive`, `NEGative`

---

### 3.5.29–3.5.31 Window Trigger
- **3.5.29 `:TRIGger:WINDOw:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.30 `:TRIGger:WINDOw:ALEVel <level>`**: Upper window threshold voltage ($V_A$)
- **3.5.31 `:TRIGger:WINDOw:BLEVel <level>`**: Lower window threshold voltage ($V_B$)

---

### 3.5.32–3.5.34 Pattern Trigger
- **3.5.32 `:TRIGger:PATTern:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.33 `:TRIGger:PATTern:PATTern <pa_ch1>[,<pa_ch2>]`**: Logic states: `H` (High), `L` (Low), `X` (Ignore)
- **3.5.34 `:TRIGger:PATTern:LEVEl <chan>,<level>`**: Voltage threshold for designated channel

---

### 3.5.35–3.5.39 Interval Trigger
- **3.5.35 `:TRIGger:INTERVAl:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.36 `:TRIGger:INTERVAl:SLOp <slope>`**: `RISIng`, `FALLing`
- **3.5.37 `:TRIGger:INTERVAl:WHEN <condition>`**: `EQUAl`, `NEQUal`, `GREAt`, `LESS`
- **3.5.38 `:TRIGger:INTERVAl:TIME <time>`**: Interval duration $8\,\text{ns}$ to $10\,\text{s}$
- **3.5.39 `:TRIGger:INTERVAl:ALEVel <level>`**: Voltage threshold in Volts

---

### 3.5.40–3.5.45 Underthrow / Runt Trigger
- **3.5.40 `:TRIGger:UNDER_Am:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.41 `:TRIGger:UNDER_Am:POLarity <pol>`**: `POSitive`, `NEGative`
- **3.5.42 `:TRIGger:UNDER_Am:WHEN <condition>`**: `EQUAl`, `NEQUal`, `GREAt`, `LESS`
- **3.5.43 `:TRIGger:UNDER_Am:TIME <time>`**: $8\,\text{ns}$ to $10\,\text{s}$
- **3.5.44 `:TRIGger:UNDER_Am:ALEVel <level>`**: High threshold boundary voltage ($V_A$)
- **3.5.45 `:TRIGger:UNDER_Am:BLEVel <level>`**: Low threshold boundary voltage ($V_B$)

---

### 3.5.46–3.5.52 UART Trigger
- **3.5.46 `:TRIGger:UART:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.47 `:TRIGger:UART:CONdition <condition>`**: `START`, `STOP`, `READ_DATA`, `PARITY_ERR`, `COM_ERR`
- **3.5.48 `:TRIGger:UART:BAUD <baud>`**: `110`, `300`, `600`, `1200`, `2400`, `4800`, `9600`, `14400`, `19200`, `38400`, `57600`, `115200`, `230400`, `460800`, `Custom`
- **3.5.49 `:TRIGger:UART:ALEVel <level>`**: Threshold voltage
- **3.5.50 `:TRIGger:UART:DATA <data>`**: Data byte value ($0$ to $2^N-1$)
- **3.5.51 `:TRIGger:UART:WIDTh <width>`**: `5`, `6`, `7`, `8`
- **3.5.52 `:TRIGger:UART:PARity <parity>`**: `NONE`, `ODD`, `EVEN`

---

### 3.5.53–3.5.59 LIN Bus Trigger
- **3.5.53 `:TRIGger:LIN:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.54 `:TRIGger:LIN:IDLe <level>`**: `LOW`, `HIGH`
- **3.5.55 `:TRIGger:LIN:BAUd <baud>`**: `2400` to `20000000`
- **3.5.56 `:TRIGger:LIN:CONdition <cond>`**: `INTERVAL_FIELD`, `SYNC_FIELD`, `ID_FIELD`, `SYNC_CODE_ERROR`, `IDENTIFIER`, `ID_AND_DATA`
- **3.5.57 `:TRIGger:LIN:ID <id>`**: Identifier ($1$ to $255$)
- **3.5.58 `:TRIGger:LIN:DATA <index>,<data>`**: Byte value at index 0–3
- **3.5.59 `:TRIGger:LIN:ALEVel <level>`**: Voltage threshold

---

### 3.5.60–3.5.66 CAN Bus Trigger
- **3.5.60 `:TRIGger:CAN:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.5.61 `:TRIGger:CAN:IDLe <level>`**: `LOW`, `HIGH`
- **3.5.62 `:TRIGger:CAN:BAUd <baud>`**: `10000`, `20000`, `33300`, `50000`, `62500`, `83300`, `100000`, `125000`, `250000`, `500000`, `800000`, `1000000`, `Custom`
- **3.5.63 `:TRIGger:CAN:CONdition <cond>`**: `START_BIT`, `REMOTE_FRAME_ID`, `DATA_FRAME_ID`, `FRAME_ID`, `DATAFRAMEID_AND_DATA`, `FRAME_ERROR`, `ALL_ERROR`, `ACK_ERROR`, `OVERLOAD_FRAME`
- **3.5.64 `:TRIGger:CAN:ID <id>`**: ID value ($0$ to $28$)
- **3.5.65 `:TRIGger:CAN:DATA <index>,<data>`**: Byte value at index 0–3
- **3.5.66 `:TRIGger:CAN:ALEVel <level>`**: Voltage threshold

---

### 3.5.67–3.5.74 SPI Bus Trigger
- **3.5.67 `:TRIGger:SPI:SDA:SOURce <source>`**: `CHANnel1`, `CHANnel2` (Data line)
- **3.5.68 `:TRIGger:SPI:SCL:SOURce <source>`**: `CHANnel1`, `CHANnel2` (Clock line)
- **3.5.69 `:TRIGger:SPI:SCK <slope>`**: `Rising`, `Falling`
- **3.5.70 `:TRIGger:SPI:WIDTh <width>`**: Bit width `4` to `32` (Default: `4`)
- **3.5.71 `:TRIGger:SPI:DATA <data>`**: Data value ($0$ to $2^{32}-1$)
- **3.5.72 `:TRIGger:SPI:MASK <mask>`**: Mask value
- **3.5.73 `:TRIGger:SPI:ALEVel <level>`**: Clock threshold voltage
- **3.5.74 `:TRIGger:SPI:BLEVel <level>`**: Data threshold voltage

---

### 3.5.75–3.5.81 I2C Bus Trigger
- **3.5.75 `:TRIGger:IIC:SDA:SOURce <source>`**: `CHANnel1`, `CHANnel2` (SDA)
- **3.5.76 `:TRIGger:IIC:SCL:SOURce <source>`**: `CHANnel1`, `CHANnel2` (SCL)
- **3.5.77 `:TRIGger:IIC:CONdition <cond>`**: `START`, `STOP`, `RESTART`, `MISSEDACK`, `ADDRESS`, `A&D`
- **3.5.78 `:TRIGger:IIC:ADDer <addr>`**: $0$ to $127$ (7-bit) or $1023$ (10-bit)
- **3.5.79 `:TRIGger:IIC:DATA <index>,<data>`**: Byte value at index 0–8
- **3.5.80 `:TRIGger:IIC:ALEVel <level>`**: Clock (SCL) threshold voltage
- **3.5.81 `:TRIGger:IIC:BLEVel <level>`**: Data (SDA) threshold voltage

---

## 3.6 :CALibrate Commands

### 3.6.1 `:CALibrate:STARt`
- **Description**: Begins automatic internal self-calibration. (Disconnect all probe inputs first).

### 3.6.2 `:CALibrate:STATus?`
- **Description**: Queries calibration progress/status.

### 3.6.3 `:CALibrate:QUIT`
- **Description**: Aborts active self-calibration.

---

## 3.7 :MATH Commands

### 3.7.1 `:MATH:DISPlay`
- **Syntax**: `:MATH:DISPlay <bool>` | `:MATH:DISPlay?`
- **Parameters**: `{{1|ON}|{0|OFF}}`

### 3.7.2 `:MATH:OPERator`
- **Syntax**: `:MATH:OPERator <operator>` | `:MATH:OPERator?`
- **Parameters**: `ADD`, `SUBTract`, `MULTiply`, `DIVision`, `FFT`

### 3.7.3 `:MATH:SOURce1`
- **Syntax**: `:MATH:SOURce1 <source>` | `:MATH:SOURce1?`
- **Parameters**: `CHANnel1`, `CHANnel2`

### 3.7.4 `:MATH:SOURce2`
- **Syntax**: `:MATH:SOURce2 <source>` | `:MATH:SOURce2?`
- **Parameters**: `CHANnel1`, `CHANnel2`

### 3.7.5 `:MATH:SCALe`
- **Syntax**: `:MATH:SCALe <scale>` | `:MATH:SCALe?`
- **Parameters**: $1\,\text{pV}$ to $5\,\text{TV}$ (in 1-2-5 steps)

### 3.7.6 `:MATH:OFFSet`
- **Syntax**: `:MATH:OFFSet <offset>` | `:MATH:OFFSet?`
- **Parameters**: Real voltage

### 3.7.7–3.7.11 FFT Commands
- **3.7.7 `:MATH:FFT:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.7.8 `:MATH:FFT:WINDow <window>`**: `RECTangle`, `HANNing`, `HAMMing`, `BLACkman`, `TRIangle`, `FLATtop`
- **3.7.9 `:MATH:FFT:UNIT <unit>`**: `VRMS`, `DB`
- **3.7.10 `:MATH:FFT:HSCale <scale_hz>`**: `125000`, `250000`, `625000`, `1250000` (Hz)
- **3.7.11 `:MATH:FFT:HCENter <freq_hz>`**: Center frequency in Hz (Default: `125MHz`)

---

## 3.8 Waveform Data Subsystem

### 3.8.1 `:WAVeform:DATA:ALL? <source>`
- **Syntax**: `:WAVeform:DATA:ALL? <Channel1|Channel2>`
- **Description**: Reads complete binary waveform data packet including 128-byte metadata header.

#### 128-Byte Binary Header Layout
| Byte Offset | Size | Format | Description |
| :--- | :--- | :--- | :--- |
| `0..1` | 2 bytes | ASCII | Magic string `#9` |
| `2..10` | 9 bytes | ASCII | Length of current data packet in bytes |
| `11..19` | 9 bytes | ASCII | Total byte length of data volume |
| `20..28` | 9 bytes | ASCII | Uploaded data byte length |
| `29` | 1 byte | ASCII | Operation status: `'1'` = Running, `'0'` = Paused/Stopped |
| `30` | 1 byte | ASCII | Trigger status |
| `31..34` | 4 bytes | int32 (LE) | Channel 1 vertical offset in $\mu\text{V}$ |
| `35..38` | 4 bytes | int32 (LE) | Channel 2 vertical offset in $\mu\text{V}$ |
| `39..46` | 8 bytes | int32 (LE) | Channel 3 & 4 offsets (Reserved) |
| `47..53` | 7 bytes | ASCII | Channel 1 vertical range string (e.g. `1.000V`) |
| `54..60` | 7 bytes | ASCII | Channel 2 vertical range string |
| `61..74` | 14 bytes| ASCII | Channel 3 & 4 vertical ranges (Reserved) |
| `75` | 1 byte | ASCII | Channel enable status: `0`=none, `1`=CH2, `2`=CH1, `3`=CH1 & CH2 |
| `76..78` | 3 bytes | ASCII | Digital/LA channel enable flags |
| `79..87` | 9 bytes | ASCII | Real-time sampling rate string (e.g. `1.000e+09` Sa/s) |
| `88..93` | 6 bytes | ASCII | Sampling multiple (`1x`) |
| `94..101` | 8 bytes | int64 (LE)| Horizontal offset in picoseconds |
| `102` | 1 byte | — | Reserved |
| `103..110`| 8 bytes | int64 (LE)| Pre-trigger duration in picoseconds |
| `111..127`| 17 bytes| — | Reserved |
| `128..end`| N bytes | uint8 | Raw ADC sample array |

#### Mathematical Voltage Reconstruction Formula:
$$\text{Voltage (V)} = \left(\frac{\text{Header Voltage Range} \times \text{Probe Ratio}}{24}\right) \times (\text{Sample Byte} - 128) - (\text{Offset Value (V)} \times \text{Probe Ratio})$$

---

## 3.9 :DISPlay Commands

### 3.9.1 `:DISPlay:TYPE`
- **Syntax**: `:DISPlay:TYPE <type>` | `:DISPlay:TYPE?`
- **Parameters**: `VECTors` (connected lines) | `DOTS` (discrete points)
- **Default**: `VECTors`

### 3.9.2 `:DISPlay:WBRightness`
- **Syntax**: `:DISPlay:WBRightness <brightness>` | `:DISPlay:WBRightness?`
- **Parameters**: Integer `0` to `100` (Default: `100`)

### 3.9.3 `:DISPlay:GRID`
- **Syntax**: `:DISPlay:GRID <grid>` | `:DISPlay:GRID?`
- **Parameters**: `{{0|DOT}|{1|LINE}|{2|CLOSE}}`
- **Default**: `1` (LINE)

### 3.9.4 `:DISPlay:GBRightness`
- **Syntax**: `:DISPlay:GBRightness <brightness>` | `:DISPlay:GBRightness?`
- **Parameters**: Integer `0` to `100` (Default: `0`)

---

## 3.10 :CURSor Commands

### 3.10.1 `:CURSor:MODE`
- **Syntax**: `:CURSor:MODE <mode>` | `:CURSor:MODE?`
- **Parameters**: `OFF`, `MANual`, `TRACk` (Default: `OFF`)

### 3.10.2–3.10.11 Manual Cursor Controls
- **3.10.2 `:CURSor:MANual:TYPE <type>`**: `X`, `Y`
- **3.10.3 `:CURSor:MANual:SOURce <src>`**: `CHANnel1`, `CHANnel2`
- **3.10.4 `:CURSor:MANual:AX <x>`**: Pixel position $0$ to $770$ (Default: `600`)
- **3.10.5 `:CURSor:MANual:AXValue?`**: Queries X-axis time value at Cursor A
- **3.10.6 `:CURSor:MANual:BX <x>`**: Pixel position $0$ to $770$ (Default: `400`)
- **3.10.7 `:CURSor:MANual:BXValue?`**: Queries X-axis time value at Cursor B
- **3.10.8 `:CURSor:MANual:AY <y>`**: Pixel position $0$ to $400$ (Default: `179`)
- **3.10.9 `:CURSor:MANual:AYValue?`**: Queries Y-axis voltage value at Cursor A
- **3.10.10 `:CURSor:MANual:BY <y>`**: Pixel position $0$ to $400$ (Default: `299`)
- **3.10.11 `:CURSor:MANual:BYValue?`**: Queries Y-axis voltage value at Cursor B

### 3.10.12–3.10.21 Tracking Cursor Controls
- **3.10.12 `:CURSor:TRACk:SOURceA <source>`**: `CHANnel1`, `CHANnel2`
- **3.10.13 `:CURSor:TRACk:SOURceB <source>`**: `CHANnel1`, `CHANnel2`
- **3.10.14 `:CURSor:TRACk:AX <x>`**: Pixel position $0$ to $770$
- **3.10.15 `:CURSor:TRACk:AXValue?`**: X value at Cursor A
- **3.10.16 `:CURSor:TRACk:AY <y>`**: Vertical pixel position of Cursor A ($0$ to $400$)
- **3.10.17 `:CURSor:TRACk:AYValue?`**: Y value at Cursor A
- **3.10.18 `:CURSor:TRACk:BX <x>`**: Pixel position $0$ to $770$
- **3.10.19 `:CURSor:TRACk:BXValue?`**: X value at Cursor B
- **3.10.20 `:CURSor:TRACk:BY <y>`**: Vertical pixel position of Cursor B ($0$ to $400$)
- **3.10.21 `:CURSor:TRACk:BYValue?`**: Y value at Cursor B

---

## 3.11 :MEASure Commands

### 3.11.1 `:MEASure:ENABle`
- **Syntax**: `:MEASure:ENABle <bool>` | `:MEASure:ENABle?`
- **Parameters**: `{{1|ON}|{0|OFF}}`

### 3.11.2 `:MEASure:SOURce`
- **Syntax**: `:MEASure:SOURce <source>` | `:MEASure:SOURce?`
- **Parameters**: `CHANnel1`, `CHANnel2`

### 3.11.3 `:MEASure:ADISplay`
- **Syntax**: `:MEASure:ADISplay <bool>` | `:MEASure:ADISplay?`
- **Description**: Displays all 30 automatic measurement items on screen simultaneously.

### 3.11.4 `:MEASure:CHANnel<n>:ITEM`
- **Syntax**: `:MEASure:CHANnel<n>:ITEM <item>` | `:MEASure:CHANnel<n>:ITEM? <item>`
- **Supported Parameters**:
  - `FREQuency`, `PERiod`, `VAVG`, `VMAX`, `VMIN`, `VPP`, `VTOP`, `VMID`, `VBASE`, `VAMP`, `RMS`, `OVERshoot`, `PREShoot`, `PERIodRMS`, `PERIodMEAN`, `RTIMe`, `FTIMe`, `PPULess`, `NPULses`, `PDUTy`, `NDUTy`, `FRR`, `FFF`, `FOVshoot`, `RPREshoot`, `BNIDth`, `FRF`, `FFR`, `LRR`, `LRF`, `LFR`, `LFF`
- **Example**: `:MEASure:CHANnel1:ITEM VPP` | Query $\rightarrow$ `8.888889e-03`

### 3.11.5–3.11.7 Gated Measurement Cursors
- **3.11.5 `:MEASure:GATE:ENABle <bool>`**: `{{1|ON}|{0|OFF}}`
- **3.11.6 `:MEASure:GATE:AY <value>`**: Cursor A horizontal boundary ($0$ to $400$)
- **3.11.7 `:MEASure:GATE:BY <value>`**: Cursor B horizontal boundary ($0$ to $400$)

---

## 3.12 :MASK Commands (Pass/Fail Testing)

### 3.12.1 `:MASK:ENABle`
- **Syntax**: `:MASK:ENABle <bool>` | `:MASK:ENABle?`
- **Parameters**: `{{1|ON}|{0|OFF}}` (Default: `OFF`)

### 3.12.2 `:MASK:SOURce`
- **Syntax**: `:MASK:SOURce <source>` | `:MASK:SOURce?`
- **Parameters**: `CHANnel1`, `CHANnel2`

### 3.12.3 `:MASK:MDISplay`
- **Syntax**: `:MASK:MDISplay <bool>` | `:MASK:MDISplay?`
- **Description**: Displays pass/fail statistical counts on screen (`:MASK:PASSed?`, `:MASK:FAILed?`, `:MASK:TOTAL?`).

### 3.12.4 `:MASK:OUTPut`
- **Syntax**: `:MASK:OUTPut <bool>` | `:MASK:OUTPut?`
- **Description**: Enables buzzer sound prompt on test failure.

### 3.12.5 `:MASK:SOOutput`
- **Syntax**: `:MASK:SOOutput <bool>` | `:MASK:SOOutput?`
- **Description**: Stops acquisition on fail when `ON`.

### 3.12.6 `:MASK:X`
- **Syntax**: `:MASK:X <value>` | `:MASK:X?`
- **Parameters**: $0.02$ to $4.0\,\text{div}$ (Default: `0.24`)

### 3.12.7 `:MASK:Y`
- **Syntax**: `:MASK:Y <value>` | `:MASK:Y?`
- **Parameters**: $0.04$ to $5.12\,\text{div}$ (Default: `0.04`)

### 3.12.8 `:MASK:CREate`
- **Syntax**: `:MASK:CREate`
- **Description**: Creates pass/fail mask boundary based on current horizontal/vertical adjustments.

---

## 3.13 :SYSTem Commands

### 3.13.1 `:SYSTem:GAM?`
- **Syntax**: `:SYSTem:GAM?`
- **Description**: Queries number of horizontal screen grids. Returns fixed `12`.

### 3.13.2 `:SYSTem:RAM?`
- **Syntax**: `:SYSTem:RAM?`
- **Description**: Queries number of analog channels. Returns fixed `2`.

### 3.13.3 `:SYSTem:PON`
- **Syntax**: `:SYSTem:PON <value>` | `:SYSTem:PON?`
- **Description**: Power-on configuration restore behavior.
- **Parameters**: `LATest`, `DEFault` (Default: `DEFault`)
- **Example**: `:SYSTem:PON LATest` | Query $\rightarrow$ `LATest`

### 3.13.4 `:SYSTem:LANGuage`
- **Syntax**: `:SYSTem:LANGuage <language>` | `:SYSTem:LANGuage?`
- **Parameters**: `ENGLish`, `SCHinese`
- **Default**: `ENGLish`
- **Example**: `:SYSTem:LANGuage ENGLish` | Query $\rightarrow$ `ENGLish`

### 3.13.5 `:SYSTem:LOCKed`
- **Syntax**: `:SYSTem:LOCKed <bool>` | `:SYSTem:LOCKed?`
- **Description**: Locks or unlocks front-panel physical keypad buttons.
- **Parameters**: `{{1|ON}|{0|OFF}}`
- **Default**: `ON`
- **Example**: `:SYSTem:LOCKed OFF` (Unlocks front panel) | Query $\rightarrow$ `OFF`

---

## 3.14 [:SOURce] / :DDS Commands
*(Built-in DDS Arbitrary Signal Generator on DSO2D models)*

### 3.14.1 `:DDS:SWITch`
- **Syntax**: `:DDS:SWITch <bool>` | `:DDS:SWITch?`
- **Parameters**: `{{1|ON}|{0|OFF}}` (Default: `ON`)

### 3.14.2 `:DDS:TYPE`
- **Syntax**: `:DDS:TYPE <type>` | `:DDS:TYPE?`
- **Parameters**: `SINE`, `SQUAre`, `RAMP`, `EXP`, `NOISe`, `DC`, `ARB1`, `ARB2`, `ARB3`, `ARB4`
- **Default**: `SINE`

### 3.14.3 `:DDS:FREQ`
- **Syntax**: `:DDS:FREQ <freq>` | `:DDS:FREQ?`
- **Parameters**: $0\,\text{Hz}$ to $25\,\text{MHz}$ (Default: `1kHz`)
- **Example**: `:DDS:FREQ 1000` | Query $\rightarrow$ `1.0000000 e+03`

### 3.14.4 `:DDS:AMP`
- **Syntax**: `:DDS:AMP <amp>` | `:DDS:AMP?`
- **Parameters**: $0\,\text{V}$ to $7\,\text{V}$ (Default: `1.5V`)

### 3.14.5 `:DDS:OFFSet`
- **Syntax**: `:DDS:OFFSet <offset>` | `:DDS:OFFSet?`
- **Parameters**: $-3.5\,\text{V}$ to $+3.5\,\text{V}$ (Default: `0.0V`)

### 3.14.6 `:DDS:DUTY`
- **Syntax**: `:DDS:DUTY <duty>` | `:DDS:DUTY?`
- **Parameters**: $0$ to $99\%$ (Default: `50%`)

### 3.14.7 `:DDS:WAVE:MODE`
- **Syntax**: `:DDS:WAVE:MODE <bool>` | `:DDS:WAVE:MODE?`
- **Description**: Enables/disables signal generator modulation.

### 3.14.8 `:DDS:MODE:TYPE`
- **Syntax**: `:DDS:MODE:TYPE <type>` | `:DDS:MODE:TYPE?`
- **Parameters**: `AM`, `FM` (Default: `AM`)

### 3.14.9 `:DDS:MODE:WAVE:TYPE`
- **Syntax**: `:DDS:MODE:WAVE:TYPE <type>` | `:DDS:MODE:WAVE:TYPE?`
- **Parameters**: `SINE`, `SQUAre`, `RAMP` (Default: `SINE`)

### 3.14.10 `:DDS:MODE:FREQ`
- **Syntax**: `:DDS:MODE:FREQ <freq>` | `:DDS:MODE:FREQ?`
- **Parameters**: $0\,\text{Hz}$ to $50\,\text{kHz}$ (Default: `100Hz`)

### 3.14.11 `:DDS:MODE:DEPThordeviation`
- **Syntax**: `:DDS:MODE:DEPThordeviation <value>` | `:DDS:MODE:DEPThordeviation?`
- **Parameters**: `0` to `100` (AM modulation depth in % or FM deviation in Hz)

### 3.14.12 `:DDS:BURSt:SWITch`
- **Syntax**: `:DDS:BURSt:SWITch <bool>` | `:DDS:BURSt:SWITch?`
- **Parameters**: `{{1|ON}|{0|OFF}}`

### 3.14.13 `:DDS:BURSt:TYPE`
- **Syntax**: `:DDS:BURSt:TYPE <type>` | `:DDS:BURSt:TYPE?`
- **Parameters**: `N_CYCLE`, `INFInit` (Default: `N_CYCLE`)

### 3.14.14 `:DDS:BURSt:CNT`
- **Syntax**: `:DDS:BURSt:CNT <cnt>` | `:DDS:BURSt:CNT?`
- **Parameters**: Integer `0` to `1024` (Default: `0`)

### 3.14.15 `:DDS:BURSt:TRIGger`
- **Syntax**: `:DDS:BURSt:TRIGger`
- **Description**: Emits a single burst cycle on demand.

### 3.14.16 `:DDS:ARB:DAC16:BIN`
- **Syntax**: `:DDS:ARB:DAC16:BIN <binary_block>`
- **Description**: Uploads 4096-point 16-bit binary waveform data. Data block starts with `#508192` (8192 bytes total, 2 bytes per point, little-endian DAC words).

---

## 3.15 :AUToscale
- **Syntax**: `:AUToscale`
- **Description**: Executes automatic waveform setup (equivalent to pressing `[AUTO Scale]` button on front panel).

---

## 3.16 :RUNing
- **Syntax**: `:RUNing <bool>`
- **Parameters**: `ON` | `OFF`
- **Description**: Starts (`:RUNing ON`) or stops (`:RUNing OFF`) oscilloscope acquisition.

---

## 3.17 :SINGle
- **Syntax**: `:SINGle`
- **Description**: Sets oscilloscope to single trigger mode (equivalent to pressing front-panel `[Single]` button).

---

## 3.18 :BUS Protocol Decoding Commands

### 3.18.1–3.18.5 :BUS:CAN Decoding
- **3.18.1 `:BUS:CAN:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.18.2 `:BUS:CAN:THReshold <voltage>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$ (Default: `0V`)
- **3.18.3 `:BUS:CAN:STYPe <type>`**: `CANH`, `CANL`, `RX`, `TX`, `DIFF`
- **3.18.4 `:BUS:CAN:BAUD <baud>`**: `10000`, `20000`, `33300`, `50000`, `62500`, `83300`, `100000`, `125000`, `250000`, `500000`, `800000`, `1000000`, `2000000`, `4000000`, `5000000`
- **3.18.5 `:BUS:CAN:SPOint <percent>`**: Integer $10$ to $90\%$ (Default: `10%`)

---

### 3.18.6–3.18.10 :BUS:IIC Decoding
- **3.18.6 `:BUS:IIC:SCLK:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.18.7 `:BUS:IIC:SDA:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.18.8 `:BUS:IIC:SCLK:THReshold <voltage>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.9 `:BUS:IIC:SDA:THReshold <voltage>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.10 `:BUS:IIC:ADDRess <mode>`**: `RW` (includes R/W bit), `NORW` (excludes R/W bit)

---

### 3.18.11–3.18.15 :BUS:LIN Decoding
- **3.18.11 `:BUS:LIN:SOURce <source>`**: `CHANnel1`, `CHANnel2`
- **3.18.12 `:BUS:LIN:THReshold <voltage>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.13 `:BUS:LIN:BAUD <baud>`**: `2400` to `20000000`
- **3.18.14 `:BUS:LIN:PARity <type>`**: `WITH`, `WITHOUT`
- **3.18.15 `:BUS:LIN:STANdard <std>`**: `1.X`, `2.X`, `BOTH`

---

### 3.18.16–3.18.25 :BUS:RS232 Decoding
- **3.18.16 `:BUS:RS232:BAUD <baud>`**: `600`, `1200`, `1800`, `2000`, `2400`, `4800`, `9600`, `19200`, `38400`, `57600`, `115200`, `230400`, `460800`, `921600`, `1000000`, `2000000`, `5000000`, `10000000`, `20000000`
- **3.18.17 `:BUS:RS232:TX <source>`**: `CHANnel1`, `CHANnel2`
- **3.18.18 `:BUS:RS232:TX:THReshold <v>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.19 `:BUS:RS232:RX <source>`**: `CHANnel1`, `CHANnel2`, `OFF`
- **3.18.20 `:BUS:RS232:RX:THReshold <v>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.21 `:BUS:RS232:POLarity <pol>`**: `POSitive`, `NEGative`
- **3.18.22 `:BUS:RS232:ENDian <endian>`**: `LSB`, `MSB`
- **3.18.23 `:BUS:RS232:DBITs <bits>`**: `5`, `6`, `7`, `8`, `9`
- **3.18.24 `:BUS:RS232:PARity <parity>`**: `NONE`, `ODD`, `EVEN` (also `EVENT`)
- **3.18.25 `:BUS:RS232:STOP <stop_bits>`**: `1`, `1.5`, `2`

---

### 3.18.26–3.18.39 :BUS:SPI Decoding
- **3.18.26 `:BUS:SPI:SCLK:SOURce <source>`**: `CHANnel1`, `CHANnel2`, `OFF`
- **3.18.27 `:BUS:SPI:SCLK:SLOPe <slope>`**: `POSitive`, `NEGative`
- **3.18.28 `:BUS:SPI:MISO:SOURce <source>`**: `CHANnel1`, `CHANnel2`, `OFF`
- **3.18.29 `:BUS:SPI:MOSI:SOURce <source>`**: `CHANnel1`, `CHANnel2`, `OFF`
- **3.18.30 `:BUS:SPI:SCLK:SOURce:THReshold <v>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.31 `:BUS:SPI:MISO:SOURce:THReshold <v>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.32 `:BUS:SPI:MOSI:SOURce:THReshold <v>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.33 `:BUS:SPI:MODE <mode>`**: `TIMEOUT`, `CS`
- **3.18.34 `:BUS:SPI:CS:SOURce <source>`**: `CHANnel1`, `CHANnel2`, `OFF`
- **3.18.35 `:BUS:SPI:CS:POLarity <polarity>`**: `POSitive`, `NEGative`
- **3.18.36 `:BUS:SPI:CS:THReshold <v>`**: $-1.0\,\text{V}$ to $+1.0\,\text{V}$
- **3.18.37 `:BUS:SPI:ENDian <endian>`**: `LSB`, `MSB`
- **3.18.38 `:BUS:SPI:DBITs <bits>`**: `4` to `32` (also `Custom`)
- **3.18.39 `:BUS:SPI:POLarity <polarity>`**: `POSitive`, `NEGative`
