# Pip's friend on a clear background, so no edge shows where the strip meets the scene behind it
src=open('pack.py').read();exec(src[:src.index("strip('home'")])
from PIL import ImageFilter
X,Y=36,144;out=None
for i in range(12):
    a=o(f'friend{i}');b=o(f'home{i}').crop((X,Y,X+a.width,Y+a.height))
    d=np.abs(np.asarray(a.filter(ImageFilter.GaussianBlur(1)),float)-np.asarray(b.filter(ImageFilter.GaussianBlur(1)),float)).max(2)
    d[56:]=0
    m=Image.fromarray(((d>16)*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3))
    f=pix(a,pal,7,X,Y).convert('RGBA');f.putalpha(m)
    if out is None: out=Image.new('RGBA',(a.width*12,a.height))
    out.paste(f,(i*a.width,0))
out.save('c/s_friend.webp',lossless=True,quality=90);print(out.size,np.asarray(out)[:,:94,3].mean()/255)
