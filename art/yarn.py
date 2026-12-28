# real knit-stitch anatomy: needle axis along x, viewer at -y, z up
import re,sys,os
src=open('scene.py').read()
exec(src[:src.index("# --- knitted shell")])
exec(src[src.index("def ball("):src.index("# pearls on the seam")])
exec(src[src.index("def tube("):src.index("for (x0,x1,z1,y1)")])
what=A[4];P=.46;H=.30;YR=.088;NR=.115
yarn=mat('yarn',S['k1'],.8,Sheen_Weight=.7);bump(yarn,130,.5,.012)
new=mat('new',S['k0'],.8,Sheen_Weight=.7);bump(new,130,.5,.012)
def fil(m):  # plied twist
    t=m.node_tree;tc=t.nodes.new('ShaderNodeTexCoord');w=t.nodes.new('ShaderNodeTexWave');w.bands_direction='DIAGONAL';w.inputs['Scale'].default_value=9
    t.links.new(tc.outputs['Object'],w.inputs[0]);b=t.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.02;b.inputs['Strength'].default_value=.6
    old=[n for n in t.nodes if n.type=='BUMP' and n!=b][0];t.links.new(w.outputs[1],b.inputs['Height']);t.links.new(b.outputs[0],old.inputs['Normal'])
fil(yarn);fil(new)
def row(n,z,flip,warp=lambda p:p,m=yarn,x0=0):
    pts=[]
    for i in range(n*16+1):
        t=i/16*2*math.pi
        x=x0+P*(i/16)+.29*P*math.sin(2*t);zz=z-H*.92*math.cos(t);y=flip*.095*math.cos(2*t)
        pts.append(warp((x,y,zz)))
    return tube(pts,YR,m,kind='NURBS')
def needle(a,b,tip,m=gold,r=NR):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(b-a)
    s=[0,(L-tip)*.33,(L-tip)*.66,L-tip,L-tip*.6,L-tip*.25,L-tip*.05,L]
    return tube([a+d*q for q in s],r,m,rad=[1,1,1,1,.82,.42,.2,.12],kind='POLY')
WIDE=int(os.environ.get('WIDE','0'))
def wallpaper(back):  # the same striped wall Pip's room has, kept pale so the yarn stands out
    def hexl(h): return tuple((int(h[q:q+2],16)/255)**2.2 for q in(1,3,5))
    a=mat('wall',hexl('#ffb3c4'),.95);b=mat('stripe',hexl('#ffbfce'),.95)
    for m_ in(a,b):  # a little glow of its own keeps the corners from going grey
        e=m_.node_tree.nodes['Principled BSDF'];e.inputs['Emission Color'].default_value=e.inputs['Base Color'].default_value;e.inputs['Emission Strength'].default_value=.55
    mesh('d',[(-20,back,-11),(20,back,-11),(20,back,11),(-20,back,11)],[(0,1,2,3)],a)
    for q in range(-26,27): mesh('d',[(q*.95-.23,back-.012,-11),(q*.95+.23,back-.012,-11),(q*.95+.23,back-.012,11),(q*.95-.23,back-.012,11)],[(0,1,2,3)],b)
n=7;SM=-1 if what=='smoothb' else 1
if what in('stitch','purl'):
    wallpaper(3.0);rows=9
    for j in range(rows): row(n,-H*1.0*(rows-j)-.50,1 if j%2 else -1,x0=-P*n)
    xs=-P*.5   # first stitch centre (rightmost)
    def loop(cx,m=yarn,top=0,w=.13,base=-.80,rr=None):
        r=NR+YR*.95 if rr is None else rr
        # right leg in front, over the top, left leg behind
        return tube([(cx+w*1.7,.10,base),(cx+w*1.05,-.02,base+.16),(cx+w*1.0,-r*.95,top-.24),(cx+w*.85,-r*1.12,top-.02),(cx+w*.45,-r*.72,top+r*.85),(cx,0,top+r*1.15),(cx-w*.45,r*.72,top+r*.85),(cx-w*.85,r*1.12,top-.02),(cx-w*1.0,r*.95,top-.24),(cx-w*1.05,.02,base+.16),(cx-w*1.7,.10,base)],YR,m)
    for i in range(1,n): loop(xs-P*i)
    pass
    cam_t=(-.38,0,-.42);dist=11;width=2.75
if what in('slip','cast','off'):
    wallpaper(3.0);cam_t=(-.38,0,-.42);dist=11;width=2.75
elif what in('ridges','hole','wide','edge','pucker','smooth','bump','smoothb'):
    wallpaper(1.25);rows=11;n=7
    def warp(p):
        x,y,z=p
        if what=='hole':
            dx,dz=x-.15,z-.2;d=math.hypot(dx,dz)+1e-6;k=.34*math.exp(-(d/.42)**2)/d;return (x+dx*k,y,z+dz*k)
        if what=='pucker':
            q=min(1,max(0,(z+.9)/2.5));q=q*q*(3-2*q);return (x*(1-.36*q),y-.16*q*math.sin(x*7),z+.13*q*math.sin(x*5.2+.6))
        if what=='wide': return (x*(1.05+.24*(z)),y,z)
        return (x+.02*math.sin(z*5),y,z)
    for j in range(rows): row(n,(j-(rows-1)/2)*H,SM*(-1 if what=='bump' and j in(5,6) else 1) if what in('smooth','bump','smoothb') else 1 if j%2 else -1,warp,x0=-P*n/2)
    if what in('edge','pucker'):
        zt=(rows-1)/2*H+.74
        for i in range(n):
            cx=-P*n/2+P*(i+.95);b=cx-P
            tube([warp(p) for p in[(cx+.1,.1,zt-.8),(cx,-.1,zt-.62),(cx-.2,-.22,zt-.5),(b,-.22,zt-.46),(b-.13,-.13,zt-.46),(b-.17,0,zt-.46),(b-.13,.13,zt-.46),(b,.2,zt-.46),(cx-.2,.2,zt-.5),(cx,.1,zt-.62),(cx-.1,.1,zt-.8)]],YR,new)
    cam_t=(0,0,-.95);dist=14;width=5.6
def ar(loc,size,e,c):
    d=bpy.data.lights.new('a','AREA');d.size=size;d.energy=e;d.color=c;o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)
if what=='gather':
    yarn=mat('yg',S['k1'],.8,Sheen_Weight=.7);bump(yarn,130,.4,.006)
    wallpaper(1.3)
    c=np.array([-1.27,.15,.62]);R=.62;ball(c,R*.93,yarn)
    for w_ in range(17):
        ax=Vector(np.random.normal(size=3)).normalized();e1=ax.orthogonal().normalized();e2=ax.cross(e1)
        for kk in range(7):
            o=(kk-3)*.081;rr=math.sqrt(R*R-o*o)*(1+.03*(w_/17))
            tube([Vector(c)+ax*o+(e1*math.cos(t)+e2*math.sin(t))*rr for t in np.linspace(0,2*math.pi,20)[:-1]],.040,yarn,True)
    for a_,b_ in [((.86,-.05,1.48),(1.64,.1,-.22)),((1.70,.15,1.48),(.92,.2,-.22))]:
        needle(a_,b_,.25,r=.045);ball(a_,.11,pearl)
    pv=np.array([.0,.15,.52])
    Q=.80
    for sg in(-1,1):
        th=sg*.20
        def T(x,z,y=0): return (pv[0]+Q*(x*math.cos(th)-z*math.sin(th)),pv[1]+y+sg*.03,pv[2]+Q*(x*math.sin(th)+z*math.cos(th)))
        pr=[(-.10,-.25),(-.115,.0),(-.10,.55),(-.055,1.05),(0,1.3),(.045,1.05),(.07,.55),(.08,0),(.06,-.25)]
        o=mesh('bl',[T(x*1.15,z,0) for x,z in pr],[list(range(len(pr)))],gold,False)
        m_=o.modifiers.new('s','SOLIDIFY');m_.thickness=.05;m_=o.modifiers.new('b','BEVEL');m_.width=.02;m_.segments=3
        tube([T(0,-.2),T(sg*.05,-.38),T(sg*.12,-.55)],.045,gold)
        tube([T(sg*.17+.30*math.cos(t)*.85,-.86+.36*math.sin(t)) for t in np.linspace(0,2*math.pi,24)[:-1]],.045,gold,True)
    ball(pv+np.array([0,-.07,0]),.06,pearl)
    cam_t=(0,0,.35);dist=14;width=4.75
ar((-3.5,-4.5,4.5),1.8,430,S['key']);ar((4,-2.5,2.5),1.6,170,S['rim']);ar((1,-7,-2),3.5,70,S['key'])
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*S['world'],1);w.node_tree.nodes['Background'].inputs[1].default_value=S['ws']
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);col.objects.link(co);sc.camera=co
co.location=(cam_t[0]-.6,-dist,cam_t[2]+1.3);co.rotation_euler=(Vector(cam_t)-co.location).to_track_quat('-Z','Y').to_euler()
cam.sensor_fit='HORIZONTAL';cam.lens=36*dist/width;cam.dof.use_dof=True;cam.dof.focus_distance=dist-.1;cam.dof.aperture_fstop=.9
sc.render.engine='CYCLES';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=6;sc.cycles.use_adaptive_sampling=True
sc.render.resolution_x=W;sc.render.resolution_y=round(W*844/390)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=.1

if WIDE: sc.render.resolution_x=WIDE;cam.lens*=130/WIDE;cam.dof.aperture_fstop*=130/WIDE
sc.render.image_settings.file_format='PNG';sc.render.filter_size=1.0;sc.cycles.seed=3;TP=2*math.pi
FR=[int(q) for q in A[5].split(',')]
tube0=tube
def tube(p,r,m,*a,**kw):
    if WIDE and m is new and r==YR and not a and not kw and len(p)>30 or WIDE and m is new and len(p)==5:
        p=[np.array(q,float) for q in p];ends=what in('stitch','purl') or p[-1][0]>1.2
        if ends:
            d=p[-1]-p[-min(6,len(p)-1)-0];d=d/np.linalg.norm(d);d[2]*=.45;p=p+[p[-1]+d*q for q in(.8,2.2,4.5,8,12)]
        p=[tuple(q) for q in p]
    return tube0(p,r,m,*a,**kw)
def shot(i): sc.render.filepath=out%i;bpy.ops.render.render(write_still=True)
def rs(p,n=44):
    p=np.array(p,float)
    q=[]                                        # Catmull-Rom so the lerped yarn stays round
    P_=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    for i in range(1,len(P_)-2):
        for t in np.linspace(0,1,14,endpoint=False):
            a_,b_,c_,d_=P_[i-1:i+3];q.append(.5*((2*b_)+(-a_+c_)*t+(2*a_-5*b_+4*c_-d_)*t*t+(-a_+3*b_-3*c_+d_)*t**3))
    q.append(p[-1]);q=np.array(q);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.linspace(0,s_[-1],n)
    return np.stack([np.interp(u,s_,q[:,j]) for j in range(3)],-1)
ez=lambda t:t*t*(3-2*t)
cl=lambda t:ez(min(1,max(0,t)))
if what=='slip':
    S_,Z0,X0=.62,-.38,-.38
    ring=[(-2.9,0,-2.0),(-1.2,0,-1.0),(-.55,.08,-.74),(0,-.10,-.85),(.7,0,-.5),(.85,0,.1),(.45,.05,.72),(0,.08,.85),(-.6,0,.65),(-.85,0,0),(-.70,-.14,-.62)]
    K0=[(-2.9+5.9*i/22,.0,-.55+.16*math.sin(i*.55)) for i in range(23)]
    K1=ring+[(-.45+3.4*(i/11)**1.15,0,-1.25-.9*(i/11)) for i in range(12)]
    end=[(.42,.1,-1.35),(1.3,0,-1.9),(3,0,-2.6)]
    K2=ring+[(-.55,0,-1.25),(-.27,.16,-1.2),(-.18,.24,-.75),(-.17,.24,-.2),(-.13,.24,.12),(0,.24,.27),(.13,.24,.12),(.17,.24,-.2),(.18,.24,-.75)]+end
    K3=ring+[(-.55,0,-1.25),(-.27,.16,-1.2),(-.18,.22,-.75),(-.15,.02,.05),(-.30,-.24,.95),(0,-.24,1.75),(.30,-.24,.95),(.15,.02,.05),(.18,.22,-.75)]+end
    q=.36;cz=-.42
    K4=[(x*(q if abs(x)<1 else 1),y*1.0,(z*q+cz) if i>1 else z-.1) for i,(x,y,z) in enumerate(ring)]+[(-.22,.02,-.82),(-.10,.16,-.80),(-.08,.18,-.62),(-.09,.02,-.35),(-.24,-.12,.75),(0,-.12,1.55),(.24,-.12,.75),(.09,.02,-.35),(.10,.18,-.62),(.22,.1,-1.0),(1.0,0,-1.7),(3,0,-2.6)]
    W_=lambda K:np.array([(x*S_+X0,y,z*S_+Z0) for x,y,z in K])
    K0,K1,K2,K3,K4=map(W_,(K0,K1,K2,K3,K4));nz=-.12;nr=NR+YR*.95
    K5=K4.copy();K5[14]=(X0-.02,.10,-.55);K5[15]=(X0-.03,.24,.0);K5[16]=(X0,0,.36);K5[17]=(X0+.03,-.24,.0);K5[18]=(X0+.02,-.02,-.55)
    K6=K4.copy();K6[14]=(X0-.02,.12,-.42);K6[15]=(X0-.03,nr*1.08,nz);K6[16]=(X0,0,nz+nr*1.12);K6[17]=(X0+.03,-nr*1.08,nz);K6[18]=(X0+.02,-.10,-.42)
    Ks=[K0,K1,K2,K3,K4]
    def frame(f):
        mv,t=f//8,(f%8+1)/8
        if mv<4: K=Ks[mv]*(1-ez(t))+Ks[mv+1]*ez(t);o=[]
        else:
            a,b=cl(t/.45),cl((t-.7)/.3);K=(K4*(1-a)+K5*a)*(1-b)+K6*b;tip=-2.6+3.0*cl((t-.15)/.6);o=[needle((tip-9,0,nz),(tip,0,nz),.62)]
        return o+[tube([tuple(p) for p in rs(K,90)],YR,new)]
    for f in FR:
        o=frame(f);shot(f)
        for q_ in o:bpy.data.objects.remove(q_)
elif what=='cast':
    nz=-.10;r0=NR+YR*.98;tipx=.05
    def hitch(c,rad,th,w=.10):
        A=np.array([math.cos(th),math.sin(th),0]);W2=np.array([math.sin(th),-math.cos(th),0]);p=[]
        for i,ph in enumerate(np.linspace(-80,260,11)):
            f_=math.radians(ph);rr=rad*(1+(.0 if i<8 else .16*(i-7)));p.append(np.array(c)+rr*(math.cos(f_)*A+math.sin(f_)*np.array([0,0,1]))+W2*w*(1-2*i/10))
        return p
    old=[-1.95,-1.50,-1.05,-.62]
    pre=[(-3.2,0,nz-.2)]
    for x in old: pre+=[(x-.24,-.02,nz-.30)]+hitch((x,0,nz),r0,math.pi/2)
    pre+=[]
    def end(c,rad): return [(c[0]+rad*.6+.1,-.02,c[2]-rad-.22),(c[0]+.9,0,c[2]-rad-.55),(c[0]+2.6,.1,c[2]-rad-1.5)]
    P0=[(-.44,-.02,nz-.30)]+[(-.2+.13*i,0,nz-.42-.05*i) for i in range(11)]+[(1.35,0,nz-1.0),(1.8,0,nz-1.3),(3.4,0,nz-2.3)]
    P0=np.array(P0)
    def st(c,rad,th): return np.array([(min(-.44,c[0]-rad),-.02,nz-.31)]+hitch(c,rad,th)+end(c,rad))
    def frame(f):
        mv,t=f//8,(f%8+1)/8
        cA=(.52,0,nz+.02)
        if mv==0: K=P0*(1-ez(t))+st(cA,.34,0)*ez(t)
        elif mv==1:
            a,b=cl(t/.45),cl((t-.35)/.65);K=st((.52+(-.19-.52)*b,0,nz),.34,a*math.pi/2)
        else: K=st((-.19,0,nz),.34+(r0-.34)*ez(t),math.pi/2)
        return [tube([tuple(p) for p in rs(K,70)],YR,new)]
    needle((-9,0,nz),(tipx+.35,0,nz),.62)
    tube([tuple(p) for p in rs(pre+[(-.38,-.02,nz-.305)],200)],YR,yarn)
    for f in FR:
        o=frame(f);shot(f)
        for q_ in o:bpy.data.objects.remove(q_)
elif what=='off':
    B_,A_=-.63,-.17;rr0=NR+YR*.95;arr=lambda p:np.array(p,float)
    def lp(cx,top,w=.13,base=-.80,rr=rr0):
        tx,ty,tz=top
        return arr([(cx+w*1.7,.10,base),(cx+w*1.05+.2*(tx-cx),-.02+.2*ty,base+.16),(tx+w,ty-rr*.95,tz-.24),(tx+w*.85,ty-rr*1.12,tz-.02),(tx+w*.45,ty-rr*.72,tz+rr*.85),(tx,ty,tz+rr*1.15),(tx-w*.45,ty+rr*.72,tz+rr*.85),(tx-w*.85,ty+rr*1.12,tz-.02),(tx-w,ty+rr*.95,tz-.24),(cx-w*1.05+.2*(tx-cx),.02+.2*ty,base+.16),(cx-w*1.7,.10,base)])
    def drop(cx):
        b=cx-P;return arr([(cx+.1,.1,-.8),(cx,-.1,-.62),(cx-.2,-.24,-.5),(b,-.24,-.46),(b-.15,-.14,-.46),(b-.19,0,-.46),(b-.15,.14,-.46),(b,.22,-.46),(cx-.2,.2,-.5),(cx,.1,-.62),(cx-.1,.1,-.8)])
    fin=min(int(q) for q in A[5].split(','))>=24
    assert fin or max(int(q) for q in A[5].split(','))<24
    for j in range(9): row(6 if fin else 10,-H*(9-j)-.50,1 if j%2 else -1,x0=-.88 if fin else -P*5.5)
    for cx in (.29,.75,1.21,1.67): tube([tuple(p) for p in drop(cx)],YR,new)
    if fin: tube([tuple(p) for p in drop(A_)],YR,new)
    mixp=lambda a,b,t:a*(1-t)+b*t
    def keys(ks,t):
        for (t0,k0),(t1,k1) in zip(ks,ks[1:]):
            if t<=t1: return mixp(arr(k0),arr(k1),ez(max(0,(t-t0)/(t1-t0))))
        return arr(ks[-1][1])
    T=lambda p,m=new:tube([tuple(q) for q in p],YR,m)
    yn=lambda x:arr([(x+.1,.14,-.75),(x+.3,.36,-.5),(x+.7,.46,-.05),(x+1.4,.5,.32),(x+3.2,.4,.75)])
    A0=lp(A_,(A_,0,0));Ab=A0.copy();Ab[1:5,1]-=[.04,.24,.26,.18]
    A1=arr([(A_+.1,.1,-.8),(A_+.1,-.1,-.6),(A_+.12,-.46,-.2),(A_+.1,-.5,.12),(A_+.05,-.40,.40),(A_,-.15,.50),(A_-.05,.08,.42),(A_-.1,.2,.14),(A_-.12,.2,-.2),(A_-.12,.1,-.6),(A_-.1,.1,-.8)])
    A2=arr([(A_+.1,.1,-.8),(A_,-.1,-.5),(A_-.15,-.42,.0),(B_,-.50,.30),(B_-.28,-.40,.46),(B_-.40,-.12,.50),(B_-.28,.16,.44),(B_,.3,.30),(A_-.15,.26,.0),(A_,.1,-.5),(A_-.1,.1,-.8)])
    A3=arr([(A_+.1,.1,-.8),(A_,-.1,-.6),(A_-.15,-.34,-.3),(B_,-.34,-.16),(B_-.32,-.24,-.12),(B_-.42,0,-.12),(B_-.32,.2,-.12),(B_,.28,-.16),(A_-.15,.26,-.3),(A_,.1,-.6),(A_-.1,.1,-.8)])
    A4=drop(A_)
    def left(tip,o):
        tip=arr(tip);p=arr((-3.4,0,0));d=nrm_(tip-p);o.append(needle(tip-d*9,tip,.5))
        for cx in(-1.09,-1.55,-2.01):
            x=cx-.2;q=p+(tip-p)*((x-p[0])/(tip[0]-p[0]));o.append(T(lp(cx,tuple(q)),yarn))
    nrm_=lambda v:v/np.linalg.norm(v)
    def frame(f):
        mv,t=f//8,(f%8+1)/8;o=[]
        if mv==0:
            zR=-.24+.24*cl((t-.55)/.4);xR=-.38-.52*cl(t/.45);xL=-.36-.66*cl((t-.5)/.45)
            left((xL,0,0),o);o.append(needle((9,0,zR),(xR,0,zR),.5));o.append(T(lp(A_,(A_,0,zR))))
            dn=cl((t-.5)/.4);o.append(T(lp(B_,(B_,0,-.46*dn),rr=rr0*(1-.45*dn)),yarn))
            up=cl((t-.3)/.45)
            if up>0: o.append(T(lp(B_,(B_,.10*(1-up),-.55*(1-up)+zR*up),rr=rr0*(.5+.5*up),base=-.74)))
            o.append(T(yn(A_+(B_-A_)*up)))
        elif mv<3:
            if mv==1:
                Lt=keys([(0,(-1.02,0,0)),(.25,(-1.0,-.34,-.12)),(.6,(.06,-.31,-.10)),(1,(.04,-.31,.22))],t);Ap=keys([(0,A0),(.35,A0),(.6,Ab),(1,A1)],t)
            else:
                Lt=keys([(0,(.04,-.31,.22)),(.45,(-.86,-.26,.34)),(.65,(-1.22,-.2,.2)),(1,(-1.02,0,0))],t);Ap=keys([(0,A1),(.45,A2),(.7,A3),(1,A4)],t)
            left(Lt,o);o+=[needle((9,0,0),(-.90,0,0),.5),T(lp(B_,(B_,0,0),base=-.74)),T(Ap),T(yn(B_))]
        else:
            g=cl((t-.6)/.4);big=lp(B_,(B_,0,.10),w=.17,base=-.74,rr=.27);sm=lp(B_,(B_,0,-.44),w=.09,base=-.74,rr=.13);o.append(T(mixp(big,sm,g)))
            op=rs([(B_+.1,.14,-.75),(B_+.5,.4,-.45),(B_+1.0,.35,.10),(B_+.75,.15,.45),(B_+.3,0,.24),(B_-.25,0,.06),(B_-.62,-.05,-.12),(B_-.80,-.1,-.45)],80)
            ti=rs([(B_+.1,.14,-.75),(B_+.2,.22,-.62),(B_+.24,.2,-.48),(B_+.18,.1,-.40),(B_+.08,0,-.40),(B_-.16,0,-.42),(B_-.55,-.06,-.55),(B_-.95,-.1,-1.0)],80)
            m=int(34+46*cl(t/.6));o.append(T(mixp(op,ti,g)[:max(4,m)]))
        return o
    for f in FR:
        o=frame(f);shot(f)
        for q_ in o:bpy.data.objects.remove(q_)
elif what=='purl':
    R_=NR+YR;nrm=lambda d:np.array(d,float)/np.linalg.norm(d);V=lambda *p:np.array(p,float)
    d1=nrm([-.80,-.16,.46]);a1=V(xs+.02,-.27,-.12);tip1=a1+d1*1.0;c=a1+d1*.52;pr=np.array([d1[2],0,-d1[0]])
    B0=(xs+.30,.12,-.80)
    Yin=[B0,(xs+.42,-.18,-.92),(xs+.72,-.55,-1.15),(xs+1.1,-.7,-1.6),(xs+1.6,-.7,-2.4),(xs+2.2,-.7,-4.5)]
    Yar=[B0,(xs+.42,-.2,-.86),(xs+.50,-.62,-.42),(xs+.22,-.62,.12),c+pr*R_*.8+V(0,-R_*.75,0),c+pr*R_*1.08,c+V(0,R_*1.02,0)+pr*.05,c-pr*R_*.95+V(0,R_*.35,0),c-pr*R_*.75+V(.02,-R_*.85,0),(xs+.02,-.78,-.10),(xs+.6,-.95,-.32),(xs+1.6,-.9,-.75),(xs+3.4,-.7,-1.5)]
    d3=nrm([-.70,.62,.42]);a3=V(xs+.02,-.02,-.36);tip3=a3+d3*1.0;c3=a3+d3*.50;p3=np.array([d3[2],0,-d3[0]]);p3=p3/np.linalg.norm(p3)
    Yth=[B0,(xs+.40,-.2,-.80),(xs+.26,-.36,-.56),(xs+.14,-.24,-.34),c3+p3*R_*.8+V(0,-R_*.6,0),c3+p3*R_*1.08,c3+V(0,R_*1.02,0),c3-p3*R_*.95+V(0,R_*.3,0),c3-p3*R_*.8+V(0,-R_*.7,0),(xs-.03,-.30,-.54),(xs+.35,-.66,-.62),(xs+1.4,-.85,-.95),(xs+3.4,-.7,-1.7)]
    rx=xs+.42;tip4=V(rx-.42,0,.16);d4=nrm([-8.42,0,2.36]);r=NR+YR*.95;cz=.16-.42*2.36/8.42;cx=rx
    Yof=[(cx-.24,.2,-.70),(cx-.14,.05,-.62),(cx-.13,r*.95,cz-.24),(cx-.12,r*1.12,cz),(cx-.06,r*.72,cz+r*.85),(cx,0,cz+r*1.15),(cx+.06,-r*.72,cz+r*.85),(cx+.12,-r*1.12,cz-.02),(cx+.13,-r*.95,cz-.24),(cx+.16,-.12,-.62),(cx+.42,-.45,-.72),(cx+1.2,-.8,-1.0),(cx+3.0,-.7,-1.7)]
    w_=.17;rl=NR+YR*.95
    L0=[(xs+w_*1.7,.10,-.80),(xs+w_*1.05,-.02,-.64),(xs+w_,-rl*.95,-.24),(xs+w_*.85,-rl*1.12,-.02),(xs+w_*.45,-rl*.72,rl*.85),(xs,0,rl*1.15),(xs-w_*.45,rl*.72,rl*.85),(xs-w_*.85,rl*1.12,-.02),(xs-w_,rl*.95,-.24),(xs-w_*1.05,.02,-.64),(xs-w_*1.7,.10,-.80)]
    LI=[(xs+w_*1.7,.10,-.80),(xs+w_*1.2,-.16,-.66),(xs+w_*1.1,-.52,-.26),(xs+w_*.8,-.56,.04),(xs+w_*.45,-.36,.28)]+L0[5:]
    L1=[(xs+.24,.10,-.86),(xs+.30,-.10,-.72),(cx+.12,-.24,-.56),(cx-.06,-.28,-.48),(cx-.26,-.22,-.54),(xs-.12,-.05,-.68),(xs-.22,.10,-.86)]
    in0,ar_,th,of=map(rs,(Yin,Yar,Yth,Yof));l0,li,l1=rs(L0),rs(LI),rs(L1)
    ml=int(np.argmin(np.linalg.norm(ar_-(c-pr*R_*.75+V(.02,-R_*.85,0)),axis=1)))
    hand=[V(*h) for h in((xs+1.4,-.75,-2.4),(xs+1.3,-1.1,.5),(xs+.2,-1.0,1.5),(xs-.7,-.1,1.7),(xs-1.4,-.1,.5),(xs-.7,-1.0,-.5),(xs+3.4,-.7,-1.5))]
    def frame(f):
        mv,t=f//8,ez((f%8+1)/8);L=li;lx=.62
        if mv==0: tip,d=tip1-d1*(1.45*(1-t)),d1;Y=in0;g=cl((t-.15)/.5);L=l0*(1-g)+li*g
        elif mv==1:
            tip,d=tip1,d1;m_=int(round(6+(ml-6)*t/.8 if t<.8 else ml+(len(ar_)-1-ml)*(t-.8)/.2));m_=max(6,m_);q_=min(5.999,t*6);j_=int(q_);h=hand[j_]*(1-q_+j_)+hand[j_+1]*(q_-j_)
            Y=ar_ if t>.98 else rs(np.vstack([ar_[:m_:3],ar_[m_],ar_[m_]*.55+h*.45,h+(h-ar_[m_])*.6]))
        elif mv==2:
            d=nrm(d1*(1-t)+d3*t);tip=tip1*(1-t)+tip3*t-d*(.62*math.sin(math.pi*t));Y=ar_*(1-t)+th*t
        else:
            d=nrm(d3*(1-t)+d4*t);tip=tip3*(1-t)+tip4*t+V(.35,.25,.05)*math.sin(math.pi*t);Y=th*(1-t)+of*t;L=li*(1-t)+l1*t+V(0,0,.16)*math.sin(math.pi*t)*np.sin(np.linspace(0,math.pi,44))[:,None];lx=.62-.34*t
        return [needle(tip-d*9,tip,.5),needle((-9,0,0),(lx,0,0),.62),tube([tuple(q) for q in Y],YR,new),tube([tuple(q) for q in L],YR,yarn)]
    for f in FR:
        o=frame(f);shot(f)
        for q_ in o:bpy.data.objects.remove(q_)
elif what=='stitch':
    R_=NR+YR;ease=lambda t:t*t*(3-2*t);nrm=lambda d:np.array(d,float)/np.linalg.norm(d)
    d1=nrm([-.62,.60,.80]);a1=np.array([xs-.01,-.05,-.30]);tip1=a1+d1*1.25;c=a1+d1*.78
    Yin=[(xs+.30,.12,-.80),(xs+.55,.35,-.75),(xs+1.0,.55,-.95),(xs+1.7,.5,-1.6),(xs+2.4,.4,-3.0),(xs+2.8,.4,-5)]
    Yar=[(xs+.30,.12,-.80),(xs+.50,.42,-.55),(xs+.42,.85,.02),c+np.array([.26,.26,.10]),c+np.array([-.03,.27,.20]),c+np.array([-.25,.05,.16]),c+np.array([-.10,-.21,.06]),c+np.array([.18,-.17,.02]),(xs+.62,.26,.42),(xs+1.3,.2,.55),(xs+2.1,.2,.35),(xs+3.4,.2,-.4)]
    d3=nrm([-.74,-.10,.60]);a3=np.array([xs-.02,-.42,-.33]);tip3=a3+d3*.86;c3=a3+d3*.12;pr=np.array([d3[2],0,-d3[0]])
    Yth=[(xs+.30,.12,-.80),(xs+.30,.45,-.60),(xs+.02,.30,-.52),c3+np.array([-.10,.17,-.20]),c3-pr*R_+np.array([0,-.06,0]),c3+np.array([0,-R_*1.02,0]),c3+pr*R_+np.array([0,-.04,0]),c3+pr*.16+np.array([.0,.22,.0]),(xs+.06,.36,-.02),(xs+.45,.55,.02),(xs+1.2,.5,.10),(xs+2.1,.4,-.1),(xs+3.4,.3,-.9)]
    rx=xs+.42;tip4=np.array([rx-.42,0,.16]);d4=nrm([-8.42,0,2.36]);r=NR+YR*.95;cz=.16-.42*2.36/8.42;cx=rx
    T1=[(cx+.62,.42,-.35),(cx+.34,.24,-.62),(cx+.14,-.05,-.62),(cx+.13,-r*.95,cz-.24),(cx+.12,-r*1.12,cz-.02),(cx+.06,-r*.72,cz+r*.85),(cx,0,cz+r*1.15),(cx-.06,r*.72,cz+r*.85),(cx-.12,r*1.12,cz),(cx-.13,r*.95,cz-.24),(cx-.14,.05,-.62),(cx-.24,.2,-.70)]
    Yof=T1[::-1]+[(cx+1.0,.55,-.18),(cx+1.7,.6,-.2),(cx+3.2,.5,-.9)]
    w_=.17;rl=NR+YR*.95
    L0=[(xs+w_*1.7,.10,-.80),(xs+w_*1.05,-.02,-.64),(xs+w_,-rl*.95,-.24),(xs+w_*.85,-rl*1.12,-.02),(xs+w_*.45,-rl*.72,rl*.85),(xs,0,rl*1.15),(xs-w_*.45,rl*.72,rl*.85),(xs-w_*.85,rl*1.12,-.02),(xs-w_,rl*.95,-.24),(xs-w_*1.05,.02,-.64),(xs-w_*1.7,.10,-.80)]
    L1=[(xs+.24,.10,-.86),(xs+.30,-.04,-.70),(cx+.16,-.16,-.52),(cx-.04,-.05,-.43),(cx-.26,.12,-.50),(xs-.12,.05,-.68),(xs-.22,.10,-.86)]
    in0,ar,th,of=map(rs,(Yin,Yar,Yth,Yof));l0,l1=rs(L0),rs(L1)
    hand=[np.array(h,float) for h in((xs+2.6,.5,-3.2),(xs+2.2,1.3,.6),(xs-.2,1.4,2.6),(xs-1.6,.2,2.2),(xs-.6,-1.3,1.2),(xs+1.8,-.8,.9),(xs+3.4,.2,-.4))]
    def frame(f):
        mv,t=f//8,ease((f%8+1)/8);L=l0;lx=.62
        if mv==0:
            tip,d=tip1-d1*(1.75*(1-t)),d1;Y=in0
        elif mv==1:
            tip,d=tip1,d1;ml=int(np.argmin(np.linalg.norm(ar-(c+np.array([-.25,.05,.16])),axis=1)));m_=int(round(6+(ml-6)*t/.5 if t<.5 else ml+(len(ar)-1-ml)*(t-.5)/.5));q_=min(5.999,t*6);j_=int(q_);h=hand[j_]*(1-q_+j_)+hand[j_+1]*(q_-j_)
            Y=ar if t>.99 else rs(np.vstack([ar[:m_:3],ar[m_],ar[m_]*.55+h*.45+0,h+(h-ar[m_])*.6]))
        elif mv==2:
            d=nrm(d1*(1-t)+d3*t);tip=tip1*(1-t)+tip3*t-d*(.62*math.sin(math.pi*t));Y=ar*(1-t)+th*t
        else:
            d=nrm(d3*(1-t)+d4*t);tip=tip3*(1-t)+tip4*t+np.array([.35,-.10,.12])*math.sin(math.pi*t);Y=th*(1-t)+of*t;L=l0*(1-t)+l1*t+np.array([0,0,.16])*math.sin(math.pi*t)*np.sin(np.linspace(0,math.pi,44))[:,None];lx=.62-.34*t
        o=[needle(tip-d*9,tip,.62),needle((-9,0,0),(lx,0,0),.62)]
        o+=[tube([tuple(q) for q in Y],YR,new),tube([tuple(q) for q in L],YR,yarn)];return o
    for f in FR:
        o=frame(f);shot(f)
        for q in o:bpy.data.objects.remove(q)
else:
    ob=[o for o in bpy.data.objects if o.type in('MESH','CURVE') and o.name.split('.')[0]!='d']
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();G=[]
    for o in ob:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3)
        n_=bpy.data.objects.new('x',me);col.objects.link(n_);bpy.data.objects.remove(o);G.append((n_,c))
    NA=set();PA=set();SA={}
    if what=='gather':
        nd=[o for o,c in G if o.data.materials[0].name=='gold' and c.mean(0)[2]>.4];NA={nd[0].name}
        top=[(o,c.mean(0)) for o,c in G if o.data.materials[0].name=='pearl' and c.mean(0)[2]>1.3];PA={min(top,key=lambda q:q[1][0])[0].name}
        sc_=[o for o,c in G if o.data.materials[0].name=='gold' and c.mean(0)[2]<.4]
        for i,o in enumerate(sc_): SA[o.name]=1 if i<len(sc_)//2 else -1
    def rot(c,p,q): d=c-p;r=c.copy();r[:,0]=p[0]+d[:,0]*math.cos(q)-d[:,2]*math.sin(q);r[:,2]=p[2]+d[:,0]*math.sin(q)+d[:,2]*math.cos(q);return r
    S_=np.sin
    for f in FR:
        t=TP*f/8
        for i,(o,c) in enumerate(G):
            m=c.mean(0)
            if what=='gather':
                mt=o.data.materials[0].name
                if mt=='yg':
                    c=rot(c,np.array([-1.02,.15,1.62]),.16*math.sin(t)) if m[2]>1.2 else c+np.stack([0*c[:,0],0*c[:,0],.05*S_(t+c[:,0]*2)*np.clip(.8-c[:,2],0,1)],-1)
                    if m[2]>1.2: c=c+np.array([0,0,.05*abs(math.sin(t))])
                elif m[2]>.4 : sg=1 if (o.data.materials[0].name=='gold' and o.name in NA) or o.name in PA else -1;c=rot(c,np.array([1.18,0,1.45]),sg*.075*math.sin(t))
                elif o.name in SA: c=rot(c,np.array([.05,.15,-1.02]),SA[o.name]*(-.085+.105*math.cos(t)))
            else:
                k_=np.clip(1.9-c[:,2],0,4);c=c+np.stack([.028*S_(t+c[:,2]*1.6)*k_,-.10*S_(t+c[:,2]*1.6+c[:,0]*.8)*k_*.6,.012*S_(t+c[:,0]*2)],-1)
            o.data.vertices.foreach_set('co',c.astype('f').ravel());o.data.update()
        shot(f)
