"""Validation sweep of the 24 approved Beast images in client/assets/beasts (0 credits, read-only).
Checks: size, RGBA, transparent padding, connected components, stray alpha islands, magenta key leak on edge pixels, bytes."""
import glob, json, os
import numpy as np, cv2
from PIL import Image
SPEC = {"battler": None, "portrait": (512, 512), "card": (512, 720)}
out = []
for p in sorted(glob.glob("client/assets/beasts/beast_ph_0*/*.png")):
    kind = os.path.basename(p).split("__")[1].replace(".png", "")
    im = Image.open(p); a = np.array(im.convert("RGBA")); al = a[..., 3]
    r = {"file": p.replace("client/assets/", ""), "kind": kind, "size": [im.width, im.height], "mode": im.mode, "bytes": os.path.getsize(p)}
    want = SPEC.get(kind)
    r["size_ok"] = True if want is None else (im.width, im.height) == want
    solid = (al > 127).astype(np.uint8)
    if kind != "card":
        n, lab, st, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
        areas = sorted([int(st[i, 4]) for i in range(1, n)], reverse=True)
        r["components"] = len(areas); r["islands_lt100px"] = sum(1 for x in areas if x < 100)
        ys, xs = np.where(al > 0); r["transparent_border_px"] = int(min(ys.min(), xs.min(), al.shape[0] - 1 - ys.max(), al.shape[1] - 1 - xs.max()))
        edge = (cv2.dilate(solid, np.ones((3, 3), np.uint8)) - cv2.erode(solid, np.ones((3, 3), np.uint8))) > 0
        rgb = a[..., :3].astype(int); d = np.sqrt(((rgb - [255, 0, 255]) ** 2).sum(-1)); m = (d < 60) & edge
        r["key_colour_edge_px"] = int(m.sum()); r["key_colour_edge_max_alpha"] = int(al[m].max()) if m.any() else 0
        r["key_colour_interior_px"] = int(((d < 60) & ~edge & (al > 127)).sum())
    out.append(r)
json.dump(out, open("documentation/art/audit/approved_beasts_validation_v1.json", "w"), indent=0)
bad = [r for r in out if not r["size_ok"] or r["mode"] != "RGBA" or r.get("islands_lt100px", 0) or r.get("key_colour_edge_px", 0)]
print(len(out), "files;", len(bad), "flagged")
for r in bad: print(r["file"], r["size"], r.get("components"), r.get("islands_lt100px"), r.get("key_colour_edge_px"), r.get("transparent_border_px"))
print("total MB", round(sum(r["bytes"] for r in out) / 1e6, 1))
print({r["file"].split("/")[0] + r["kind"]: r.get("transparent_border_px") for r in out if r["kind"] == "battler"})
