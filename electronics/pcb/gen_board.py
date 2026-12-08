"""Build the RoboCars V2 boards from design.py: custom footprints, placed parts, nets,
net classes, outline. Routing is done afterwards by Freerouting (route.py).

Runs inside KiCad's own Python (flatpak), via ./build.sh:
    flatpak run --command=python3 org.kicad.KiCad gen_board.py main|panel
"""
import json
import sys
from pathlib import Path

import pcbnew

import design as D

HERE = Path(__file__).resolve().parent
PRETTY = HERE / f"{D.CUSTOM}.pretty"
KX, KY = 50.0, 30.0          # robot coords -> KiCad page coords (main board)


# =========================================================================== footprints
def fp_text(name, descr, pads, outline, crt, models, extra="", silk=True):
    """Write a simple through-hole .kicad_mod. pads: (num, x, y, shape, size, drill)."""
    x0, y0, x1, y1 = outline
    c0, c1, c2, c3 = crt
    L = [f'(footprint "{name}"', '  (version 20240108)', '  (generator "robocars_v2_gen")',
         '  (layer "F.Cu")', f'  (descr "{descr}")', '  (attr through_hole)',
         f'  (property "Reference" "REF**" (at {x0} {y0 - 1.5} 0) (layer "F.SilkS") '
         '(effects (font (size 1 1) (thickness 0.15)) (justify left)))',
         f'  (property "Value" "{name}" (at {x0} {y1 + 1.5} 0) (layer "F.Fab") '
         '(effects (font (size 1 1) (thickness 0.15)) (justify left)))',
         (f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.12) (type solid)) (fill no) (layer "F.SilkS"))'
          if silk else ''),
         f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',
         f'  (fp_rect (start {c0} {c1}) (end {c2} {c3}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))']
    L.append(extra)
    for num, x, y, shape, size, drill in pads:
        if num is None:
            L.append(f'  (pad "" np_thru_hole circle (at {x} {y}) (size {drill} {drill}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
        else:
            L.append(f'  (pad "{num}" thru_hole {shape} (at {x} {y}) (size {size} {size}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
    for path, z, rot in models:
        L.append(f'  (model "{path}" (offset (xyz 0 0 {z})) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {rot})))')
    L.append(')')
    (PRETTY / f"{name}.kicad_mod").write_text("\n".join(L) + "\n")


def write_footprints():
    PRETTY.mkdir(exist_ok=True)
    m = "${KIPRJMOD}/3d"
    sock = "${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes"

    # Pololu DRV8874 carrier (md41a): 2 x 7, columns 12.7 apart
    pads = []
    for i in range(7):
        pads.append((i + 1, 0, i * 2.54, "rect" if i == 0 else "circle", 1.7, 1.0))
        pads.append((i + 8, 12.7, i * 2.54, "rect" if i == 0 else "circle", 1.7, 1.0))
    fp_text("Pololu_DRV8874_Carrier",
            "Pololu #4035 DRV8874 carrier on 2x 1x7 female headers. Left column VM GND EN PH PMODE SLP VREF, "
            "right column VIN GND OUT1 OUT2 IMODE FLT CS (from Pololu md41a drawing)",
            pads, (-1.27, -1.27, 13.97, 16.51), (-1.6, -1.6, 14.3, 16.85),
            [(f"{m}/pololu_drv8874_carrier_socketed.step", 0, 0)])

    # Pololu D36V50F5 (reg24d): 2 x 6, edge row y=0 (pads 1-6), inner row y=-2.54 (7-12)
    pads = []
    for c in range(6):
        pads.append((c + 1, c * 2.54, 0, "rect" if c == 0 else "circle", 1.7, 1.02))
        pads.append((c + 7, c * 2.54, -2.54, "circle", 1.7, 1.02))
    fp_text("Pololu_D36V50F5",
            "Pololu #4091 D36V50F5 5V 5.5A on a 2x6 female header. Columns VOUT GND GND VIN VRP EN/PG "
            "(edge row 1-6, inner 7-12; PG = 12). Inferred from Pololu reg24d drawing: CHECK WITH THE REAL BOARD",
            pads, (-6.35, -24.13, 19.05, 1.27), (-6.7, -24.5, 19.4, 1.6),
            [(f"{m}/pololu_d36v50f5_socketed.step", 0, 0)])

    # Pololu D36V6F5 (reg04b): 1 x 4, SHDN VIN GND VOUT
    pads = [(i + 1, i * 2.54, 0, "rect" if i == 0 else "circle", 1.7, 1.02) for i in range(4)]
    fp_text("Pololu_D36V6F5", "Pololu #3792 D36V6F5 5V 600mA on a 1x4 female header: SHDN VIN GND VOUT",
            pads, (-1.27, -11.43, 8.93, 1.27), (-1.6, -11.8, 9.3, 1.6),
            [(f"{m}/pololu_d36v6f5_socketed.step", 0, 0)])

    # generic 4S BMS, wire-linked: B- B1 B2 B3 B+ P- (5.08 pitch, big pads), board beside them
    pads = [(i + 1, i * 5.08, 0, "rect" if i == 0 else "circle", 3.2, 1.6) for i in range(6)]
    fp_text("BMS_4S_WireLinked", "Generic 4S balance BMS, linked by short wires: B- B1 B2 B3 B+ P-",
            pads, (-3.0, -23.0, 42.0, 2.0), (-3.5, -23.5, 42.5, 2.5),
            [(f"{m}/bms_4s_generic.step", 0, 0)])

    # generic USB-C PD 4S charger, wire-linked OUT+ OUT-, on standoffs
    pads = [(1, 0, 0, "rect", 3.2, 1.6), (2, 5.08, 0, "circle", 3.2, 1.6)]
    fp_text("Charger_PD_4S_WireLinked", "Generic USB-C PD 4S charger module (IP2368 class): OUT+ OUT-",
            pads, (-2.0, -10.0, 22.9, 10.0), (-2.5, -10.5, 23.4, 10.5),
            [(f"{m}/charger_pd_4s_generic.step", 0, 0)])

    # Raspberry Pi 5 on M2.5 standoffs, centred; header towards +y
    pads = [(None, x, y, "circle", 0, 2.75) for x, y in ((39, -24.5), (-19, -24.5), (39, 24.5), (-19, 24.5))]
    crt = ""
    for x, y in ((39, -24.5), (-19, -24.5), (39, 24.5), (-19, 24.5)):
        crt += (f'  (fp_circle (center {x} {y}) (end {x + 3.2} {y}) (stroke (width 0.05) (type solid)) '
                f'(fill no) (layer "F.CrtYd"))\n')
    fp_text("RPi5_Standoffs", "Raspberry Pi 5 on 11 mm M2.5 standoffs (board outline on Fab; low parts may sit under it)",
            pads, (-45.5, -28.0, 42.5, 28.0), (-3.2 + 39, -3.2 - 24.5, 3.2 + 39, 3.2 - 24.5),
            [(f"{m}/rpi5_on_standoffs.step", 0, 0)], extra=crt, silk=False)

    # GY-BMI160 on a 1x9 socket
    pads = [(i + 1, 0, i * 2.54, "rect" if i == 0 else "circle", 1.7, 1.0) for i in range(9)]
    fp_text("GY-BMI160_Socketed", "GY-BMI160 breakout on a 1x9 female header: VIN 3V3 GND SCL SDA CS SAO INT1 INT2 "
            "(board size generic: measure)",
            pads, (-1.5, -1.5, 12.0, 21.8), (-1.9, -1.9, 12.4, 22.2),
            [(f"{sock}/PinSocket_1x09_P2.54mm_Vertical.step", 0, 0),
             (f"{m}/gy_bmi160_on_socket.step", 0, 0)])

    # 2.4" SPI display on a 1x8 socket (pins along x), module below the pin row
    pads = [(i + 1, i * 2.54, 0, "rect" if i == 0 else "circle", 1.7, 1.0) for i in range(8)]
    fp_text("Display_2in4_Socketed", "Generic 2.4in ST7789 SPI display, 1x8 header: GND VCC SCL SDA RES DC CS BLK",
            pads, (-27.11, -2.5, 44.89, 41.5), (-27.5, -2.9, 45.3, 41.9),
            [(f"{sock}/PinSocket_1x08_P2.54mm_Vertical.step", 0, 90),
             (f"{m}/display_2in4_on_socket.step", 0, 0)])


# =========================================================================== board
def load_fp(spec):
    lib, name = spec.split(":")
    path = str(PRETTY) if lib == D.CUSTOM else f"{D.FP}/{lib}.pretty"
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {spec}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def mm(v):
    return pcbnew.FromMM(v)


def set_models(fp, models):
    """models: "path" or "path@x,y,z" (offset in mm) or "path@x,y,z@rz" (rotation)."""
    lst = fp.Models()
    lst.clear()
    for spec in models:
        bits = spec.split("@")
        off = [float(v) for v in bits[1].split(",")] if len(bits) > 1 else [0, 0, 0]
        rz = float(bits[2]) if len(bits) > 2 else 0.0
        m = pcbnew.FP_3DMODEL()
        m.m_Filename = bits[0]
        m.m_Offset = pcbnew.VECTOR3D(*off)
        m.m_Scale = pcbnew.VECTOR3D(1, 1, 1)
        m.m_Rotation = pcbnew.VECTOR3D(0, 0, rz)
        m.m_Show = True
        lst.push_back(m)


def courtyard_box(fp):
    fp.BuildCourtyardCaches()
    poly = fp.GetCourtyard(pcbnew.F_CrtYd)
    if poly.OutlineCount() > 0:
        return poly.BBox()
    return fp.GetBoundingBox(False)


def outline(board, x0, y0, x1, y1, r):
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1]))); s.SetEnd(pcbnew.VECTOR2I(mm(b[0]), mm(b[1])))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); board.Add(s)

    def arc(c, start, mid, end):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(pcbnew.VECTOR2I(mm(start[0]), mm(start[1])), pcbnew.VECTOR2I(mm(mid[0]), mm(mid[1])),
                         pcbnew.VECTOR2I(mm(end[0]), mm(end[1])))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); board.Add(s)

    k = r * (1 - 0.70710678)
    seg((x0 + r, y0), (x1 - r, y0)); seg((x1, y0 + r), (x1, y1 - r))
    seg((x1 - r, y1), (x0 + r, y1)); seg((x0, y1 - r), (x0, y0 + r))
    arc(None, (x1 - r, y0), (x1 - k, y0 + k), (x1, y0 + r))
    arc(None, (x1, y1 - r), (x1 - k, y1 - k), (x1 - r, y1))
    arc(None, (x0 + r, y1), (x0 + k, y1 - k), (x0, y1 - r))
    arc(None, (x0, y0 + r), (x0 + k, y0 + k), (x0 + r, y0))


def write_project(stem, clearance=0.3):
    classes = [dict(name="Default", clearance=clearance, track_width=0.3, via_diameter=0.8, via_drill=0.4,
                    microvia_diameter=0.3, microvia_drill=0.1, diff_pair_gap=0.25, diff_pair_via_gap=0.25,
                    diff_pair_width=0.2, bus_width=12, wire_width=6, line_style=0, priority=2147483647,
                    pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)")]
    patterns = []
    for i, w in enumerate(sorted(set(D.POWER_NETS.values()), reverse=True)):
        name = f"Power_{w:g}mm"
        c = dict(classes[0]); c.update(name=name, track_width=w, clearance=0.4 if w >= 1 else 0.3,
                                       via_diameter=1.6 if w >= 1 else 1.0, via_drill=0.8 if w >= 1 else 0.5,
                                       priority=i)
        classes.append(c)
        patterns += [dict(netclass=name, pattern=n) for n, ww in D.POWER_NETS.items() if ww == w]
    pro = {
        "board": {"design_settings": {"defaults": {}, "rules": {
            "min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3,
            "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.25, "min_hole_clearance": 0.25}}},
        "meta": {"filename": f"{stem}.kicad_pro", "version": 3},
        "net_settings": {"classes": classes, "meta": {"version": 4}, "net_colors": None,
                         "netclass_assignments": None, "netclass_patterns": patterns},
        "pcbnew": {"page_layout_descr_file": ""},
    }
    (HERE / f"{stem}.kicad_pro").write_text(json.dumps(pro, indent=2))
    (HERE / "fp-lib-table").write_text(
        f'(fp_lib_table\n  (version 7)\n  (lib (name "{D.CUSTOM}")(type "KiCad")(uri "${{KIPRJMOD}}/{D.CUSTOM}.pretty")(options "")(descr "RoboCars V2 parts"))\n)\n')


def build(which):
    if which == "main":
        parts, stem = D.MAIN, "robocars-v2-main"
        ox, oy = KX, KY
        x0, y0, x1, y1 = D.MAIN_OUTLINE
    else:
        parts, stem = D.PANEL, "robocars-v2-panel"
        ox, oy = 50.0, 50.0
        x0, y0, x1, y1 = 0.0, 0.0, *D.PANEL_SIZE
    write_project(stem, 0.3 if which == "main" else 0.25)
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    nets = {}

    def net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]

    for p in parts:
        fp = load_fp(p["fp"])
        fp.SetReference(p["ref"])
        fp.SetValue(p["value"])
        if p["models"]:
            set_models(fp, p["models"])
        board.Add(fp)
        fp.SetOrientationDegrees(p["rot"])
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        bb = courtyard_box(fp)
        c = bb.Centre()
        want = pcbnew.VECTOR2I(mm(p["x"] + ox), mm(p["y"] + oy))
        fp.SetPosition(pcbnew.VECTOR2I(want.x - c.x, want.y - c.y))
        if "-v" in sys.argv:
            print(f"  {p['ref']:5} {pcbnew.ToMM(bb.GetWidth()):6.1f} x {pcbnew.ToMM(bb.GetHeight()):6.1f}  "
                  f"x {p['x'] - pcbnew.ToMM(bb.GetWidth()) / 2:6.1f}..{p['x'] + pcbnew.ToMM(bb.GetWidth()) / 2:6.1f}  "
                  f"y {p['y'] - pcbnew.ToMM(bb.GetHeight()) / 2:6.1f}..{p['y'] + pcbnew.ToMM(bb.GetHeight()) / 2:6.1f}  {p['value'][:30]}")
        used = set()
        for pad in fp.Pads():
            num = pad.GetNumber()
            name = p["pads"].get(num, "")
            if name:
                pad.SetNet(net(name))
                used.add(num)
        missing = set(p["pads"]) - used - {k for k, v in p["pads"].items() if not v}
        if missing:
            raise SystemExit(f"{p['ref']}: pads {sorted(missing)} not in footprint {p['fp']}")
        fp.Reference().SetVisible(True)
        fp.Value().SetVisible(False)

    outline(board, x0 + ox, y0 + oy, x1 + ox, y1 + oy, D.MAIN_CORNER_R if which == "main" else 3.0)
    out = HERE / f"{stem}.kicad_pcb"
    board.Save(str(out))
    print("wrote", out.name, len(parts), "parts,", len(nets), "nets")


if __name__ == "__main__":
    write_footprints()
    build(next((a for a in sys.argv[1:] if not a.startswith("-")), "main"))
