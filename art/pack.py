# Packs rendered frames into strips with one shared palette. One art pixel is 3 CSS pixels.
# usage: pack.py PIPFRAMES YARNFRAMES OUT [names...]
import os,sys,numpy as np
from PIL import Image,ImageEnhance,ImageFilter
PF,YF,OUT=sys.argv[1:4];ONLY=set(sys.argv[4:]);os.makedirs(OUT+'/wide',exist_ok=True)
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],'f4')/16-.47
def pip(n):
    i=Image.open(f'{PF}/{n}.png').convert('RGB');i=i.resize((i.width//3,round(i.height/3)),Image.LANCZOS)
    if n.startswith('homewide'):  # the far right of the room is away from the lamp, so lift it
        a=np.asarray(i,'f4');t=np.clip((np.arange(500)-335)/150,0,1);t=t*t*(3-2*t);i=Image.fromarray(np.clip(a*(1+t[None,:,None]*np.array([.24,.27,.25])),0,255).astype('uint8'))
    return ImageEnhance.Color(i).enhance(1.12)
def yarn(n):
    a=np.asarray(photo(n),'f4');R,Gr,Bl=a[...,0],a[...,1],a[...,2];step=lambda x,lo,hi:np.clip((x-lo)/(hi-lo),0,1)
    # tint only the wall, to the same warm pink as Pip's room
    w=step(R,150,175)*step(R-Gr,6,14)*step(86-(R-Gr),0,18)*step(Bl-Gr,-6,0)*step(R-Bl,0,8);d=(R-Gr)-34
    wall=np.stack([R*1.0+(255-R)*.80,Gr*.985-d*.9-6,Bl*.985-d*.7-5],-1);return Image.fromarray(np.clip(a+(wall-a)*w[...,None],0,255).astype('uint8'))
def photo(n): return ImageEnhance.Contrast(ImageEnhance.Color(Image.open(f'{YF}/{n}.png').convert('RGB')).enhance(1.2)).enhance(1.03)
def quant(ims,n):
    m=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)),ims[0].getpixel((3,3)));x=0
    for i in ims: m.paste(i,(x,0));x+=i.width
    q=m.quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=3);return np.array(q.getpalette()[:n*3],'f4').reshape(-1,3)
home=pip('homewide_0');mid=home.crop((185,80,315,190))
PIP=np.vstack([quant([home],60),quant([mid.crop((20,20,112,100))],90),quant([pip('friend_0'),pip('crown_0')],40),np.array([(255,255,255),(43,15,30),(94,15,43)],'f4')])
YARN=None
def pix(im,pal,ox=0,oy=0,amp=6):
    a=np.asarray(im,'f4');h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];a=(a+B[(y+oy)%4,(x+ox)%4][...,None]*amp).reshape(-1,3);W=np.array([.9,1.2,.8],'f4');o=np.empty(len(a),'i4')
    for i in range(0,len(a),20000): o[i:i+20000]=((((a[i:i+20000,None]-pal[None])*W)**2).sum(-1)).argmin(1)
    return Image.fromarray(pal[o].reshape(h,w,3).round().astype('uint8'))
def save(fr,name):
    w,h=fr[0].size;m=Image.new(fr[0].mode,(w*len(fr),h))
    for i,f in enumerate(fr): m.paste(f,(i*w,0))
    m.save(f'{OUT}/{name}.webp',lossless=True,quality=90,method=4);print(name,m.size,os.path.getsize(f'{OUT}/{name}.webp')//1024,'KB',flush=True)
want=lambda n:not ONLY or n in ONLY
X0,X1=185,315  # the phone's part of a wide picture
if want('home'):
    f=[pix(pip(f'homewide_{i}'),PIP,-X0) for i in range(12)];save(f,'wide/home');save([i.crop((X0,0,X1,281)) for i in f],'home')
# drawn on clear wherever they match the room, so no edges show
for n,(x,y),cut in [(f'shell{k}',(12,86),9) for k in range(11)]+[('blink',(74,96),30),('crown',(74,96),16),('friend',(74,150),20)]:
    if not want(n): continue
    fr=[]
    for i in range(12):
        a=pip(f'{n}_{i}');b=pip(f'homewide_{i}').crop((X0+x,y,X0+x+a.width,y+a.height));d=np.abs(np.asarray(a,'f4')-np.asarray(b,'f4')).max(2)
        if n=='friend': c=np.asarray(a,'f4');d[(c[...,0]-c[...,2]>8)&(np.arange(a.height)[:,None]>34)&(d<70)]=0  # leave out its soft shadow
        m=Image.fromarray(((d>cut)*255).astype('uint8')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(3));f=pix(a,PIP,x,y).convert('RGBA');f.putalpha(m);fr.append(f)
    save(fr,n)
J={}
for p,ks in(('st','in around through off'),('kn','loop tuck pull snug slide'),('co','twist slip hug'),('of','knit lift over finish'),('pu','purl_in purl_around purl_back purl_off')):
    for i,k in enumerate(ks.split()): J[k]=[f'{p}{i*8+j}' for j in range(8)]
for k in 'gather ridges hole wide edge pucker smooth bump'.split(): J[k]=[f'{k}{j}' for j in range(8)]
if any(want(k) for k in J): YARN=np.vstack([quant([yarn(k) for k in('st15','kn30','gather0','of31','pu20','bump0')],110),quant([yarn('gather0').crop((230,85,315,150)),yarn('pu3').crop((230,85,315,150))],60),np.array([(255,255,255),(94,15,43)],'f4')])
for k,v in J.items():
    if want(k): f=[pix(yarn(i),YARN,-X0) for i in v];save(f,'wide/'+k);save([i.crop((X0,0,X1,281)) for i in f],k)
