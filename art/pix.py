from PIL import Image,ImageEnhance
import numpy as np
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def palette(ims,n=48):
    w=sum(i.width for i in ims);m=Image.new('RGB',(w,max(i.height for i in ims)),ims[0].getpixel((0,0)));x=0
    for i in ims: m.paste(i,(x,0));x+=i.width
    q=m.quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=2);return np.array(q.getpalette()[:n*3]).reshape(-1,3).astype(float)
juice=lambda im:ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.04)
def pix(im,pal,amp=11,ox=0,oy=0):
    a=np.asarray(im.convert('RGB')).astype(float);h,w=a.shape[:2]
    y,x=np.mgrid[0:h,0:w];a=a+B[(y+oy)%4,(x+ox)%4][...,None]*amp
    W=np.array([.9,1.2,.8]);d=((a[:,:,None,:]-pal[None,None])*W)**2
    r=Image.fromarray(d.sum(-1).argmin(-1).astype('uint8'),'P');r.putpalette(pal.astype('uint8').reshape(-1).tolist());return r
