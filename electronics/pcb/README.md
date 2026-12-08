# RoboCars V2 PCBs (module version, v0)

Two boards, generated from one file: **`design.py`** (every part, footprint, position and
net). Nothing here is drawn by hand, and nothing is routed by hand: tracks come from
[Freerouting](https://github.com/freerouting/freerouting), checks from KiCad's DRC / ERC.

| Board | Size | What's on it |
|---|---|---|
| `robocars-v2-main` | 134 × 230 mm, the robot's floor | 4× 18650 holders, BMS, USB-C PD charger, fuse + P-MOSFET switch, Pico 2 (socketed), 2× DRV8874, D36V50F5 (Pi) + D36V6F5 (always on), Pi 5 on standoffs, IMU, motor / LiDAR / Pi power connectors, ribbons to the Pi header and the panel |
| `robocars-v2-panel` | 116 × 63 mm | 2.4" SPI display, D-pad (up / down / left / right / GO), GO LED, e-stop slide switch, 2×10 ribbon to the main board |

All parts are through-hole or modules on headers: order bare boards, solder by hand.

## Open in KiCad

Open `robocars-v2-main.kicad_pro` (or `-panel`) in KiCad 10, then the PCB editor and
**View → 3D Viewer** (Alt+3). Every part has a 3D model; the module models that KiCad
doesn't have are in `3d/` (made by `gen_models.py`).

Pictures: `renders/`.

## Rebuild

```bash
~/.local/share/uv/tools/hexcad/bin/python gen_models.py   # 3D models of the modules (build123d)
./run_main.sh main        # place + Freerouting + ground pours + DRC (~3 min)
./run_main.sh panel       # same for the panel (~10 s)
python3 gen_schematic.py  # schematics + check KiCad's netlist against design.py
```

Move a part: `python3 setpos.py main U6=143,138[,rot]` (robot coordinates, see
`design.py`), then rerun. Helper scripts: `gen_board.py` (footprints + board, runs in
KiCad's Python), `route.py` (DSN export / SES import, pours, neck check),
`check_models.py` (every part has a model file), `drc_summary.py`, `plot_tracks.py`.

## Checks (last run)

- Main: 0 unrouted, no clearance / short / width errors. Warnings left: a few
  "starved thermal" (GND pads that also have a track, fine) and silkscreen text overlaps.
- Panel: same.
- Schematics: KiCad's netlist == `design.py` for both; ERC clean (the panel's `+5V_PI`
  pin is unused there on purpose).
- 3D: every footprint has a model and every model file exists.

Rules: 0.3 mm signal tracks, 0.3 mm clearance (panel 0.25 to pass between ribbon pins);
3 mm battery / fused / VBUS, 2.5 mm Pi 5 V, 1.5 mm motor outputs; GND = pours on both
layers. Freerouting narrows tracks where they enter pins (normal); `route.py` prints how
much per power net. Last run: narrowest power track 1.7 mm (VBUS, +5V_PI), fine for ~4–5 A.

## Check against the real parts before ordering

These footprints are **inferred or generic**. Print the PCB 1:1 on paper and lay the real
parts on it.

| Part | What's unsure |
|---|---|
| D36V50F5 (U6) | Column order VOUT GND GND VIN VRP EN/PG read off Pololu's drawing |
| LiDAR C1 (J3, XH 5-pin) | Pin order and the MOTOCTL pin |
| BMS (U1), charger (U2) | Generic size and pad layout: depends on the module bought |
| GY-BMI160 (U9), 2.4" display | Board size / pin order vary between sellers |
| 18650 holders | Footprint BH-18650-PC with the PC2 3D model |
| Pi 5 power (J2) | USB-C pigtail into a screw terminal; set `PSU_MAX_CURRENT=5000` |

Current: 3 mm on 1 oz copper carries ~6–8 A (two motors at the 2.9 A limit + Pi);
order 2 oz copper if it's cheap.
