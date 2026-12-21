import subprocess, json, sys, time, os
S2="Stylised hand-painted 2D game illustration in a simple storybook painting style, large simplified shapes, limited harmonious palette, soft painterly edges with a clean readable outline of shape, flat-ish painted light and shadow in a few clear value steps, minimal fine detail, warm key light from the upper left with cool fill shadows, bold silhouette, original design. Gentle, charming, approachable expression with expressive proportionate eyes; not a baby mascot, not realistic. Simple shapes like a children's storybook illustration, large flat-ish painted areas."
A2="Not pixel art, not 3D render, not photograph, not flat vector. No text, letters, runes, logos or watermark. No skull, gore or horror. No ball or capsule shapes. Not resembling any existing game mascot or franchise creature. No realistic photographic detail, no micro texture, no busy details, no bloom or lens effects."

R={
"06":("PH_Scalewall","a sturdy quadruped fantasy creature inspired by a pangolin, Mecha element: a low heavy body with a smooth domed back covered in a few large simple overlapping warm-grey and bronze metal plates (about a dozen big plates, no tiny rivets, no fine detail), stout four legs with rounded blunt feet, small gentle head with large friendly eyes, short thick tail. Strong defensive silhouette: wide, low, planted, like a little armoured shield on legs. Not a dinosaur, not a robot, not a ball, not an armadillo",
 ["Side view facing right, standing planted on four stout legs, head lowered and slightly forward, domed plated back, thick tail resting low.","Side view facing right, braced defensive stance, front legs wide, head tucked low behind the dome, tail curled up behind.","Side view facing right, walking forward on four stout legs, head up and curious, dome of plates smooth and rounded."],(1024,768)),
"08":("PH_Stinkbloom","a charming plant creature: a big five-lobed red-orange flower with a few soft cream spots on each petal, a smooth round cream botanical centre disc with small soft dots like a real flower (flat, closed, NO opening, NO mouth, NO teeth, NO spikes, NO hole), on a thick green stalk neck with a leaf collar, two vine arms, short root legs; large friendly eyes are NOT on the flower; keep the face off the bloom. Expressive through posture only",
 ["Side view facing right, bloom tilted forward like a curious head on a thick stalk, short root legs planted wide, vine arms hanging.","Side view facing right, bloom upright and wide like a big dish, stalk short and sturdy, vine arms raised a little.","Side view facing right, bloom slightly bowed like a shy greeting, root legs mid-step, vine arms swinging."],(768,768)),
}
import sys
ids=sys.argv[1:]
for i in ids:
    name,desc,vs,(w,h)=R[i]
    for k,v in enumerate(vs):
        out=f"rr/{i}_R{k+1}"
        if os.path.exists(out+".json"): continue
        prompt=f"{v} {desc}. Full body, one creature, centred. {S2} {A2}"
        key="#00FFFF" if i=="08" else "#FF00FF"
        r=subprocess.run(["curl","-s","https://api.gamelabstudio.co/v1/generate/image","-F",f"prompt={prompt}","-F","transparent_bg=true","-F",f"chroma_key_hex={key}","-F",f"width={w}","-F",f"height={h}","-F","2d=true"],capture_output=True,text=True)
        open(out+".json","w").write(r.stdout); print(out,r.stdout[:150],flush=True)
