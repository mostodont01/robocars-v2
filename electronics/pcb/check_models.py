"""Every footprint has >=1 visible 3D model and every model file exists. KiCad python."""
import os, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); prj = os.path.dirname(os.path.abspath(sys.argv[1])); bad = 0
env = {"KIPRJMOD": prj, "KICAD10_3DMODEL_DIR": "/app/extensions/Library/3dmodels"}
for fp in b.GetFootprints():
    ms = [m for m in fp.Models() if m.m_Show]
    if not ms and not fp.GetReference().startswith("H"):
        print("NO MODEL", fp.GetReference()); bad += 1
    for m in ms:
        p = m.m_Filename
        for k, v in env.items(): p = p.replace("${%s}" % k, v)
        if not os.path.exists(p):
            print("MISSING", fp.GetReference(), m.m_Filename); bad += 1
print(len(b.GetFootprints()), "footprints,", bad, "problems"); sys.exit(1 if bad else 0)
