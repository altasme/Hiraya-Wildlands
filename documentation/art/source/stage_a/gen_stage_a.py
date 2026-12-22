"""Playable slice Stage A (director-authorised 2026-12-22: 8 images, expected 12 credits, HARD CAP 15; no Stage B).
Never prints credentials; the proxy injects the key. Usage: python3 gen_stage_a.py KEY...  (ledger.json holds job ids and debits)."""
import subprocess,sys,json,os
CAP=15
S=("Cheerful, colourful, welcoming, charming hand-painted 2D game art in a bright storybook style, clean simplified shapes, soft painterly edges, gentle saturated colours, "
   "friendly and full of discovery, polished professional game asset, light from the upper left. Not realistic, not gritty, not medieval, not pixel art, not a 3D render, not a photograph.")
A="No text or letters unless the prompt says so. No crosses or religious symbols. No people, no creatures. Not resembling any existing game, anime or franchise."
FLAT=("Seamless tileable ground texture, perfectly flat top-down view with no perspective and no horizon, even flat lighting, no cast shadows, no large objects, "
      "low contrast and calm so a character reads clearly on top, repeats seamlessly in every direction. ")
SHEET=("Game asset sprite sheet on a plain flat pure magenta (#FF00FF) background, every item fully separate with wide empty magenta gaps, no overlap, each item complete and not cropped, "
       "three-quarter top-down game camera (about 45 degrees: tops and fronts visible, one consistent angle), same lighting and similar scale for all items, a small soft contact shadow under each item. ")
P={
"G1_HUB":FLAT+"Pale warm cream flagstone paving made of large irregular rounded stones with thin soft joints, a little fresh green moss in some joints and a few tiny pale-gold flower petals. ",
"G2_ROAD":FLAT+"A warm sandy-tan packed-earth path surface with a scattering of small smooth pebbles and a few soft darker earth patches, friendly and clean. ",
"G3_FOREST":FLAT+"Bright fresh cheerful green grass ground with small clover tufts and a few tiny white, yellow and pink flowers, soft lighter and darker grass patches. ",
"G6_TC_A":("Single game-ready building sprite, an original fantasy institution called the Tamer Center, a charming sanctuary where creature companions are cared for. "
   "Design: a slender pale carved-stone TOWER crowned by a glowing teal-and-gold beacon lantern, rising above a low compact hall with a gently curved teal tile roof; short low eaves; "
   "an arched main door with warm light at the bottom, positioned just right of the centre; a small plain sign plate over the door reading exactly TAMER CENTER in clean English capital letters; teal-and-gold trim. "
   "Composition: the whole building about 7 units wide and 6 units tall, the tower in the upper centre-left, the hall spanning the full width below, base of the building at the bottom edge. "
   "One building only, isolated on a plain flat pure magenta (#FF00FF) background, no ground, no scenery, only a small soft contact shadow, three-quarter top-down game camera about 45 degrees, front wall and roof visible. "),
"G7_TC_A_WARM":("Single game-ready building sprite, an original fantasy institution called the Tamer Center, a charming sanctuary where creature companions are cared for. "
   "Design: a slender pale carved-stone TOWER crowned by a glowing teal-and-gold beacon lantern, rising above a low compact hall; the tower and hall framed by living wood, curved branch-like beams, climbing vines with a few small flowers and a few hanging lanterns for warmth; gently curved teal-green roof; "
   "an arched main door with warm light at the bottom, positioned just right of the centre; a small plain sign plate over the door reading exactly TAMER CENTER in clean English capital letters. "
   "Composition: the whole building about 7 units wide and 6 units tall, the tower in the upper centre-left, the hall spanning the full width below, base at the bottom edge. "
   "One building only, isolated on a plain flat pure magenta (#FF00FF) background, no ground, no scenery, only a small soft contact shadow, three-quarter top-down game camera about 45 degrees, front wall and roof visible. "),
"G9_TREES":SHEET+"Four different cheerful stylised trees in a row: (1) a round broad bright-green leafy tree, (2) a tall slender oval tree with sunny yellow-green leaves, (3) a round tree covered in soft pink blossom, (4) a large hero tree with a thick gently curved trunk, a big layered crown and a few golden fruits. Full trunk base visible on each. ",
"G10_ROCKS_BUSHES":SHEET+"Five items: two chunky rounded blue-grey rocks of different sizes with a little moss, one small cluster of pebbles with a rock, a round leafy bright-green bush, and a round green bush with red berries. ",
"G11_HUB_PROPS":SHEET+"Three items: a tall wooden lantern post with a glowing warm gold-teal lantern, a carved pale-stone planter overflowing with colourful flowers, and a wooden signpost with a blank empty wooden plate (no text). ",
}
SIZE={"G1_HUB":(1024,1024),"G2_ROAD":(1024,1024),"G3_FOREST":(1024,1024),"G6_TC_A":(1536,1152),"G7_TC_A_WARM":(1536,1152),"G9_TREES":(1536,1024),"G10_ROCKS_BUSHES":(1536,1024),"G11_HUB_PROPS":(1536,1024)}
SPRITE={"G6_TC_A","G7_TC_A_WARM","G9_TREES","G10_ROCKS_BUSHES","G11_HUB_PROPS"}
led=json.load(open("ledger.json")) if os.path.exists("ledger.json") else {"jobs":[]}
spent=sum(j.get("credits_debited",0) for j in led["jobs"])
for k in sys.argv[1:]:
    if spent+1>CAP: print("CAP REACHED"); break
    w,h=SIZE[k]; p=P[k]+S+" "+A
    cmd=["curl","-s","-m","90","https://api.gamelabstudio.co/v1/generate/image","--form-string",f"prompt={p}","-F",f"width={w}","-F",f"height={h}","-F","2d=true"]
    if k in SPRITE: cmd+=["-F","transparent_bg=true","-F","chroma_key_hex=#FF00FF"]
    r=subprocess.run(cmd,capture_output=True,text=True)
    try: d=json.loads(r.stdout)
    except Exception: print(k,"BAD",r.stdout[:200]); break
    cd=d.get("credits_debited",0); spent+=cd
    led["jobs"].append({"key":k,"job_id":d.get("job_id"),"w":w,"h":h,"credits_debited":cd,"status":d.get("status")}); json.dump(led,open("ledger.json","w"),indent=1)
    print(k,d.get("job_id"),d.get("status"),"debited",cd,"total",spent)
    if cd>1: print("STOP: >1 credit"); break
