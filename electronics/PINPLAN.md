# RoboCars V2 — pin plan (v0, 2026-12-08)

What connects to what. **Both PCB versions use this same plan** (same nets, same pins):

| | **Module version** (order bare, hand-solder) | **SOČ version** (order assembled, if funded) |
|---|---|---|
| Brain | Raspberry Pi 5 on the 40-pin header | **Compute Module 5** on its 2 connectors (same GPIOs) |
| Real-time | Pico 2 board on female headers | bare **RP2350** + flash + crystal |
| Motor drivers | 2× Pololu DRV8874 carrier | 2× bare DRV8874 |
| 5 V for the Pi | 5 V 5 A buck module with EN | 5 V 5 A buck IC |
| Charging + BMS | USB-C PD 4S charger module + 4S balance BMS board | PD + 4S charger IC, BMS IC |
| IMU | GY-BMI160 board | bare IMU (BMI160 is old: BMI270 / ICM-42688-P) |

The SOČ parts are **candidates** (check JLC stock and price before designing). The module
version comes first: every part can be bought now, and it proves this plan.

**Off the board (decided 2026-12-08):** both motors, the control panel (own small board, ribbon
cable), the LiDAR (its own UART cable, no USB adapter). Everything else is on the main board.
**Battery: on the board** (2026-12-08): 4 through-hole 18650 holders (Keystone 1042 type,
~77 × 21 mm each) soldered on the main board, which becomes the **robot's floor** (~134 × 226 mm,
see `docs/layout/layout.svg`). The BMS balance wires become traces.

## Block diagram

```
 USB-C ──► PD charger (20 V) ──► 4S BMS ◄──► 4×18650 (12.0–16.8 V)
                                    │
                         main switch + fuse
                                    │  VBAT (4S bus)
        ┌───────────────┬───────────┼──────────────────┬──────────────────┐
        ▼               ▼           ▼                  ▼                  ▼
  small 5 V (always   DRV8874 L   DRV8874 R      5 V 5 A buck       VBAT divider
  on while switched)     │           │           EN ◄─ Pico           → Pico ADC
        │             motor L     motor R            │
        ▼            (cable)     (cable)             ├──► Pi 5 (5 V pins)
     Pico 2 ──UART──────────────────────────────────►│      ├─ UART ── LiDAR (cable)
       │ PWM/dir, encoders, current, e-stop          ├──► LiDAR 5 V    ├─ I²C ── IMU
       │ "please shut down" line ──────────────────► Pi    ├─ SPI ── display ┐
       │ RUN + SWD ◄──── Pi flashes the Pico                └─ GPIO ─ buttons ┘ panel (ribbon)
```

**Power idea:** the Pico is the power manager (does what the UPS HAT did). It runs from a small
always-on 5 V supply, switches the **big 5 V buck (Pi + LiDAR + panel) on and off**, watches the
pack, and asks the Pi to shut down before the cells get too low. The main switch cuts
everything (rule: the referee can switch the robot off).

## Raspberry Pi 5 (BCM GPIO numbers)

| GPIO | Use | Notes |
|---|---|---|
| 2 / 3 | I²C1 SDA / SCL → IMU | BMI160 at 0x68 |
| 14 / 15 | **UART0 TX / RX → LiDAR** | 460800 8N1, 3.3 V logic. Turn off the serial console |
| 4 / 5 | **UART2 TX / RX → Pico 2** | `dtoverlay=uart2-pi5` |
| 10 / 11 / 8 | SPI0 MOSI / SCLK / CE0 → display | MISO (9) left free |
| 25 / 24 | display DC / RESET | |
| 18 | display backlight (PWM) | hardware PWM pin |
| 16 / 20 / 21 / 26 / 6 | buttons UP / DOWN / LEFT / RIGHT / GO | to GND, internal pull-ups |
| 13 | GO button LED ring | via a transistor (ring is 3–6 V, ≤ 20 mA) |
| 17 | ← Pico "please shut down" | `dtoverlay=gpio-shutdown,gpio_pin=17` |
| 22 / 23 | SWCLK / SWDIO → Pico | flashing over SSH with openocd |
| 27 | → Pico RUN (reset) | through 1 kΩ |
| 12 | → LiDAR MOTOCTL (if needed) | check the datasheet; C1 may control the motor over UART |
| 5 V pins | ← big 5 V buck | Pi 5 config: `PSU_MAX_CURRENT=5000` (no USB-C PSU to ask) |
| free | 0, 1 (ID EEPROM, keep free), 7, 9, 19 | spare |

## Pico 2 (GP numbers)

| GP | Use | Notes |
|---|---|---|
| 0 / 1 | UART0 TX / RX ↔ Pi GPIO5 / GPIO4 | |
| 2 / 3 | motor L: EN (PWM) / PH (direction) | DRV8874 in PH/EN mode |
| 4 / 5 | motor R: EN (PWM) / PH | different PWM slice from L |
| 6 | drivers nSLEEP (both), **through the e-stop** | see e-stop below |
| 7 | e-stop sense | reads the switch's other contact |
| 8 | drivers nFAULT (both, open drain) | pull-up |
| 10 / 11 | encoder L A / B | PIO quadrature (pins next to each other) |
| 12 / 13 | encoder R A / B | PIO |
| 14 | big 5 V buck EN (Pi power on/off) | pull-down: Pi stays off until the Pico says so |
| 15 | → Pi GPIO17 "please shut down" | |
| 16 / 17 | charger status (charging / full) | from the charger |
| 26 (ADC0) | motor L current (IPROPI) | stall detection |
| 27 (ADC1) | motor R current (IPROPI) | |
| 28 (ADC2) | pack voltage, divider 100 k / 20 k | 16.8 V → 2.8 V; voltage compensation + low-battery |
| SWCLK / SWDIO | ← Pi GPIO22 / 23 | Pico 2's 3-pin debug header |
| RUN | ← Pi GPIO27 | |
| VSYS | ← small always-on 5 V | |
| 3V3 OUT | encoders' supply | so their outputs are 3.3 V |
| free | 9, 18–22 | spare |

## E-stop (hardware, not software)

The e-stop is a 2-way (SPDT/DPDT) switch on the panel. **The Pico's "motors allowed" line (GP6)
runs through the switch to the drivers' nSLEEP**, with a pull-down at the drivers. Press the
e-stop, unplug the panel cable or crash the Pico, and nSLEEP falls low: **motors stop without
any software.** The switch's second contact goes to GP7 so the Pico (and through it the Pi) knows
why.

## Connectors off the board

**Motor L / R — PH2.0, 6 pins** (the motors' own cables): M1, M2 (driver outputs), VCC (3.3 V),
A, B, GND. PH2.0 contacts are rated ~2 A continuous, the motors stall at 3.5 A. The user can
desolder the motor boards' connectors (not the boards: the encoders would move), so a bigger
connector or soldered wires are possible. Short peaks above the rating are fine; long stalls are
not. **Stall protection, two layers:** DRV8874 hardware current limit at ~3.5 A (chops instead of
burning), and the Pico cuts a motor that draws high current (IPROPI) while its encoder says
it isn't turning for ~0.5–1 s, then tells the Pi (V1's Unstuck takes over).

**LiDAR — XH2.54, 5 pins** (the C1's own connector): 5 V (switched), GND, TX → Pi RX15,
RX ← Pi TX14, MOTOCTL. Exact pin order: from Slamtec's C1 datasheet before the layout.

**Control panel — 2×10 IDC box header + ribbon** (keyed, can't go in backwards):

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 5 V | 2 | GND |
| 3 | 3.3 V | 4 | GND |
| 5 | SPI MOSI | 6 | SPI SCLK |
| 7 | display CS | 8 | display DC |
| 9 | display RESET | 10 | display backlight |
| 11 | button UP | 12 | button DOWN |
| 13 | button LEFT | 14 | button RIGHT |
| 15 | button GO | 16 | GO LED |
| 17 | e-stop in (from Pico GP6) | 18 | e-stop out (to nSLEEP) |
| 19 | e-stop sense (GP7) | 20 | GND |

**On the board's edge:** USB-C charge port, main power switch, fuse.

## Open / to check
- C1 pin order and what MOTOCTL does (Slamtec datasheet).
- Exact module picks: PD 4S charger module, 4S BMS board, small 5 V regulator, 5 V 5 A buck with
  an EN pin (LaskaKit / botland / AliExpress).
- Pi 5 power: D36V50F5 -> screw terminal J2 -> short USB-C pigtail into the Pi (not back-fed
  through header pins 2/4; the ribbon can't carry 5 A). The Pi can't ask it for 5 A over PD, so set
  `PSU_MAX_CURRENT=5000` in its EEPROM config.
- **PCB v0 (module version) is modelled and autorouted:** `electronics/pcb/` (README there,
  incl. the footprints to check against the real parts).
- SOČ version: CM5 connector parts, RP2350 minimal circuit (Raspberry Pi's "hardware design with
  RP2350" guide), charger + BMS ICs — all from JLC's library.
