# packs frames into strips with one shared palette; one pixel = 3 css px
from pix import *
import os,sys
D='c/';o=lambda f:juice(Image.open(f'{D}{f}.png').convert('RGB'))
pal=np.vstack([palette([o(k) for k in ('home0','st15','st31','gather0','hole0','kn30','home6')],74),[(255,255,255),(94,15,43),(60,8,28),(255,240,238),(150,86,48),(244,190,150)]])
def strip(name,files,ox=0,oy=0):
    f=[pix(o(k),pal,7,ox,oy).convert('RGB') for k in files];w,h=f[0].size;m=Image.new('RGB',(w*len(f),h))
    for i,x in enumerate(f): m.paste(x,(i*w,0))
    m.save(f'{D}s_{name}.webp',lossless=True,quality=90,method=4);print(name,m.size,os.path.getsize(f'{D}s_{name}.webp')//1024,'KB')
strip('home',[f'home{i}' for i in range(12)]);strip('eye',[f'eye{i}' for i in range(12)],98,93)
for k in('crown','crowneye'): strip(k,[f'{k}{i}' for i in range(12)],98,93)
strip('friend',[f'friend{i}' for i in range(12)],36,144)
for k in range(11): strip(f'shell{k}',[f'shell{k}_{i}' for i in range(12)],16,97)
for p,ks in(('st','in around through off'),('kn','loop tuck pull snug slide'),('co','twist slip hug'),('of','knit lift over finish'),('pu','purl_in purl_around purl_back purl_off')):
    for i,k in enumerate(ks.split()): strip(k,[f'{p}{i*8+j}' for j in range(8)])
for k in('gather','ridges','hole','wide','edge','pucker','smooth','bump'): strip(k,[f'{k}{j}' for j in range(8)])
f=pix(o('home3'),pal,7).convert('RGB');ic=f.crop((27,93,130,196))
for n in(192,512): ic.resize((n,n),0).save(f'{D}icon-{n}.png')
ic.resize((180,180),0).save(f'{D}apple-touch-icon.png')
m=Image.new('RGB',(134,134));m.paste(f.crop((0,78,130,212)),(2,0));m.paste(f.crop((0,78,2,212)),(0,0));m.paste(f.crop((128,78,130,212)),(132,0));m.resize((512,512),0).save(f'{D}icon-mask.png')
