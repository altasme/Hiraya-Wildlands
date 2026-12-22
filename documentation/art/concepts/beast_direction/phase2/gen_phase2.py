"""Phase 2 (director authorisation: exaggerated redesign of the seven remaining Beasts; total budget 185, Scalewall used 5). 1 job = 1 credit. Reference = the approved battler on magenta (originals untouched).
Usage: gen_phase2.py <beast ids...> [--variant a|b|c]. Writes job_<beast>_<variant>.json; the proxy injects the key, nothing secret is printed."""
import subprocess, sys, json, os
S = "Premium hand-painted 2D collectible creature illustration, polished professional game art, bold readable silhouette, richly painted textures with strong material definition, warm key light from the upper left with a rim light, depth and volume, clean cut silhouette."
A = "Not pixel art, not 3D render, not photograph, no text, letters, logos or watermark, no gore, not resembling any existing game mascot or franchise creature, not a variation of another creature in the roster."
KEEP = "Keep the SAME species and identity as the reference image (same creature type, element look, personality and colour palette family), but redesign it with EXAGGERATED, memorable proportions and a much stronger, more distinctive silhouette, a more expressive face, and bolder material definition. Side view facing right, full body, one creature, centred. "
B = {
"01": ("Sprigdeer, a graceful young leaf-crowned deer (Flora): warm tan coat, cream chest, leafy foliage crest and a fan of leaves as tail, gentle alert personality, slender.", {
  "a": "EXAGGERATION a, 'canopy crest': very long slender legs and neck, a huge sweeping crest of layered leaves rising high above the head like a canopy, a giant leaf-fan tail as large as the body, large kind expressive eyes, delicate hooves.",
  "b": "EXAGGERATION b, 'blossom antlers': branching bark-textured antlers that grow leaves and a few pale blossoms, thick sturdy bark-like forelegs, a big fluffy cream chest ruff, an oversized single leaf-fan tail, a lively bright eye.",
  "c": "EXAGGERATION c, 'sprinter': a lean low-forward bounding pose with long stretched legs, sleek swept-back leaf mane flowing like wind, a long trailing ribbon of leaves for a tail, bold painted bark-stripe markings, confident eye."}),
"02": ("Mudhorn, a heavy bison-like earth beast (Terra): thick short legs, SHORT BLUNT stubby horns (keep horns, not a bear), a mud-and-stone mound on the shoulders, pale chest ruff, brown fur, stern face.", {
  "a": "EXAGGERATION a, 'boulder shoulders': an enormous mountainous shoulder hump of stacked boulders and moss, a very large front half and smaller hindquarters, thick short blunt horns with heavy ridged bosses, huge ridged rock hooves, stern brow.",
  "b": "EXAGGERATION b, 'ram boss': a massive broad skull with a big thick rock-hard horn boss and short heavy curved blunt horns, a huge shaggy mane flowing over the shoulders, a rocky back ridge, small hind end, fierce stubborn face.",
  "c": "EXAGGERATION c, 'living cliff': a wide low powerful body with layered stone plates on the back and flanks growing out of the fur, glowing cracks of amber in the stone, big stone-capped hooves, short blunt horns, grumpy heavy-lidded eyes."}),
"03": ("Hoodfang, a reared cobra-like serpent (Venom): slate-black body, deep purple hood with sickly green edge, two fang tips, narrowed alert eyes.", {
  "a": "EXAGGERATION a, 'grand hood': an enormous flared hood wider than the body with big glowing eye-spot patterns and a ragged scalloped green-edged rim, very thin tall neck, long curved dripping fangs.",
  "b": "EXAGGERATION b, 'thorn coil': a tall S-curved body with bone-spike ridges along the spine, a spiked crown-like hood, a long barbed tail whip curling up, glowing green venom sacs at the jaw, wide fangs, cruel eyes.",
  "c": "EXAGGERATION c, 'cloak serpent': a hood like a tattered hanging cloak with deep ribs and tassel-like tendrils, a wide head with huge curved fangs, swirling coils piled up like a tower, a sinister grin."}),
"04": ("Sailback, a long low lizard-like creature (Aqua): large teal sail with dark vertical stripes on the back, olive-khaki mottled body, long tail, spiky crest, curved dark claws, calm teal eye.", {
  "a": "EXAGGERATION a, 'giant sail': an enormous glassy teal sail taller than the body with bold dark stripes and translucent membrane, a long lean body, huge webbed claws, a ribbon-like long tail with a fin, a bright confident eye.",
  "b": "EXAGGERATION b, 'river drake': a long sinuous crocodile-like body with a toothy snout, a tall fin-ridged sail running from head to tail tip, big frilled gills at the neck, powerful clawed forelimbs, glistening wet scales.",
  "c": "EXAGGERATION c, 'tide runner': a sleek low sprinting pose with a swept-back sail like a sail boat, a frilled neck collar, long powerful hind legs, a big paddle-fin tail, bold teal and cream markings."}),
"05": ("Sparkeel, a long slender eel-like creature (Volt): slate-blue body, dorsal ridge, thin fins, pale-gold and cold white-blue electric accents, narrowed focused eye.", {
  "a": "EXAGGERATION a, 'lightning body': a zigzag lightning-bolt shaped body with sharp angular bends, a jagged dorsal crest of electric blades, a big head with a pointed crown, crackling white-blue arcs, a fierce focused eye.",
  "b": "EXAGGERATION b, 'storm coil': a thick coiled spiral body with a huge ribbon-like dorsal fin and long flowing whisker-tendrils, glowing electrode nodes along the flank, a broad expressive head with a spark crest.",
  "c": "EXAGGERATION c, 'thunder serpent': a big armoured head with two curved tusks and spark horns, wide fan-like pectoral fins like wings, a high arched body ending in a tail fork crackling with electricity."}),
"07": ("Glimmerbat, a small bat-like creature in flight (Arcane): wide purple wings with cyan crystal shards on the wing edges, cyan crystal crest, large upright ears, fluffy chest fur, calm cool-blue eye.", {
  "a": "EXAGGERATION a, 'crystal wings': enormous wings whose finger bones end in huge glowing cyan crystal spears, a large crystal crown, huge ears, a tiny fluffy body, a bright knowing eye.",
  "b": "EXAGGERATION b, 'moon moth bat': giant rounded petal-like wings with glowing arcane rune-like crystal patterns, huge ears with crystal tips, a big fluffy white-purple chest ruff, a tail ending in a crystal teardrop, a mischievous eye.",
  "c": "EXAGGERATION c, 'star diver': a diving swept-back pose with very long narrow wings trailing crystal shards like a comet tail, a large pointed crystal horn on the forehead, oversized glowing eyes, a streamlined body."}),
"08": ("Stinkbloom, a faceless plant creature (Flora): stout body, a large blooming orange flower with spotted petals on top, root-like legs, leafy accents, a mild but wary posture. Keep it FACELESS (no eyes or mouth).", {
  "a": "EXAGGERATION a, 'giant bloom': an immense layered flower with huge ruffled spotted petals taller than the body, a thick bulb stem, big gnarled root legs, spore pods hanging from the petals, faceless.",
  "b": "EXAGGERATION b, 'spore tower': a tall twisting bulbous body with swollen spore sacs and drooping vine arms, a flower on top with a long frilled collar, big knobby root feet, faceless, a visible puff of greenish spores.",
  "c": "EXAGGERATION c, 'bulb brute': a fat round bulb body with thick short stubby root legs and big leafy hands, a wide flat-topped flower with a bulging pistil core, strong colourful spotted petals, faceless, wary squat stance."}),
}
args = [x for x in sys.argv[1:] if not x.startswith("--")]; only = None
if "--variant" in sys.argv: only = sys.argv[sys.argv.index("--variant")+1]
for k in args:
    desc, V = B[k]
    for v, t in V.items():
        if only and v != only: continue
        jf = f"beast_ph_{k}/job_{v}.json"
        if os.path.exists(jf) and '"job_id"' in open(jf).read(): continue   # never re-submit a job that already debited a credit
        p = f"The reference image shows {desc} " + KEEP + t + " " + S + " " + A
        r = subprocess.run(["curl", "-s", "https://api.gamelabstudio.co/v1/generate/image", "--form-string", f"prompt={p}", "-F", f"images=@ref_{k.zfill(2)}_mag.png", "-F", "transparent_bg=true", "-F", "chroma_key_hex=#FF00FF", "-F", "width=1536", "-F", "height=1152", "-F", "2d=true"], capture_output=True, text=True)
        os.makedirs(f"beast_ph_{k}", exist_ok=True); open(f"beast_ph_{k}/job_{v}.json", "w").write(r.stdout); print(k, v, r.stdout[:160]); import time; time.sleep(12)
