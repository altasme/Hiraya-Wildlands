"""V1 concept validation (director-authorised 2026-12-22: 8 images, expected 12 credits, HARD CAP 15). Never prints credentials; the proxy injects the key.
Usage: python3 gen_v1.py KEY [KEY...]  -> submits one job per key, records credits_debited in ledger.json, stops if the cap would be exceeded."""
import subprocess,sys,json,os,time
CAP=15
S=("Premium hand-painted 2D fantasy RPG concept painting, polished AAA game art, original fantasy world, warm key light from the upper left with cool shadows, "
   "clear value structure, bold simplified shapes with controlled detail, soft painterly edges, rich atmosphere, strongly readable silhouette, three-quarter top-down game camera.")
A=("Not pixel art, not 3D render, not photograph. No letters or logos except where the prompt asks for a sign. No crosses or religious symbols. "
   "Not resembling any existing game, anime or franchise building, creature or scene. No people crowds, no creatures.")
TC=("Concept study of an original fantasy institution building called the Tamer Center, where creature companions are healed and cared for: a sanctuary of care and return, "
    "welcoming, memorable, calm and safe. Exterior, three-quarter top-down view, whole building centred on a simple soft hub plaza, one clearly lit entrance at the front, a plain carved sign plate reading exactly TAMER CENTER in clean English capital letters. Pale carved stone grounded by living wood and growth, sparing teal-and-gold luminous details. ")
P={
"TC_A":TC+"SILHOUETTE A, 'beacon tower': a tall slender central spire crowned by a luminous lantern beacon visible from far away, flanked by broad low wings, strong vertical outline. ",
"TC_B":TC+"SILHOUETTE B, 'living canopy': a wide low building sheltered under one enormous sweeping living-tree canopy roof with long curved eaves, hanging lanterns, strong wide horizontal outline. ",
"TC_C":TC+"SILHOUETTE C, 'terraced crescent': stepped terraces of pale carved stone curving around a central entrance courtyard, an arched gateway and a ring of glowing inlay, strong stepped outline. ",
"HUB":"Key painting of the hub plaza of a fantasy region: a warm, welcoming gathering space of pale stone and packed earth with three roads leading away, a distant iconic institution building with a glowing beacon, a small lone adventurer standing on the plaza for scale, soft lanterns, safe and inviting mood, the plaza paving not brighter than the building. ",
"HUB2":"Key painting of the hub plaza of an original fantasy region: a warm, welcoming gathering plaza of pale carved stone and packed earth with three wide roads leading away, in the far background ONE iconic sanctuary building crowned by a single luminous beacon lantern (grown-and-carved pale stone and living wood, curved organic roofs, teal-and-gold inlays), a few simple lantern posts and low planters, a small lone adventurer standing on the plaza for scale, safe and inviting mood, the plaza paving not brighter than the building. IMPORTANT: no half-timbered cottages, no chimneys, no castle, no towers with pointed spires, no market stalls, no generic medieval European village; keep the architecture one consistent original family. ",
"FOREST":"Key painting of a dense humid fantasy forest habitat: a lighter earth path winding through dark canopy masses, arching hero trees with shafts of warm light, layered depth far-to-near (far lighter and cooler, near darker and warmer), dark blocking undergrowth clearly different from the walkable path, a small lone adventurer on the path for scale. ",
"RIVER":"Key painting of a bright airy river and lake habitat: teal-blue water clearly darker and bluer than the yellow-green banks, a wooden footbridge crossing the river as a strong leading line, shallow water with a pale foam rim and stepping stones, reeds, big pale sky colour, readable stone-and-sand walking path, a small lone adventurer on the bank for scale. ",
"CAVE":"Key painting of a quiet mysterious cave habitat: a dark violet-grey rock mass with a lit pale lane walkable path, limestone-like formations, two crystal glow colours (cool cyan and a little warm gold torch light), the path and a small lone adventurer lighter than the walls, enclosed and point-lit. ",
"GATE":"Landmark-language study with TWO subjects in one frame: on the left an original fantasy Cave Gate (a grown-and-carved stone and living-wood gateway blocking a cave mouth, closed, luminous teal inlays) and on the right a wooden footbridge over teal water with the same material language, same lighting and same palette, showing one consistent architectural family; three-quarter top-down view. ",
}
SIZE={k:(1536,1024) for k in P}
ledger=json.load(open("ledger.json")) if os.path.exists("ledger.json") else {"jobs":[]}
spent=sum(j.get("credits_debited",0) for j in ledger["jobs"])
for k in sys.argv[1:]:
    if spent+1>CAP: print("CAP REACHED, stop"); break
    w,h=SIZE[k]
    p=P[k]+S+" "+A
    r=subprocess.run(["curl","-s","-m","90","https://api.gamelabstudio.co/v1/generate/image","--form-string",f"prompt={p}","-F",f"width={w}","-F",f"height={h}","-F","2d=true"],capture_output=True,text=True)
    try: d=json.loads(r.stdout)
    except Exception: print(k,"BAD RESPONSE",r.stdout[:200]); break
    cd=d.get("credits_debited",0); spent+=cd
    ledger["jobs"].append({"key":k,"job_id":d.get("job_id"),"w":w,"h":h,"status":d.get("status"),"credits_debited":cd})
    json.dump(ledger,open("ledger.json","w"),indent=1)
    print(k,d.get("job_id"),d.get("status"),"debited",cd,"total",spent)
    if cd>1: print("STOP: a job debited more than 1 credit"); break
