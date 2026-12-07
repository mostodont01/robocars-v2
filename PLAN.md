# RoboCars V2 — plan

A substantial redesign of RoboCars V1 (the school competition robot: drives laps of a 3.2 × 3.2 m
arena with coloured walls and obstacles, Raspberry Pi 5 + C1 LiDAR, two driven wheels + caster,
programmed in VL). V2 should be meaningfully more capable, and cleaner to build and wire.

**Status:** planning, started 2026-12-07. Nothing built. Start seriously **after the V1
competition (Fri 2026-12-18)** — V1 comes first.

## Why V2
V1 works but grew organically: wiring is a hand-crimped Dupont/Faston harness (see V1
`electronics/wiring`), the LED/control panel is a hand-soldered perfboard, power is a stack of
modules (UPS HAT, boost converter) held with zip ties. It's fragile and slow to reassemble. V2's
headline idea: **one custom board** the Pi plugs into, with batteries, motors and the control
panel as plug-in connectors — "plug four things in and it works".

## The big early decision: the all-in-one PCB
The user likes the idea but wants it **cheap, cool, safely orderable, and with no hand-soldering
of SMD parts** (optionally order it assembled). Full write-up and costs: **`electronics/PCB.md`**.
Short version of the options:
1. **Carrier / baseboard, through-hole only** — the board is just connectors, headers, a fuse,
   screw terminals; all the "brains" stay as modules (Pi, motor driver, boost, IMU) plugged into
   headers. Order bare boards (~5 for a few $), solder the through-hole parts by hand (chunky,
   easy). Cheapest and lowest-risk. **Recommended first board.**
2. **Same board, ordered assembled** by JLCPCB (they place the SMD; through-hole added by hand-
   solder service). Costs more and needs the design to use their parts library, but no soldering.
3. **Fully integrated** (motor driver, regulators, maybe the MCU as SMD on the board) — "coolest",
   but real SMD design, more risk, only worth it once V2's architecture is settled.

Decide 1 vs 2 first; 3 is a later version. Don't block V2 on the PCB — the mechanics and software
can progress with V1-style wiring and a PCB slots in later.

## Scope to decide (open — this is what the planning chat is for)
Carried over from the roadmap's V2 notes plus new:
- **Drivetrain / mechanics:** keep diff-drive + caster, or change? Better wheels/motors, lower CG,
  easier assembly. Reuse V1's HexCAD model (`robocars/modelling/V1/cad`) as the starting point.
- **Compute:** stay on Pi 5? Or Pi + microcontroller for the real-time motor/sensor loop (a theme
  that also feeds the PCB — an onboard MCU vs. a plugged-in Pi).
- **Sensors:** keep the C1 LiDAR; better IMU; wheel encoders; anything new.
- **Navigation / software:** improved algorithms, more of the NN-localization work, all in VL.
  V2 is a chance to clean up the VL graph.
- **NullGhost light** controlled by the robot: ESP32 + small LiPo inside the ghost, talking to the
  Pi over Wi-Fi/BLE (wires can't cross the LiDAR scan plane; induction ruled out). V1 uses a
  coin-cell LED module.
- **Promo video** (project 2.5) comes after, like V1's.

## Suggested order of work
1. After 2026-12-18: lock V2 goals (what's actually wrong with V1, what must improve).
2. Pick PCB approach (1 or 2 above); draft a block diagram of everything that connects.
3. Schematic in KiCad (reuse the `gen_schematic.py` generator approach from V1 wiring and the
   HP-charger project — code-generated netlist + ERC).
4. Breadboard / modules prototype of the power + motor path before committing a board.
5. First PCB spin (carrier board), test, iterate.
6. Mechanics redesign in HexCAD around the board.
7. Software: port and improve the VL graph.

## Constraints / preferences (from CLAUDE.md + roadmap)
- Shipping from China is the cost the user dislikes — batch orders, slow shipping, avoid rush.
- No hand SMD soldering. Through-hole hand-soldering is fine (and cheap to add at JLC).
- Prices in CZK; LaskaKit first for modules/parts, AliExpress when much cheaper.
- Keep logic separate from UI; VL for programming; tests + CI where it's code.
- This repo is public on GitHub.

## Links
- V1: https://github.com/mostodont01/robocars (local `~/Projects/robots/robocars`)
- V1 wiring: `robocars/electronics/wiring`, LED board `robocars/electronics/led_board`
- VL: https://github.com/mostodont01/vl · HexCAD: https://github.com/mostodont01/hexcad
