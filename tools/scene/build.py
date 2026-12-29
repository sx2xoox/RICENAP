import os,sys,glob
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from post import post
from PIL import Image
F='final/'; R='../../assets/'
def fresh(s,d): return os.path.exists(s) and (not os.path.exists(d) or os.path.getmtime(d)<os.path.getmtime(s))
def ok(p):
    try: Image.open(p).load(); return True
    except Exception: return False
from beats import QUARTERS,quarter
names=sorted(['%03d'%i for i in range(100)]+['%03dh'%i for i in [*range(14,30),*range(41,70),13,73,85]]+[quarter(f) for f in QUARTERS])  # main.js의 beats와 같은 순서
for n,nm in enumerate(names):
    p=F+'f'+nm+'.png'; i='%03d'%n
    if fresh(p,R+f'scene/d/{i}.webp') and ok(p):
        q=post(Image.open(p),gaps=42<=int(nm[:3])<=57); q.resize((640,640),3).save(R+f'scene/m/{i}.webp',quality=68,alpha_quality=85,method=6); q.save(R+f'scene/d/{i}.webp',quality=82,alpha_quality=100,method=4)
for p in sorted(glob.glob(F+'r*.png')):
    i='%03d'%int(os.path.basename(p)[1:3])
    if fresh(p,R+f'spin/d/{i}.webp') and ok(p): q=post(Image.open(p)); q.resize((800,800),3).save(R+f'spin/d/{i}.webp',quality=84,alpha_quality=100,method=4); q.resize((540,540),3).save(R+f'spin/m/{i}.webp',quality=72,alpha_quality=85,method=6)
for p in sorted(glob.glob(F+'c-*.png')):   # 조합기 파츠
    n=os.path.basename(p)[2:-4]
    if fresh(p,R+f'combo/{n}.webp') and ok(p): a=Image.open(p).convert('RGBA'); (a if n.startswith('top-') else post(a)).save(R+f'combo/{n}.webp',quality=80,alpha_quality=95,method=6)
for s,d,box in (('f000','s1',0),('f033','s2',0),('f058','s3',0),('f099','s4',0)):
    if fresh(F+s+'.png',R+f'stills/{d}.webp'): post(Image.open(F+s+'.png')).resize((640,640),3).save(R+f'stills/{d}.webp',quality=82)
for s,d in (('sleep','sleep'),('f099','awake')):
    if fresh(F+s+'.png',R+f'stills/{d}.webp'): post(Image.open(F+s+'.png')).save(R+f'stills/{d}.webp',quality=84)
for s,d,c in (('mrice','rice',(243,240,232,255)),('mgim','gim',(35,38,27,255)),('megg','egg',(246,191,63,255))):
    if fresh(F+s+'.png',R+f'stills/{d}.webp'):
        a=Image.open(F+s+'.png'); 
        if d=='egg':
            from post import post as P; a=a.convert('RGBA')
        b=Image.new('RGBA',a.size,c); b.alpha_composite(a.convert('RGBA')); b.convert('RGB').save(R+f'stills/{d}.webp',quality=84)
for d in ('full','bare'):
    if not os.path.exists(R+f'stills/{d}.webp'): Image.open(d+'_c.png').save(R+f'stills/{d}.webp',quality=88)
if not os.path.exists(R+'stills/icon.png') and os.path.exists(F+'f099.png'):
    q=Image.open(F+'f099.png').convert('RGBA'); a=q.split()[3].point(lambda v:255 if v>250 else 0); q.putalpha(a); q.crop((90,120,910,940)).resize((96,96),3).save(R+'stills/icon.png')
print(len(glob.glob(R+'scene/d/*')),len(glob.glob(R+'spin/*')),os.listdir(R+'stills'))
