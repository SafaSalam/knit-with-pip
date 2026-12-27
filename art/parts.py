from PIL import Image,ImageDraw,ImageFont
def text(name,lines,size,lh,col=(94,15,43)):
    f=ImageFont.truetype('bod.ttf',size)
    im=Image.new('L',(175,lh*len(lines)+(22 if name[:2]=='w_' else 14)),0);d=ImageDraw.Draw(im);d.fontmode='L'
    for i,l in enumerate(lines): d.text((87,(5 if name[:2]=='w_' else 2)+lh*i),l,font=f,fill=255,anchor='ma')
    m=im.point(lambda v:255 if v>105 else 0);o=Image.new('RGBA',im.size,col+(0,));o.putalpha(m);o.save(f'a/t_{name}.png')
T=dict(home=['Knit Pip a','bigger shell'],gather=['Find these','for real'],grow=['Pip grew','a little'],check=['Hold yours','up to this'],yay=['You really','knitted that'],slip_yay=['You tied','a slip knot'],cast_yay=['Twelve little','stitches'],makes=['Things','you made'],crown=['Pip got','a crown'],off_yay=['You made','a real thing'],friend=['Pip made','a friend'],purl_yay=['Smooth as','satin'],fresh=['Fill your','needle'])
for k,v in T.items(): text(k,v,26,26)
for w in ['in','around','through','off','loop','tuck','pull','snug','slide','twist','slip','knit','lift','over','finish','back']: text('w_'+w,[w],39,39)
text('w_hug',['snug'],39,41)
P=['#FFFFFF','#FBE9E6','#F1CFCD','#DDAAAB','#B97784']
def pearl(n,name,ring=False):
    im=Image.new('RGBA',(n,n));c=(n-1)/2;r=n/2
    for y in range(n):
        for x in range(n):
            d=((x-c)**2+(y-c)**2)**.5
            if d>r-.05: continue
            if ring:
                if d>r-1.35: im.putpixel((x,y),(150,70,92,255))
                continue
            e=((x-c*.68)**2+(y-c*.62)**2)**.5/r+((x+y)%2)*.05
            k=0 if e<.3 else 1 if e<.62 else 2 if e<.95 else 3
            if d>r-1.2 and x+y>n*.9: k=4 if e>.95 else 3
            im.putpixel((x,y),tuple(int(P[k][i:i+2],16) for i in(1,3,5))+(255,))
    im.save(f'a/{name}.png')
pearl(11,'bead');pearl(11,'ring',True);pearl(17,'pearl')
