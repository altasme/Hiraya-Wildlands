"""ART-ENH-01 zero-credit local enhancement probe (PROPOSED). Non-generative: relight, rim, fur grain,
local contrast, earth-tone grade. Cannot change anatomy, face or silhouette. Usage: python3 enhance_local_probe.py"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
SRC='../../../client/assets/beasts/beast_ph_02/beast_ph_02__battler.png'
im=Image.open(SRC).convert('RGBA'); S=2
im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
a=np.asarray(im).astype(np.float32)/255; rgb=a[...,:3]; al=a[...,3]
lum=rgb@np.array([.299,.587,.114],np.float32)
# pseudo-height from blurred alpha + luminance, then light from upper-left
h=ndi.gaussian_filter(al,18*S/2)*1.0+ndi.gaussian_filter(lum,6)*0.35
gy,gx=np.gradient(h); nx,ny=-gx,-gy
L=(nx*-0.6+ny*-0.8); L=L/(np.abs(L).max()+1e-6)
shade=1+0.55*L
# local contrast (unsharp on luminance)
detail=lum-ndi.gaussian_filter(lum,5*S/2)
out=rgb*shade[...,None]*(1+detail[...,None]*1.6)
# fur grain, only on body
rng=np.random.default_rng(7); g=ndi.gaussian_filter(rng.standard_normal(lum.shape),(0.6,1.6)); out*=1+0.06*g[...,None]
# rim light: warm gold-ochre on edge facing upper-left
edge=al-ndi.gaussian_filter(al,6*S/2); rim=np.clip(edge,0,1)*np.clip(L*1.5+0.3,0,1)
out+=rim[...,None]*np.array([.55,.40,.18])*1.2
# belly bounce light (teal-green earth reflection from below)
yy=np.linspace(0,1,al.shape[0])[:,None]; bounce=np.clip((yy-0.6)*2.2,0,1)*ndi.gaussian_filter(al,4)
out+=bounce[...,None]*np.array([.02,.05,.04])
# earth-element accent: lift saturation slightly, cool shadows
m=out.mean(2,keepdims=True); out=m+(out-m)*1.12
sh=np.clip(1-m*1.6,0,1); out+=sh*np.array([-.01,.0,.025])
out=np.clip(out,0,1)
res=np.dstack([out,al]); res=Image.fromarray((res*255).astype(np.uint8),'RGBA')
res.save('probe_mudhorn_local_v1.png')
b=Image.open(SRC).convert('RGBA').resize(im.size,Image.LANCZOS)
W=im.width*2+60; c=Image.new('RGBA',(W,im.height+80),(245,243,234,255))
c.paste(b,(20,60),b); c.paste(res,(im.width+40,60),res)
from PIL import ImageDraw; d=ImageDraw.Draw(c); d.text((24,20),'BEFORE (approved battler)',fill=(24,59,46,255)); d.text((im.width+44,20),'AFTER (zero-credit local probe, PROPOSED)',fill=(24,59,46,255))
c.convert('RGB').save('probe_mudhorn_compare.png')
