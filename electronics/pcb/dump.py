import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); T = pcbnew.ToMM; out = {"tracks": [], "vias": [], "pads": [], "fps": []}
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        out["vias"].append([T(t.GetX()), T(t.GetY()), T(t.GetWidth(pcbnew.F_Cu))])
    else:
        out["tracks"].append([T(t.GetStartX()), T(t.GetStartY()), T(t.GetEndX()), T(t.GetEndY()), T(t.GetWidth()), t.GetLayer() == pcbnew.F_Cu, t.GetNetname()])
for fp in b.GetFootprints():
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False)
    out["fps"].append([fp.GetReference(), T(bb.GetLeft()), T(bb.GetTop()), T(bb.GetRight()), T(bb.GetBottom())])
    for p in fp.Pads():
        out["pads"].append([T(p.GetX()), T(p.GetY()), T(p.GetSizeX()) if hasattr(p, "GetSizeX") else 1.7])
e = b.GetBoardEdgesBoundingBox(); out["edge"] = [T(e.GetLeft()), T(e.GetTop()), T(e.GetRight()), T(e.GetBottom())]
json.dump(out, open(sys.argv[2], "w"))
