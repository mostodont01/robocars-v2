"""RoboCars V2 layout sketch v2 (2026-12-07): two top-view layers, a side view, a rear cut
through the motors, and a weight / balance estimate.

Units: mm, drawn at 2 px/mm. Coordinates: x across (0 = left edge, 90 = middle, 180 = right
edge), y along (0 = front, 280 = back), z up from the floor.
Motor geometry is from V1's notes (robocars/modelling/V1/components.md); masses are estimates.
Not CAD: positions are to be checked in HexCAD.

Run: python3 gen_layout.py  ->  layout.svg next to this file.
"""
from pathlib import Path

S = 2                     # px per mm
W, L = 180, 280           # rule footprint
MID = W / 2

# --- rear drive (V1 numbers, robot widened to the full 180 mm) ---
WHEEL_D, WHEEL_W = 65.8, 14
AXLE_Y = L - 33.5                          # rear axle, 33.5 from the back (as V1)
WHEEL_OUT = MID                            # wheel outer face, from the middle
SHAFT_FACE = WHEEL_OUT - 24.2              # gearbox shaft-side face (V1: 75.9 -> 51.7)
GEARBOX_T = 10.5
MOTOR_D, MOTOR_STICK = 33, 32.6            # motor + encoder, sticks out behind the gearbox
MOTOR_OFF = 32                             # motor axis in front of the output shaft
MOTOR_IN = SHAFT_FACE - GEARBOX_T - MOTOR_STICK   # inner end of the motor, from the middle
MOTOR_Y = AXLE_Y - MOTOR_OFF
AXLE_Z = WHEEL_D / 2

# --- front ---
OMNI_D, OMNI_W, FRONT_Y = 48, 20, 42

# --- middle / electronics ---
LIDAR = 55.6
LIDAR_Y = 140                              # robot's middle (sim + NN assume it)
LIDAR_Z0 = 36                              # LiDAR base height
CELL_D, CELL_L = 18.4, 65
CELLS_Y0 = 66                              # 4 cells lying across, front to back
PI_W, PI_D = 85, 56
PI_Y0 = MOTOR_Y - MOTOR_D / 2 - 2 - PI_D   # just in front of the motors
PI_Z0, PI_Z1 = 12, 33                      # board + active cooler
PCB_Z = AXLE_Z + MOTOR_D / 2 + 3           # above the motors
PANEL_Z1 = PCB_Z + 13
SCAN_Z = 80                                # rule: scan plane below 80

out = []


def P(ox, oy, x, y):
    return ox + S * x, oy + S * y


def rect(ox, oy, x, y, w, h, cls, rx=0, extra=""):
    X, Y = P(ox, oy, x, y)
    out.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{S*w:.1f}" height="{S*h:.1f}" rx="{S*rx:.1f}" class="{cls}" {extra}/>')


def circ(ox, oy, x, y, r, cls):
    X, Y = P(ox, oy, x, y)
    out.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{S*r:.1f}" class="{cls}"/>')


def ln(x1, y1, x2, y2, cls):
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}"/>')


def tx(x, y, s, cls="s", anchor="middle"):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">{s}</text>')


def dim(x1, y1, x2, y2, label, off=0, vertical=False):
    """Dimension line with arrows between two pixel points; label beside it."""
    ln(x1, y1, x2, y2, "dim")
    if vertical:
        tx(x1 + 6 + off, (y1 + y2) / 2 + 4, label, "d", "start")
    else:
        tx((x1 + x2) / 2, y1 - 5 + off, label, "d")


# ======================= top view helpers =======================
def chassis(ox, oy, faint):
    f = " faint" if faint else ""
    rect(ox, oy, 0, 0, W, L, "rule")
    # body: narrower at the wheels
    rect(ox, oy, OMNI_W + 3, 4, W - 2 * (OMNI_W + 3), L - 6, "body" + f, 10)
    rect(ox, oy, OMNI_W + 3, 0, W - 2 * (OMNI_W + 3), 9, "bumper" + f, 4)
    for x in (0, W - OMNI_W):
        rect(ox, oy, x, FRONT_Y - OMNI_D / 2, OMNI_W, OMNI_D, "omni" + f, 4)
        for i in range(7):
            y = FRONT_Y - OMNI_D / 2 + 4 + i * 6.5
            rect(ox, oy, x + 3, y, OMNI_W - 6, 4, "roller" + f, 2)
    for side in (-1, 1):
        x0 = MID + side * WHEEL_OUT - (WHEEL_W if side > 0 else 0)
        rect(ox, oy, x0, AXLE_Y - WHEEL_D / 2, WHEEL_W, WHEEL_D, "wheel" + f, 4)
        for i in range(9):  # tread
            y = AXLE_Y - WHEEL_D / 2 + 4 + i * 7
            rect(ox, oy, x0 + 2, y, WHEEL_W - 4, 2.5, "tread" + f)


def motors(ox, oy, cls="motor"):
    for side in (-1, 1):
        g0 = MID + side * SHAFT_FACE
        g1 = MID + side * (SHAFT_FACE - GEARBOX_T)
        rect(ox, oy, min(g0, g1), AXLE_Y - 45.2, GEARBOX_T, 58.4, "gearbox", 2)
        m0 = g1
        m1 = MID + side * MOTOR_IN
        rect(ox, oy, min(m0, m1), MOTOR_Y - MOTOR_D / 2, abs(m1 - m0), MOTOR_D, cls, 4)
        enc = m1 - side * 9  # encoder end
        rect(ox, oy, min(enc, m1), MOTOR_Y - MOTOR_D / 2 + 2, 9, MOTOR_D - 4, "encoder", 2)
        # shaft
        rect(ox, oy, min(g0, MID + side * (WHEEL_OUT - 1)), AXLE_Y - 3, abs(WHEEL_OUT - 1 - SHAFT_FACE), 6, "shaft")


# ======================= TOP VIEW A: bottom layer =======================
oxA, oyA = 80, 130
tx(oxA + S * MID, 70, "TOP VIEW · bottom layer", "h")
tx(oxA + S * MID, 92, "front ↑", "s")
chassis(oxA, oyA, False)
# front beam axle with pivot + springs
rect(oxA, oyA, 8, FRONT_Y - 3, W - 16, 6, "axle", 2)
circ(oxA, oyA, MID, FRONT_Y, 4.5, "pivot")
for x in (MID - 32, MID + 32):
    rect(oxA, oyA, x - 5, FRONT_Y + 5, 10, 14, "spring", 2)
    for k in range(4):
        X1, Y1 = P(oxA, oyA, x - 5, FRONT_Y + 6 + k * 3.3)
        X2, Y2 = P(oxA, oyA, x + 5, FRONT_Y + 7.6 + k * 3.3)
        ln(X1, Y1, X2, Y2, "coil")
tx(oxA + S * MID, oyA + S * (FRONT_Y - 8), "pivot", "s")
tx(oxA + S * (MID + 40), oyA + S * (FRONT_Y + 15), "springs", "s", "start")
# cells
for i in range(4):
    rect(oxA, oyA, MID - CELL_L / 2, CELLS_Y0 + i * CELL_D, CELL_L, CELL_D, "cell", 4)
    X, Y = P(oxA, oyA, MID, CELLS_Y0 + i * CELL_D + CELL_D / 2)
    tx(X, Y + 5, f"18650 #{i+1}", "w")
rect(oxA, oyA, MID + CELL_L / 2 + 2, CELLS_Y0 + 10, 10, 50, "bms", 2)
X, Y = P(oxA, oyA, MID + CELL_L / 2 + 16, CELLS_Y0 + 35)
tx(X, Y, "BMS", "s", "start")
# Pi across, in front of the motors
rect(oxA, oyA, MID - PI_W / 2, PI_Y0, PI_W, PI_D, "pi", 3)
rect(oxA, oyA, MID - PI_W / 2 + 4, PI_Y0 + PI_D - 7, 51, 5, "header")  # 40-pin header, back edge
X, Y = P(oxA, oyA, MID, PI_Y0 + PI_D / 2 + 5)
tx(X, Y, "Pi 5 (across)", "w")
for i, y in enumerate((PI_Y0 + 14, PI_Y0 + 32)):  # USB ports on the right edge
    rect(oxA, oyA, MID + PI_W / 2 - 2, y, 6, 14, "usb", 1)
motors(oxA, oyA)
tx(oxA + S * (MID - 45), oyA + S * (MOTOR_Y + 4), "motor", "s")
tx(oxA + S * (MID + 45), oyA + S * (MOTOR_Y + 4), "motor", "s")
# LiDAR footprint (it sits above)
rect(oxA, oyA, MID - LIDAR / 2, LIDAR_Y - LIDAR / 2, LIDAR, LIDAR, "ghost", 6)
X, Y = P(oxA, oyA, -3, LIDAR_Y - 14)
tx(X, Y, "LiDAR ↑", "g", "end")
# dimensions
X1, Y1 = P(oxA, oyA, 0, -6); X2, _ = P(oxA, oyA, W, -6)
dim(X1, Y1, X2, Y1, "180 max")
X1, Y1 = P(oxA, oyA, MID - MOTOR_IN, MOTOR_Y + MOTOR_D / 2 + 6)
X2, _ = P(oxA, oyA, MID + MOTOR_IN, 0)
dim(X1, Y1, X2, Y1, f"{2*MOTOR_IN:.0f} gap", off=18)
X1, Y1 = P(oxA, oyA, W + 8, 0); _, Y2 = P(oxA, oyA, 0, L)
dim(X1, Y1, X1, Y2, "280 max", vertical=True)
X1, Y1 = P(oxA, oyA, -8, LIDAR_Y); X2, _ = P(oxA, oyA, -2, 0)
ln(X1 - 10, Y1, X2 + 2, Y1, "mid")
tx(X1 - 12, Y1 + 4, "middle", "d", "end")

# ======================= TOP VIEW B: top layer =======================
oxB = 560
tx(oxB + S * MID, 70, "TOP VIEW · top layer", "h")
tx(oxB + S * MID, 92, "front ↑", "s")
chassis(oxB, oyA, True)
motors(oxB, oyA, "motor faint")
# LiDAR on a bridge plate; posts at the body sides (clear of the cells and the Pi)
rect(oxB, oyA, 26, LIDAR_Y - 20, W - 52, 40, "bridge", 3)
for bx in (29, W - 29):
    for by in (LIDAR_Y - 16, LIDAR_Y + 16):
        circ(oxB, oyA, bx, by, 3, "postc")
rect(oxB, oyA, MID - LIDAR / 2, LIDAR_Y - LIDAR / 2, LIDAR, LIDAR, "lidar", 6)
circ(oxB, oyA, MID, LIDAR_Y, 22, "lidarc")
circ(oxB, oyA, MID, LIDAR_Y, 4, "lidarhub")
for dx in (-21.5, 21.5):
    for dy in (-21.5, 21.5):
        circ(oxB, oyA, MID + dx, LIDAR_Y + dy, 1.6, "screw")
X, Y = P(oxB, oyA, MID, LIDAR_Y + 33)
tx(oxB + S * 31, oyA + S * (LIDAR_Y + 3), "bridge", "s", "start")
# PCB over the Pi + motors
pcb_y0 = LIDAR_Y + LIDAR / 2 + 3   # behind the LiDAR
rect(oxB, oyA, 26, pcb_y0, W - 52, L - 4 - pcb_y0, "pcb", 4)
# panel (the PCB with Pico 2, 2x DRV8874, buck, PD charger is underneath)
rect(oxB, oyA, 30, pcb_y0 + 5, 72, 50, "display", 3)
rect(oxB, oyA, 34, pcb_y0 + 9, 64, 42, "screen", 1)
X, Y = P(oxB, oyA, 66, pcb_y0 + 30)
tx(X, Y, "2.4\" display", "w")
tx(X, Y + 16, "battery · state · map", "wm")
dpx, dpy = 125, pcb_y0 + 30
for (x, y) in ((dpx, dpy - 15), (dpx, dpy + 15), (dpx - 15, dpy), (dpx + 15, dpy)):
    circ(oxB, oyA, x, y, 7.5, "btn")
circ(oxB, oyA, dpx, dpy, 7.5, "start")
X, Y = P(oxB, oyA, dpx, dpy)
tx(X, Y + 4, "GO", "m")
rect(oxB, oyA, 118, L - 44, 14, 24, "estop", 3)
X, Y = P(oxB, oyA, 125, L - 46)
tx(X, Y, "e-stop", "s")
rect(oxB, oyA, 145, L - 8, 10, 4, "usbc", 1)
X, Y = P(oxB, oyA, 34, pcb_y0 + 70)
tx(X, Y, "PCB underneath:", "s", "start")
tx(X, Y + 16, "Pico 2 · 2× DRV8874", "s", "start")
tx(X, Y + 32, "buck · PD charger", "s", "start")
tx(oxB + S * MID, oyA + S * L + 22, "panel: display · arrows + GO · e-stop", "s")
tx(oxB + S * MID, oyA + S * L + 40, "USB-C charge port at the back edge", "s")

# ======================= REAR CUT through the motors =======================
oxR, gyR = 1010, 360
tx(oxR + S * MID, 70, "REAR CUT · through the motors", "h")
tx(oxR + S * MID, 92, "looking forward", "s")
ln(oxR - 20, gyR, oxR + S * W + 20, gyR, "floor")
ln(oxR - 20, gyR - S * SCAN_Z, oxR + S * W + 20, gyR - S * SCAN_Z, "scan")
def rr(x0, x1, z0, z1, cls, rx=0):
    out.append(f'<rect x="{oxR+S*x0:.1f}" y="{gyR-S*z1:.1f}" width="{S*(x1-x0):.1f}" height="{S*(z1-z0):.1f}" rx="{S*rx}" class="{cls}"/>')
for side in (-1, 1):
    a, b = sorted((MID + side * WHEEL_OUT, MID + side * (WHEEL_OUT - WHEEL_W)))
    rr(a, b, 0, WHEEL_D, "wheel", 4)
    a, b = sorted((MID + side * SHAFT_FACE, MID + side * (SHAFT_FACE - GEARBOX_T)))
    rr(a, b, AXLE_Z - 19, AXLE_Z + 19, "gearbox", 2)
    a, b = sorted((MID + side * (SHAFT_FACE - GEARBOX_T), MID + side * MOTOR_IN))
    rr(a, b, AXLE_Z - MOTOR_D / 2, AXLE_Z + MOTOR_D / 2, "motor", 4)
rr(20, W - 20, 8, 12, "body", 2)
rr(26, W - 26, PCB_Z, PCB_Z + 1.6, "pcbs")
rr(40, W - 40, PCB_Z + 2, PANEL_Z1, "panel", 3)
X1, _ = P(oxR, 0, MID - MOTOR_IN, 0); X2, _ = P(oxR, 0, MID + MOTOR_IN, 0)
dim(X1, gyR - S * 5, X2, gyR - S * 5, f"{2*MOTOR_IN:.0f}")
tx(oxR + S * MID, gyR - S * 36, "Pi (56)", "d")
tx(oxR + S * MID, gyR - S * 36 + 14, "won't fit", "d")
tx(oxR + S * MID, gyR - S * PANEL_Z1 - 6, f"PCB + panel, top ≈ {PANEL_Z1:.0f}", "s")
tx(oxR + S * W + 22, gyR - S * SCAN_Z + 4, "80", "d", "start")

# ======================= weight / balance =======================
parts = [  # name, grams, y of its centre
    ("front axle + omni wheels + springs", 90, FRONT_Y),
    ("bumper", 20, 5),
    ("4×18650 + holder + BMS", 225, CELLS_Y0 + 2 * CELL_D),
    ("LiDAR C1", 110, LIDAR_Y),
    ("Pi 5 + cooler", 75, PI_Y0 + PI_D / 2),
    ("2 motors (gearbox + can)", 334, (AXLE_Y + MOTOR_Y) / 2),
    ("2 rear wheels", 60, AXLE_Y),
    ("PCB + Pico + drivers + buck + charger", 70, (pcb_y0 + L) / 2),
    ("panel + display + buttons", 75, (pcb_y0 + L) / 2 + 5),
    ("printed chassis + shell (guess)", 320, 150),
    ("wires, screws", 40, 170),
]
total = sum(g for _, g, _ in parts)
cg = sum(g * y for _, g, y in parts) / total
rear_share = (cg - FRONT_Y) / (AXLE_Y - FRONT_Y)
ty = 470
tx(oxR - 20, ty, "WEIGHT + BALANCE (estimate)", "h", "start")
for i, (n, g, y) in enumerate(parts):
    tx(oxR - 20, ty + 30 + i * 19, n, "s", "start")
    tx(oxR + 360, ty + 30 + i * 19, f"{g} g", "s", "end")
yy = ty + 30 + len(parts) * 19 + 6
ln(oxR - 20, yy - 12, oxR + 360, yy - 12, "rulel")
tx(oxR - 20, yy + 4, "total", "b", "start")
tx(oxR + 360, yy + 4, f"≈ {total/1000:.2f} kg", "b", "end")
tx(oxR - 20, yy + 30, f"centre of mass ≈ {cg:.0f} mm from the front", "b", "start")
tx(oxR - 20, yy + 52, f"on the driven wheels ≈ {rear_share*100:.0f} %, front ≈ {(1-rear_share)*100:.0f} %", "b", "start")
tx(oxR - 20, yy + 74, "→ most weight on the driven wheels = grip;", "s", "start")
tx(oxR - 20, yy + 92, "   light front = small springs", "s", "start")
# main PCB = robot floor (battery holders on it), bottom layer view
FLOOR_Y0 = CELLS_Y0 - 16
rect(oxA, oyA, OMNI_W + 3, FLOOR_Y0, W - 2 * (OMNI_W + 3), L - 4 - FLOOR_Y0, "floorpcb", 6)
X, Y = P(oxA, oyA, MID, L + 10)
tx(X, Y + 10, f"green dashes: main PCB = floor ≈ {W - 2*(OMNI_W + 3):.0f} × {L - 4 - FLOOR_Y0:.0f}", "fp")

# CG marker on both top views
for ox in (oxA, oxB):
    X, Y = P(ox, oyA, MID, cg)
    circ(ox, oyA, MID, cg, 5, "cg")
    ln(X - 10, Y, X + 10, Y, "cgx"); ln(X, Y - 10, X, Y + 10, "cgx")
X, Y = P(oxA, oyA, MID + 8, cg)
tx(X, Y - 6, "CG", "cgt", "start")

# ======================= SIDE VIEW =======================
sx, gy = 120, 1060
tx(sx + S * L / 2, 790, "SIDE VIEW (front ←)", "h")
ln(sx - 30, gy, sx + S * L + 30, gy, "floor")
ln(sx - 30, gy - S * SCAN_Z, sx + S * L + 30, gy - S * SCAN_Z, "scan")
tx(sx + S * L + 34, gy - S * SCAN_Z + 4, "80 = scan plane limit", "s", "start")


def sd(y0, y1, z0, z1, cls, rx=0):
    out.append(f'<rect x="{sx+S*y0:.1f}" y="{gy-S*z1:.1f}" width="{S*(y1-y0):.1f}" height="{S*(z1-z0):.1f}" rx="{S*rx}" class="{cls}"/>')


def sc(y, z, r, cls):
    out.append(f'<circle cx="{sx+S*y:.1f}" cy="{gy-S*z:.1f}" r="{S*r:.1f}" class="{cls}"/>')


sd(4, L - 2, 8, 12, "body", 2)                     # floor plate
sd(0, 9, 10, 42, "bumper", 4)
sd(CELLS_Y0, CELLS_Y0 + 4 * CELL_D, 12, 12 + CELL_D, "cell", 3)
for i in range(4):
    sc(CELLS_Y0 + CELL_D * (i + .5), 12 + CELL_D / 2, CELL_D / 2 - 1, "cellend")
sd(PI_Y0, PI_Y0 + PI_D, PI_Z0, PI_Z0 + 1.6, "pi")
sd(PI_Y0 + 8, PI_Y0 + 48, PI_Z0 + 1.6, PI_Z1, "cooler", 2)
for dy in (-16, 16):                               # bridge posts (at the body sides)
    sd(LIDAR_Y + dy - 3, LIDAR_Y + dy + 3, 12, LIDAR_Z0 - 2, "post")
sd(LIDAR_Y - 20, LIDAR_Y + 20, LIDAR_Z0 - 2, LIDAR_Z0, "post")
sd(LIDAR_Y - LIDAR / 2, LIDAR_Y + LIDAR / 2, LIDAR_Z0, LIDAR_Z0 + 41.3, "lidar", 4)
scan_est = LIDAR_Z0 + 30
ln(sx + S * (LIDAR_Y - LIDAR / 2 - 8), gy - S * scan_est, sx + S * (LIDAR_Y + LIDAR / 2 + 8), gy - S * scan_est, "beam")
tx(sx + S * LIDAR_Y, gy - S * (LIDAR_Z0 + 41.3) - 6, "C1 LiDAR", "s")
sd(MOTOR_Y - MOTOR_D / 2, MOTOR_Y + MOTOR_D / 2, AXLE_Z - MOTOR_D / 2, AXLE_Z + MOTOR_D / 2, "motor", 4)
sd(AXLE_Y - 45.2, AXLE_Y + 13.2, AXLE_Z - 19, AXLE_Z + 19, "gearbox seethru", 3)
sd(pcb_y0, L - 4, PCB_Z, PCB_Z + 1.6, "pcbs")
sd(pcb_y0 + 4, L - 6, PCB_Z + 2, PANEL_Z1, "panel", 3)
sd(pcb_y0 + 8, pcb_y0 + 58, PANEL_Z1 - 1, PANEL_Z1 + 1, "screen")
sc(AXLE_Y, AXLE_Z, WHEEL_D / 2, "wheel seethru")
sc(AXLE_Y, AXLE_Z, 3, "pivot")
sc(FRONT_Y, OMNI_D / 2, OMNI_D / 2, "omni seethru")
sc(FRONT_Y, OMNI_D / 2, 3, "pivot")
sd(FRONT_Y + 6, FRONT_Y + 12, OMNI_D / 2, OMNI_D / 2 + 14, "spring")
# CG
X, Y = sx + S * cg, gy - S * 26
out.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="10" class="cg"/>')
ln(X - 14, Y, X + 14, Y, "cgx"); ln(X, Y - 14, X, Y + 14, "cgx")
tx(sx + S * FRONT_Y, gy + 22, "omni, sprung", "s")
tx(sx + S * AXLE_Y, gy + 22, "driven, solid", "s")
tx(sx + S * (CELLS_Y0 + 36), gy - S * 12 + 22, "4×18650", "w")
tx(sx + S * (PI_Y0 + PI_D / 2), gy + 40, "Pi + cooler (under LiDAR/panel)", "s")
tx(sx + S * ((pcb_y0 + L) / 2), gy - S * PANEL_Z1 - 6, "panel on the PCB", "s")
dim(sx + S * L + 12, gy - S * PANEL_Z1, sx + S * L + 12, gy, f"{PANEL_Z1:.0f}", vertical=True)

# ======================= notes =======================
nx, ny = 990, 850
notes = [
    ("CHANGED vs sketch v1", "b"),
    ("• Pi moved IN FRONT of the motors, lying across:", "s"),
    (f"  the L-shaped motors leave only ~{2*MOTOR_IN:.0f} mm between them", "s"),
    ("• cells forward a bit, still under the LiDAR", "s"),
    ("• LiDAR on a bridge: posts at the body sides", "s"),
    ("• panel + PCB start behind the LiDAR", "s"),
    ("", "s"),
    ("TO CHECK IN HEXCAD", "b"),
    ("• PCB ↔ Pi: PCB ~20 mm above the Pi's header", "s"),
    ("  → tall stacking header or short ribbon", "s"),
    ("• Pi cooler air: vents in the panel / side", "s"),
    ("• C1's real scan height (here a guess, red line)", "s"),
    ("• LiDAR cable to the Pi's USB (right side, short)", "s"),
    ("• omni wheel size; front wheels inside 180 mm", "s"),
]
for i, (n, c) in enumerate(notes):
    tx(nx, ny + i * 19, n, c, "start")

style = """
.rule{fill:none;stroke:#c33;stroke-width:1.5;stroke-dasharray:6 4}
.rulel{stroke:#999;stroke-width:1}
.body{fill:#eef1f5;stroke:#55606e;stroke-width:1.5}
.bumper{fill:#f3c969;stroke:#a07a1c;stroke-width:1.2}
.omni{fill:#9ab;stroke:#345;stroke-width:1.5}
.roller{fill:#cdd;stroke:#345;stroke-width:.8}
.wheel{fill:#333;stroke:#111;stroke-width:1.5}
.tread{fill:#555}
.faint{opacity:.28}
.seethru{fill-opacity:.25}
.axle{fill:#888;stroke:#444}
.shaft{fill:#bbb;stroke:#666}
.pivot{fill:#c33;stroke:#600}
.spring{fill:#fff;stroke:#2a7;stroke-width:1.5}
.coil{stroke:#2a7;stroke-width:1.5}
.cell{fill:#7a4fa3;stroke:#4d2f69;stroke-width:1.2}
.cellend{fill:#9b74c2;stroke:#4d2f69}
.bms{fill:#3a3a6a;stroke:#222}
.gearbox{fill:#d9a441;stroke:#7a5a14;stroke-width:1.2}
.motor{fill:#b0b6bd;stroke:#555;stroke-width:1.5}
.encoder{fill:#4a4f55}
.pi{fill:#3c9a5f;stroke:#1f5e38;stroke-width:1.5}
.header{fill:#222}
.usb{fill:#ccc;stroke:#666}
.cooler{fill:#5d6670;stroke:#333}
.post{fill:#999}
.floorpcb{fill:none;stroke:#1d6a3a;stroke-width:2.5;stroke-dasharray:10 5}
.fp{font-size:12px;font-weight:bold;fill:#1d6a3a}
.bridge{fill:#ccd3db;stroke:#667;stroke-width:1.2}
.postc{fill:#999;stroke:#555}
.usbc{fill:#222}
.pcb{fill:#2f6db5;fill-opacity:.3;stroke:#1d4a80;stroke-width:1.5}
.pcbs{fill:#2f6db5;stroke:#1d4a80}
.module{fill:#1d4a80;stroke:#0d2a50}
.panel{fill:#444;stroke:#222}
.display{fill:#222;stroke:#000}
.screen{fill:#123a5a}
.btn{fill:#ddd;stroke:#555;stroke-width:1.5}
.start{fill:#4c4;stroke:#262;stroke-width:1.5}
.estop{fill:#d33;stroke:#711;stroke-width:1.5}
.lidar{fill:#2b2b2b;stroke:#000;stroke-width:1.5}
.lidarc{fill:none;stroke:#888;stroke-width:1.5}
.lidarhub{fill:#666}
.screw{fill:#aaa}
.ghost{fill:none;stroke:#222;stroke-width:1.5;stroke-dasharray:5 4}
.beam{stroke:#f55;stroke-width:2}
.floor{stroke:#555;stroke-width:2}
.scan{stroke:#c33;stroke-width:1.5;stroke-dasharray:8 5}
.dim{stroke:#c33;stroke-width:1;marker-start:url(#a);marker-end:url(#a)}
.mid{stroke:#c33;stroke-width:1;stroke-dasharray:3 3}
.cg{fill:#fff;stroke:#000;stroke-width:1.5}
.cgx{stroke:#000;stroke-width:1.5}
text{font-family:sans-serif;fill:#222}
.h{font-size:19px;font-weight:bold}
.s{font-size:13px}
.b{font-size:14px;font-weight:bold}
.d{font-size:12px;fill:#c33}
.g{font-size:12px;fill:#555}
.w{font-size:12px;font-weight:bold;fill:#fff}
.wm{font-size:10px;fill:#bcd}
.m{font-size:9px;fill:#fff}
.cgt{font-size:13px;font-weight:bold}
"""
marker = ('<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" '
          'orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="#c33"/></marker></defs>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1140" viewBox="0 0 1440 1140">'
       f'{marker}<rect width="100%" height="100%" fill="#fff"/><style>{style}</style>'
       '<text x="720" y="34" class="h" text-anchor="middle">RoboCars V2 · layout sketch v2 '
       '(rough, 2026-12-07; motor sizes from V1, masses estimated)</text>'
       + "".join(out) + "</svg>")
Path(__file__).with_name("layout.svg").write_text(svg)
print(f"wrote layout.svg  (motor gap {2*MOTOR_IN:.1f} mm, total {total} g, CG y={cg:.0f}, rear {rear_share*100:.0f} %)")
