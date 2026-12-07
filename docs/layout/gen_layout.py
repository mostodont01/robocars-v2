"""Rough V2 layout sketch (2026-12-07): two top-view layers + a side view.

All sizes in mm, drawn at 2 px/mm. Not a CAD model: positions are guesses to check in HexCAD.
Run: python3 gen_layout.py  ->  layout.svg next to this file.
"""
from pathlib import Path

S = 2  # px per mm
W, L = 180, 280  # rule footprint (width, length)
out = []


def rect(ox, oy, x, y, w, h, cls, rx=0):
    out.append(f'<rect x="{ox+S*x:.1f}" y="{oy+S*y:.1f}" width="{S*w:.1f}" height="{S*h:.1f}" rx="{S*rx}" class="{cls}"/>')


def circle(ox, oy, x, y, r, cls):
    out.append(f'<circle cx="{ox+S*x:.1f}" cy="{oy+S*y:.1f}" r="{S*r:.1f}" class="{cls}"/>')


def text(x, y, s, cls="t", anchor="middle"):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">{s}</text>')


def line(x1, y1, x2, y2, cls):
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}"/>')


def chassis(ox, oy, faint):
    f = " faint" if faint else ""
    rect(ox, oy, 0, 0, W, L, "rule")
    rect(ox, oy, 22, 6, W - 44, L - 10, "body" + f, 10)
    rect(ox, oy, 22, 0, W - 44, 10, "bumper" + f, 5)
    for x in (0, W - 20):  # front omni wheels, Ø48 × 20
        rect(ox, oy, x, 11, 20, 48, "omni" + f, 4)
        for y in range(15, 57, 6):
            line(ox + S * (x + 3), oy + S * y, ox + S * (x + 17), oy + S * y, "roller" + f)
    for x in (0, W - 26):  # rear driven wheels, Ø65 × 26
        rect(ox, oy, x, L - 65, 26, 65, "wheel" + f, 6)


# ---------- top view 1: bottom layer ----------
ox, oy = 90, 110
text(ox + S * W / 2, 60, "TOP VIEW — bottom layer", "h")
text(ox + S * W / 2, 80, "front ↑", "s")
chassis(ox, oy, False)
rect(ox, oy, 10, 32, 160, 6, "axle")  # front beam axle
circle(ox, oy, 90, 35, 4, "pivot")
for x in (55, 125):
    rect(ox, oy, x - 4, 40, 8, 12, "spring")
for i in range(4):  # 4×18650 in series, under the LiDAR
    rect(ox, oy, 54 + 18 * i, 107, 18, 65, "cell", 3)
for x in (28, 122):  # L-shaped gearmotors, motor pointing forward
    rect(ox, oy, x, 195, 30, 67, "motor", 4)
rect(ox, oy, 62, 190, 56, 85, "pi", 3)  # Pi 5, lengthwise between the motors
text(ox + S * 90, oy + S * 30, "pivot", "s")
text(ox + S * 90, oy + S * 62, "springs", "s")
text(ox + S * 90, oy + S * 100, "4×18650 (4S)", "s")
text(ox + S * 90, oy + S * 237, "Pi 5", "l")
text(ox + S * 43, oy + S * 190, "motor", "s")
text(ox + S * 137, oy + S * 190, "motor", "s")
text(ox + S * 90, oy + S * L + 26, "Pi gap ≈ 64 mm for a 56 mm Pi: tight, check", "s")

# ---------- top view 2: top layer ----------
ox2 = 560
text(ox2 + S * W / 2, 60, "TOP VIEW — top layer", "h")
text(ox2 + S * W / 2, 80, "front ↑", "s")
chassis(ox2, oy, True)
rect(ox2, oy, 62.2, 112.2, 55.6, 55.6, "lidar", 6)  # C1 at the robot's middle
circle(ox2, oy, 90, 140, 22, "lidarc")
text(ox2 + S * 90, oy + S * 141 + 5, "LiDAR", "l")
rect(ox2, oy, 30, 180, 120, 96, "pcb", 4)  # PCB on the Pi's header, under the panel
text(ox2 + S * 90, oy + S * 178 - 4, "PCB: Pico 2, 2× DRV8874, BMS, buck", "s")
rect(ox2, oy, 50, 186, 70, 44, "display", 3)
text(ox2 + S * 85, oy + S * 210, "2.4\" display", "l")
for (x, y) in ((70, 237), (70, 269), (54, 253), (86, 253)):
    circle(ox2, oy, x, y, 7, "btn")
circle(ox2, oy, 70, 253, 7, "start")
rect(ox2, oy, 118, 242, 14, 22, "estop", 3)
text(ox2 + S * 125, oy + S * 238, "e-stop", "s")
rect(ox2, oy, 138, 270, 10, 6, "usbc", 1)
text(ox2 + S * 143, oy + S * L + 18, "USB-C charge", "s")
text(ox2 + S * 70, oy + S * L + 18, "start / OK + arrows", "s")

# ---------- side view ----------
sx, gy = 150, 1010  # front at the left; gy = floor line
def side(y0, y1, z0, z1, cls, rx=0):
    out.append(f'<rect x="{sx+S*y0:.1f}" y="{gy-S*z1:.1f}" width="{S*(y1-y0):.1f}" height="{S*(z1-z0):.1f}" rx="{S*rx}" class="{cls}"/>')


text(sx + S * L / 2, 760, "SIDE VIEW (front ←)", "h")
line(sx - 40, gy, sx + S * L + 40, gy, "floor")
line(sx - 40, gy - S * 80, sx + S * L + 40, gy - S * 80, "scan")
text(sx + S * L + 44, gy - S * 80 + 5, "80 mm: LiDAR scan plane must stay below", "s", "start")
side(6, 276, 8, 12, "body", 2)  # floor plate
side(0, 10, 10, 40, "bumper", 4)
side(107, 172, 12, 32, "cell", 3)
side(112, 168, 38, 79, "lidar", 4)
line(sx + S * 112, gy - S * 68, sx + S * 168, gy - S * 68, "beam")
text(sx + S * 140, gy - S * 82 - 6, "LiDAR", "s")
side(195, 262, 16, 49, "motor", 4)
side(190, 275, 14, 32, "pi", 2)
side(180, 276, 50, 53, "pcb", 1)
side(184, 276, 53, 64, "panel", 3)
text(sx + S * 230, gy - S * 64 - 8, "panel (top ≈ 64)", "s")
text(sx + S * 140, gy - S * 22 + 5, "4×18650", "s")
circle(sx, gy, L - 32.5, -32.5, 32.5, "wheel seethru")  # rear wheel Ø65 (z drawn upward via -z)
circle(sx, gy, 35, -24, 24, "omni")
circle(sx, gy, 35, -24, 3, "pivot")
side(31, 35, 24, 36, "spring")
text(sx + S * 35, gy + 24, "omni, sprung", "s")
text(sx + S * (L - 32.5), gy + 24, "driven wheel", "s")

style = """
.rule{fill:none;stroke:#c33;stroke-width:1.5;stroke-dasharray:6 4}
.body{fill:#eef1f5;stroke:#55606e;stroke-width:1.5}
.bumper{fill:#f3c969;stroke:#a07a1c;stroke-width:1.2}
.omni{fill:#9ab;stroke:#345;stroke-width:1.5}
.roller{stroke:#345;stroke-width:1}
.wheel{fill:#333;stroke:#111;stroke-width:1.5}
.faint{opacity:.3}
.seethru{fill-opacity:.25}
.axle{fill:#888;stroke:#444}
.pivot{fill:#c33;stroke:#600}
.spring{fill:#fff;stroke:#2a7;stroke-width:1.5;stroke-dasharray:2 2}
.cell{fill:#7a4fa3;stroke:#4d2f69;stroke-width:1.2}
.motor{fill:#b0b6bd;stroke:#555;stroke-width:1.5}
.pi{fill:#3c9a5f;stroke:#1f5e38;stroke-width:1.5}
.pcb{fill:#2f6db5;fill-opacity:.35;stroke:#1d4a80;stroke-width:1.5}
.panel{fill:#444;stroke:#222}
.display{fill:#111;stroke:#000}
.btn{fill:#ddd;stroke:#555;stroke-width:1.5}
.start{fill:#4c4;stroke:#262;stroke-width:1.5}
.estop{fill:#d33;stroke:#711;stroke-width:1.5}
.usbc{fill:#222}
.lidar{fill:#2b2b2b;stroke:#000;stroke-width:1.5}
.lidarc{fill:none;stroke:#888;stroke-width:1.5}
.beam{stroke:#f55;stroke-width:2}
.floor{stroke:#555;stroke-width:2}
.scan{stroke:#c33;stroke-width:1.5;stroke-dasharray:8 5}
.t,.s,.l,.h{font-family:sans-serif;fill:#222}
.h{font-size:20px;font-weight:bold}
.s{font-size:13px}
.l{font-size:15px;font-weight:bold;fill:#fff}
"""
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="1080" viewBox="0 0 1100 1080">'
       f'<rect width="100%" height="100%" fill="#fff"/><style>{style}</style>'
       f'<text x="550" y="30" class="h" text-anchor="middle">RoboCars V2 — layout sketch (rough, 2026-12-07)</text>'
       + "".join(out) + "</svg>")
Path(__file__).with_name("layout.svg").write_text(svg)
print("wrote layout.svg")
