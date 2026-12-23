#!/usr/bin/env python3
"""DES content gate (D-DES-092): verifies the VS-1 content package in data/ against the approved gate and internal consistency.
Stdlib only, read-only. Usage: python3 -B -I tools/des_check/content_gate.py [repo_root]   Exit 1 on any FAIL.
Level of proof: DATA ONLY (defined). It does not show the content works in the running game."""
import hashlib, json, os, sys
from collections import deque
args = [a for a in sys.argv[1:] if not a.startswith("--")]; UPDATE = "--update-snapshot" in sys.argv
root = args[0] if args else os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
D = lambda *p: os.path.join(root, "data", *p)
def load(d): return {json.load(open(os.path.join(D(d), f)))["id"]: json.load(open(os.path.join(D(d), f))) for f in sorted(os.listdir(D(d))) if f.endswith(".json")}
beasts, cards, npcs, pois, habs, regions = (load(x) for x in ("beasts", "cards", "npcs", "pois", "habitats", "regions"))
fails = []; n = 0
def chk(ok, what):
    global n; n += 1
    if not ok: fails.append(what); print("FAIL", what)
# gate counts (director VS-1 gate)
chk(len(regions) == 1, f"1 playable region (found {len(regions)})")
chk(len(habs) == 3, f"3 habitats (found {len(habs)})")
chk(len(beasts) == 8, f"8 Beasts (found {len(beasts)})")
combat = [c for c in cards if c != "card_basic_attack"]
chk("card_basic_attack" in cards and len(combat) == 24, f"24 combat cards + Basic Attack (found {len(combat)} + {'1' if 'card_basic_attack' in cards else '0'})")
chk(3 <= len(npcs) <= 4, f"3-4 NPC Tamers (found {len(npcs)})")
chk(len(pois) == 2, f"2 discovery locations (found {len(pois)})")
R = next(iter(regions.values())); W, H = R["size"]
blocked = set()
for x, y, w, h in R["blocked"]:
    for yy in range(y, y + h):
        for xx in range(x, x + w): blocked.add((xx, yy))
zone = {}
for z in R["habitat_zones"]:
    for x, y, w, h in z["rects"]:
        for yy in range(y, y + h):
            for xx in range(x, x + w): zone[(xx, yy)] = z["habitat"]
chk({z["habitat"] for z in R["habitat_zones"]} == set(habs), "region zones name exactly the 3 habitat files")
# beasts and cards
used = set()
for b in beasts.values():
    ids = [c["id"] for c in b["cards"]]; used.update(ids)
    chk(all(i in cards for i in ids), f"{b['id']} cards exist")
    chk([c["unlock_level"] for c in b["cards"]] == sorted(c["unlock_level"] for c in b["cards"]) and b["cards"][0]["unlock_level"] == 1, f"{b['id']} first card unlocks at L1, ascending")
    chk(all(h in habs for h in b["habitats"]), f"{b['id']} habitats exist")
    for h in b["habitats"]: chk(b["id"] in [s["beast"] for s in habs[h]["species"]], f"{b['id']} listed in {h} species")
chk(len(used) >= 23, f"cards used by Beasts cover the pool ({len(used)} of 25 ids; basic and defend-type cards may be implicit)")
chk(sorted(b for b in beasts if beasts[b]["starter"]) == ["beast_ph_01", "beast_ph_02", "beast_ph_03"], "3 starters are beast_ph_01..03")
chk(all(s["beast"] in beasts for h in habs.values() for s in h["species"]), "habitat species exist")
obtainable = {s["beast"] for h in habs.values() for s in h["species"]} | {p["outcome"]["beast"] for p in pois.values()}
chk(obtainable == set(beasts), f"every Beast is obtainable in the world (missing {sorted(set(beasts) - obtainable)})")
# tamers
gate_flags = {g["requires_flag"] for g in R["gates"]}
wardens = [n_ for n_ in npcs.values() if n_.get("on_defeat", {}).get("set_flag") in gate_flags]
chk(len(wardens) == 1, "exactly 1 Warden whose defeat sets the gate flag")
occupied = set()
for nn in npcs.values():
    x, y = nn["pos"]; chk(0 <= x < W and 0 <= y < H and (x, y) not in blocked, f"{nn['id']} stands inside the map on a non-blocked tile"); 
    chk((x, y) not in occupied, f"{nn['id']} tile not shared"); occupied.add((x, y))
    for r in nn["roster"]:
        b = beasts.get(r["beast"]); chk(b is not None, f"{nn['id']} roster beast exists")
        if b:
            allowed = {c["id"] for c in b["cards"] if c["unlock_level"] <= r["level"]}
            chk(all(c in allowed or c in cards for c in r["cards"]) and all(c in {k["id"] for k in b["cards"]} for c in r["cards"]), f"{nn['id']} {r['beast']} cards belong to the Beast")
    chk(1 <= len(nn["roster"]) <= 3, f"{nn['id']} roster size 1-3")
if wardens: chk(all(r["level"] == 7 for r in wardens[0]["roster"]), "Warden roster is level 7 (approved DD-2d)")
# pois and gate
for p in pois.values():
    x, y = p["pos"]; chk(0 <= x < W and 0 <= y < H and (x, y) not in blocked, f"{p['id']} on a non-blocked tile")
    chk(p["outcome"]["beast"] in beasts, f"{p['id']} outcome Beast exists")
chk(sum(1 for p in pois.values() if p.get("requires_flag") in gate_flags) == 1, "exactly one discovery location sits behind the gate flag (Glimmer Hollow)")
# reachability from spawn (gate open; NPC tiles are obstacles; targets are the tile or a neighbour)
sx, sy = R["spawn"]; chk((sx, sy) not in blocked, "spawn is walkable")
seen = {(sx, sy): 0}; q = deque([(sx, sy)])
while q:
    c = q.popleft()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        t = (c[0] + dx, c[1] + dy)
        if 0 <= t[0] < W and 0 <= t[1] < H and t not in blocked and t not in occupied and t not in seen: seen[t] = seen[c] + 1; q.append(t)
near = lambda t: min((seen[(t[0] + dx, t[1] + dy)] for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if (t[0] + dx, t[1] + dy) in seen), default=None)
for what, t in [*[(k, tuple(v["pos"])) for k, v in npcs.items()], *[(k, tuple(v["pos"])) for k, v in pois.items()]]:
    d = near(t); chk(d is not None, f"{what} reachable from spawn (gate open); steps {d}")
# mandatory-path limits (approved 2026-12-23, D-DES-103): NPC tiles are obstacles; Warden reachability limit 58 steps (was PROPOSED 56)
chk(seen.get((47, 25)) == 57, f"spawn to the tile north of the Warden (47,25) is 57 steps with NPC tiles as obstacles (found {seen.get((47, 25))})")
chk(seen.get((47, 25), 99) <= 58, "Warden reachability within the approved 58-step limit")
chk(seen.get((28, 52)) == 25 and seen.get((28, 52), 99) <= 30, "Scout approach tile (28,52) is 25 steps, within the 30-step limit")
chk(seen.get((45, 50)) == 4 and seen.get((62, 55)) == 18 and seen.get((66, 55)) == 22, "Tamer Center entrance 4, bridge west 18, bridge east 22 steps")
for hab in habs:
    tiles = [t for t, h in zone.items() if h == hab and t in seen]; chk(len(tiles) > 100, f"{hab} has reachable encounter tiles ({len(tiles)})")
    print(f"  {hab}: nearest encounter tile {min(seen[t] for t in tiles)} steps, {len(tiles)} reachable tiles")
# Tamer Center: entrance walkable, footprint blocked (layout v2: footprint x39-51,y42-49, entrance 45,50)
chk((45, 50) in seen and (45, 50) not in zone, "Tamer Center entrance (45,50) reachable, outside habitats")
chk(all((x, y) in blocked for x in range(40, 51) for y in range(43, 49)), "Tamer Center footprint core is blocked")
# progression and encounter configuration (data level; the rules themselves are ENG code, tested by the server suite)
ob = json.load(open(D("onboarding", "onboarding_vs1.json"))); P = json.load(open(D("combat", "params.json")))
gf, eb = ob["guided_fight"], ob["early_band"]
forest = habs.get(gf["habitat"]); chk(forest is not None, "guided fight habitat exists")
for st, foe in gf["by_starter"].items():
    chk(st in beasts and foe in beasts and st != foe, f"guided fight: starter {st} faces a different Beast {foe}")
    chk(foe in [s["beast"] for s in forest["species"]], f"guided foe {foe} lives in {gf['habitat']}")
chk(set(gf["by_starter"]) == {b for b in beasts if beasts[b]["starter"]}, "guided fight defined for exactly the 3 starters")
chk(eb["level_min"] <= eb["level_max"] <= 3 and eb["encounters"] == 6, "early band: first 6 wild encounters at L2-3 (approved DD-2)")
expn = lambda lv: P["exp_to_next"]["base"] + P["exp_to_next"]["per_level_squared"] * lv * lv
cum = lambda lv: sum(expn(l) for l in range(1, lv))
chk(cum(7) == 666 and cum(8) == 980, f"EXP table: cumulative to L7 = 666 and L8 = 980 (found {cum(7)}, {cum(8)})")
chk(P["card_slots"] == 4 and P["active_slots"] == 3 and P["level_cap"] >= 12, "party and card slot parameters present (3 active, 4 card slots)")
for h in habs.values():
    lo, hi = h["level_range"]; chk(1 <= lo <= hi <= P["level_cap"], f"{h['id']} level range within the cap")
    chk(sum(h["rarity_weights"].values()) > 0 and h["base_chance_percent"] > 0, f"{h['id']} has positive encounter chance and rarity weights")
chk(max(h["level_range"][1] for h in habs.values() if h["id"] == "hab_dense_forest") <= 7, "forest wild Beasts stay at or below the Warden level 7 (approved DD-2)")
chk(all(p["outcome"]["level"] <= P["level_cap"] for p in pois.values()), "discovery location levels within the cap")
# starter kits (approved separation)
kit = json.load(open(D("economy", "starter_kit.json"))); q_ = {i["item_id"]: i["qty"] for i in kit["items"]}
chk(q_ == {"item_essence_capsule": 3, "item_healing_potion": 1} and kit["grant_id"] == "starter_kit_v1", "production starter kit unchanged: 3 capsules + 1 potion, starter_kit_v1")
dk = D("economy", "starter_kit_demo.json")
if os.path.exists(dk):
    k2 = json.load(open(dk)); q2 = {i["item_id"]: i["qty"] for i in k2["items"]}
    chk(q2 == {"item_essence_capsule": 5, "item_healing_potion": 1} and k2["grant_id"] != kit["grant_id"], "demo starter kit separate: 5 capsules + 1 potion, own grant id")
else: print("  note: no data/economy/starter_kit_demo.json on this branch (demo kit lives on main)")
# approved-values lock: gameplay values may change only by a deliberate, recorded act (no silent drift)
def canon(o):
    if isinstance(o, dict): return {k: canon(v) for k, v in sorted(o.items()) if k not in ("comment", "description", "art")}
    if isinstance(o, list): return [canon(v) for v in o]
    return o
snap = {}
for sub in ("beasts", "cards", "npcs", "pois", "habitats", "combat", "economy", "items", "elements", "statuses"):
    d = D(sub)
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        if f.endswith(".json"): snap[f"{sub}/{f}"] = hashlib.sha256(json.dumps(canon(json.load(open(os.path.join(d, f)))), sort_keys=True).encode()).hexdigest()[:16]
snapfile = os.path.join(os.path.dirname(os.path.abspath(__file__)), "approved_values.json")
if UPDATE:
    json.dump({"comment": "Hash of each gameplay data file (comments, descriptions and art ids ignored). Update ONLY with an approved change: python3 -B -I tools/des_check/content_gate.py --update-snapshot, and record the decision (D-DES-nnn).", "files": snap}, open(snapfile, "w"), indent=1); print("snapshot updated:", len(snap), "files")
else:
    ref = json.load(open(snapfile))["files"]
    changed = sorted(k for k in snap if k in ref and snap[k] != ref[k]); added = sorted(set(snap) - set(ref)); gone = sorted(set(ref) - set(snap))
    chk(not changed, f"approved gameplay values unchanged since the snapshot (changed: {changed})")
    chk(not gone, f"no approved data file removed (removed: {gone})")
    if added: print("  note: files not in the snapshot yet (new content, update the snapshot when approved):", added)
print(f"content_gate: {n} checks, {len(fails)} failed (DATA level only)"); sys.exit(1 if fails else 0)
