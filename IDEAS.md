# RoboCars V2 — ideas & decisions log

A place to drop ideas as they come. Not a full plan. We discuss one topic at a time; side
thoughts go to **Parked** and get picked up later.

## Leaning towards (liked, not final)
- **Microcontroller next to the Pi** for the real-time stuff (PWM, encoders, e-stop, battery
  watch, motors stop by themselves if the Pi dies). Pi sends speeds over UART. *Which* chip is
  open: Pico, ESP32, Arduino. Wish: **swappable, not soldered** (socket / headers).
- **Simpler power:** 4 cells in series + BMS, MOSFET motor driver straight from the pack, 5 V 5 A
  buck for the Pi 5. Drops the UPS HAT, the boost and the L298N.
- **PCB:** Claude designs it (it's a real robot); the user may want to learn KiCad along the way.

## Open topics (to discuss one by one)
1. **Microcontroller choice** ← discussing now (2026-12-07)
2. **Drivetrain:** keep diff-drive + caster, or omni / mecanum (4 motors instead of 2)?
3. Power details (cell type, motor voltage, BMS, clean Pi shutdown without the UPS HAT).

## Parked (came up, discuss later)
- (empty)
