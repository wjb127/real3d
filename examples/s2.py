import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from props import *
reset(frames=144,spp=80);S=bpy.context.scene
ROT=float(os.environ.get('ROT',0));sky('kloofendal_48d_partly_cloudy_puresky',rot=ROT,st=1.,sat=1.25)
CX,CY=10.,95.;RR=112.
def isl(x,y):return np.hypot((x-CX)*.82,(y-CY)*1.12)-52+(fbm(x*.022+4,y*.022,5)-.5)*62
def land(x,y):
    d=isl(x,y);h=np.where(d<0,2.6*(1-np.exp(np.minimum(d,0)*.07)),-3.4*(1-np.exp(-np.maximum(d,0)*.022)))+(fbm(x*.02+20,y*.02,6)-.5)*3.2*sst(6,60,d);r=np.hypot(x-CX,(y-CY)*1.05)+(fbm(x*.011,y*.011,5)-.5)*150
    return h+2.9*np.exp(-((r-265)/20)**2)-30*sst(275,480,r)+.10*(fbm(x*.5,y*.5,3)-.5)
ax=spread(CX,150,.62,9000,1.03);ay=spread(CY-25,170,.62,9000,1.03);X,Y=np.meshgrid(ax,ay,indexing='ij');Z=land(X,Y);dp=np.maximum(-Z,0);print('@@ 지형',X.size)
m=N('bed');t=tex_nodes(m,'coast_sand_01',5.,0,None,.8,.05);d=m.attr('dep');veg=m.attr('veg');cor=m.attr('cor');big=m.noise(.05,m.pos(),6.);sand=m.mix(1.,t['diff'],m.mix(big,(1.75,1.85,2.05),(2.05,2.2,2.5)),'MULTIPLY');g=tex_nodes(m,'forrest_ground_01',4.);sand=m.mix(veg,sand,m.mix(1.,g['diff'],(.55,.75,.35),'MULTIPLY'));r2=tex_nodes(m,'coral_ground_02',6.);cn=m.ramp(m.math('ADD',m.noise(.35,m.pos(),6.),m.math('MULTIPLY',cor,.8)),.80,1.02);sand=m.mix(cn,sand,m.mix(1.,r2['diff'],(.30,.33,.22),'MULTIPLY'))
wet=m.ramp(m.math('SUBTRACT',m.attr('hh'),m.math('MULTIPLY',big,.25)),.0,.28);sand=m.mix(wet,m.mix(1.,sand,(.62,.58,.52),'MULTIPLY'),sand)
v=m.n('TexVoronoi',feature='SMOOTH_F1',voronoi_dimensions='4D');v.inputs['Scale'].default_value=.34;m.set(v.inputs['W'],m.time(.45));ad=m.n('VectorMath',operation='ADD');nn=m.n('TexNoise');nn.inputs['Scale'].default_value=.25;m.set(nn.inputs['Vector'],m.pos());sc=m.n('VectorMath',operation='SCALE');m.set(sc.inputs[0],nn.outputs[1]);sc.inputs[3].default_value=3.;m.set(ad.inputs[0],m.pos());m.set(ad.inputs[1],sc.outputs[0]);m.set(v.inputs['Vector'],ad.outputs[0]);cs=m.math('MULTIPLY_ADD',m.math('MULTIPLY',m.math('POWER',m.ramp(v.outputs[0],.25,.95),3.),m.ramp(d,.05,.8)),.85,1.05)
ab=m.n('CombineColor')   # 수심에 따른 빛 흡수
for i,k in enumerate((.58,.062,.040)):m.set(ab.inputs[i],m.math('MULTIPLY',m.math('EXPONENT',m.math('MULTIPLY',d,-k*1.45)),cs))
c=m.mix(1.,sand,ab,'MULTIPLY');sca=m.mix(m.ramp(d,.0,14.),(.0,.0,.0),(.002,.045,.11));sc2=m.mix(m.ramp(d,.1,4.),(0,0,0),(.0,.055,.062));c=m.mix(1.,m.mix(1.,c,sc2,'ADD'),sca,'ADD')
b=grid('land',X,Y,Z,m.done(m.bsdf(c,.95,nor=t['nor'],Specular_IOR_Level=.1)));dd=isl(X,Y)
setattr_f(b,'dep',dp);setattr_f(b,'hh',Z);setattr_f(b,'veg',sst(-9,-17,dd+8*(fbm(X*.12,Y*.12,4)-.5)));setattr_f(b,'cor',sst(.55,.70,fbm(X*.035+11,Y*.035,6))*sst(1.2,2.4,dp)*sst(14,6,dp))
# 수면: 얕은 곳은 투명, 파도 마루와 해변 거품
m=N('surf');p=m.pos();cd=m.n('CameraData').outputs['View Distance'];n1=m.noise(.55,p,6.,m.time(.5));n2=m.noise(2.4,p,4.,m.time(.9));nr=m.bump(m.math('MULTIPLY_ADD',n2,.25,n1),m.math('DIVIDE',.55,m.math('MULTIPLY_ADD',cd,.004,1.)),.22)
fr=m.n('Fresnel');fr.inputs[0].default_value=1.333;m.set(fr.inputs['Normal'],nr);gl=m.n('BsdfGlossy');m.set(gl.inputs['Roughness'],m.math('MULTIPLY_ADD',m.ramp(cd,120.,900.),.36,.05));m.set(gl.inputs['Normal'],nr);rf=m.n('BsdfRefraction');rf.inputs['IOR'].default_value=1.12;rf.inputs['Roughness'].default_value=0;m.set(rf.inputs['Normal'],nr);tr=m.n('BsdfTransparent');lp=m.n('LightPath')
a=m.n('MixShader');m.set(a.inputs[0],m.math('MULTIPLY',fr.outputs[0],.85));m.set(a.inputs[1],rf.outputs[0]);m.set(a.inputs[2],gl.outputs[0]);fo=m.attr('foam');fn=m.noise(1.3,p,8.,m.time(.15),.8,.68);fk=m.ramp(m.math('ADD',fo,m.math('MULTIPLY_ADD',fn,1.1,-.75)),.42,.80);fb=m.bsdf((.9,.93,.93),.7);a2=m.n('MixShader');m.set(a2.inputs[0],m.math('MULTIPLY',fk,.92));m.set(a2.inputs[1],a.outputs[0]);m.set(a2.inputs[2],fb);a3=m.n('MixShader');m.set(a3.inputs[0],m.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']));m.set(a3.inputs[1],a2.outputs[0]);m.set(a3.inputs[2],tr.outputs[0])
sea=ocean(X,Y,m.done(a3.outputs[0]),z=0,wind=4.,amp=.16,size=110,res=20,speed=.9,wind_dir=1.);rr=np.hypot(X-CX,(Y-CY)*1.05)+(fbm(X*.011,Y*.011,5)-.5)*150;nf=fbm(X*.06,Y*.06,4)
def surf(f):
    t=f/24;sh=np.exp(-((Z+.10+.13*math.sin(t*.9)+.10*np.sin(t*.7+nf*14))/.10)**2)*.9;q=265+16*nf
    rf=np.zeros_like(X)
    for k in range(3):o=(t*3.2+k*13)%39;rf=np.maximum(rf,np.exp(-((rr-(300-o))/(2.2+o*.10))**2)*math.sin(math.pi*o/39)*(.55+.9*nf))
    setattr_f(sea,'foam',np.clip(np.maximum(sh*sst(-2.,-.2,Z),rf),0,1));sea.data.update()
# 야자숲과 덤불
P=[palm(h,i,24,40,l,big=1.15) for i,(h,l) in enumerate(((8.,.14),(7.,.22),(9.,.12),(6.3,.30),(8.4,.18)))]
for o in P:o.location.z=-900
r=np.random.default_rng(8);n=0;pts=[]
for _ in range(9000):
    x,y=r.uniform(CX-90,CX+90),r.uniform(CY-75,CY+75);d=float(isl(np.array([x]),np.array([y]))[0])
    if d>-6 or(d>-13 and r.random()>.28):continue
    md=2.7 if d<-14 else 4.
    if any((x-a)**2+(y-b)**2<md*md for a,b in pts):continue
    pts.append((x,y));z=float(land(np.array([x]),np.array([y]))[0]);inst(P[r.integers(5)],(x,y,z-.1),(r.normal(0,.05),r.normal(0,.05),r.uniform(0,6.28)),r.uniform(.82,1.2))
print('@@ 야자수',len(pts))
def bush(seed):
    rg=random.Random(seed);V=[];F=[];A=[]
    for i in range(1500):
        a,b=rg.uniform(0,6.28),rg.random()**.6;q=(1.2+.3*rg.random());p=(q*b*math.cos(a),q*b*math.sin(a),q*math.sqrt(max(0,1-b*b*.95))*.8*rg.uniform(.75,1));l=.26;u=Vector((rg.gauss(0,1),rg.gauss(0,1),rg.gauss(.3,.6))).normalized();w=u.cross(Vector((rg.random(),rg.random(),1))).normalized();c=Vector(p);k=len(V);V+=[tuple(c-u*l),tuple(c+w*.09),tuple(c+u*l),tuple(c-w*.09)];F.append((k,k+1,k+2,k+3));A+=[rg.uniform(0,.5)]*4
    o=mesh('bush',V,F,leaf_mat(),ang=180);setattr_f(o,'age',A);o.location.z=-900;return o
B=[bush(i) for i in range(3)];k=0
for _ in range(9000):
    x,y=r.uniform(CX-90,CX+90),r.uniform(CY-75,CY+75);d=float(isl(np.array([x]),np.array([y]))[0])
    if d>-10 or (d<-22 and r.random()>.25):continue
    z=float(land(np.array([x]),np.array([y]))[0]);inst(B[r.integers(3)],(x,y,z-.2),(0,0,r.uniform(0,6.28)),r.uniform(.6,1.6));k+=1
    if k>900:break
# 수상 빌라와 잔교
V=join(villa(False,False,2),'villa');V.location.z=-900
jo=[];wd=pbr('wood_floor_deck',2.,bump=.8,depth=.008,hsv=(.525,.55,1.35));ps=pbr('brown_planks_05',1.3,hsv=(.5,.8,.8));a0,a1=math.radians(188),math.radians(352)
th=np.linspace(a0,a1,900);
for i in range(len(th)-1):
    a=(th[i]+th[i+1])/2;box((CX+RR*math.cos(a),CY+RR*math.sin(a),1.5),(2.3,RR*(th[1]-th[0])*.90,.08),wd,0,rot=(0,0,a),smooth=False)
for a in np.linspace(a0,a1,86):
    for s in(-1,1):tube([(CX+(RR+s)*math.cos(a),CY+(RR+s)*math.sin(a),-7),(CX+(RR+s)*math.cos(a),CY+(RR+s)*math.sin(a),1.75)],.12,ps,n=8)
ar=math.radians(318)
for i in range(230):
    q=RR-1.2-i*.31
    if q<46:break
    box((CX+q*math.cos(ar),CY+q*math.sin(ar),1.5),(.28,2.3,.08),wd,0,rot=(0,0,ar),smooth=False)
for i in range(16):
    q=RR-3-i*4.3
    for s in(-1,1):tube([(CX+q*math.cos(ar)-s*math.sin(ar),CY+q*math.sin(ar)+s*math.cos(ar),-7),(CX+q*math.cos(ar)-s*math.sin(ar),CY+q*math.sin(ar)+s*math.cos(ar),1.7)],.11,ps,n=8)
for i in range(15):
    a=math.radians(193+i*11.1);q=RR+13.5;inst(V,(CX+q*math.cos(a),CY+q*math.sin(a),1.65),(0,0,a+math.pi/2));box((CX+(RR+5)*math.cos(a),CY+(RR+5)*math.sin(a),1.5),(9.,1.5,.08),wd,0,rot=(0,0,a))
camera((-78,-138,46),(-20,-120,60),(4,62,7),(14,66,4),lens=25,ease=.25)
go('s2',surf)
