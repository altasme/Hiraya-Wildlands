"""VS-1 art inventory (0 credits): every PNG under client/assets with size, mode, bytes, .import presence and a licence-row check."""
import json, os, re, glob
from PIL import Image
root = "client/assets"; lic = open(f"{root}/_licenses.md").read()
rows = []
for p in sorted(glob.glob(f"{root}/**/*.png", recursive=True)):
    im = Image.open(p); rel = p[len(root) + 1:]
    top = rel.split("/")[0]
    group = "candidate (not in game)" if top == "_candidates" else "pipeline/placeholder (not shipped)" if top == "_pipeline" else top
    name = os.path.basename(p)
    rows.append({"path": p, "group": group, "w": im.width, "h": im.height, "mode": im.mode, "bytes": os.path.getsize(p),
                 "import_file": os.path.exists(p + ".import"), "licence_row": (name in lic) or (rel in lic) or (os.path.dirname(rel) + "/" in lic) or re.search(re.escape(name.split("__")[0]), lic) is not None})
json.dump(rows, open("documentation/art/audit/VS1_ART_INVENTORY_v1.json", "w"), indent=0)
from collections import Counter
c = Counter(r["group"] for r in rows); print(c)
bad = [r["path"] for r in rows if r["mode"] != "RGBA" and not r["path"].startswith("client/assets/_pipeline")]
print("non-RGBA outside pipeline:", bad)
print("no import (outside pipeline):", [r["path"] for r in rows if not r["import_file"] and r["group"] not in ("pipeline/placeholder (not shipped)",)][:10])
