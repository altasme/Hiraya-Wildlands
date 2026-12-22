"""Writes the ART-proposed 96x64 tile map in the DES legend (v2/region_ph_01_tilemap_t2_proposed.txt) so DES's read-only verifier can run on it. Mapping: every NEW blocked tile (building footprint, rear garden, prop, NPC placeholder) = 'T' (blocked obstacle); lane tiles = '='; paved decoration = '.'; TC 'C' unchanged. ART file in ART's folder; no DES file is modified."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import town_t2 as T
src = open(T.ROOT+"/documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt").read().split("\n")
rows = [list(l) for l in src if len(l) == 96]; head = [l for l in src if l.startswith("#  ") or l.startswith("# ")]
for (x, y), c in T.BLK.items():
    if T.EX0 <= x < T.EX1 and T.EY0 <= y < T.EY1 and rows[y][x] not in "C": rows[y][x] = "T"
for (x, y) in T.LANET: rows[y][x] = "="
out = ["# ART PROPOSAL (H-ART-0161): DES tile map with the T2 town applied inside x40-59,y33-63. New blocked tiles are written as T (DES legend) for verification only; see TOWN_T2_VISUAL_MASTERPLAN_v1.md. NOT approved, not in data/."]+head+["".join(r) for r in rows]
open(HERE+"/v2/region_ph_01_tilemap_t2_proposed.txt", "w").write("\n".join(out)+"\n"); print("written")
# cave corridor y25-32 untouched
same = all(src_row == "".join(r) for src_row, r in zip([l for l in src if len(l) == 96][25:33], rows[25:33])); print("cave corridor y25-32 identical to DES map:", same)
