#!/usr/bin/env python3
"""Copy data/ to a scratch directory and apply the PROPOSED starter patch (D-DES-040). Never edits data/.
Usage: python3 -I make_after.py <target_dir>   then   node parity.ts --data <target_dir> ..."""
import json, shutil, sys, os
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "data")
dst = sys.argv[1]
shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
def patch(path, change):
    p = os.path.join(dst, path); j = json.load(open(p)); change(j); json.dump(j, open(p, "w"), indent=2)
patch("beasts/beast_ph_01.json", lambda j: j.update(base={"hp": 44, "atk": 10, "def": 9, "spd": 10}))   # was 44/8/9/12
patch("cards/card_leaf_dart.json", lambda j: j.update(cost=2, power=14))                                  # was cost 1, power 9
print("patched", dst)
