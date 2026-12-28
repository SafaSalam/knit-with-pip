import os
src=open('pack.py').read();exec(src[:src.index("strip('home'")])
D='w/';OUT='../src/art/wide';os.makedirs(OUT,exist_ok=True)
J={'home':[f'home{i}' for i in range(12)]}
for p,ks in(('st','in around through off'),('kn','loop tuck pull snug slide'),('co','over slip hug'),('of','knit lift over finish'),('pu','purl_in purl_around purl_back purl_off')):
    for i,k in enumerate(ks.split()): J[k if p!='co' else ['twist','slip','hug'][i]]=[f'{p}{i*8+j}' for j in range(8)]
for k in 'gather ridges hole wide edge pucker smooth bump'.split(): J[k]=[f'{k}{j}' for j in range(8)]
e=o('home0');e.crop((0,0,170,180)).save('w/x1.tif');side=Image.new('RGB',(340,180));side.paste(e.crop((0,0,170,180)),(0,0));side.paste(e.crop((330,0,500,180)),(170,0))
extra=palette([side],14);lum=extra.astype(float).mean(1);pal=np.vstack([pal,extra[np.argsort(lum)[:8]]]);pal=np.vstack([pal,[(96,132,92),(120,158,114),(146,182,138),(176,206,166),(206,226,196)]])
have=sorted(f[:-4] for f in os.listdir('w') if f.endswith('.png'))
fall=next(f for f in have if not f.startswith('home'));miss=[]
for k,v in J.items():
    if not all(f in have for f in v): miss.append(k);v=[fall]*len(v)
    strip(k,v,7,0) if os.environ.get('ALL') or k not in miss else None
    if os.path.exists(f'w/s_{k}.webp'): os.replace(f'w/s_{k}.webp',f'{OUT}/{k}.webp')
print('missing',miss)
