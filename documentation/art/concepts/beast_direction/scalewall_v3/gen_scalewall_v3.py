"""Scalewall exaggerated-direction candidates (director authorisation: exaggerated Beast art redesign). 1 job = 1 credit. Never prints credentials; the proxy injects the key."""
import subprocess,sys,json
S="Premium hand-painted 2D collectible creature illustration, polished professional game art, bold readable silhouette, richly painted metal textures, warm key light from the upper left with a rim light, depth and volume."
A="Not pixel art, not 3D render, not photograph, not a humanoid robot, not an animal in armour, not furry. No text, letters, logos or watermark. Not resembling any existing game mascot or franchise creature."
BASE=("Redesign the creature in the reference image as a bolder, MORE EXAGGERATED version, keeping its identity: a heavy defensive four-legged MECHANICAL beast (Mecha element), constructed machine, steel-grey and dark-steel dominant, brass gears and trim, orange used ONLY as a small accent on joints and energy cores, stern expressive angular mechanical face with a heavy brow plate and one strong eye, riveted layered plates, pistons, segmented tail. Side view facing right, full body, one creature, centred. ")
V={
"A":"EXAGGERATION A, 'siege engine': an enormous forward-weighted front half with huge slab shoulder plates, small low hindquarters, a tall upright exhaust stack and two tall piston towers rising from the back so the outline is stepped and jagged on top, a long tail arching high over the body ending in a heavy mallet block, short thick pillar legs.",
"B":"EXAGGERATION B, 'bulwark': a very low wide wedge-shaped body dominated by one giant angled shield-plate wall across the front like a ram prow, massive oversized forearms with huge claw-like clamps, a small head peeking over the shield, a very long segmented tail trailing low and straight behind with a spiked end, flat stepped top.",
"C":"EXAGGERATION C, 'walking cannon': a tall narrow barrel-chested body on long thick jointed piston legs with big round knee joints, a big cannon-like barrel and flywheel gear mounted on the back pointing up and back, a heavy blocky head on a short neck, a tail made of three large spiked rings, sharply different from a furry round animal.",
}
for k in (sys.argv[1:] or V):
    p=BASE+V[k]+" Keep the steel palette and gear construction of the reference but change the proportions and silhouette dramatically. "+S+" "+A
    r=subprocess.run(["curl","-s","https://api.gamelabstudio.co/v1/generate/image","--form-string",f"prompt={p}","-F","images=@ref_v2_mag.png","-F","transparent_bg=true","-F","chroma_key_hex=#FF00FF","-F","width=1536","-F","height=1152","-F","2d=true"],capture_output=True,text=True)
    open(f"job_{k}.json","w").write(r.stdout); print(k,r.stdout[:200])
