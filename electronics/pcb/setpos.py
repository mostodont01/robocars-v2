"""Move parts in design.py: python3 setpos.py main|panel REF=x,y[,rot] ..."""
import re, sys
p = "design.py"; s = open(p).read()
board = sys.argv[1]
a = s.index("MAIN = [") if board == "main" else s.index("PANEL = [")
b = s.index("PANEL = [") if board == "main" else len(s)
part = s[a:b]
for arg in sys.argv[2:]:
    ref, val = arg.split("=")
    v = val.split(",")
    pat = re.compile(r'(P\("%s",(?:(?!\n    P\().)*?,\s*)(-?[\d.]+),\s*(-?[\d.]+),\s*(-?\d+)' % re.escape(ref), re.S)
    m = pat.search(part)
    if not m:
        sys.exit(f"not found: {ref}")
    rot = v[2] if len(v) > 2 else m.group(4)
    part = part[:m.start()] + f"{m.group(1)}{v[0]}, {v[1]}, {rot}" + part[m.end():]
open(p, "w").write(s[:a] + part + s[b:])
