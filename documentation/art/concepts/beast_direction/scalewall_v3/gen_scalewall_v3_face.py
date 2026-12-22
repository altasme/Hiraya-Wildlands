"""Scalewall Candidate A face refinement (director approval: max 4 credits). 1 job = 1 credit. The proxy injects the key; nothing secret is printed."""
import subprocess,sys
S="Premium hand-painted 2D collectible creature illustration, polished professional game art, richly painted metal textures, warm key light from the upper left with a rim light, depth and volume."
A="Not pixel art, not 3D render, not photograph, not a humanoid robot, not an animal in armour, not furry. No text, letters, logos or watermark. Not resembling any existing game mascot or franchise creature."
BASE=("Keep the creature in the reference image EXACTLY: same heavy mechanical four-legged body, same giant segmented scorpion-like tail arching high, same three exhaust stacks on the back, same shoulder plates, gears, pistons, legs, pose, proportions, outline and colours (steel grey and dark steel dominant, brass trim, only small restrained burnt-orange glows). "
"CHANGE ONLY THE HEAD AND FACE: make it larger and far more expressive, memorable and readable at small size, still clearly a machine. ")
V={"1":"A broad heavy bulldog-like steel head with a thick overhanging brow plate casting a stern angry shadow, a single bright round amber eye under the brow with a visible pupil ring, a wide blunt muzzle with a heavy underbite jaw plate and two short brass tusk-like teeth, riveted cheek plates, small vent grille nostrils.",
"2":"A bold hammerhead-style steel head, wide and angular, with two eyes of glowing amber lenses set under a thick visor-brow in a fierce scowl, a blunt ram-like snout with a ridged brass crest on top, a heavy clamping jaw with square brass teeth, piston cheeks."}
for k in (sys.argv[1:] or V):
    p=BASE+V[k]+" Side view facing right, full body, one creature, centred. "+S+" "+A
    r=subprocess.run(["curl","-s","https://api.gamelabstudio.co/v1/generate/image","--form-string",f"prompt={p}","-F","images=@ref_p1_mag.png","-F","transparent_bg=true","-F","chroma_key_hex=#FF00FF","-F","width=1536","-F","height=1152","-F","2d=true"],capture_output=True,text=True)
    open(f"jobface_{k}.json","w").write(r.stdout); print(k,r.stdout[:200])
