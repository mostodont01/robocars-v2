"""DSN export / SES import for Freerouting. Runs in KiCad's Python (flatpak):
    python3 route.py export BOARD.kicad_pcb OUT.dsn
    python3 route.py import BOARD.kicad_pcb IN.ses   (adds tracks, GND pours, saves)
"""
import sys
import pcbnew

import design as D

cmd, pcb, f = sys.argv[1:4]
board = pcbnew.LoadBoard(pcb)
if cmd == "export":
    ok = pcbnew.ExportSpecctraDSN(board, f)
    print("dsn", ok)
else:
    ok = pcbnew.ImportSpecctraSES(board, f)
    print("ses", ok)
    # Freerouting may neck a few short stubs below the net class width: put them back
    fixed = 0
    for t in board.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            if t.GetWidth() < pcbnew.FromMM(0.2):          # below the fab / board minimum
                t.SetWidth(pcbnew.FromMM(0.2)); fixed += 1
    print("widened", fixed, "tracks below 0.2 mm")
    # report: narrowest point of every power net (necks into pins are normal; check they're short)
    neck = {}
    for t in board.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == "PCB_TRACK" and n in D.POWER_NETS and t.GetWidth() < pcbnew.FromMM(D.POWER_NETS[n]):
            w, L = pcbnew.ToMM(t.GetWidth()), pcbnew.ToMM(t.GetLength())
            a = neck.setdefault(n, [w, 0.0]); a[0] = min(a[0], w); a[1] += L
    for n, (w, L) in sorted(neck.items()):
        print(f"  neck {n}: down to {w:.2f} mm over {L:.1f} mm total (class {D.POWER_NETS[n]} mm)")
    # ground pour on both layers over the whole board
    gnd = board.FindNet("GND")
    bb = board.GetBoardEdgesBoundingBox()
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNetCode(gnd.GetNetCode())
        z.SetLocalClearance(pcbnew.FromMM(0.4))
        z.SetMinThickness(pcbnew.FromMM(0.3))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.5))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.8))
        ol = z.Outline()
        ol.NewOutline()
        for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()),
                     (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())):
            ol.Append(x, y)
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(pcb)
