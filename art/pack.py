# frames -> smooth pictures with clear backgrounds, plus sheets.json saying where each one sits
# usage: pack.py PIPDIR YARNDIR OUT [names...]
import sys,os,json,math
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance
PIP,YARN,OUT=sys.argv[1:4];ONLY=sys.argv[4:];want=lambda n:not ONLY or n in ONLY
os.makedirs(OUT+'/wide',exist_ok=True);N=12
def save(i,n,q=86):
    p=f'{OUT}/{n}.webp';i.save(p,quality=q,alpha_quality=80,method=5);print(n,i.size,os.path.getsize(p)//1024,'KB',flush=True)
def light(i):  # the far right of the room is away from the lamp, so lift it
    a=np.asarray(i.convert('RGB'),'f4');t=np.clip((np.arange(a.shape[1])/a.shape[1]*500-335)/150,0,1);t=t*t*(3-2*t)
    return Image.fromarray(np.clip(a*(1+t[None,:,None]*np.array([.24,.27,.25])),0,255).astype('uint8'))
glow=lambda i:ImageEnhance.Color(i).enhance(1.12)
if want('room'):
    r=glow(light(Image.open(f'{PIP}/room.png')));k=r.width/500
    save(r.crop((round(185*k),0,round(315*k),r.height)),'room');save(r.resize((2500,1405),Image.LANCZOS),'wide/room',84)
def tint(i): a=i.getchannel('A');i=glow(i.convert('RGB'));i.putalpha(a);return i
def soft(i,e=60):  # shadows caught on the body and floor: warm, light, and faded out before the edge
    a=np.asarray(i).astype('f4');h,w=a.shape[:2];x=np.minimum(np.arange(w),np.arange(w)[::-1]);y=np.minimum(np.arange(h),np.arange(h)[::-1]);m=np.minimum.outer(np.clip(y/e,0,1),np.clip(x/e,0,1));m=m*m*(3-2*m)
    dark=np.clip((70-a[...,:3].max(2))/40,0,1)*np.clip((235-a[...,3])/30,0,1);a[...,:3]=a[...,:3]*(1-dark[...,None])+dark[...,None]*np.array([196,92,92]);a[...,3]*=1-dark+dark*m*.62
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
for n in [f'shell{k}' for k in range(12)]+'head eyes happy fl fr bow crown friend'.split():
    if want(n): i=tint(Image.open(f'{PIP}/{n}.png').convert('RGBA'));save(i if n in('eyes','happy') else soft(i),n,88)
for k in range(7):
    if want(f'ball{k}'): save(tint(Image.open(f'{PIP}/ball{k}.png').convert('RGBA')).resize((114,114),Image.LANCZOS),f'ball{k}',88)
J={}
for p,ks in(('st','in around through off'),('kn','loop tuck pull snug slide'),('co','twist slip hug'),('of','knit lift over finish'),('pu','purl_in purl_around purl_back purl_off')):
    for i,k in enumerate(ks.split()): J[k]=[f'{p}{i*N+j}' for j in range(N)]
for k in 'gather ridges hole wide edge pucker smooth bump'.split(): J[k]=[f'{k}0']
Z=4  # frame pixels per picture pixel; the scene has 3
def clean(i):  # trim the dark, jagged rim: smooth the outline, then carry the colour from just inside it outwards
    a=i.getchannel('A');k=np.asarray(a.filter(ImageFilter.MinFilter(5)),'f4')/255;c=np.asarray(i.convert('RGB'),'f4');blur=lambda x:np.asarray(Image.fromarray(x.astype('uint8')).filter(ImageFilter.GaussianBlur(2.2)),'f4')
    w=blur(k*255)/255;near=blur(c*k[...,None])/np.maximum(w,.02)[...,None];m=k[...,None]*1.0;m=np.where(w[...,None]>.03,m,1);o=Image.fromarray(np.clip(c*m+near*(1-m),0,255).astype('uint8')).convert('RGBA')
    o.putalpha(a.filter(ImageFilter.GaussianBlur(1.5)).point(lambda v:int(min(255,max(0,(v-95)*1.9)))));return o
def frame(n):
    i=clean(tint(Image.open(f'{YARN}/{n}.png').convert('RGBA')));a=i.getchannel('A')
    s=a.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.30));sh=Image.new('RGBA',i.size,(0,0,0,0));sh.paste(Image.merge('RGBA',[Image.new('L',i.size,v) for v in(150,45,80)]+[s]),(6,16));sh.alpha_composite(i);return sh
for k,v in J.items():
    if not want(k) or not all(os.path.exists(f'{YARN}/{n}.png') for n in v): continue
    f=[frame(n) for n in v];b=[q.getchannel('A').point(lambda v:255*(v>6)).getbbox() for q in f];x0,y0,x1,y1=min(q[0] for q in b),min(q[1] for q in b),max(q[2] for q in b),max(q[3] for q in b);out={}
    for name,l,r in(('wide/'+k,0,500*Z),(k,185*Z,315*Z)):
        c=(max(x0,l)//4*4,y0//4*4,min(-(-x1//4)*4,r),min(-(-y1//4)*4,281*Z));w,h=c[2]-c[0],c[3]-c[1];across=1 if len(f)==1 else 3 if w>h*1.6 else 4;rows=-(-len(f)//across)
        z=.75 if name[:4]=='wide' else 1;W,H=round(w*z),round(h*z);s=Image.new('RGBA',(W*across,H*rows),(0,0,0,0))
        for i,q in enumerate(f): s.paste(q.crop(c).resize((W,H),Image.LANCZOS) if z<1 else q.crop(c),(i%across*W,i//across*H))
        save(s,name,64);out[name]=[c[0]*3/Z-555,c[1]*3/Z,w*3/Z,h*3/Z,len(f),across]
    json.dump(out,open(f'{YARN}/{k}.json','w'))
if any(os.path.exists(f'{YARN}/{k}.json') for k in J):
    d={}
    for k in J:
        if os.path.exists(f'{YARN}/{k}.json'): d.update(json.load(open(f'{YARN}/{k}.json')))
    open(f'{OUT}/sheets.json','w').write('{\n'+',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k,v in sorted(d.items()))+'\n}\n')
