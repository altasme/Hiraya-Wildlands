import subprocess,sys
base=("Enhance the creature in the FIRST reference image (the approved design) using the rendering quality and direction of the SECOND reference image. "
"Keep the first image's identity and bulk exactly: heavy, broad, powerful bison-like body, thick short legs, the same short BLUNT stubby horns (do not lengthen, thin or curve them), the mud-and-stone shoulder mound, pale chest ruff, small pink ear, brown palette, side view facing right, same proportions and pose. "
"Take from the second image: richly layered fur with flowing tufts, warm orange-gold rim light, ridged rock-textured hooves, fur markings, small vines with leaves and moss on the mound as earth-element accents, a stern intelligent eye. Full body, one creature, centred.")
S="Premium hand-painted 2D collectible creature illustration, polished professional game art, soft form shading, depth and volume, clean readable silhouette."
A="Not pixel art, not 3D render, not photograph. No text, letters, logos or watermark. No gore. Not resembling any existing game mascot or franchise creature."
r=subprocess.run(["curl","-s","https://api.gamelabstudio.co/v1/generate/image","--form-string",f"prompt={base} {S} {A}","-F","images=@ref.png","-F","images=@direction_ref.png","-F","transparent_bg=true","-F","chroma_key_hex=#FF00FF","-F","width=1536","-F","height=1152","-F","2d=true"],capture_output=True,text=True)
print(r.stdout[:300])
