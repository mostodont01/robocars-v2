# RoboCars V2 — ideas & decisions log

A place to drop ideas as they come. Not a full plan. We discuss one topic at a time; side
thoughts go to **Parked** and get picked up later.

## Decided
- **MCU: Raspberry Pi Pico 2 (RP2350)** (2026-12-07), on female headers, flashed from the Pi over
  SWD (+ RUN pin for reset). Does PWM, encoders (PIO), e-stop, battery watch.
- **Drivetrain: diff-drive** (changed 2026-12-07, was car-style with servo steering): **2 driven
  rear wheels** (own motor + encoder each, steering by speed difference, like V1) + **2 passive
  omni wheels in front** (just support; roll forward, slide sideways when turning). Keeps V1's
  motion model, simulator, NN and spin-on-the-spot Unstuck. Alternative: 2 ball casters.
  4 contact points on a floor with seams → front omni wheels on a **pivoting front axle**
  (rocker, like a truck) so all wheels stay down. The servo is not needed.
- **Power: 4S on the board** (2026-12-07): V1's **4× 18650 in series** (~14.8 V, 12–16.8 V),
  balancing BMS, **USB-C PD charging** (charger module, needs a 20 V PD charger / power bank),
  motors straight from the pack (PWM capped, voltage compensation), **5 V 5 A buck** for the Pi 5.
  No UPS HAT, no boost, no L298N. Pico 2 watches the pack and asks the Pi to shut down.
- **Motor driver: 2× Pololu DRV8874 carrier** (Claude's pick, 2026-12-07): one small module per
  motor, plugged into female headers (swappable, no SMD). 4.5–37 V, 2.1 A continuous / 6 A peak,
  adjustable current limit (handles the 3.5 A stall safely), current-sense output (IPROPI) →
  Pico 2 ADC for stall detection. PWM + direction from the Pico. Ruled out: L298N (~2 V loss,
  hot), TB6612 (max 13.5 V, too low for 4S), BTS7960 (huge, overkill). Pololu sold at
  botland.cz (where V1's boost came from); price to check.
- **Sensors: keep the C1 LiDAR and the BMI160 IMU** (2026-12-07). The BMI160's gyro is plenty:
  heading drift is corrected by LiDAR localization, no magnetometer needed (motors would disturb
  it anyway), so a fusion IMU (BNO085 etc.) buys nothing. On the board on headers, near the rear
  axle centre, flat and rigid. Car-style makes the gyro *more* useful (wheels slip in turns).
  User: the NN might be trained to work without the IMU, but keep it for safety.
- **Control panel: physical buttons + a colour display filling the rest** (Claude's pick,
  2026-12-07; user's option 2). **5 buttons: up / down / left / right + start (= OK)**, the
  **emergency switch stays physical**. Display ~2.0–2.4" IPS TFT (ST7789, 240×320, SPI, on
  headers), driven by the Pi: menu (start position, modes), battery, state, errors, maybe a mini
  LiDAR map. Replaces the 4 position LEDs. Touch-only (user's option 1) rejected: start and stop
  must work blind and with a bump while lifting the robot; touch + a moving robot = accidental
  taps.

- **Only these are wired off the main board** (user, 2026-12-08): **both motors** (their own
  6-pin PH2.0 cables: M1, M2, VCC, A, B, GND; the motors' little boards stay as they are), the
  **control panel** (own small panel board, linked by a ribbon/flex or Dupont cable), and the
  **LiDAR straight to the board** with its own UART connector (no USB adapter). Everything else
  sits on the main board (Pico 2, drivers, IMU, power, charger port...).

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
2. ~~Drivetrain~~ → decided: diff-drive, 2 rear motors + 2 passive omni wheels in front
3. ~~Power~~ → decided: 4S on the board, USB-C PD charging

## Ideas for the Pico 2 firmware
- **Battery voltage compensation** (user's idea, 2026-12-07): the Pico measures the pack (divider
  → ADC) all the time and scales PWM so the motors get the same *volts*, not the same %:
  `duty = wanted_volts / pack_volts` (e.g. 12 V wanted: 71 % at 16.8 V full, 92 % at 13 V).
  Also caps the 12 V motors on a full 4S pack. Pairs with a wheel-speed loop on the encoders.

4. ~~Motor driver~~ → 2× Pololu DRV8874
5. ~~Sensors~~ → keep C1 LiDAR + BMI160
6. ~~Control panel~~ → physical buttons + colour display (see Decided)
7. **Body / mechanics** ← discussing. Rules (from V1): max **180 × 280 mm at all times**
   , min 80 mm tall, LiDAR scan plane below 80 mm and
   clear 360°, soft/rounded front, power switch easy to reach. Sub-topics, one at a time:
   - 7a ~~Layout~~ → decided (sketch level), **sketch v2**: `docs/layout/layout.svg`
     (generated by `gen_layout.py`). User's idea: panel + PCB at the back, cells under the LiDAR,
     front light. Fixed by Claude after checking V1's motor sizes: the L-shaped motors leave only
     **~45 mm** between them (Pi is 56), so the **Pi lies across just in front of the motors**;
     the **LiDAR sits on a bridge** whose posts stand at the body sides (clear of the cells and the
     Pi); **panel + PCB start behind the LiDAR**. Estimate: ~1.4 kg, **~60 % on the driven
     wheels**. To check: PCB ↔ Pi link (~20 mm up: stacking header or short ribbon), Pi cooler
     air, C1's real scan height, LiDAR USB cable.
   - 7b ~~Front support~~ → front omni wheels on **one beam axle** (each wheel spins freely on
     it), the axle **pivots in the middle** and **2 springs** (user's own, or LEGO Technic shock
     absorbers) keep it level and soak up seams. Suspension only in front. Keep it fairly stiff:
     a bouncy front tilts the LiDAR and the scans.
   - 7c **Rear drive + wheels / tyres (grip)** ← next. Claude's suggestion (not decided): keep
     V1's motors + Ø65.8 wheels (sim values match; ~0.8 m/s top at 12 V); for grip a printed
     **TPU tyre** on the PLA hub (or bought rubber tyres) once V1 shows how much it slips.
   - 7d Shell / looks / bumpers, assembly
8. Software (VL graph, car motion model)

## Parked (came up, discuss later)
- **Omni / kiwi drive** — appeals because it's cool, not for race reasons. Maybe a side build
  or a later version; not V2's main drivetrain for now.
- **Printed mechanical differential** — sounds fun; earlier tries were wobbly. A side project,
  not on the robot for now.
- **Rules for V2's competition**: same as V1 (180 × 280, scan plane < 80 mm)? Not known yet.
- **SOČ on RoboCars V2** (2026-12-08, from another chat): school or the university could pay for
  most of the robot (not the LiDAR). With a budget, the board could be **ordered assembled**,
  and the Pi could go *on* the board as a **Raspberry Pi Compute Module 5** (55 × 40 mm, plugs
  into 2 fine-pitch connectors that JLC solders; the bare BCM2712 chip isn't sold to
  individuals). Would solve the "Pi doesn't fit between the motors" problem (CM5 is 40 mm wide vs
  a ~45 mm gap). Raspberry Pi publishes the CM5 IO board's KiCad design as a starting point.
  Likely needs a 4-layer board. The Pico 2 could also become a bare RP2350 chip on the board.
  Open: is SOČ happening, when are its deadlines, what does the written part need.
- **Two PCB versions** (user, 2026-12-08): a **module version** (Pi 5, Pico 2 board, module
  drivers/charger; order bare, hand-solder) and a **SOČ version** (ordered assembled, bare chips:
  CM5, RP2350, DRV8874...). Same pin plan for both: `electronics/PINPLAN.md`. Module version first.
- **Battery on the main board** (2026-12-08): 18650 holders soldered on the board, board = the
  robot's floor (~134 × 226 mm). **Motor stall protection**: driver current limit ~3.5 A + Pico
  cuts a stalled motor after ~0.5–1 s. Motor connectors may be desoldered and replaced (not the
  motor boards).
- **Power lessons from V1** (2026-12-26, from planning V1's 3S LiPo rework):
  - Motors straight from the pack, no boost: V1's boost from one cell level (3.7 -> 15 V) sagged
    to ~9 V under load. Fits V2's 4S plan; the software caps the 12 V motors.
  - If a regulated motor supply is ever wanted: a boost can't absorb braking energy, so the
    motor driver needs plenty of voltage headroom (e.g. a 30 V driver on 15 V).
  - Alternative to 18650 holders: an RC LiPo pack is much smaller (3S 2200 mAh = 106.5 x 35 x
    21.5 mm, 175 g, ~500 Kč) and gives high current, but has no protection and is charged outside
    the robot.
  - Check the *continuous* current of every part in the path, also inside ready-made boards
    (Waveshare's 3S UPS looks right but its battery output is rated 2 A).
