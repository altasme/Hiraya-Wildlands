import sys,numpy as np
from PIL import Image
M={ # Machado 2009, severity 1.0
'protanopia':[[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
'deuteranopia':[[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
'tritanopia':[[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]]}
def lin(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def enc(c): c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)*255
src,out=sys.argv[1],sys.argv[2]
im=np.asarray(Image.open(src).convert('RGB')).astype(float)
l=lin(im)
tiles=[Image.open(src).convert('RGB')]
for n,m in M.items():
    r=enc(l@np.array(m).T).astype('uint8'); tiles.append(Image.fromarray(r))
w,h=tiles[0].size
# crop the left player half (badges) and tile 2x2
crop=(0,180,w//2+100,h-180)
ts=[t.crop(crop) for t in tiles]
cw,ch=ts[0].size
sheet=Image.new('RGB',(cw*2,ch*2))
for i,t in enumerate(ts): sheet.paste(t,((i%2)*cw,(i//2)*ch))
sheet.save(out)
