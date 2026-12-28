import bpy,math,random,sys,json,os
G=float(os.environ.get('GROW','1'));HEAD=os.environ.get('HEAD')
import numpy as np
from mathutils import Vector,noise
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
style,out,W,SMP=A[0],A[1],int(A[2]),int(A[3])
random.seed(5);np.random.seed(5)
S={
'candy':dict(sat=(.86,.42,.50),body=(.97,.80,.70),k0=(.50,.010,.045),k1=(.16,.36,.80),bow=(.50,.008,.035),metal=(1,.62,.22),pearl=(.98,.93,.90),key=(1,.95,.90),rim=(.90,.80,1),world=(.90,.82,.92),ws=.32,exp=-.25),
'pearl':dict(sat=(.80,.36,.40),body=(.95,.70,.66),k0=(.98,.90,.86),k1=(.74,.17,.27),bow=(.66,.10,.20),metal=(.95,.62,.34),pearl=(.98,.90,.88),key=(1,.93,.88),rim=(1,.72,.78),world=(.95,.72,.74),ws=.28,exp=-.25),
'cherry':dict(sat=(.20,.006,.022),body=(.93,.74,.66),k0=(.96,.86,.80),k1=(.42,.012,.045),bow=(.30,.006,.025),metal=(1,.66,.28),pearl=(.98,.92,.86),key=(1,.86,.72),rim=(1,.42,.40),world=(.20,.04,.06),ws=.35,exp=.3),
'ballet':dict(sat=(.66,.54,.70),body=(.92,.84,.90),k0=(.97,.95,.97),k1=(.62,.56,.78),bow=(.90,.55,.68),metal=(.90,.88,.92),pearl=(.95,.92,.98),key=(.97,.96,1),rim=(.80,.74,1),world=(.82,.76,.88),ws=.3,exp=-.3)}[style]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;col=sc.collection
def mat(name,c,rough=.4,metal=0,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
    return m
def bump(m,scale,strength,dist=.01,detail=4):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist
    t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
def mesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]);me.update()
    o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def grid(nu,nv,wrap=False):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv if wrap else nv-1),indexing='ij');k=(j+1)%nv
    return np.stack([i*nv+j,(i+1)*nv+j,(i+1)*nv+k,i*nv+k],-1).reshape(-1,4).tolist()
satin=mat('satin',S['sat'],.44 if style=='cherry' else .30,Specular_IOR_Level=.7,Sheen_Weight=.35,Sheen_Roughness=.4,Anisotropic=.5);satin.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value=(1,.9,.9,1)
ribbon=mat('ribbon',S['bow'],.27,Specular_IOR_Level=.8,Sheen_Weight=.4,Anisotropic=.5)
gold=mat('gold',S['metal'],.16,1)
pearl=mat('pearl',S['pearl'],.16,0,Coat_Weight=1,Coat_Roughness=.04,Subsurface_Weight=.25,Subsurface_Scale=.03,Thin_Film_Thickness=380)
bodym=mat('body',S['body'],.26,0,Subsurface_Weight=.55,Subsurface_Scale=.12,Coat_Weight=.7,Coat_Roughness=.1);bodym.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.35,.3)
rose=mat('rose',tuple(x*.45 for x in S['k1']),.4)
# --- knitted shell
g=2.15;N=3.55;Rm=.74+.38*G;nu,nv=2600,220;cols=13
u=np.linspace(0,1,nu);th_end=math.radians(-62)
turn=(u-1)*N;R=Rm*g**turn;ang=th_end-turn*2*math.pi*1.0  # grows clockwise
a=.405*R
Yo=-(Rm-R)*.42
cx=R*np.cos(ang);cz=R*np.sin(ang)
v=np.arange(nv)/nv*2*math.pi
# arc-length rows keep stitches square-ish
ds=np.hypot(np.gradient(cx),np.gradient(cz));sw=2*math.pi*a/cols
rows=np.cumsum(ds/(sw*.82))
U,V=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij')
q=(V/nv*cols)%1-.5;h=np.abs(q)*2                     # 0 centre of the V, 1 edge
ph=(rows[U]-h*.95)%1
strand=np.sqrt(np.clip(1-(2*ph-1)**2,0,1))**.8*np.sqrt(np.clip(1-(2*h-1)**2,0,1))**.7
aa=a[U]*(1+.24*strand-.07)
er=np.stack([np.cos(ang),0*ang,np.sin(ang)],-1)
P=np.stack([cx,Yo,cz],-1)[U]+aa[...,None]*(np.cos(v)[V][...,None]*er[U]+np.sin(v)[V][...,None]*np.array([0,1,0]))
C0=np.array([.35-.60*Rm/1.12,0,.27+1.13*Rm/1.12]);P=P+C0
knit=mat('knit',S['k0'],.75,Sheen_Weight=.7,Sheen_Roughness=.35);bump(knit,260,.35,.006)
sh=mesh('shell',P.reshape(-1,3),grid(nu,nv,True),knit)
ca=sh.data.color_attributes.new('c','FLOAT_COLOR','POINT')
f=np.clip((u-.25)/.75,0,1)[U]
stripe=.5+.5*np.sin(u*N*2*math.pi*1.5)[U]
mix=np.clip(f*.75+.35*(stripe>.62)*f,0,1)[...,None]
BANDS=np.array([(.96,.50,.60),(.99,.93,.86),(.62,.03,.11),(.99,.74,.30),(.96,.50,.60),(.52,.38,.86),(.99,.93,.86),(.36,.66,.40),(.34,.54,.94)])
bi=(np.floor((1-u)*N*7)).astype(int)[U];colr=BANDS[bi%9]
colr=colr*(.32+.68*strand[...,None])
ca.data.foreach_set('color',np.concatenate([colr,np.ones(colr.shape[:2]+(1,))],-1).reshape(-1).astype('f'))
nt=knit.node_tree;at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='c';nt.links.new(at.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
def ball(p,r,m,seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=seg,ring_count=seg//2);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
# pearls on the seam
acc=0;last=-1
for i in range(int(nu*.30),nu-60):
    acc+=ds[i];r=.030+.026*(R[i]/Rm)
    if acc>2.15*r:
        acc=0;p=np.array([cx[i],Yo[i],cz[i]])+C0+a[i]*1.06*(-.70*er[i]+np.array([0,-.74,0]))
        ball(p,r,pearl,24)
ball(C0+np.array([0,Yo[0]-.06,0]),.085,pearl)
# --- body
mb=bpy.data.metaballs.new('b');mb.resolution=.035;mb.render_resolution=.035;mb.threshold=.1;bo=bpy.data.objects.new('b',mb);col.objects.link(bo)
key=[(-2.35,.02,.10),(-1.7,.10,.20),(-.9,.18,.32),(0,.24,.40),(.75,.30,.44),(1.25,.46,.42),(1.52,.82,.36),(1.62,1.22,.33),(1.72,1.58,.36),(1.80,1.74,.38)]
for k in range(len(key)-1):
    for s in np.linspace(0,1,9)[:-1]:
        x,z,r=[key[k][j]*(1-s)+key[k+1][j]*s for j in range(3)]
        e=mb.elements.new();e.co=(x,-.02-.10*max(0,x-1),z);e.radius=r*1.28
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(bo.evaluated_get(dg));bpy.data.objects.remove(bo)
body=bpy.data.objects.new('body',me);col.objects.link(body);me.materials.clear();me.materials.append(bodym);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
sm=body.modifiers.new('s','SMOOTH');sm.factor=.6;sm.iterations=10
def tube(pts,r,m,cyc=False,rad=None,kind='NURBS'):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.resolution_u=8
    s=c.splines.new(kind);s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1);s.points[i].radius=rad[i] if rad else 1
    s.use_cyclic_u=cyc;s.use_endpoint_u=True;s.order_u=4;c.use_fill_caps=True
    o=bpy.data.objects.new('t',c);col.objects.link(o);c.materials.append(m);return o
def stalks(q):
    o=[]
    for (x0,x1,z1,y1,k) in [(1.70,1.56,2.52,-.22,.06),(1.90,2.12,2.46,-.05,.19)]:
        x1-=k*q;z1+=.03*math.sin(q*3.1)
        o+=[tube([(x0,-.12,1.80),(x0,-.14,2.02),((x0+x1)/2+.05*q,(y1-.14)/2,2.25),(x1,y1,z1)],.062,bodym,rad=[1.5,1.05,.8,.72]),ball((x1,y1,z1+.07),.115,pearl)]
    return o
ST=stalks(0)
# --- satin bow
def strip(path,wid,up=(0,0,1),cre=0,nw=26):
    path=np.array(path);n=len(path);vv=[]
    for i,p in enumerate(path):
        for j in range(nw):
            w=j/(nw-1)-.5;s=i/(n-1)
            t=path[min(i+1,n-1)]-path[max(i-1,0)];nrm=np.cross(t,np.array(up));nrm/=np.linalg.norm(nrm)+1e-9
            vv.append(p+np.array(up)*w*wid[i]+nrm*cre*math.sin(w*17+1)*(wid[0]/wid[i])*.9)
    o=mesh('rib',vv,grid(n,nw),ribbon);so=o.modifiers.new('so','SOLIDIFY');so.thickness=.008;ss=o.modifiers.new('ss','SUBSURF');ss.levels=ss.render_levels=1;return o
B=np.array([1.50,-.56,1.12])
for sg in (-1,1):
    s=np.linspace(0,1,60);L=.62
    p=np.stack([B[0]+sg*L*np.sin(math.pi*s)**.85,B[1]-.21*np.sin(2*math.pi*s),B[2]+.16*np.sin(math.pi*s)],-1)
    strip(p,.12+.44*np.sin(math.pi*s)**.9,cre=.016)
    s=np.linspace(0,1,50);p=np.stack([B[0]+sg*(.05+.40*s+.05*np.sin(s*7)),B[1]-.02-.07*np.sin(s*6),B[2]-.05-.92*s],-1)
    d=np.array([1,0,.42*sg]);strip(p,.10+.24*s**.7,up=tuple(d/np.linalg.norm(d)),cre=.012)
k=ball(B+np.array([0,-.05,0]),.115,ribbon);k.scale=(.85,.7,1.15)
tube([(1.36+.36*math.cos(t)*1.0+.22,-.12+.40*math.sin(t),1.10+.04*math.cos(t)) for t in np.linspace(0,2*math.pi,24)[:-1]],.055,ribbon,True)
# --- drape
WIDE=int(os.environ.get('WIDE','0'));ex=330 if WIDE else 0;st_=11/459
nx,ny=460+2*ex,620;X=-5.5-ex*st_+np.arange(nx)*st_;Yv=np.linspace(-9.5,8.6,ny);vs=[]
for x in X:
    for y in Yv:
        n1=noise.noise(Vector((x*.33,y*.33,1.7)));n2=noise.noise(Vector((x*.8,y*.8,5.1)))
        p=x*.75+y*1.05+2.1*n1
        f=(.5+.5*math.sin(p*2.5))**2.2*.34+(.5+.5*math.sin(p*5.3+3*n2+x))**2*.10
        flat=1-math.exp(-((x+.1)**2/4.2+(y)**2/.9));z=(f-.10)*(.12+.88*flat)
        if y>2:
            t=(y-2);z+=.22*t**2.1;y2=2+t*.62;q=.26*math.sin(x*3.1+1.3*n1*3)+.12*math.sin(x*6.7+n2*2);vs.append((x,y2+q*min(1,t*.5),z*1.0));continue
        vs.append((x,y,z))
DR=mesh('drape',vs,grid(nx,ny),satin)
dv=np.array(vs);w_=np.clip((dv[:,1]-1.7)/.9,0,1)[:,None];w_=w_*w_*(3-2*w_)
dcol=np.array(S['sat'])*(1-w_)+np.array((.50,.40,.86))*w_
da=DR.data.color_attributes.new('d','FLOAT_COLOR','POINT');da.data.foreach_set('color',np.concatenate([dcol,np.ones((len(dv),1))],-1).reshape(-1).astype('f'))
st=satin.node_tree;sa=st.nodes.new('ShaderNodeVertexColor');sa.layer_name='d';st.links.new(sa.outputs[0],st.nodes['Principled BSDF'].inputs['Base Color'])
# --- yarn ball + needles
yc=np.array([-1.35,-1.35,.50]);yr=.50;ym=mat('yarn',S['k1'],.8,Sheen_Weight=.7);bump(ym,300,.4,.006);ball(yc,yr*.93,ym)
for w in range(15):
    ax=Vector(np.random.normal(size=3)).normalized();e1=ax.orthogonal().normalized();e2=ax.cross(e1)
    for kk in range(7):
        o=(kk-3)*.052;rr=math.sqrt(max(.01,yr*yr-o*o))*(1+.03*(w/15))
        tube([Vector(yc)+ax*o+(e1*math.cos(t)+e2*math.sin(t))*rr for t in np.linspace(0,2*math.pi,20)[:-1]],.027,ym,True)
for a0,b0 in [((-2.0,-1.65,1.62),(-.75,-1.15,.02)),((-.95,-1.5,1.70),(-1.62,-1.15,.0))]:
    tube([a0,tuple((np.array(a0)+np.array(b0))/2),b0],.03,gold,kind='POLY');ball(a0,.085,gold)
tail=[(-1.0,-1.6,.12),(-.5,-1.9,.10),(.1,-1.7,.13),(.6,-2.05,.10),(1.2,-1.8,.13),(1.7,-2.2,.1),(2.4,-2.0,.12)];tube(tail,.027,ym)
# --- scattered pearls sit on the drape
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();dr=bpy.data.objects['drape']
def onto(x,y):
    ok,l,_,_=dr.ray_cast(Vector((x,y,5)),Vector((0,0,-1)));return l.z if ok else 0
for _ in range(34):
    x=random.uniform(-1.9,2.2);y=random.uniform(-3.3,-1.5);r=random.choice([.045,.06,.06,.08,.11])
    if math.hypot(x-yc[0],y-yc[1])<.75: continue
    ball((x,y,onto(x,y)+r*.85),r,pearl,32)
for i in range(40):
    t=i/39;x=.35+1.75*t;y=-1.15-.32*math.sin(t*5);ball((x,y,onto(x,y)+.05),.052,pearl,24)
if WIDE:  # a few more things out on the satin
    rr_=random.Random(8)
    for _ in range(46):
        x=rr_.choice((-1,1))*rr_.uniform(2.7,8.6);y=rr_.uniform(-3.6,-1.4);r=rr_.choice([.045,.06,.08,.11]);ball((x,y,onto(x,y)+r*.85),r,pearl,32)
    nr_=np.random.RandomState(4)
    for (x,y,r,c) in((-4.7,-.7,.62,(.50,.36,.88)),(4.9,-.9,.52,(.99,.66,.22)),(6.1,.1,.74,(.62,.03,.11)),(-6.6,.3,.80,(.36,.66,.40))):
        m_=mat('side',c,.8,Sheen_Weight=.7);bump(m_,300,.4,.006);q=np.array([x,y,onto(x,y)+r*.86]);ball(q,r*.93,m_)
        for w in range(15):
            ax=Vector(nr_.normal(size=3)).normalized();e1=ax.orthogonal().normalized();e2=ax.cross(e1)
            for kk in range(7):
                o=(kk-3)*.104*r;rr=math.sqrt(max(.01,r*r-o*o))*(1+.03*(w/15));tube([Vector(q)+ax*o+(e1*math.cos(t)+e2*math.sin(t))*rr for t in np.linspace(0,2*math.pi,20)[:-1]],.054*r,m_,True)
# --- lashes: gentle closed eye on the cheek
ok,l,nn,_=body.ray_cast(Vector((1.80,-4,1.70)),Vector((0,1,0)))
if ok:
    def onb(x,z):
        o,q,_,_=body.ray_cast(Vector((x,-4,z)),Vector((0,1,0)));return (x,(q.y if o else l.y)-.004,z)
    tube([onb(1.84+.10*math.cos(t),1.70+.075*math.sin(t)) for t in np.linspace(math.pi*1.05,math.pi*1.95,9)],.010,rose)
    for t in (1.2,1.5,1.8):
        c_,s_=math.cos(t*math.pi),math.sin(t*math.pi);tube([onb(1.84+.10*c_,1.70+.075*s_),onb(1.84+.13*c_,1.70+.11*s_),onb(1.84+.165*c_,1.70+.135*s_)],.007,rose)
LASH=[o for o in bpy.data.objects if o.type=='CURVE' and o.data.materials[0]==rose]
# --- light + camera
def area(loc,size,e,c,tgt=(0,0,1)):
    d=bpy.data.lights.new('a','AREA');d.size=size;d.energy=e;d.color=c;o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)
E=1 if style!='cherry' else 1.15
area((-3.5,-4,5.5),2.2,430*E,S['key']);area((4,1.6,3.6),1.6,330*E,S['rim']);area((3,-6,2.5),3.5,90*E,S['key']);area((-1,1.2,6),1.2,140*E,S['key'])
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*S['world'],1);w.node_tree.nodes['Background'].inputs[1].default_value=S['ws']
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);col.objects.link(co);sc.camera=co
co.location=(.25,-12.5,4.1);tg=Vector((.02,0,1.42));co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
cam.sensor_fit='HORIZONTAL';cam.lens=36*12.9/4.75;cam.dof.use_dof=True;cam.dof.focus_distance=12.4;cam.dof.aperture_fstop=.55
if False:
    co.location=(-.9,-6.6,2.9);tg=Vector((-.12,0,1.62));co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=36*6.9/2.75;cam.dof.focus_distance=5.75;cam.dof.aperture_fstop=.9
sc.render.engine='CYCLES';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=8;sc.cycles.use_adaptive_sampling=True
sc.render.resolution_x=W;sc.render.resolution_y=round(W*844/390)+(W==130);sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=S['exp']+.35
sc.render.image_settings.file_format='PNG';
if WIDE: sc.render.resolution_x=WIDE;cam.lens*=130/WIDE;cam.dof.aperture_fstop*=130/WIDE
NF=12;TP=2*math.pi
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
skip={'drape'};pip=[];ballg=[]
for o in list(bpy.data.objects):
    if o.type not in('MESH','CURVE') or o.name=='drape': continue
    m=o.data.materials[0].name if o.data.materials else ''
    ev=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev);me.transform(o.matrix_world)
    co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);c=co.mean(0)
    n=bpy.data.objects.new('x',me);col.objects.link(n);bpy.data.objects.remove(o)
    if m in('yarn','gold') and c[2]>.2: ballg.append((n,co))
    elif m in('knit','body','ribbon','rose') or (m=='pearl' and c[1]>-1.0 and c[2]>.3): pip.append((n,co,m))
    elif m=='pearl' and c[1]>-.95: pip.append((n,co,m))
# eyes: closed lashes plus an open one
dark=mat('dark',(.05,.008,.02),.08,0,Coat_Weight=1);bdy=[n for n,c,m in pip if m=='body'];big=max(bdy,key=lambda n:len(n.data.vertices))
def yy(x,z):
    o_,q,_,_=big.ray_cast(Vector((x,-4,z)),Vector((0,1,0)));return q.y
y=yy(1.84,1.70);ey=[ball((1.84,y+.02,1.69),.092,dark,32),ball((1.812,y-.07,1.728),.028,mat('w',(1,1,1),.2),16)];ey[0].scale=(.85,.6,1.1)
for t in (.12,.27,.42):
    c_,s_=math.cos(t*math.pi),math.sin(t*math.pi);ey.append(tube([(1.84+k*c_,yy(1.84+k*c_,1.69+q*s_)-.004,1.69+q*s_) for k,q in((.07,.09),(.105,.125),(.13,.165))],.012,dark))
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();op=[]
for o in ey:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co)
    n=bpy.data.objects.new('e',me);col.objects.link(n);bpy.data.objects.remove(o);op.append(n);pip.append((n,co.reshape(-1,3),'open'))
if os.environ.get('CROWN'):
    cx_,cy_,z0,rc=1.80,-.16,2.04,.25
    pts=[tube([(cx_+rc*math.cos(a),cy_+rc*math.sin(a),z0) for a in np.linspace(0,TP,28)[:-1]],.032,gold,True)]
    for k in range(7):
        a=TP*(k+.25)/7;x,y=cx_+rc*math.cos(a),cy_+rc*math.sin(a);u_=TP/14
        L_=[(cx_+rc*math.cos(a-u_),cy_+rc*math.sin(a-u_),z0),(cx_+rc*1.12*math.cos(a),cy_+rc*1.12*math.sin(a),z0+.19),(cx_+rc*math.cos(a+u_),cy_+rc*math.sin(a+u_),z0)]
        pts+=[tube(L_,.022,gold,kind='POLY'),ball((L_[1][0],L_[1][1],z0+.22),.047,pearl,16)]
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in pts:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co)
        n=bpy.data.objects.new('cr',me);col.objects.link(n);bpy.data.objects.remove(o);pip.append((n,co.reshape(-1,3),'crown'))
if os.environ.get('FRIEND'):
    lil=ribbon.copy();lil.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.30,.16,.78,1)
    SC=.40
    for n,c0,m in list(pip):
        if m in('crown','rose'): continue
        q=bpy.data.objects.new('fr',n.data);col.objects.link(q);q.scale=(SC,)*3;q.location=tuple(map(float,os.environ["FRIEND"].split(",")))
        if m=='ribbon': q.material_slots[0].link='OBJECT';q.material_slots[0].material=lil
rose_=[n for n,c,m in pip if m=='rose']
dc=np.empty(len(DR.data.vertices)*3,'f');DR.data.vertices.foreach_get('co',dc);dc=dc.reshape(-1,3)
def setco(n,c): n.data.vertices.foreach_set('co',c.astype('f').ravel());n.data.update()
def pose(i,happy=False):
    t=TP*i/NF
    for n,c0,m in pip:
        c=c0.copy();x,y_,z=c[:,0],c[:,1],c[:,2]
        A=1.6 if happy else 1
        crawl=.07*np.sin(t+ -x*.9)                      # wave runs along the foot
        c[:,0]+=crawl
        c[:,2]+=.045*np.sin(t-1.2-x*1.1)*np.clip(z*1.4,0,1)
        up=np.clip(z-.75,0,None)*np.clip((x-.95)/.4,0,1)
        if m=='knit' or (m=='pearl' and x.mean()<.95): up=up*0
        c[:,0]+=-A*.075*math.sin(t+.5)*up**1.25
        c[:,2]+=-.03*A*(1-math.cos(t+.5))*up
        st=np.clip(z-2.0,0,None);c[:,0]+=A*.16*math.sin(t-.7)*st
        if m=='ribbon': c[:,0]+=.10*np.sin(t-z*4)*np.clip(1.05-z,0,1);c[:,1]-=.05*np.sin(t-z*4+1)*np.clip(1.05-z,0,1)
        setco(n,c)
    q=.13*math.sin(t);cs,sn=math.cos(q),math.sin(q);ce=np.array([-1.35,-1.35,.50])
    for n,c0 in ballg:
        d=c0-ce;c=c0.copy();c[:,0]=ce[0]+d[:,0]*cs+d[:,2]*sn+.06*math.sin(t);c[:,2]=ce[2]-d[:,0]*sn+d[:,2]*cs;setco(n,c)
    c=dc.copy();b=np.clip((c[:,1]-1.6)/1.5,0,1);c[:,0]+=b*.13*np.sin(t+c[:,2]*.9+c[:,0]*.7);c[:,1]+=b*.10*np.sin(t+c[:,0]*1.7);f_=np.clip((-1.9-c[:,1])/1.5,0,1);c[:,2]+=f_*.05*np.sin(t+c[:,0]*1.3+c[:,1]);setco(DR,c)
sc.render.filter_size=1.0;sc.cycles.seed=3
r=os.environ.get('CROP')
if r:
    x0,y0,x1,y1=map(int,r.split(','));H_=sc.render.resolution_y;sc.render.use_border=True;sc.render.use_crop_to_border=True
    sc.render.border_min_x=(x0+.01)/W;sc.render.border_max_x=(x1+.01)/W;sc.render.border_min_y=1-(y1-.01)/H_;sc.render.border_max_y=1-(y0-.01)/H_
E_=os.environ.get('EYE')=='1'
for i in range(NF):
    if len(A)>4 and i not in map(int,A[4].split(',')): continue
    pose(i)
    for n in op:n.hide_render=not E_
    for n in rose_:n.hide_render=E_
    sc.render.filepath=out%i;bpy.ops.render.render(write_still=True)
