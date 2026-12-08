"""Summarize a KiCad DRC JSON report: counts per type + the items involved."""
import json, sys
from collections import Counter
r = json.load(open(sys.argv[1]))
v = r.get("violations", [])
u = r.get("unconnected_items", [])
c = Counter(x["type"] for x in v)
print("violations:", len(v), dict(c), "| unconnected:", len(u))
show = sys.argv[2:] or [t for t in c if t not in ("silk_overlap", "silk_over_copper", "silk_edge_clearance", "text_height", "text_thickness", "lib_footprint_mismatch", "lib_footprint_issues")]
for x in v:
    if x["type"] in show:
        print(" -", x["type"], "|", " / ".join(i["description"][:70] for i in x["items"]))
