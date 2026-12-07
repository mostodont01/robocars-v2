# RoboCars V2 — ideas & decisions log

A place to drop ideas as they come. Not a full plan. We discuss one topic at a time; side
thoughts go to **Parked** and get picked up later.

## Decided
- **MCU: Raspberry Pi Pico 2 (RP2350)** (2026-12-07), on female headers, flashed from the Pi over
  SWD (+ RUN pin for reset). Does PWM, encoders (PIO), e-stop, battery watch.
- **Drivetrain: car-style** (2026-12-07): **2 rear motors** (one per wheel, electronic diff on the
  Pico 2) + **servo steering in front**. Uses the 2 motors + servo on hand. To check later in V1's
  simulator with a car motion model (can't turn on the spot; Unstuck needs a new manoeuvre).

## Leaning towards (liked, not final)
- **Microcontroller next to the Pi** for the real-time stuff (PWM, encoders, e-stop, battery
  watch, motors stop by themselves if the Pi dies). Pi sends speeds over UART. *Which* chip is
  open: Pico, ESP32, Arduino. Wish: **swappable, not soldered** (socket / headers).
  - Arduino (ATmega) **out**: weak at reading 2 quadrature encoders, reliability matters.
  - Wireless not needed on the MCU.
  - Mounting: **female pin headers** on the board, the dev board plugs in (no soldering the MCU,
    easy swap). The user is fine soldering the rest of the board.
  - Flashing **from the Pi over SSH**, ideally through pins (no USB cable): Pico = SWD (2 GPIOs,
    openocd on the Pi) + RUN pin for reset; ESP32 = UART + EN/GPIO0 (esptool).
  - Candidate: **Pico 2 (RP2350)** — PIO encoders, SWD from the Pi; ESP32's ADC is worse for
    battery measurement.
- **NullGhost light is driven by the Pi**, not the MCU (colours from position, speed etc. —
  the Pi has that data).
- **Simpler power:** 4 cells in series + BMS, MOSFET motor driver straight from the pack, 5 V 5 A
  buck for the Pi 5. Drops the UPS HAT, the boost and the L298N.
- **PCB:** Claude designs it (it's a real robot); the user may want to learn KiCad along the way.

## Open topics (to discuss one by one)
1. ~~Microcontroller choice~~ → decided: Pico 2
2. ~~Drivetrain~~ → decided: car-style, 2 rear motors + servo
3. **Power** ← discussing. Keep V1's **4× 18650**. USB-C charging wanted. Leaning **B: 4S on the
   board** (~14.8 V, balancing BMS, USB-C PD charger module needing a 20 V PD charger, motors
   straight from the pack, 5 V 5 A buck for the Pi). Alternative: 1S parallel on the board
   (like the X1202, but needs boosts for both the Pi and the motors).

## Ideas for the Pico 2 firmware
- **Battery voltage compensation** (user's idea, 2026-12-07): the Pico measures the pack (divider
  → ADC) all the time and scales PWM so the motors get the same *volts*, not the same %:
  `duty = wanted_volts / pack_volts` (e.g. 12 V wanted: 71 % at 16.8 V full, 92 % at 13 V).
  Also caps the 12 V motors on a full 4S pack. Pairs with a wheel-speed loop on the encoders.

## Parked (came up, discuss later)
- **Omni / kiwi drive** — appeals because it's cool, not for race reasons. Maybe a side build
  or a later version; not V2's main drivetrain for now.
- **Printed mechanical differential** — sounds fun; earlier tries were wobbly. A side project,
  not on the robot for now.
