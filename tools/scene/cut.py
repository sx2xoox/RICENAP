from PIL import Image, ImageFilter
import numpy as np
# front views, same scale & feet line; keep the sheet's own cream, normalised to the page cream
for fn,cx,base,out,sc in (('full.png',264,604,'full',1.0),('bare.png',272,583,'bare',386/372*1.0)):
    a=Image.open(fn).convert('RGB'); s=int(500/sc); x0=int(cx-s/2); y0=int(base-s*.90); im=Image.new('RGB',(s,s),(243,240,232))
    c=a.crop((max(0,x0),max(0,y0),x0+s,min(756,y0+s))); im.paste(c,(max(0,-x0),max(0,-y0)))
    im=im.resize((1000,1000),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))
    A=np.asarray(im).astype(float); n=1000; y,x=np.mgrid[0:n,0:n]/(n-1.); d=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); f=np.clip(d/.05,0,1)[...,None]; f=f*f*(3-2*f)
    A=A*f+np.array([243,240,232])*(1-f); Image.fromarray(A.astype('uint8')).save(f'{out}_c.png')
