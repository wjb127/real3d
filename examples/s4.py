import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib;from lib import *
reset(frames=144,spp=96);S=bpy.context.scene
# 노을 바다 쪽(+y)을 보게 하늘을 돌린다
SUN_AZ=float(os.environ.get('ROT',215))
sky('the_sky_is_on_fire',rot=SUN_AZ,st=1.15,sat=1.12)
stone=pbr('floor_tiles_06',2.4,tint=(.95,.82,.68),bump=.25,depth=.004,rmul=.7)
wood=pbr('wood_floor_deck',2.2,bump=.7,depth=.006,rmul=.75,hsv=(.525,.65,1.05))
W=4.2;Y1=9.5
# 풀: 모자이크 타일
m=N('tile');u=m.obj();br=m.n('TexBrick',offset=0.);mp=m.n('Mapping');m.set(mp.inputs[0],u);sp=m.n('SeparateXYZ');m.set(sp.inputs[0],m.n('NewGeometry').outputs['Normal'])
cx=m.n('CombineXYZ');s2=m.n('SeparateXYZ');m.set(s2.inputs[0],u);wall=m.math('GREATER_THAN',m.math('ABSOLUTE',sp.outputs[2]),.5)
wx=m.math('GREATER_THAN',m.math('ABSOLUTE',sp.outputs[0]),.5);a1=m.mix(wx,s2.outputs[0],s2.outputs[1]);
m.set(cx.inputs[0],a1);m.set(cx.inputs[1],m.mix(wall,s2.outputs[2],s2.outputs[1]));m.set(br.inputs['Vector'],cx)
for k,v in(('Scale',1.),('Mortar Size',.0022),('Mortar Smooth',.2),('Brick Width',.05),('Row Height',.05),('Bias',0.)):br.inputs[k].default_value=v
br.inputs['Color1'].default_value=(.010,.085,.115,1);br.inputs['Color2'].default_value=(.05,.26,.30,1);br.inputs['Mortar'].default_value=(.20,.30,.31,1)
cau=m.n('TexVoronoi',feature='SMOOTH_F1',voronoi_dimensions='4D');m.set(cau.inputs['Scale'],1.7);m.set(cau.inputs['W'],m.time(.45));ds=m.n('VectorMath',operation='ADD');nn=m.n('TexNoise');nn.inputs['Scale'].default_value=1.4;m.set(nn.inputs['Vector'],m.pos());m.set(ds.inputs[0],m.pos());m.set(ds.inputs[1],nn.outputs[1]);m.set(cau.inputs['Vector'],ds.outputs[0])
cv=m.math('MULTIPLY_ADD',m.math('POWER',m.ramp(cau.outputs[0],.25,.95),3.),1.6,.75);cc=m.n('CombineColor');[m.set(cc.inputs[i],cv) for i in range(3)]
tile=m.done(m.bsdf(m.mix(1.,br.outputs[0],cc,'MULTIPLY'),.18,nor=m.bump(br.outputs[1],-.5,.002)))
box((0,Y1/2-3,-1.45),(2*W,Y1+6,.1),tile,0);box((-W-.05,Y1/2-3,-.68),(.1,Y1+6,1.5),tile,0);box((W+.05,Y1/2-3,-.68),(.1,Y1+6,1.5),tile,0);box((0,Y1-.06,-.735),(2*W,.22,1.45),tile,.01)
box((0,Y1+.6,-1.5),(2*W+.4,1.2,.1),tile,0)
# 물: 완만한 물결 메시 + 잔물결
x=np.linspace(-W,W,420);y=np.linspace(-6,Y1+.05,620);X,Y=np.meshgrid(x,y,indexing='ij')
m=N('pw');p=m.pos();n1=m.noise(1.5,p,2.,m.time(.34));n2=m.noise(5.5,p,2.,m.time(.55));nr=m.bump(m.math('MULTIPLY_ADD',n2,.16,n1),.34,.05);wm=glass((.93,.995,.99),1.333,0.,nr,m,(.80,.97,.96));pw=grid('pool',X,Y,np.zeros_like(X),wm)
def pool(f):
    t=f/24;Z=sum(a*np.sin(X*kx+Y*ky+t*w+q) for a,kx,ky,w,q in((.0022,1.1,1.7,1.5,0),(.0016,-2.1,1.2,1.9,1),(.001,2.9,-2.6,2.5,2),(.0007,4.2,3.1,3.2,4)));pw.data.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype('f4').ravel());pw.data.update()
# 수중 조명
for sx in(-1,1):
    for yy in(1.,4.2,7.4):
        l=lamp((sx*(W-.12),yy,-.75),260,(.30,.90,1.),.09);l.visible_camera=False;l.visible_transmission=False
# 데크
for sx in(-1,1):
    box((sx*(W+.32),Y1/2-3,.02),(.6,Y1+6,.10),stone,.012);box((sx*(W+5.1),Y1/2-3,.0),(9.,Y1+6,.08),wood,.01)
    box((sx*(W+4.8),Y1/2-3,-1.),(9.6,Y1+6,1.9),pbr('rock_face_03',3.,tint=(.6,.5,.42)),.02)
# 라운저
frame=pbr('oak_veneer_01',.9,bump=.2,hsv=(.5,1.05,.62));linen=pbr('poly_wool_herringbone',.35,tint=(1.,.95,.88),bump=.35,depth=.002,hsv=(.5,.12,1.9),Sheen_Weight=.3);towel=pbr('crepe_satin',.3,hsv=(.5,0.,2.2),bump=.7,depth=.004);rust=pbr('poly_wool_herringbone',.3,tint=(.85,.34,.16),hsv=(.5,.3,1.7),bump=.4,depth=.002)
def lounger(x,y,r):
    e=link(bpy.data.objects.new('L',None));e.location=(x,y,.04);e.rotation_euler=(0,0,r)
    for sx in(-.34,.34):
        box((sx,.0,.26),(.06,1.95,.07),frame,.012,e)
        for yy in(-.85,.55):box((sx,yy,.12),(.06,.06,.25),frame,.01,e)
    for i in range(12):box((0,.93-i*.105,.285),(.64,.07,.025),frame,.006,e)
    cushion((0,.36,.36),(.68,1.26,.14),linen,e,puff=.12,seed=1);b=.62;cushion((0,-.56,.56),(.68,.92,.14),linen,e,rot=(-b,0,0),puff=.12,seed=2)
    box((0,-.58,.47),(.66,.86,.03),frame,.01,e,rot=(-b,0,0));tube([(0,-.55,.30),(0,-.80,.55)],.018,frame,e)
    cushion((0,-.74,.80),(.50,.30,.13),rust,e,rot=(-b,0,0),puff=.5,seed=3)
    # 돌돌 만 수건
    sp=[];
    for i in range(70):a=i*.30;q=.018+a*.0033;sp.append((q*math.cos(a),q*math.sin(a)))
    v=[(sx*.24,c,.50+d) for sx in(-1,1) for c,d in sp];n=len(sp);v=[(p[0],p[1]+.72,p[2]) for p in v];t=mesh('tw',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],towel,par=e,ang=180);so=t.modifiers.new('s','SOLIDIFY');so.thickness=.012
for i,yy in enumerate((2.9,5.3,7.7)):lounger(W+2.15,yy,-math.pi/2-.10+.05*i)
# 협탁과 잔
def table(x,y):
    lathe([(0,.42),(.24,.42),(.25,.43),(.25,.455),(.24,.465),(0,.465)],frame,loc=(x,y,.04));lathe([(.03,0),(.03,.42)],frame,loc=(x,y,.04));lathe([(0,0),(.17,0),(.17,.02),(0,.03)],frame,loc=(x,y,.04))
    g=glass();lathe([(.0,.002),(.033,.002),(.036,.01),(.040,.15),(.038,.15),(.034,.014),(0,.012)],g,loc=(x-.06,y+.04,.505));j=N('juice');jm=j.done(j.bsdf((.95,.28,.03),.1,Transmission_Weight=.55,IOR=1.34));lathe([(0,.0125),(.0335,.0145),(.0372,.115),(0,.115)],jm,loc=(x-.06,y+.04,.505))
table(W+1.35,4.1);table(W+1.35,6.5)
# 파라솔: 처진 천 + 술장식
def parasol(x,y,h=2.75,R=1.85):
    cl=N('cloth');c=cl.bsdf((.86,.78,.66),.8);t=cl.n('BsdfTranslucent');t.inputs[0].default_value=(.9,.70,.48,1);k=cl.n('MixShader');k.inputs[0].default_value=.4;cl.set(k.inputs[1],c);cl.set(k.inputs[2],t);cm=cl.done(k.outputs[0]);n=8;A_=np.linspace(0,2*np.pi,161);rr=np.linspace(.02,1,26);RR,AA=np.meshgrid(rr,A_,indexing='ij');ph=np.abs(((AA*n/(2*np.pi))%1)-.5)*2;sag=(1-ph**2);rad=R*RR*(1-.075*sag*RR);Z=h-.62*RR**1.15-.05*sag*np.sin(np.pi*RR)
    grid('par',x+rad*np.cos(AA),y+rad*np.sin(AA),Z,cm);v=np.linspace(0,1,8);VV,A2=np.meshgrid(v,A_,indexing='ij');ph=np.abs(((A2*n/(2*np.pi))%1)-.5)*2;ra=R*(1-.075*(1-ph**2))+.012*np.sin(A2*60)*VV;grid('val',x+ra*np.cos(A2),y+ra*np.sin(A2),h-.62-.17*VV*(1+.10*np.abs(np.sin(A2*20))),cm)
    tube([(x,y,.04),(x,y,h+.10)],.027,frame);lathe([(0,.0),(.30,0),(.30,.06),(.05,.09),(0,.09)],stone,loc=(x,y,.04))
    for i in range(n):a=2*math.pi*i/n;tube([(x+.05*math.cos(a),y+.05*math.sin(a),h-.03),(x+R*math.cos(a),y+R*math.sin(a),h-.65)],.010,frame)
parasol(W+2.6,4.15);parasol(W+2.7,8.6)
# 등롱
from props import lantern
for sx in(-1,1):
    for i,yy in enumerate((.6,3.4,6.2,9.0)):
        lantern(sx*(W+.36),yy,.07,i*.25)
# 야자수: 흔들리는 관
ps=[palm(8.2,1,24,lean=.16),palm(7.,2,22,lean=.22),palm(9.4,3,25,lean=.12)]
for o in ps:o.location.z=-500
pl=[];rg=random.Random(4)
for i,(k,x,y,s,r) in enumerate([(0,-W-2.6,8.4,.80,2.4),(1,-W-4.4,6.2,.92,1.2),(2,-W-6.9,9.6,.95,4.),(1,W+5.0,10.0,.92,3.6),(0,W+6.6,7.4,.95,.3),(2,W+9.,10.6,.9,2.),(1,-W-9.,3.6,.9,5.)]):
    q=inst(ps[k],(x,y,-.1),(0,0,r),s);pl.append(q);d=q.driver_add('rotation_euler',0).driver;d.expression=f'.008*sin(frame*{.045+.006*i}+{i*1.7})+.004*sin(frame*.13+{i})';d=q.driver_add('rotation_euler',1).driver;d.expression=f'.008*sin(frame*{.052+.004*i}+{i*2.3})'
# 화단
def tidy(e,mats=1.):return e
rk=[]
for i in range(16):
    sx=(-1,1)[i%2];k=('shrub_03','fern_02','calathea_orbifolia_01','shrub_01')[(i//2)%4];y=rg.uniform(7.2,11.) ;x=sx*(W+rg.uniform(1.2,1.6)+(3.5 if sx>0 else rg.uniform(0,6)));e=model(k,(x,y if sx<0 else 10.4+rg.random(),.0),rg.uniform(1.3,2.1),rg.uniform(0,6))
# 먼 바다와 섬
yy=np.concatenate([10+np.cumsum(.16*1.0125**np.arange(640))]);xx=np.linspace(-1,1,900);Yg=np.repeat(yy[None],900,0);Xg=xx[:,None]*(14+Yg*.95)
ocean(Xg,Yg,sea_mat((.004,.012,.020),(.01,.05,.06),ripple=.12,scale=.9,rough=.05),z=-16,wind=5.5,amp=.55,size=160,res=20,speed=1.,wind_dir=2.2)
def isle(x0,y0,w,h,sd,hz):
    n=420;u=np.linspace(-1,1,n);U,V=np.meshgrid(u,u*.5,indexing='ij');wx=fbm(U*2+sd,V*2,4)*.5;e=np.clip(1-(U*U+4*V*V)-.35*fbm(U*4+sd,V*4,4),0,1);r=1-np.abs(2*fbm(U*1.7+sd+wx,V*1.7+sd*2,6,.42)-1);Z=h*e**.85*(.25+r**1.6*.95)+h*.03*fbm(U*40,V*40,3)*(e>0)-8
    m=N('isle');c=m.mix(m.noise(.012,m.obj(),8.),(.018,.03,.012),(.06,.05,.03));b=m.bsdf(c,.9);em=m.n('Emission');em.inputs[0].default_value=(*HZ,1);x=m.n('MixShader');x.inputs[0].default_value=hz;m.set(x.inputs[1],b);m.set(x.inputs[2],em);grid('isle',U*w+x0,V*w+y0,Z-16,m.done(x.outputs[0]))
HZ=(.62,.30,.27)
area((3,-7,5),(3,4,0),(7,4),260,(1,.72,.52))
isle(-1500,3300,900,420,3.1,.30);isle(-2900,5200,1500,650,8.3,.52);isle(2100,3900,1000,480,5.7,.36);isle(3900,6200,1700,760,1.9,.58)
camera((.9,-3.4,.75),(-.2,-1.2,1.75),(.3,10,1.35),(.0,10,.85),lens=24,foc=8.,f=4.)
go('s4',pool)
