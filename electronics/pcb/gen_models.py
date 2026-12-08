"""3D models (STEP) for the parts KiCad's library has no model for.

Run with the HexCAD Python (has build123d):
    ~/.local/share/uv/tools/hexcad/bin/python gen_models.py

Coordinates follow KiCad's model convention: origin = the footprint origin, X right,
Y *up on screen* (KiCad's footprint y is down, so a pad at footprint (x, y) is at model
(x, -y)), Z up from the PCB's top surface. Sizes from Pololu's dimension drawings
(md41a, reg24d, reg04b) or marked as generic.
"""
from pathlib import Path

from build123d import (Box, Color, Compound, Cylinder, Location, Pos, Rot, export_step,
                       import_step)

OUT = Path(__file__).resolve().parent / "3d"
OUT.mkdir(exist_ok=True)
V1_STEP = Path.home() / "Projects/robots/robocars/modelling/V1/step"

GREEN = Color(0.10, 0.42, 0.20)
BLUE = Color(0.10, 0.25, 0.60)
BLACK = Color(0.08, 0.08, 0.08)
GREY = Color(0.55, 0.57, 0.60)
SILVER = Color(0.80, 0.80, 0.82)
GOLD = Color(0.85, 0.65, 0.20)
TAN = Color(0.75, 0.62, 0.40)
WHITE = Color(0.92, 0.92, 0.92)

SOCKET_H = 8.5       # female header body height
PIN_SPACER = 2.5     # male header plastic under a module
MOD_Z = SOCKET_H + PIN_SPACER   # module PCB bottom when plugged into sockets


def part(shape, color, label=""):
    shape.color = color
    shape.label = label
    return shape


def box(x0, y0, z0, x1, y1, z1, color, label=""):
    """Axis box from corner to corner, in model coordinates."""
    b = Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    b = Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * b
    return part(b, color, label)


def cyl(x, y, z0, r, h, color, label=""):
    c = Pos(x, y, z0 + h / 2) * Cylinder(r, h)
    return part(c, color, label)


def socket_row(xs, ys, label="socket"):
    """Black female header bodies (one 2.54 cell per pin) at pin centres (model coords)."""
    out = []
    for x, y in zip(xs, ys):
        out.append(box(x - 1.27, y - 1.27, 0, x + 1.27, y + 1.27, SOCKET_H, BLACK, label))
    return out


def male_pins(pts, z0, z1):
    return [box(x - 0.32, y - 0.32, z0, x + 0.32, y + 0.32, z1, GOLD, "pin") for x, y in pts]


def save(name, parts):
    comp = Compound(children=parts)
    comp.label = name
    export_step(comp, str(OUT / f"{name}.step"))
    print("wrote", name)


# ---------------------------------------------------------------- Pololu DRV8874 carrier
def drv8874():
    # footprint: pin 1 = VM at (0,0); columns x = 0 and 12.7, rows y = 0..15.24 (down)
    pins = [(x, -y) for x in (0, 12.7) for y in [i * 2.54 for i in range(7)]]
    p = socket_row(*zip(*pins))
    z = MOD_Z
    p.append(box(-1.27, 1.27, z, 13.97, -16.51, z + 1.0, GREEN, "carrier pcb"))
    p += male_pins(pins, SOCKET_H - 3, z + 2.0)
    p.append(box(3.5, -8.0, z + 1, 9.5, -14.5, z + 2.1, BLACK, "DRV8874 HTSSOP"))
    p.append(box(1.6, -0.6, z + 1, 4.6, -3.2, z + 2.8, TAN, "cap"))
    p.append(box(1.6, -3.6, z + 1, 4.6, -6.0, z + 2.8, TAN, "cap"))
    p.append(box(8.6, -0.4, z + 1, 11.4, -3.2, z + 2.0, BLACK, "FET"))
    save("pololu_drv8874_carrier_socketed", p)


# ---------------------------------------------------------------- Pololu D36V50F5
def d36v50():
    # footprint origin = VOUT edge-row pin (bottom-left of the 2x6 cluster, top view)
    # columns x = 0..12.7 (VOUT, GND, GND, VIN, VRP, EN/PG), rows y = 0 (edge) and -2.54 (inner)
    pins = [(x, y) for x in [i * 2.54 for i in range(6)] for y in (0, 2.54)]
    p = socket_row(*zip(*pins))
    z = MOD_Z
    # board: cluster centred, edge row 1.27 from the bottom edge
    x0, y0 = -6.35, -1.27
    p.append(box(x0, y0, z, x0 + 25.4, y0 + 25.4, z + 1.57, GREEN, "D36V50F5 pcb"))
    p += male_pins(pins, SOCKET_H - 3, z + 2.2)
    zt = z + 1.57
    p.append(box(x0 + 2.5, y0 + 7, zt, x0 + 11.5, y0 + 17.5, zt + 6.1, GREY, "inductor"))
    p.append(cyl(x0 + 11.0, y0 + 19.5, zt, 3.0, 6.0, SILVER, "cap"))
    p.append(cyl(x0 + 17.5, y0 + 17.0, zt, 3.0, 6.0, SILVER, "cap"))
    p.append(box(x0 + 15.5, y0 + 6.5, zt, x0 + 21.5, y0 + 12.5, zt + 2.3, BLACK, "FET"))
    save("pololu_d36v50f5_socketed", p)


# ---------------------------------------------------------------- Pololu D36V6F5
def d36v6():
    # footprint: pins SHDN, VIN, GND, VOUT at x = 0..7.62, y = 0; board above the row
    pins = [(i * 2.54, 0) for i in range(4)]
    p = socket_row(*zip(*pins))
    z = MOD_Z
    p.append(box(-1.27, -1.27, z, 8.93, 11.43, z + 1.0, GREEN, "D36V6F5 pcb"))
    p += male_pins(pins, SOCKET_H - 3, z + 2.0)
    p.append(box(4.5, 6.5, z + 1, 8.0, 10.5, z + 2.8, GREY, "inductor"))
    p.append(box(0.0, 4.0, z + 1, 3.0, 7.0, z + 1.6, BLACK, "IC"))
    save("pololu_d36v6f5_socketed", p)


# ---------------------------------------------------------------- generic 4S BMS
def bms():
    # pads B-, B1, B2, B3, B+, P- in a row (x = 0..25.4, pitch 5.08); board beside them (+y model)
    p = []
    for i in range(6):
        p.append(cyl(i * 5.08, 0, 0, 0.6, 3.0, SILVER, "wire link"))
    p.append(box(-3, 3, 0, 42, 23, 1.2, BLUE, "BMS pcb (on tape)"))
    for i in range(4):
        p.append(box(2 + i * 9, 8, 1.2, 8 + i * 9, 14, 2.4, BLACK, "MOSFET"))
    p.append(box(14, 16, 1.2, 22, 21, 2.2, BLACK, "BMS IC"))
    save("bms_4s_generic", p)


# ---------------------------------------------------------------- generic USB-C PD 4S charger
def charger():
    # pads OUT+ (0,0), OUT- (5.08,0); board to +x on 4 standoffs, USB-C sticks out at the +x end
    p = [cyl(0, 0, 0, 0.6, 3.0, SILVER, "wire link"), cyl(5.08, 0, 0, 0.6, 3.0, SILVER, "wire link")]
    p.append(box(-2, -10, 2, 21, 10, 3.2, BLUE, "charger pcb (on standoffs)"))
    for x, y in ((-1, -9), (20, -9), (-1, 9), (20, 9)):
        p.append(cyl(x, y, 0, 1.0, 2.0, GOLD, "standoff"))
    p.append(box(4, -4, 3.2, 10, 2, 4.2, BLACK, "IP2368"))
    p.append(box(10.5, -7, 3.2, 15, -2, 6.0, GREY, "inductor"))
    p.append(box(15.5, -4.5, 3.2, 22.9, 4.5, 6.4, SILVER, "USB-C receptacle"))
    save("charger_pd_4s_generic", p)


# ---------------------------------------------------------------- GY-BMI160 on a 1x9 socket
def bmi160():
    # sits on PinSocket_1x09 (pins at x=0, y = 0..-20.32 in model coords)
    pins = [(0, -i * 2.54) for i in range(9)]
    p = male_pins(pins, SOCKET_H - 3, MOD_Z + 2)
    p.append(box(-1.5, 1.5, MOD_Z, 12.0, -21.8, MOD_Z + 1.0, Color(0.1, 0.2, 0.55), "GY-BMI160 pcb (generic size)"))
    p.append(box(5.0, -9.0, MOD_Z + 1, 7.5, -11.5, MOD_Z + 1.9, BLACK, "BMI160"))
    p.append(box(7.5, -3.0, MOD_Z + 1, 10.0, -5.0, MOD_Z + 2.0, BLACK, "LDO"))
    save("gy_bmi160_on_socket", p)


# ---------------------------------------------------------------- Raspberry Pi 5 on standoffs
STANDOFF = 11.0


def pi5():
    src = V1_STEP / "raspberry_pi_5" / "rpi-5b_simplified.step"
    pi = import_step(str(src))
    # rotate 180 deg (header ends up toward +y footprint = robot's back) and centre the board
    pi = Pos(0, 0, STANDOFF) * Rot(0, 0, 180) * Pos(-42.5, -28, 0) * pi
    pi.color = GREEN
    p = [pi]
    # holes (model coords) after the rotation: (+-, +-) around the centre
    for x, y in ((39, 24.5), (-19, 24.5), (39, -24.5), (-19, -24.5)):
        p.append(cyl(x, y, 0, 2.5, STANDOFF, GOLD, "M2.5 standoff"))
    # active cooler (approximate: real model unknown), over the SoC
    p.append(box(-8, -20, STANDOFF + 1.5, 32, 16, STANDOFF + 1.5 + 7.5, GREY, "active cooler (approx.)"))
    p.append(cyl(12, -2, STANDOFF + 9.0, 13, 0.6, BLACK, "fan"))
    save("rpi5_on_standoffs", p)


# ---------------------------------------------------------------- 2.4" SPI display on a 1x8 socket
def display():
    # pins along a row at y = 0 (model), x = 0..17.78; module extends to -y (down on screen)
    pins = [(i * 2.54, 0) for i in range(8)]
    p = male_pins(pins, SOCKET_H - 3, MOD_Z + 2)
    x0 = 8.89 - 36
    p.append(box(x0, 2.5, MOD_Z, x0 + 72, -41.5, MOD_Z + 1.6, BLUE, "display pcb (generic 2.4in)"))
    p.append(box(x0 + 5, -3.5, MOD_Z + 1.6, x0 + 67, -40.5, MOD_Z + 4.0, BLACK, "LCD"))
    p.append(box(x0 + 8, -6.0, MOD_Z + 4.0, x0 + 58, -38.0, MOD_Z + 4.05, Color(0.05, 0.12, 0.25), "screen"))
    for x, y in ((x0 + 3, 0), (x0 + 69, 0), (x0 + 3, -39), (x0 + 69, -39)):
        p.append(cyl(x, y, 0, 1.6, MOD_Z, GOLD, "standoff"))
    save("display_2in4_on_socket", p)


if __name__ == "__main__":
    drv8874(); d36v50(); d36v6(); bms(); charger(); bmi160(); display(); pi5()
