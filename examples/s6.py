import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from yacht import *
reset(frames=240,spp=80);S=bpy.context.scene
ROT=float(os.environ.get('ROT',150));sky('rogland_clear_night',rot=ROT,st=.11,tilt=24,tint=(.62,.80,1.35))
E=yacht(True);E.location=(0,0,0)
for x in(-20,-12,-4,4,11):
    for s in(-1,1):l=lamp((x,s*6.4,-1.3),280,(.12,.75,1.),.3);l.visible_camera=False;l.visible_glossy=False
for x,z in((-19,6.6),(-16,6.6),(-15.5,9.5),(-11,11.7)):
    for s in(-1,1):lamp((x,s*2.6,z),70,(1,.66,.36),.1,E)
yy=-99+np.cumsum(np.concatenate([[0],.10*1.0098**np.arange(800)]));xx=np.linspace(-1,1,850);X=xx[:,None]*(60+(yy[None]+95)*1.15);Y=np.repeat(yy[None],850,0)
m=N('ns');p=m.pos();cd=m.n('CameraData').outputs['View Distance'];n1=m.noise(.7,p,5.,m.time(.4));n2=m.noise(3.,p,3.,m.time(.7));nr=m.bump(m.math('MULTIPLY_ADD',n2,.2,n1),m.math('DIVIDE',.5,m.math('MULTIPLY_ADD',cd,.010,1.)),.16);g=m.n('VectorMath',operation='MULTIPLY');m.set(g.inputs[0],p);g.inputs[1].default_value=(.036,.13,0);ln=m.n('VectorMath',operation='LENGTH');m.set(ln.inputs[0],g.outputs[0]);gl=m.ramp(ln.outputs['Value'],1.9,.6);b=m.bsdf((.001,.004,.008),.03,nor=nr,IOR=1.333,Emission_Color=(.01,.42,.62),Emission_Strength=m.math('MULTIPLY',gl,m.math('MULTIPLY_ADD',n1,.9,-.18)))
ocean(X,Y,m.done(b),wind=3.4,amp=.22,size=90,res=20,speed=.8,wind_dir=1.4)
# 해안 언덕과 불빛
u=np.linspace(-1,1,900);v=np.linspace(0,1,90);U,W=np.meshgrid(u,v,indexing='ij');X2=U*2600;Y2=900+W*900;H2=(30+190*fbm(U*7+3,W*2.5,6)**1.8*1.6)*np.sin(np.pi*np.clip(W,0,1))**.7-3;grid('hill',X2,Y2,H2,pbr('rock_face_03',60.,tint=(.12,.15,.12)))
r=np.random.default_rng(4);V=[];F=[]
for i in range(1500):
    a=r.integers(0,900);b=int(45*r.random()**2.2);c=(X2[a,b]+r.uniform(-3,3),Y2[a,b],H2[a,b]+4);s=.7+1.3*r.random()**3
    if fbm(np.array([a*.02]),np.array([.5]),3)[0]<.46 or c[2]<3:continue
    k=len(V);V+=[(c[0]-s,c[1]-4,c[2]-s),(c[0]+s,c[1]-4,c[2]-s),(c[0]+s,c[1]-4,c[2]+s),(c[0]-s,c[1]-4,c[2]+s)];F.append((k,k+1,k+2,k+3))
mesh('lts',V,F,emit((1,.60,.26),9))
# 불꽃: 물리 낙하하는 별들과 꼬리
FW=[(.15,(-46,70,46),28,(1,.55,.16)),(.95,(44,80,53),31,(1,.16,.22)),(1.75,(-4,90,64),39,(1,.70,.30)),(2.4,(-76,85,43),28,(.18,.42,1.)),(2.75,(74,85,47),29,(.62,.22,1.)),(3.4,(-30,95,61),37,(1,.58,.18)),(3.65,(34,95,62),37,(1,.64,.24)),(4.45,(0,100,68),50,(1,.68,.34))]
mats=[];obs=[];lt=[]
for i,(t0,c,R,col) in enumerate(FW):
    m=N(f'fw{i}');a=m.attr('hot');e=m.n('Emission');m.set(e.inputs[0],m.mix(m.ramp(a,.55,1.),col,(1,.80,.55)));m.set(e.inputs[1],m.math('MULTIPLY',m.math('POWER',a,2.),9. if i==7 else 15.));tr=m.n('BsdfTransparent');ad=m.n('AddShader');m.set(ad.inputs[0],e.outputs[0]);m.set(ad.inputs[1],tr.outputs[0]);mats.append(m.done(ad.outputs[0]));obs.append(mesh(f'fw{i}',[(0,0,-99)],[],mats[-1]));l=lamp(c,0,col,6.);l.visible_camera=False;l.visible_glossy=False;lt.append(l)
cam=None
def fw(f):
    t=f/24;C=np.array(S.camera.matrix_world.translation)
    for i,(t0,c,R,col) in enumerate(FW):
        a=t-t0;o=obs[i];r=np.random.default_rng(i+20);big=i==7;n=420 if big else 260;lt[i].data.energy=(2.6e6*math.exp(-a*3.2)+3.2e5*math.exp(-a*.9))*(1.6 if big else 1) if 0<=a<4.5 else 0
        P=[];Hh=[]
        if -1.<a<0:   # 상승하는 불씨
            k=1+a;K=np.linspace(max(0,k-.10),k,8);z=c[2]*(1-(1-K)**2);p=np.stack([c[0]+np.sin(K*20)*.5,np.full(8,c[1]),z],-1);P=[p[None]];Hh=[np.linspace(0,.55,8)[None]];W=np.array([[.2]])
        elif 0<=a<(5.2 if big else 3.8):
            g=np.arange(n)+.5;ph=np.arccos(1-2*g/n);an=g*2.39996;d=np.stack([np.cos(an)*np.sin(ph),np.sin(an)*np.sin(ph),np.cos(ph)],-1)+r.normal(0,.05,(n,3));sp=R*(.90+.14*r.random(n));sg=9;tl=(.55 if big else .30)+a*(.16 if big else .07);T=np.maximum(a-tl*np.linspace(1,0,sg)[None]*(.8+.4*r.random((n,1))),0);dr=1.9
            q=(1-np.exp(-T*dr))/1.;p=np.array(c)[None,None]+d[:,None]*(sp[:,None]*q)[...,None];p[...,2]-=3.4*T**2*(.6 if not big else .75)*(1-np.exp(-T*1.2));p[...,0]+=1.2*T
            lf=(3.4 if big else 2.2)*(.7+.6*r.random(n));fade=np.clip(1-a/lf,0,1)**.8;fl=np.where(a>1.1,.45+.9*(np.random.default_rng(f*9+i).random(n)>.45),1.);Hh=[np.linspace(0,1,sg)[None]**1.5*(fade*fl)[:,None]];P=[p];W=(.085+.06*r.random(n))[:,None]*(1.25 if big else 1)
        me=bpy.data.meshes.new('f')
        if P:
            p=P[0];h_=Hh[0];n_,s_=p.shape[:2];tan=np.gradient(p,axis=1);vw=p-C;sd=np.cross(tan,vw);sd/=np.linalg.norm(sd,axis=-1,keepdims=True)+1e-6;w=W*np.linspace(.25,1,s_)[None];L=p-sd*w[...,None];Rr=p+sd*w[...,None];co=np.stack([L,Rr],2).reshape(-1,3);b=(np.arange(n_)[:,None]*s_+np.arange(s_-1)[None]).reshape(-1)*2;fc=np.stack([b,b+1,b+3,b+2],-1);me.from_pydata(co.tolist(),[],fc.tolist());me.attributes.new('hot','FLOAT','POINT').data.foreach_set('value',np.repeat(h_[...,None],2,-1).astype('f4').ravel())
        else:me.from_pydata([(0,0,-99)],[],[])
        me.materials.append(mats[i]);old=o.data;o.data=me;bpy.data.meshes.remove(old)
def h(f):E.location.z=.05*math.sin(f/24*1.1);E.rotation_euler=(.006*math.sin(f/24*.9),0,.16);fw(f)
camera((17,-84,4.6),(4,-97,8.),(0,0,18),(0,0,22),lens=22,ease=.4)
go('s6',h)
