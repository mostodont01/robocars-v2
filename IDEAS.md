# RoboCars V2 — ideas & decisions log

A place to drop ideas as they come. Not a full plan. We discuss one topic at a time; side
thoughts go to **Parked** and get picked up later.

## Decided
- **MCU: Raspberry Pi Pico 2 (RP2350)** (2026-12-07), on female headers, flashed from the Pi over
  SWD (+ RUN pin for reset). Does PWM, encoders (PIO), e-stop, battery watch.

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
2. **Drivetrain** ← discussing now. User's idea: **car-style** — rear wheels driven through a
   differential, **servo steering in front** (like a real car / RC car). Parts on hand: 2 motors
   + 1 servo. Sub-question: 1 motor + mechanical diff vs 2 rear motors (electronic diff).
   Catch: can't turn on the spot (V1's Unstuck spins in place; 3.2 m arena). Idea: try a car
   motion model in V1's simulator first and compare bench races before building.
   Was: keep diff-drive + caster, or omni / mecanum (4 motors instead of 2)?
3. Power details (cell type, motor voltage, BMS, clean Pi shutdown without the UPS HAT).

## Parked (came up, discuss later)
- **Omni / kiwi drive** — appeals because it's cool, not for race reasons. Maybe a side build
  or a later version; not V2's main drivetrain for now.
