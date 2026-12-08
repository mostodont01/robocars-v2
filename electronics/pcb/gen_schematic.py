#!/usr/bin/env python3
"""Schematics for both RoboCars V2 boards, from design.py (same source as the PCBs).

Every part is a box, every pin has a short wire and a net label: readable as a pin
table, and KiCad's own netlist is checked against design.py afterwards, so the
schematic can't drift from the board.

    python3 gen_schematic.py            # writes robocars-v2-{main,panel}.kicad_sch + checks them
"""
import math
import re
import subprocess
import sys
import tempfile
import uuid as uuidlib
from collections import defaultdict
from pathlib import Path

import design as D

HERE = Path(__file__).resolve().parent
KICAD_CLI = ["flatpak", "run", "--command=kicad-cli", "org.kicad.KiCad"]
NS = uuidlib.UUID("0c5e1a70-6b1d-4c55-9a51-2f0a3c1e2026")
G = 2.54
STUB = 5.08
BOX_W = 15.24


def uid(*parts):
    return str(uuidlib.uuid5(NS, "/".join(map(str, parts))))


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def f(x):
    return f"{x:.4f}".rstrip("0").rstrip(".")


def snap(v):
    return round(v / G) * G


def pad_key(n):
    return (0, int(n)) if n.isdigit() else (1, n)


def symbol(name, p):
    """Box symbol for one part: pads split over the left and right side."""
    pads = sorted(p["pads"], key=pad_key)
    half = math.ceil(len(pads) / 2)
    left, right = pads[:half], pads[half:]
    rows = max(len(left), len(right), 1)
    top = snap((rows + 1) * G / 2)
    pins, pos = [], {}
    for side, lst in ((-1, left), (1, right)):
        for i, num in enumerate(lst):
            x, y = side * (BOX_W / 2 + G), top - G - i * G
            ang = 0 if side < 0 else 180
            pos[num] = (x, y, ang)
            pins.append(f'(pin passive line (at {f(x)} {f(y)} {ang}) (length 2.54) '
                        f'(name "~" (effects (font (size 1.27 1.27)))) '
                        f'(number {q(num)} (effects (font (size 1.27 1.27)))))')
    bare = name.split(":")[1]
    txt = (f'(symbol {q(name)} (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
           f'  (property "Reference" "U" (at 0 {f(top + 1.27)} 0) (effects (font (size 1.27 1.27))))\n'
           f'  (property "Value" {q(bare)} (at 0 {f(-top - 1.27)} 0) (effects (font (size 1.27 1.27))))\n'
           f'  (property "Footprint" "" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))\n'
           f'  (property "Datasheet" "" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))\n'
           f'  (property "Description" "" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))\n'
           f'  (symbol {q(bare + "_0_1")} (rectangle (start {f(-BOX_W / 2)} {f(top)}) (end {f(BOX_W / 2)} {f(-top)}) '
           f'(stroke (width 0.254) (type default)) (fill (type background))))\n'
           f'  (symbol {q(bare + "_1_1")}\n    ' + "\n    ".join(pins) + ")\n"
           f'  (embedded_fonts no))')
    return txt, pos, top


def build(which):
    parts = D.MAIN if which == "main" else D.PANEL
    stem = f"robocars-v2-{which}"
    root = uid(stem, "root")
    longest = max((len(n) for p in parts for n in p["pads"].values()), default=8)
    col_w = snap(BOX_W + 2 * (G + STUB + longest * 1.1 + 6))
    page_h = 380 if which == "main" else 200
    x0, y0 = 25.4, 30.48
    x, y = x0, y0
    out, lib_syms, expected = [], [], defaultdict(set)
    for p in parts:
        ref = p["ref"]
        if not p["pads"]:
            continue                      # mounting holes: nothing to draw
        name = f"rcv2:{stem}_{ref}"
        txt, pos, top = symbol(name, p)
        h = 2 * top + 10.16
        if y + h > page_h:
            x, y = x + col_w, y0
        X, Y = snap(x + col_w / 2), snap(y + top + 3.81)
        y += h
        lib_syms.append(txt)
        LIBSYMS.append(txt.replace(f'(symbol {q(name)}', f'(symbol {q(name.split(":")[1])}', 1))
        out.append(
            f'  (symbol (lib_id {q(name)}) (at {f(X)} {f(Y)} 0) (unit 1) (exclude_from_sim no) '
            f'(in_bom yes) (on_board yes) (dnp no) (uuid {q(uid(stem, ref))})'
            f'\n    (property "Reference" {q(ref)} (at {f(X)} {f(Y - top - 1.27)} 0) (effects (font (size 1.27 1.27) (bold yes))))'
            f'\n    (property "Value" {q(p["value"])} (at {f(X)} {f(Y + top + 1.27)} 0) (effects (font (size 1.27 1.27))))'
            f'\n    (property "Footprint" {q(p["fp"])} (at {f(X)} {f(Y)} 0) (hide yes) (effects (font (size 1.27 1.27))))'
            f'\n    (property "Datasheet" "" (at {f(X)} {f(Y)} 0) (hide yes) (effects (font (size 1.27 1.27))))'
            + "".join(f'\n    (pin {q(n)} (uuid {q(uid(stem, ref, "pin", n))}))' for n in pos)
            + f'\n    (instances (project {q(stem)} (path {q("/" + root)} (reference {q(ref)}) (unit 1)))))')
        for num, (px, py, ang) in pos.items():
            sx, sy = X + px, Y - py
            net = p["pads"][num]
            if not net:
                out.append(f'  (no_connect (at {f(sx)} {f(sy)}) (uuid {q(uid(stem, ref, "nc", num))}))')
                continue
            expected[net].add((ref, num))
            dx = -1 if ang == 0 else 1
            ex = sx + dx * STUB
            rot, just = (180, "right") if dx < 0 else (0, "left")
            out.append(f'  (wire (pts (xy {f(sx)} {f(sy)}) (xy {f(ex)} {f(sy)})) '
                       f'(stroke (width 0) (type default)) (uuid {q(uid(stem, ref, "w", num))}))')
            out.append(f'  (label {q(net)} (at {f(ex)} {f(sy)} {rot}) '
                       f'(effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {q(uid(stem, ref, "l", num))}))')
    notes = ("Generated from design.py by gen_schematic.py: don't edit by hand.\n"
             "Every pin is labelled with its net; same-named labels are connected.\n"
             "Pin numbers = footprint pad numbers. Pin plan: ../PINPLAN.md")
    out.append(f'  (text {q(notes)} (exclude_from_sim no) (at {f(x0)} {f(y0 - 10.16)} 0) '
               f'(effects (font (size 1.524 1.524)) (justify left top)) (uuid {q(uid(stem, "note"))}))')
    paper = "A1" if which == "main" else "A3"
    title = "RoboCars V2 main board (floor)" if which == "main" else "RoboCars V2 control panel"
    sch = (f'(kicad_sch (version 20260306) (generator "robocars_v2_gen_schematic") (generator_version "10.0")\n'
           f'  (uuid {q(root)})\n  (paper {q(paper)})\n'
           f'  (title_block (title {q(title)}) (company "generated from design.py - do not edit by hand"))\n'
           f'  (lib_symbols\n' + "\n".join(lib_syms) + "\n  )\n" + "\n".join(out) +
           '\n  (sheet_instances (path "/" (page "1")))\n  (embedded_fonts no)\n)\n')
    path = HERE / f"{stem}.kicad_sch"
    path.write_text(sch)
    return path, expected


LIBSYMS = []


def write_library():
    (HERE / "rcv2.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20251024) (generator "robocars_v2_gen_schematic") (generator_version "10.0")\n'
        + "\n".join(LIBSYMS) + "\n)\n")
    (HERE / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "rcv2")(type "KiCad")(uri "${KIPRJMOD}/rcv2.kicad_sym")'
        '(options "")(descr "RoboCars V2 part boxes"))\n)\n')


def kicad_nets(sch):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as d:   # flatpak can't see /tmp
        out = Path(d) / "n.net"
        r = subprocess.run(KICAD_CLI + ["sch", "export", "netlist", "--format", "kicadsexpr",
                                        "-o", str(out), str(sch)], capture_output=True, text=True)
        if not out.exists():
            sys.exit("kicad-cli could not load the schematic:\n" + r.stdout + r.stderr)
        text = out.read_text()
    nets = {}
    for blk in re.split(r"\(net\s*\(code", text[text.index("(nets"):])[1:]:
        name = re.search(r'\(name "([^"]*)"', blk)[1].lstrip("/")
        nets[name] = set(re.findall(r'\(ref "([^"]*)"\)\s*\(pin "([^"]*)"\)', blk))
    return nets


def check(sch, expected):
    got = {n: s for n, s in kicad_nets(sch).items() if not n.startswith("unconnected")}
    bad = [f"MISMATCH {n}: plan {sorted(s)} kicad {sorted(got.get(n, []))}"
           for n, s in expected.items() if got.get(n) != s]
    bad += [f"UNPLANNED NET {n}" for n in set(got) - set(expected)]
    for line in bad:
        print(line)
    return not bad


if __name__ == "__main__":
    ok = True
    LIBSYMS.clear()
    for which in ("main", "panel"):
        sch, expected = build(which)
        write_library()
        single = sorted(n for n, s in expected.items() if len(s) < 2)
        good = check(sch, expected)
        ok &= good
        print(f"{sch.name}: {len(expected)} nets, netlist check {'OK' if good else 'FAILED'}"
              + (f"; one-pin nets (go to the other board): {', '.join(single)}" if single else ""))
    sys.exit(0 if ok else 1)
