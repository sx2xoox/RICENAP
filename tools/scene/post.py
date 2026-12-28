"""lighten & warm the caught shadow (keep deep gaps dark), fade it at the frame edge"""
import sys, numpy as np, cv2
from PIL import Image
def post(a,gain=.52,gaps=False):
    a=np.asarray(a.convert('RGBA')).astype(np.float32)/255; n=a.shape[0]; rgb,al=a[...,:3],a[...,3]
    obj=np.clip((rgb.max(2)-.006)/.03,0,1)
    y,x=np.mgrid[0:n,0:n]/(n-1.); ed=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); f=np.clip(ed/.16,0,1); f=f*f*(3-2*f)
    r=max(3,int(n*.012)); k=np.ones((2*r+1,2*r+1),np.uint8); er=cv2.dilate(cv2.erode(al,k),k); deep=np.clip((er-.72)/.22,0,1); deep=cv2.GaussianBlur(deep,(0,0),r*.4)
    deep=deep*gaps; sh=np.minimum(np.clip(al-.10,0,1)/.90,.60)*gain*f; sh=sh*(1-deep)+al*.96*deep
    na=np.where(obj>=1,al,obj*al+(1-obj)*sh); base=np.array([58,44,30])/255*(1-deep[...,None])+np.array([26,24,17])/255*deep[...,None]
    c=rgb*obj[...,None]+(1-obj[...,None])*base
    return Image.fromarray((np.dstack([c,na])*255+.5).clip(0,255).astype('uint8'),'RGBA')
if __name__=='__main__':
    for f in sys.argv[1:]: post(Image.open(f)).save(f.replace('.png','_p.png'))
