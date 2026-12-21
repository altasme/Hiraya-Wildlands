import sys, itertools
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import review_runs as R
print("### N7 River angler options (player 3 Beasts, all formations of 13 sets)")
print("| team | NPC level | player level | A | sets with a winning formation | formations won |\n|---|--:|--:|--:|--:|--:|")
for lc in (6,7):
    for c in [("04","05"),("04","05","03"),("05","04","08"),("04","08","05"),("04","03","05")]:
        a,b,cc=R.summarize(R.eval_challenger(list(c),lc,(6,),12,tag="n7"))
        print(f"| {'/'.join(c)} | {lc} | 6 | {a*100:.0f} | {b*100:.0f} | {cc*100:.0f} |")
