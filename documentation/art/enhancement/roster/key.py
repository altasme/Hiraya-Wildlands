import sys,numpy as np
from PIL import Image
from scipy import ndimage as ndi
def key(src,dst):
    b=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32);r,g,bl=b[...,0],b[...,1],b[...,2]
    d=np.sqrt((r-255)**2+g**2+(bl-255)**2);a=np.clip((d-55)/80,0,1);body=a>0.5
    lab,n=ndi.label(body);sz=ndi.sum(body,lab,range(1,n+1));keep=lab==(1+int(np.argmax(sz)))
    a=a*ndi.binary_dilation(keep,iterations=2);af=ndi.gaussian_filter(a,0.6)
    rgb=b[...,:3].copy();ex=np.clip((r+bl)/2-g-25,0,None)*(af<0.99);rgb[...,0]-=ex*.6;rgb[...,2]-=ex*.6
    im=Image.fromarray(np.dstack([np.clip(rgb,0,255),af*255]).astype(np.uint8),'RGBA');im=im.crop(im.getbbox());im.save(dst);return im
if __name__=='__main__': key(sys.argv[1],sys.argv[2])
