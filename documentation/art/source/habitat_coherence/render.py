import json, os, sys
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))+"/"; R=os.path.abspath(H+"../../../../")+"/"
d=json.load(open(R+"client/data/world_ph__art_layer_v2.json"))
def load(dirn,name): return Image.open(dirn+"world_ph__"+name+".png").convert("RGBA")
def render(dirn, tx0, ty0, tw=17, th=9):
    ter=load(dirn,"terrain_atlas"); ov=load(dirn,"overlay_atlas"); pr=load(dirn,"props_atlas"); T=64
    im=Image.new("RGBA",(tw*T,th*T),(0,0,0,255))
    for y in range(th):
        for x in range(tw):
            wx,wy=tx0+x,ty0+y; i=d['ground'][wy][wx]; c,r=i%8,i//8
            im.alpha_composite(ter.crop((c*68+2,r*68+2,c*68+66,r*68+66)),(x*T,y*T))
            for o in d['overlays'].get(f"{wx},{wy}",[]):
                c,r=o%16,o//16; im.alpha_composite(ov.crop((c*68+2,r*68+2,c*68+66,r*68+66)),(x*T,y*T))
    items=[]
    for p in d['props']:
        f=d['props_atlas']['frames'][p['id']]; items.append((p['y'],'p',p,f))
    for l in d['landmarks']:
        if l['id'] in ('eel_pool','glimmer_hollow','footbridge','cave_gate_closed'): items.append((l.get('sort_y') or l['y'],'l',l,None))
    for _,k,p,f in sorted(items,key=lambda t:(0 if (t[1]=='l' and t[2].get('layer')=='decal') else 1,t[0])):
        if k=='p': spr=pr.crop((f['x'],f['y'],f['x']+f['w'],f['y']+f['h'])); px,py=p['x']-f['anchor'][0]-tx0*T,p['y']-f['anchor'][1]-ty0*T
        else: spr=load(dirn,p['file'][len('world_ph__'):-4]); px,py=p['x']-tx0*T,p['y']-ty0*T
        if px+spr.width>0 and py+spr.height>0 and px<tw*T and py<th*T: im.alpha_composite(spr,(px,py)) if px>=0 and py>=0 and px+spr.width<=tw*T and py+spr.height<=th*T else im.paste(spr,(px,py),spr)
    return im.convert("RGB")
views={"dense_forest":(18,30),"river":(78,34),"glimmer_hollow":(40,0),"cave_gate_hub_edge":(38,18)}
if __name__=="__main__":
    for n,(x,y) in views.items():
        a=render(H+"before/",x,y); b=render(H+"after/",x,y); o=Image.new("RGB",(a.width*2+12,a.height),(255,255,255)); o.paste(a,(0,0)); o.paste(b,(a.width+12,0)); o.save(H+f"ba_{n}.png")   # copy to documentation/art/overworld/habitat_coherence/; print(n,o.size)
