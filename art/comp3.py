from pix import *
import glob,os,json
o=lambda f:Image.open('a/'+f+'.png').convert('RGB')
ref=[o('home0'),o('st15'),o('st31'),o('gather0') if os.path.exists('a/gather0.png') else o('st0'),o('eye3')]
pal=palette(ref,58);ex=[(255,255,255),(94,15,43),(60,8,28),(255,240,238),(150,86,48),(244,190,150)]
pal=np.vstack([pal,ex])
def strip(name,files,ox=0,oy=0):
    f=[pix(o(k),pal,6,ox,oy) for k in files];w,h=f[0].size;m=Image.new('RGB',(w*len(f),h))
    for i,x in enumerate(f): m.paste(x.convert('RGB'),(i*w,0))
    m.save(f'a/s_{name}.webp',lossless=True,quality=90,method=4);print(name,m.size,os.path.getsize(f'a/s_{name}.webp')//1024,'KB')
import sys
want=sys.argv[1:]
J=dict(home=([f'home{i}' for i in range(12)],0,0),eye=([f'eye{i}' for i in range(12)],147,140))
for k in range(8): J[f'sh{k}']=([f'sh{k}_{i}' for i in range(12)],24,146)
for i,k in enumerate(['in','around','through','off']): J[k]=([f'st{i*8+j}' for j in range(8)],0,0)
for k in ['gather','ridges','hole','wide']: J[k]=([f'{k}{j}' for j in range(8)],0,0)
for k,(f,x,y) in J.items():
    if all(os.path.exists(f'a/{q}.png') for q in f): strip(k,f,x,y)
for i,k in enumerate(['loop','tuck','pull','snug','slide']): strip(k,[f'kn{i*8+j}' for j in range(8)])
for i,k in enumerate(['twist','slip','hug']): strip(k,[f'co{i*8+j}' for j in range(8)])
for i in(1,2,3): strip(f'shell{3-i}',[f'bb{i}_{j}' for j in range(12)],24,146)
import shutil
for i in range(8): shutil.copy(f'a/s_sh{i}.webp',f'a/s_shell{i+3}.webp')
# home-screen icon: Pip, close up
ic=pix(o('home3'),pal,6).convert('RGB').crop((40,140,195,295))
for n in(192,512): ic.resize((n,n),0).save(f'a/icon-{n}.png')
m=Image.new('RGB',(200,200),ic.getpixel((3,3)));m.paste(pix(o('home3'),pal,6).convert('RGB').crop((0,115,195,310)),(3,3));m.resize((512,512),0).save('a/icon-mask.png');ic.resize((180,180),0).save('a/apple-touch-icon.png')
