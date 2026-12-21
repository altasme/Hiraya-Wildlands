"""ART-ENH-02: premium enhancement pass for Beasts 01,03-08. 1 job per Beast, no retries. Run from documentation/art/enhancement/roster."""
import subprocess,sys,json
M="../../masters/"
B={
"01":("beast_ph_01__master_m3.png","a slender, graceful young deer-like creature with a leafy green foliage crest on its head and a fan of large leaves as its tail, warm tan coat with a cream chest and belly, long thin legs, dark hooves, a gentle alert eye, small fangs tips just visible, side view facing right. Flora element: keep the leaves lush, layered and clearly leaf-like with veins and light through them, no flowers added"),
"03":("beast_ph_03__master_m1.png","a reared cobra-like serpent with a broad flared hood, slate-black body with a lighter belly scale band, deep purple inner hood with sickly green edge accents, a tight coiled tail curl, alert narrowed eyes, two small fang tips, side-leaning view facing right. Keep the green and purple only on the hood edge and tail accents"),
"04":("beast_ph_04__master_m1.png","a long low lizard-like creature with a large teal sail on its back with dark vertical stripes, olive-khaki body with darker mottled spots, a long tail, small spiky crest behind the head, dark curved claws, a calm teal eye, side view facing right. Keep the sail shape and stripes"),
"05":("beast_ph_05__master_m1.png","a long slender eel-like creature floating in an open arch, slate blue body, a single long dorsal ridge and thin pectoral and tail fins, thin pale-gold and cold white-blue electric accents along the dorsal ridge and flanks, a narrowed focused eye, closed mouth with no teeth, side view facing right. Keep the electric accents thin and restrained"),
"06":("beast_ph_06__master_m1.png","a heavy tortoise-like creature with a domed shell of large overlapping copper-bronze and grey stone plates, a ridged armoured tail that curls up, thick stubby legs with blunt toes, a stern amber eye, closed straight mouth, side view facing right. Keep the plate layout and the curled tail"),
"07":("beast_ph_07__master_m1.png","a small bat-like creature in flight with wide purple wings that have cyan crystal shards on the wing edges, a cyan crystal crest on the head, large upright ears, soft fluffy chest fur, small feet, a calm cool-blue eye, side view facing right with wings spread. Keep the wing shape and crystal accents"),
"08":("beast_ph_08__master_m1.png","a plant-like creature with a stout body, a large blooming flower on its back, petals and a central core, root-like legs, leafy accents, a mild but wary eye, side view facing right. Keep the flower, the petals and the core exactly as in the reference"),
}
S="Premium hand-painted 2D collectible creature illustration, polished professional game art, richly layered texture appropriate to each material, soft form shading, warm key light from the upper left with a gentle warm rim light and cool fill shadows, depth and volume, clean readable silhouette, refined anatomy, expressive detailed eye and face."
A="Not pixel art, not 3D render, not photograph. No text, letters, logos or watermark. No gore. Not resembling any existing game mascot or franchise creature."
ids=sys.argv[1:] or list(B)
for k in ids:
    f,d=B[k]
    p=(f"Enhance the creature in the FIRST reference image into a more premium collectible-quality painting, keeping its identity exactly: same silhouette, pose, proportions, colours and distinguishing features. It is {d}. "
       "Use the SECOND reference image ONLY as an example of the target rendering quality (layered texture, rim light, depth); do NOT copy its animal, fur, moss, vines, horns or colours. Full body, one creature, centred, same framing.")
    r=subprocess.run(["curl","-s","https://api.gamelabstudio.co/v1/generate/image","--form-string",f"prompt={p} {S} {A}","-F",f"images=@{M}{f}","-F","images=@quality_ref_mudhorn_v2.png","-F","transparent_bg=true","-F","chroma_key_hex=#FF00FF","-F","width=1536","-F","height=1152","-F","2d=true"],capture_output=True,text=True)
    print(k,r.stdout[:200]); open(f"jobs_{k}.json","w").write(r.stdout)
