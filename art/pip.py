import bpy,math,sys,random
import numpy as np
from mathutils import Vector
# usage: pip.py OUTDIR samples job...   job = room|head|eyes|happy|fl|fr|bow|crown|friend|shellK|ballN
OUT=sys.argv[1];SMP=int(sys.argv[2]);JOBS=sys.argv[3:]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
def lin(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5))
M={}
def mat(h,rough=.45,sss=.0,coat=0,em=0):
    k=(h,rough,sss,coat,em)
    if k in M: return M[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];c=(*lin(h),1)
    b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat
    if sss: b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.3,.12,.1)
    if em: b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=em
    M[k]=m;return m
def mesh(v,f,m,smooth=True):
    d=bpy.data.meshes.new('x');d.from_pydata([tuple(map(float,p)) for p in v],[],f);o=bpy.data.objects.new('x',d);col.objects.link(o)
    for m_ in(m if isinstance(m,list) else [m]): d.materials.append(m_)
    for p in d.polygons: p.use_smooth=smooth
    return o
def ell(c,r,m,n=40,rot=0):
    r=(r,r,r) if np.isscalar(r) else r;v=[];f=[]
    for i in range(n+1):
        for j in range(n): 
            a=math.pi*i/n;b=2*math.pi*j/n;p=(r[0]*math.sin(a)*math.cos(b),r[1]*math.sin(a)*math.sin(b),r[2]*math.cos(a))
            v.append((c[0]+p[0]*math.cos(rot)-p[2]*math.sin(rot),c[1]+p[1],c[2]+p[0]*math.sin(rot)+p[2]*math.cos(rot)))
    for i in range(n):
        for j in range(n): f.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    return mesh(v,f,m)
def sweep(P,R,m,n=24,idx=None):
    P=[np.array(p,float) for p in P];v=[];f=[];N=np.array([0,1,0.])
    for i,p in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);u=N-t*N.dot(t)
        if np.linalg.norm(u)<1e-3:u=np.array([1.,0,0])
        u/=np.linalg.norm(u);w=np.cross(t,u)
        for j in range(n): a=2*math.pi*j/n;v.append(p+R[i]*(u*math.cos(a)+w*math.sin(a)))
    for i in range(len(P)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+= [tuple(range(n))[::-1],tuple(range((len(P)-1)*n,len(P)*n))]
    o=mesh(v,f,m)
    if idx:
        for i in range(len(P)-1):
            for j in range(n): o.data.polygons[i*n+j].material_index=idx(i)
    return o
def interp(K,n):  # smooth path through (x,y,z,r) keys
    K=np.array(K,float);t=np.arange(len(K));u=np.linspace(0,len(K)-1,n);out=[]
    for x in u:
        i=min(int(x),len(K)-2);f=x-i;p0,p1,p2,p3=K[max(i-1,0)],K[i],K[i+1],K[min(i+2,len(K)-1)]
        out.append(.5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3))
    o=np.array(out);return o[:,:3],np.maximum(o[:,3],.02)
def stitches(P,R,cols,idx,row=.17,wid=.19):
    # little V stitches wrapped round a tube, so it reads as knitting
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(2,int(L[-1]/row));V=[];F=[];MI=[]
    k=8;base=[];bf=[]
    for i in range(k+1):
        for j in range(k): a=math.pi*i/k;q=2*math.pi*j/k;base.append((math.sin(a)*math.cos(q),math.sin(a)*math.sin(q),math.cos(a)))
    base=np.array(base)
    for i in range(k):
        for j in range(k): bf.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
    for q in range(n):
        d=(q+.5)*L[-1]/n;p=np.array([np.interp(d,L,P[:,c]) for c in range(3)]);p2=np.array([np.interp(min(d+.03,L[-1]),L,P[:,c]) for c in range(3)]);p1=np.array([np.interp(max(d-.03,0),L,P[:,c]) for c in range(3)])
        r=np.interp(d,L,R);t=(p2-p1)/np.linalg.norm(p2-p1);N=np.array([0,1,0.]);u=N-t*N.dot(t);u/=np.linalg.norm(u);w=np.cross(t,u);c=max(5,int(2*math.pi*r/wid));c+=c%2
        for j in range(c):
            for sg in(-1,1):
                a=2*math.pi*(j+.5+sg*.23)/c;out=u*math.cos(a)+w*math.sin(a);tan=-u*math.sin(a)+w*math.cos(a);ax=t+tan*sg*.55;ax/=np.linalg.norm(ax);bi=np.cross(ax,out)
                X=p+out*r+base[:,0:1]*out*.055+base[:,1:2]*bi*(2*math.pi*r/c*.29)+base[:,2:3]*ax*row*.72
                o0=len(V);V.extend(X);F.extend([tuple(o0+z for z in f) for f in bf]);MI.extend([idx(d/L[-1])]*len(bf))
    o=mesh(V,F,cols);o.data.polygons.foreach_set('material_index',MI)
def spiral(c,r1,k,turns,end,fat,yw=1.0,n=260,dome=.25):
    T=np.linspace(0,2*math.pi*turns,n);r=r1*np.exp(k*(T-T[-1]));A=-(T-T[-1])+end
    P=np.stack([c[0]+r*np.cos(A),c[1]-dome*(1-r/r1),c[2]+r*np.sin(A)],1);return P,r*fat,T
def face(hx,hy,hz,rx,ry,rz,dx,er,ez,cheek,mouth='#8a2f4c',cz=-.24,mw=.09,tilt=0):
    fy=lambda x,z:hy-ry*math.sqrt(max(0,1-((x-hx)/rx)**2-((z-hz)/rz)**2))
    D=mat('#2b0f1e',.1,0,1);Wt=mat('#ffffff',.2,0,0,1.2)
    for s in(-1,1):
        x=hx+s*dx;z=hz+ez;y=fy(x,z);ell((x,y+.02,z),(er,er*.6,er*1.22),D);ell((x-er*.28,y-er*.52,z+er*.5),(er*.40,er*.18,er*.44),Wt,16);ell((x+er*.38,y-er*.5,z-er*.45),(er*.2,er*.1,er*.2),Wt,12)
        x=hx+s*(dx+er*1.35);z=hz+cz;y=fy(x,z);ell((x,y+.03,z),(er*.95,.06,er*.6),mat(cheek,.7))
    sweep([(hx+mw*math.cos(a),fy(hx+mw*math.cos(a),hz+cz+.10+mw*.75*math.sin(a))-.006,hz+cz+.10+mw*.75*math.sin(a)) for a in np.linspace(math.pi*1.02,math.pi*1.98,12)],[.021]*12,mat(mouth,.5))
def ribbon(b,m,q=1):
    b=np.array(b,float)
    for s in(-1,1):
        ell(b+np.array([s*.20*q,0,.03*q]),(.21*q,.10*q,.15*q),m,28,s*.3);ell(b+np.array([s*.10*q,.02,-.17*q]),(.065*q,.045*q,.17*q),m,20,s*.35)
    ell(b+np.array([0,-.06*q,0]),(.08*q,.08*q,.085*q),m)
def yarn(c,r,h):
    m=mat(h,.75);c=np.array(c);ell(c,r*.94,m);g=np.random.RandomState(3)
    for w in range(12):
        ax=Vector(g.normal(size=3)).normalized();e1=ax.orthogonal().normalized();e2=ax.cross(e1)
        for kk in range(6):
            o=(kk-2.5)*.14*r;q=math.sqrt(r*r-o*o);sweep([Vector(c)+ax*o+(e1*math.cos(t)+e2*math.sin(t))*q for t in np.linspace(0,2*math.pi,28)],[.065*r]*28,m,8)
def ar(loc,size,e,c):
    d=bpy.data.lights.new('a','AREA');d.size=size;d.energy=e;d.color=c;o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)

SEG=.873;STAGES=11;KS=.125;TF=2*math.pi*2.55
YARN=['#f6768f','#ffc566','#8fc7a4','#8fbdf3','#c5aef2','#ff9fb6']
class Group:  # everything made inside is moved as one
    def __init__(s,pivot): s.p=Vector(pivot)
    def __enter__(s): s.b=set(o.name for o in col.objects);return s
    def __exit__(s,*a): s.o=[o for o in col.objects if o.name not in s.b]
    def move(s,rot=0,dz=0,sz=1,outer=None):
        from mathutils import Matrix
        m=Matrix.Translation(s.p+Vector((0,0,dz)))@Matrix.Rotation(rot,4,'Y')@Matrix.Diagonal((1,1,sz,1))@Matrix.Translation(-s.p)
        for o in s.o: o.matrix_world=(outer or Matrix())@m
    def hide(s,h):
        for o in s.o: o.hide_render=h
def shell(k):
    Te=TF-SEG*(STAGES-k);r1=.87*math.exp(KS*(Te-TF));T=np.linspace(0,Te,max(60,int(260*Te/TF)));r=.87*np.exp(KS*(T-TF));A=-(T-Te)-.95
    q=k/STAGES;c=(-.40+.22*(1-q),.04,.60+.77*r1)
    P=np.stack([c[0]+r*np.cos(A),c[1]-.25*(r1/.87)*(1-r/r1),c[2]+r*np.sin(A)],1);R=r*.40
    ms=[mat(h,.95) for h in YARN];ix=lambda t:int((TF-t)/SEG+1e-6)%6
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L/=L[-1]
    with Group((c[0],0,.45)) as g:
        sweep(P,R*.97,ms,20,lambda i:ix(T[i]));z=max(.5,(r1/.87)**.6);stitches(P,R,ms,lambda f:ix(np.interp(f,L,T)),.16*z,.18*z)
    return g
def snail(c,cd,bow,pom,k):
    c=mat(c,.95);cd=mat(cd,.95);g={}
    with Group((-.2,0,0)) as g['body']:
        P,R=interp([(-1.75,0,.14,.07),(-1.2,0,.24,.21),(-.4,0,.33,.31),(.45,0,.35,.34),(1.0,0,.46,.38),(1.22,-.03,.85,.36)],80)
        for p,r in list(zip(P,R))[::3]: ell(p,r*.99,cd,18)
        stitches(P,R,[c],lambda f:0)
    H=np.array([1.24,-.1,1.42]);rr=.66
    with Group((1.2,0,.85)) as g['head']:
        zz=np.linspace(-1,1,60)*rr*.985;HP=np.stack([H[0]+0*zz,H[1]+0*zz,H[2]+zz],1);HR=np.sqrt(np.maximum(rr*rr-zz**2,.003))
        ell(H,rr*.99,cd);stitches(HP,HR,[c],lambda f:0,.16,.18)
        fy=lambda x,z:H[1]-(rr+.075)*math.sqrt(max(0,1-((x-H[0])/(rr+.05))**2-((z-H[2])/(rr+.05))**2))
        D=mat('#2b0f1e',.5);x0=H[0]
        for s in(-1,1): x=x0+s*.40;ell((x,fy(x,1.17)+.02,1.17),(.115,.05,.075),mat('#ff8f97',.9))
        sweep([(x0+.10*math.cos(a),fy(x0+.10*math.cos(a),1.25+.075*math.sin(a))-.012,1.25+.075*math.sin(a)) for a in np.linspace(math.pi*1.02,math.pi*1.98,12)],[.026]*12,mat('#7a2440',.5))
    with Group(H) as g['eyes']:
        G=mat('#2b0f1e',.1,0,1);W=mat('#ffffff',.2,0,0,1.2);er=.135
        for s in(-1,1):
            x=x0+s*.27;z=1.44;y=fy(x,z);ell((x,y+.02,z),(er,er*.6,er*1.2),G);ell((x-er*.28,y-er*.55,z+er*.5),(er*.42,er*.18,er*.46),W,16);ell((x+er*.38,y-er*.5,z-er*.5),(er*.2,er*.1,er*.2),W,12)
    with Group(H) as g['happy']:
        for s in(-1,1):
            x=x0+s*.27;sweep([(x+.125*math.cos(a),fy(x+.125*math.cos(a),1.40+.12*math.sin(a))-.012,1.40+.12*math.sin(a)) for a in np.linspace(.06*math.pi,.94*math.pi,14)],[.034]*14,D)
    for s,n in((-1,'fl'),(1,'fr')):
        x=H[0]+s*.28
        with Group((x,-.1,H[2]+.5)) as g[n]:
            sweep([(x,-.1,H[2]+.5),(x+s*.05,-.1,H[2]+.78),(x+s*.13,-.1,H[2]+.98)],[.075,.065,.06],cd,12);ell((x+s*.15,-.1,H[2]+1.05),.135,mat(pom,.95))
    with Group(H) as g['bow']: ribbon((1.10,-.66,.78),mat(bow,.6),1.05)
    if k is not None: g['shell']=shell(k)
    return g
def crown(H=(1.24,-.1,1.42)):
    go=mat('#ffc247',.25,0,.6);
    with Group(H) as g:
        n=40;z=2.13;R=.25;sweep([(H[0]+R*math.cos(a),H[1]+R*math.sin(a),z) for a in np.linspace(0,2*math.pi,n)],[.05]*n,go,10)
        for i in range(7):
            a=2*math.pi*(i+.5)/7-math.pi/2;p=(H[0]+R*math.cos(a),H[1]+R*math.sin(a));e=sweep([(p[0],p[1],z),(p[0]*1.0,p[1],z+.15),(p[0],p[1],z+.27)],[.085,.055,.02],go,10);ell((p[0],p[1],z+.30),.05,mat('#fffaf4',.2,.1,.6),12)
        for i in range(7):
            a=2*math.pi*i/7-math.pi/2;ell((H[0]+R*1.12*math.cos(a),H[1]+R*1.12*math.sin(a),z),.042,mat('#f6476f',.2,0,.8),12)
    return g
def pose(g,f,ph=0,outer=None):
    t=2*math.pi*f/12+ph;S=math.sin;h=.035*S(t);dz=.018*S(t)
    g['body'].move(0,0,1+.012*S(t),outer)
    for k in('head','eyes','happy','bow','fl','fr'):
        if k not in g: continue
        q=g[k];p=q.p;q.p=g['head'].p;q.move(h,dz,1,outer);q.p=p
        if k in('fl','fr'):
            a=.10*S(2*t+(.8 if k=='fl' else 0));from mathutils import Matrix
            m=Matrix.Translation(p)@Matrix.Rotation(a,4,'Y')@Matrix.Translation(-p)
            for o in q.o:o.matrix_world=o.matrix_world@m
    if 'crown' in g: q=g['crown'];q.p=g['head'].p;q.move(h,dz,1,outer)
    if 'shell' in g: g['shell'].move(.022*S(t-.9),.012*S(t-.5),1,outer)
def room():
    mesh([(-15,3,-.02),(15,3,-.02),(15,3,12),(-15,3,12)],[(0,1,2,3)],mat('#ffd3dc',.9),False)
    for i in range(-18,19): mesh([(i*.8-.17,2.98,0),(i*.8+.17,2.98,0),(i*.8+.17,2.98,12),(i*.8-.17,2.98,12)],[(0,1,2,3)],mat('#ffe2e6',.9),False)
    mesh([(-15,-15.9,0),(15,-15.9,0),(15,3,0),(-15,3,0)],[(0,1,2,3)],mat('#ffe3d8',.7),False)
    mesh([(-15,2.9,0),(15,2.9,0),(15,2.9,.35),(-15,2.9,.35)],[(0,1,2,3)],mat('#fff6ee',.6),False)
    sw=6.2;f=lambda x:3.72+.075*((x+sw/2)%sw-sw/2)**2
    sweep([(x,2.7,f(x)) for x in np.linspace(-13,13,130)],[.022]*130,mat('#fffaf4',.6),8)
    for i in range(-20,21):
        x=i*.62;h=['#f6768f','#fff6ee','#ffc566','#a9cdf6','#c9b2f5'][i%5];z=f(x)
        q=mesh([(x-.22,2.66,z),(x+.22,2.66,z),(x,2.66,z-.46)],[(0,1,2)],mat(h,.7),False);q.modifiers.new('s','SOLIDIFY').thickness=.03
    ell((0,-.3,0),(2.35,1.6,.07),mat('#fff3ea',.95),64);ell((0,-.3,.02),(2.0,1.32,.08),mat('#ff9db4',.95),64)
    yarn((-1.95,-1.5,.36),.36,'#6fb1f2')
    # only wide windows see these: a window on one side, a yarn basket on the other
    wx=-4.75;fr=mat('#fffaf4',.5);n=48;arch=[(1.0*math.cos(t),1.0*math.sin(t)+2.35) for t in np.linspace(0,math.pi,n)]+[(-1.0,1.15),(1.0,1.15)]
    mesh([(wx+x*1.14,2.93,(z-2.2)*1.10+2.2) for x,z in arch],[tuple(range(n+2))],fr,False);mesh([(wx+x,2.9,z) for x,z in arch],[tuple(range(n+2))],mat('#a9d3fb',.6,0,0,.40),False)
    for a,b in(((wx,2.85,1.15),(wx,2.85,3.35)),((wx-1,2.85,2.2),(wx+1,2.85,2.2))): sweep([a,b],[.045,.045],fr,8)
    bx=4.0;n=40;pr=[(.0,0),(.62,0),(.74,.3),(.80,.72),(.74,.74),(.66,.4)];v=[(bx+r*math.cos(2*math.pi*j/n),.9+r*math.sin(2*math.pi*j/n),z) for r,z in pr for j in range(n)]
    mesh(v,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(5) for j in range(n)],mat('#e8b98c',.8))
    for q in(.18,.36,.54): rr=.66+.2*q;sweep([(bx+rr*math.cos(a),.9+rr*math.sin(a),q) for a in np.linspace(0,2*math.pi,n)],[.05]*n,mat('#d9a273',.8),8)
    for x,y,z,r,h in((-.34,.8,.86,.36,'#ffc566'),(.32,.75,.88,.38,'#c5aef2'),(.02,1.2,1.05,.38,'#8fc7a4')): yarn((bx+x,y,z),r,h)
RM=Group((0,0,0))
with RM: room()
P=snail('#ffe9cf','#f6d3b0','#e02850','#f6768f',None);SH={}

ar((-4,-6,7),3.5,430,(1,.95,.92));ar((5,-4,4),3,150,(1,.80,.88));ar((0,-9,4),4,50,(1,.92,.95))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.88,.93,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);col.objects.link(co);sc.camera=co
t=Vector((.08,0,1.45));co.location=(0,-16,3.0);co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();cam.sensor_fit='HORIZONTAL'
sc.render.engine='CYCLES';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.view_settings.view_transform='Standard';sc.render.use_persistent_data=False
Z=6  # two picture pixels for every CSS pixel
CROP={'shell':(26,96,92,180),'head':(74,112,122,176),'eyes':(80,130,120,162),'happy':(80,130,120,162),'fl':(74,96,98,132),'fr':(94,96,122,132),'bow':(74,146,118,178),'crown':(78,104,120,132),'friend':(72,146,130,206)}
def catch(g,on):
    for o in g.o:o.is_shadow_catcher=on
from mathutils import Matrix
for job in JOBS:
    n=int(job[5:]) if job.startswith('shell') else None;kind='shell' if n is not None else 'ball' if job.startswith('ball') else job
    if n is not None and n not in SH: SH[n]=shell(n)
    if kind=='crown' and 'crown' not in P: P['crown']=crown()
    if kind=='friend': FR=snail('#e6dbff','#cdb9f5','#ffc566','#ffc566',7);OM=Matrix.Translation((1.42,-2.0,0))@Matrix.Scale(.42,4);pose(FR,0,0,OM);FR['happy'].hide(True)
    if kind=='ball':
        with Group((0,0,0)) as BL: yarn((0,0,1.45),1.0,(YARN+['#fff0e2'])[int(job[4:])])
    sc.render.film_transparent=kind!='room';sc.cycles.samples=SMP*(2 if kind in('room','ball') else 1)
    RM.hide(kind not in('room','friend'));catch(RM,kind=='friend')
    for k,g in P.items(): g.hide(not(k==kind or k=='body' and kind in('room','shell','head','bow')))
    catch(P['body'],kind!='room')
    for q,g in SH.items(): g.hide(q!=n)
    r=sc.render;r.resolution_x=(500 if kind=='room' else 130)*Z;r.resolution_y=281*Z;cam.lens=36*16/5.0*130/(500 if kind=='room' else 130)
    r.use_border=r.use_crop_to_border=kind in CROP
    if kind in CROP: a,b,c,d=CROP[kind];r.border_min_x=a/130;r.border_max_x=c/130;r.border_min_y=1-d/281;r.border_max_y=1-b/281
    if kind=='ball': r.resolution_x=r.resolution_y=144;cam.lens=36*16/2.12;co.location=(0,-16,1.45);co.rotation_euler=(math.pi/2,0,0)
    r.image_settings.color_mode='RGBA';r.filepath=f'{OUT}/{job}.png';bpy.ops.render.render(write_still=True);print('DONE',job,flush=True)
    if kind=='ball': BL.hide(True)
