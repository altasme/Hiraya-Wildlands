#!/usr/bin/env python3
"""D1-D10 acceptance matrix (D-DES-095): maps each Part D check of the observation sheet to the automated checks that cover it and shows the
proof level reached. Usage: acceptance_matrix.py [--data ok|fail|skip] [--walk ok|fail|skip] [--client ok|fail|skip] [--server ok|fail|skip]
The Godot column is read from the observation sheet itself: it is EVIDENCED only if a human or a Godot run filled the Seen and Works cells.
A data or server pass never turns the Godot column green, and nothing here is acceptance."""
import os, re, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
a = dict(zip(sys.argv[1::2], sys.argv[2::2])); data, walk, client, server = a.get("--data", "skip"), a.get("--walk", "skip"), a.get("--client", "skip"), a.get("--server", "skip")
sheet = open(os.path.join(root, "documentation/design/playtest/vs1_loop_observation_sheet.md"), encoding="utf8").read()
godot = {}
for m in re.finditer(r"^\| (D\d+) \|(.*)$", sheet, re.M):
    cells = [c.strip() for c in m.group(2).split("|")]
    godot[m.group(1)] = "EVIDENCED" if len(cells) >= 5 and cells[-4] and cells[-3] else "not evidenced"
rows = [("D1", "8 Beasts", "content gate: 8 Beasts, cards exist, habitats, obtainable", "-"),
        ("D2", "24 cards", "content gate: 24 + Basic, cards belong to Beasts", "-"),
        ("D3", "4 Tamers", "content gate: roster, Warden L7, tiles; walk: NPC occupancy; Scout cone oracle (16 checks)", "walk"),
        ("D4", "2 discovery locations", "content gate: POIs, gate flag, reachability; walk: gate gated/open", "walk"),
        ("D5", "Tamer Center", "content gate: entrance, footprint; walk: footprint, entrance", "walk"),
        ("D6", "3 habitats", "content gate: zones, reachable tiles; encounter rates per habitat; none in town", "walk"),
        ("D7", "Town layout", "content gate + walk: 13 routes, collision, row 41, bridge, edge", "walk"),
        ("D8", "Distances", "walk: forest 32, river 30, Scout 25, Warden 53, gate 56 steps", "walk"),
        ("D9", "First-session guidance", "strings and objective text exist (client suite objective_test)", "client"),
        ("D10", "Demo safeguards", "content gate: kits separate; server D1 tests (switch, production refusal; --server)", "server")]
lv = {"ok": "PASS", "fail": "FAIL", "skip": "not run"}
print(f"{'#':4}{'Check':26}{'Data':9}{'Server/client':15}{'Godot (sheet)':15}Covered by")
for d, name, cov, kind in rows:
    sv = lv[walk] if kind == "walk" else lv[client] if kind == "client" else lv[server] if kind == "server" else "n/a"
    print(f"{d:4}{name:26}{lv[data]:9}{sv:15}{godot.get(d, 'not evidenced'):15}{cov}")
print("Godot column stays 'not evidenced' until the Seen and Works cells of Part D are filled from a real Godot run. Data/server/client PASS is not acceptance.")
