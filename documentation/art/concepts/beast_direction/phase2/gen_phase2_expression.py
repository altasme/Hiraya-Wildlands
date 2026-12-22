"""Phase 2 expression pass (director's exaggerated reference sheet supplied mid-turn). 1 job = 1 credit per Beast, no retries. FIRST image = ART's pick (a) on magenta, SECOND = the director's tile (style/attitude only). The proxy injects the key."""
import subprocess, sys, os, time
S = "Premium hand-painted 2D collectible creature illustration, polished professional game art, bold readable silhouette, strong material definition, warm key light from the upper left with a rim light, depth and volume, clean cut silhouette."
A = "Not pixel art, not 3D render, not photograph, no text, letters, logos or watermark, no gore. Not resembling any existing game mascot or franchise creature."
KEEP = ("Keep the creature in the FIRST reference image EXACTLY: same body, pose, silhouette, proportions, markings and colours. CHANGE ONLY THE HEAD, FACE AND EXPRESSION. Use the SECOND reference image ONLY as a guide to the level of attitude and expression wanted (fierce, characterful, a strong personality, expressive eyes); do NOT copy its anatomy, pose, colours or body shape. Side view facing right, full body, one creature, centred. ")
E_ = {
"01": "Make Sprigdeer's face spirited and proud: large bright determined eyes, nostrils flared, mouth slightly open mid-call, small sharp fang tips, a confident heroic expression (still a graceful Flora deer, not aggressive).",
"02": "Make Mudhorn's face a fierce bison snarl: heavy furrowed brow, mouth open in a roar showing blunt teeth and tusk-like lower canines, burning amber eyes. KEEP the short blunt stubby horns exactly (it is a horned bison, NOT a bear).",
"03": "Make Hoodfang's face a menacing strike pose: mouth wide open showing long curved fangs and a forked tongue, glaring slit-pupil eyes with a vicious brow, venom beading on the fangs.",
"04": "Make Sailback's face fierce and predatory: mouth open showing two rows of small sharp teeth, a hooked brow ridge, bright aggressive teal eyes, a snarling lizard expression.",
"05": "Make Sparkeel's head more menacing and electric: mouth open with sharp teeth, a fierce glowing eye, a brow ridge, crackling spark between the jaws.",
"07": "Make Glimmerbat's face mischievous and fierce: mouth open in a fanged screech, large glowing arcane-blue eyes with a sharp brow, ears pinned back.",
}
for k in (sys.argv[1:] or E_):
    jf = f"beast_ph_{k}/job_expr.json"
    if os.path.exists(jf) and '"job_id"' in open(jf).read(): continue
    p = KEEP + E_[k] + " " + S + " " + A
    r = subprocess.run(["curl", "-s", "https://api.gamelabstudio.co/v1/generate/image", "--form-string", f"prompt={p}", "-F", f"images=@beast_ph_{k}/pick_a_mag.png", "-F", f"images=@director_ref/ref_{k}.png", "-F", "transparent_bg=true", "-F", "chroma_key_hex=#FF00FF", "-F", "width=1536", "-F", "height=1152", "-F", "2d=true"], capture_output=True, text=True)
    open(jf, "w").write(r.stdout); print(k, r.stdout[:150]); time.sleep(14)
