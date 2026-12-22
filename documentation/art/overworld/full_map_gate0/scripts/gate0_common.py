"""Gate 0 shared definitions (ART, H-ART-0146). READ-ONLY use of DES / ENG data: the DES tilemap text is the authority for collision, walkability, entrance, spawn and footprint;
encounter-zone rectangles come from data/regions/region_ph_01.json (ENG placeholder layout, D-ENG-027; DES may replace it). Nothing here writes outside this folder."""
import os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
OUTD = os.path.abspath(os.path.join(HERE, "..", "out"))
MAP = ROOT + "/documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt"; REGION = ROOT + "/data/regions/region_ph_01.json"
SLICE = (34, 42, 75, 55)            # x0, y0, x1, y1 (exclusive): 41 x 13 tiles (PROPOSED slice, H-ART-0141)
PPT = 128                           # painted pixels per tile (PROPOSED, FULL_MAP_PAINTED_PROPOSAL_v1 section 5 option B)
BLOCKED = set("#T~CG")              # DES collision letters (same rule the placeholder generator uses)
def load_map():
    rows = [l for l in open(MAP).read().split("\n")[2:] if len(l) == 96]; assert len(rows) == 64; return np.array([list(r) for r in rows])
def load_zones(): return json.load(open(REGION))
def slice_grid(A): x0, y0, x1, y1 = SLICE; return A[y0:y1, x0:x1]
def tile_class(ch):
    """Visual/material class of a DES letter for painters (not a rule)."""
    return {"#": "rock", "T": "tree_cluster", "~": "water", "B": "bridge", "a": "bridge", "f": "forest_ground", "r": "river_ground", ".": "hub_ground", "=": "road", "C": "tamer_center", "e": "entrance", "S": "spawn", "i": "sign", "c": "cave_floor", "G": "cave_gate"}.get(ch, "ground")
def is_blocked(ch): return ch in BLOCKED
def zone_of(x, y, z):
    """encounter habitat id for world tile (x, y) per region json, or None"""
    for hz in z["habitat_zones"]:
        for (rx, ry, rw, rh) in hz["rects"]:
            if rx <= x < rx + rw and ry <= y < ry + rh: return hz["habitat"]
    return None
