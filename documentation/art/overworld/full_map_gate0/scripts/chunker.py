#!/usr/bin/env python3
"""Gate 0 task 4+5: slice ONE master painting into chunks and prove exact continuity with a reference loader.
usage: chunker.py slice MASTER.png OUTDIR [--gutter 4] [--chunk-tiles 8]   -> chunk PNGs + manifest.json
       chunker.py verify MASTER.png OUTDIR                                  -> reference-loader pixel-identity test + residency walk simulation (writes verify_report.json)
Design (PROPOSED): chunk = 8x8 tiles (1024 px at 128 px/tile); a trailing remainder under 4 tiles merges into the previous chunk, so 41 x 13 tiles -> 5 x 2 chunks. Each chunk file carries a GUTTER of real neighbour pixels
(edge-clamped at the outer border) so linear filtering at fractional camera scales never samples outside the chunk. The manifest is a DRAFT of the art-layer JSON v2 chunk block (not sent to ENG)."""
import sys, os, json, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate0_common import PPT, SLICE
def split(n, c):
    out = []; a = 0
    while a < n:
        b = min(a + c, n)
        if n - b < c // 2: b = n
        out.append((a, b)); a = b
    return out
def slice_master(master, outdir, gutter=4, ct=8):
    im = Image.open(master).convert("RGB"); a = np.asarray(im); Hp, Wp = a.shape[:2]; P = PPT; os.makedirs(outdir, exist_ok=True)
    cols = split(Wp // P, ct); rows = split(Hp // P, ct); ch = []; pad = np.pad(a, ((gutter, gutter), (gutter, gutter), (0, 0)), mode="edge")
    for r, (ty0, ty1) in enumerate(rows):
        for c, (tx0, tx1) in enumerate(cols):
            x, y, w, h = tx0 * P, ty0 * P, (tx1 - tx0) * P, (ty1 - ty0) * P; tile = pad[y:y + h + 2 * gutter, x:x + w + 2 * gutter]; fn = f"chunk_c{c}_r{r}.png"
            Image.fromarray(np.ascontiguousarray(tile)).save(os.path.join(outdir, fn), compress_level=6); ch.append({"file": fn, "col": c, "row": r, "x_px": x, "y_px": y, "w": w, "h": h, "gutter_px": gutter, "tiles": [SLICE[0] + tx0, SLICE[1] + ty0, tx1 - tx0, ty1 - ty0]})
    man = {"_status": "DRAFT chunk block for art-layer JSON v2 (PROPOSED, not sent to ENG)", "px_per_tile": P, "world_scale": 0.5, "origin_tile": [SLICE[0], SLICE[1]], "size_px": [Wp, Hp], "gutter_px": gutter, "chunk_tiles": ct, "chunks": ch,
           "layers_not_baked": ["tamer", "npcs", "beasts", "tamer_center", "occluders (canopies, bridge rails, posts)", "vfx", "water sparkle (masked by mask_water)"], "fallback": "tile renderer WorldArt stays selectable"}
    json.dump(man, open(os.path.join(outdir, "manifest.json"), "w"), indent=1); return man
class RefLoader:
    """Pure-python reference of what the Godot loader must do: draw only chunks that touch the view, keep a small LRU, prefetch a ring."""
    def __init__(self, outdir, cap=6, ring=1):
        self.dir = outdir; self.m = json.load(open(os.path.join(outdir, "manifest.json"))); self.cache = {}; self.order = []; self.cap = cap; self.ring = ring; self.loads = 0; self.peak = 0; self.bytes_loaded = 0
    def _get(self, ch):
        k = ch["file"]
        if k in self.cache: self.order.remove(k); self.order.append(k); return self.cache[k]
        a = np.asarray(Image.open(os.path.join(self.dir, k)).convert("RGB")); self.cache[k] = a; self.order.append(k); self.loads += 1; self.bytes_loaded += a.nbytes
        while len(self.order) > self.cap: del self.cache[self.order.pop(0)]
        self.peak = max(self.peak, len(self.cache)); return a
    def touching(self, x, y, w, h, ring=0):
        P = self.m["px_per_tile"]; r = ring * 1024
        return [c for c in self.m["chunks"] if c["x_px"] < x + w + r and c["x_px"] + c["w"] > x - r and c["y_px"] < y + h + r and c["y_px"] + c["h"] > y - r]
    def view(self, x, y, w, h):
        out = np.zeros((h, w, 3), np.uint8); used = []
        for c in self.touching(x, y, w, h):
            a = self._get(c); g = c["gutter_px"]; ix0, iy0 = max(x, c["x_px"]), max(y, c["y_px"]); ix1, iy1 = min(x + w, c["x_px"] + c["w"]), min(y + h, c["y_px"] + c["h"])
            out[iy0 - y:iy1 - y, ix0 - x:ix1 - x] = a[g + iy0 - c["y_px"]:g + iy1 - c["y_px"], g + ix0 - c["x_px"]:g + ix1 - c["x_px"]]; used.append(c["file"])
        for c in self.touching(x, y, w, h, ring=self.ring): self._get(c)         # prefetch ring (one chunk around the view)
        return out, used
def verify(master, outdir):
    a = np.asarray(Image.open(master).convert("RGB")); Hp, Wp = a.shape[:2]; L = RefLoader(outdir); P = PPT; vw, vh = 17 * P, 9 * P; fails = 0; n = 0; maxchunks = 0; seam_views = 0
    xs = list(range(0, Wp - vw + 1, 211)) + [Wp - vw]; ys = list(range(0, Hp - vh + 1, 97)) + [Hp - vh]
    for y in ys:
        for x in xs:
            v, used = L.view(x, y, vw, vh); n += 1; maxchunks = max(maxchunks, len(used)); seam_views += len(used) > 1
            if not np.array_equal(v, a[y:y + vh, x:x + vw]): fails += 1
    # walk simulation along the real route: spawn (48,51) -> road east -> bridge (69,45) -> across; camera centred on the Tamer, view 17x9 tiles; compare cache policies
    route = [(48, 51), (52, 51), (56, 50), (60, 48), (64, 47), (66, 45), (69, 45), (72, 45)]; pts = []
    for (ax, ay), (bx, by) in zip(route, route[1:]):
        steps = max(abs(bx - ax), abs(by - ay))
        for s_ in range(steps): pts.append((ax + (bx - ax) * s_ / steps, ay + (by - ay) * s_ / steps))
    walks = []
    for cap, ring in ((6, 0), (6, 1), (8, 1), (10, 1)):
        L2 = RefLoader(outdir, cap=cap, ring=ring)
        for (tx, ty) in pts:
            cx = int((tx - SLICE[0] + 0.5) * P); cy = int((ty - SLICE[1] + 0.5) * P); x = min(max(0, cx - vw // 2), Wp - vw); y = min(max(0, cy - vh // 2), Hp - vh); L2.view(x, y, vw, vh)
        walks.append({"cache_cap_chunks": cap, "prefetch_ring": ring, "chunk_loads_over_%d_steps" % len(pts): L2.loads, "peak_resident": L2.peak, "mb_loaded_rgb8": round(L2.bytes_loaded / 1e6, 1)})
    rep = {"views_tested": n, "views_not_pixel_identical": fails, "views_spanning_multiple_chunks": seam_views, "max_chunks_touching_one_view": maxchunks, "walk_policies": walks, "full_slice_resident_rgb8_mb": round(sum((c["w"] + 8) * (c["h"] + 8) * 4 for c in L.m["chunks"]) / 1e6, 1)}
    json.dump(rep, open(os.path.join(outdir, "verify_report.json"), "w"), indent=1); print(json.dumps(rep)); return rep
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "slice":
        g = int(sys.argv[sys.argv.index("--gutter") + 1]) if "--gutter" in sys.argv else 4; ct = int(sys.argv[sys.argv.index("--chunk-tiles") + 1]) if "--chunk-tiles" in sys.argv else 8
        m = slice_master(sys.argv[2], sys.argv[3], g, ct); print(len(m["chunks"]), "chunks", [(c["w"], c["h"]) for c in m["chunks"]])
    else: verify(sys.argv[2], sys.argv[3])
