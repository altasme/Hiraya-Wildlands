import subprocess, json, sys, time, os
S2="Stylised hand-painted 2D game illustration in a simple storybook painting style, large simplified shapes, limited harmonious palette, soft painterly edges with a clean readable outline of shape, flat-ish painted light and shadow in a few clear value steps, minimal fine detail, warm key light from the upper left with cool fill shadows, bold silhouette, original design. Gentle, charming, approachable expression with expressive proportionate eyes; not a baby mascot, not realistic."
A2="Not pixel art, not 3D render, not photograph, not flat vector. No text, letters, runes, logos or watermark. No skull, gore or horror. No ball or capsule shapes. Not resembling any existing game mascot or franchise creature. No realistic photographic detail, no micro texture, no busy details, no bloom or lens effects."
B={
"02":("PH_Mudhorn","low wide heavy young tamaraw-like buffalo creature, Terra element, clay and umber body with small stones and mud clumps on the shoulder hump, short V-shaped horns, calm stubborn friendly face",
 ["Side view facing right, standing low and broad, head level with the heavy shoulder hump, tail down.","Side view facing right, head lowered in a charging stance, hump high, front hoof raised.","Three-quarter side view facing right, sitting back on haunches like a resting ox, horns tilted, hump rounded."],(1024,768)),
"03":("PH_Hoodfang","reared cobra-like snake creature, Venom element, dark slate body with sickly green and deep purple accents on the hood edge only, tapering coiled tail, no skull or face markings on the hood, alert but gentle face",
 ["Side view facing right, tall S-curve reared with a wide flared hood and a tight tail coil at the base.","Side view facing right, low swaying wave with the head raised and a narrow hood half flared, long tail trailing left.","Side view facing right, spiral stacked coil with the head on top and a broad round hood."],(768,768)),
"04":("PH_Sailback","small sailfin-lizard-like creature, Aqua element, teal and deep-blue tall dorsal sail with a wet sheen, sandy olive body, long tail, friendly curious face",
 ["Side view facing right, low crouching body, tall sail fanned open, long tail extended behind and curled up at the tip.","Side view facing right, rearing up on hind legs, sail high and narrow, tail as a counterbalance.","Side view facing right, flat stalking stance with sail folded low, tail in an S-curve."],(1024,768)),
"05":("PH_Sparkeel","floating eel-like creature, Volt element, slate blue body with pale gold and cold white-blue energy accents along a single long dorsal ridge, small gentle head, small pectoral fins",
 ["Side view facing right, body in an open arch ring floating off the ground, head curled down at one end.","Side view facing right, long loose S-wave floating horizontally, head raised.","Side view facing right, rising vertical spiral with the head on top."],(1024,768)),
"06":("PH_Scalewall","pangolin-like creature with overlapping riveted metal plates (Mecha element), warm grey steel and bronze plates, small gentle head, strong forelimbs, long heavy tail; must NOT read as a ball, armadillo or robot",
 ["Side view facing right, domed plated back, head lowered and small, long heavy tail dragging left.","Side view facing right, standing semi-upright on hind legs with the plated back sloping and forelimbs lifted, tail as a prop.","Side view facing right, walking low with a long flat plated back and a tail that curls up at the end."],(1024,768)),
"07":("PH_Glimmerbat","cave fruit-bat-like creature, Arcane element, deep indigo and violet body with cool cyan crystal crest and small cyan glints on the wings, gentle calm face, no red eyes, no fangs, hooked wing thumbs",
 ["Side view facing right, hovering with wings spread wide and raised in a broad V, crystal crest on the head.","Side view facing right, wings half folded down like a cloak, perched hanging forward, crest tilted.","Front three-quarter view turned right, wings spread wide and flat like a kite, feet dangling."],(1024,768)),
"08":("PH_Stinkbloom","giant five-lobed rafflesia-like flower creature, Flora element, deep red-orange spotted petals with a cream mottled centre, thick green stalk neck with a leaf collar, two vine arms, short root legs; friendly, not a carnivorous monster, no teeth",
 ["Side view facing right, huge bloom tilted forward on a thick stalk, short root legs planted wide, vine arms hanging.","Side view facing right, bloom upright and wide like a round dish, stalk short, vine arms raised.","Side view facing right, bloom slightly drooped like a bowing head, long curved stalk, root legs mid-step."],(768,768)),
}
ids=sys.argv[1:] or list(B)
for i in ids:
    name,desc,vs,(w,h)=B[i]
    for k,v in enumerate(vs):
        out=f"{i}_T{k+1}"
        if os.path.exists(out+".json"): continue
        prompt=f"{v} {desc}. Full body, one creature, centred. {S2} {A2}"
        r=subprocess.run(["curl","-s","https://api.gamelabstudio.co/v1/generate/image","-F",f"prompt={prompt}","-F","transparent_bg=true","-F","chroma_key_hex=#FF00FF","-F",f"width={w}","-F",f"height={h}","-F","2d=true"],capture_output=True,text=True)
        open(out+".json","w").write(r.stdout); print(out,r.stdout[:160],flush=True)
