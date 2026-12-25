import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from props import *
reset(frames=144,spp=110);S=bpy.context.scene
ROT=float(os.environ.get('ROT',150));sky('rogland_clear_night',rot=ROT,st=float(os.environ.get('SKY',.42)),tint=(.72,.90,1.30),tilt=24,con=1.2)
sun((-.5,-.35,.8),.05,(.55,.70,1.),1.)
O=villa(True,True,1);root=link(bpy.data.objects.new('V',None))
for o in O:o.parent=root
root.location=(0,0,1.55);root.rotation_euler=(0,0,-.26);villa_lights(root,2.6)
for x,y in((-5.7,-6.3),(-1.1,-6.3),(2.3,-6.3),(5.7,-6.3),(5.7,-3.),(-5.7,-2.4)):lantern(x,y,.0,x,1.05,11.,root)
# 이웃 빌라: 같은 모양 재사용
bpy.context.view_layer.update()
def cp(loc,rot):
    r=link(bpy.data.objects.new('V2',None));r.location=loc;r.rotation_euler=(0,0,rot)
    for o in O:
        q=o.copy();S.collection.objects.link(q);q.parent=r
    for x in(-2.9,0,2.9):lamp((x,-1.,2.2),40,(1,.62,.32),.2,r)
    return r
for i in range(4):cp((-25-19*i,17+5*i+i*i*1.5,1.55),-.26+.05*i)
# 잔교
wd=pbr('wood_floor_deck',2.,rot=1.57,bump=.8,depth=.008,hsv=(.5,.95,.8));ps=pbr('brown_planks_05',1.3,hsv=(.5,.9,.6));J=link(bpy.data.objects.new('J',None));J.location=(-4,8.5,1.5);J.rotation_euler=(0,0,-.30+math.pi)
for i in range(330):box((i*.29,0,0),(.27,2.1,.05),wd,.006,J,seg=1)
for i in range(18):
    for s in(-1,1):tube([(i*5.3+1,s*.98,-6),(i*5.3+1,s*.98,1.0)],.10,ps,J,n=12)
    lantern(i*5.3+1,-.98,1.0,0,.9,11.,J)
# 물과 모래 바닥, 발광 플랑크톤
yy=-26+np.cumsum(np.concatenate([[0],.05*1.0092**np.arange(760)]));xx=np.linspace(-1,1,760);X=xx[:,None]*(16+(yy[None]+26)*.95)-3;Y=np.repeat(yy[None],760,0)
m=N('w');p=m.pos();cd=m.n('CameraData').outputs['View Distance'];n1=m.noise(1.1,p,3.,m.time(.30));n2=m.noise(4.6,p,2.,m.time(.55));nr=m.bump(m.math('MULTIPLY_ADD',n2,.18,n1),m.math('DIVIDE',.42,m.math('MULTIPLY_ADD',cd,.02,1.)),.10)
wm=glass((.80,.97,.97),1.333,0.,nr,m,(.75,.95,.95));ocean(X,Y,wm,z=0,wind=2.6,amp=.10,size=60,res=18,speed=.8,wind_dir=1.)
x=np.linspace(-60,60,400);y=np.linspace(-28,90,400);A_,B_=np.meshgrid(x,y,indexing='ij');Z=-1.9-.55*fbm(A_*.12,B_*.12,5)-np.clip((B_-14)*.05,0,4)
m=N('bed');t=tex_nodes(m,'coast_sand_01',3.,0,None,.9,.05);v=m.n('TexVoronoi',feature='SMOOTH_F1',voronoi_dimensions='4D');v.inputs['Scale'].default_value=.95;m.set(v.inputs['W'],m.time(.4));ad=m.n('VectorMath',operation='ADD');nn=m.n('TexNoise');nn.inputs['Scale'].default_value=.7;m.set(nn.inputs['Vector'],m.pos());m.set(ad.inputs[0],m.pos());m.set(ad.inputs[1],nn.outputs[1]);m.set(v.inputs['Vector'],ad.outputs[0]);cs=m.math('MULTIPLY_ADD',m.math('POWER',m.ramp(v.outputs[0],.25,.95),3.),2.6,.55);cc=m.n('CombineColor');[m.set(cc.inputs[i],cs) for i in range(3)]
c=m.mix(1.,m.mix(1.,t['diff'],(.45,.95,.92),'MULTIPLY'),cc,'MULTIPLY');grid('bed',A_,B_,Z,m.done(m.bsdf(c,.9,nor=t['nor'])))
for x,y,z in((-4.5,-5.2,-.55),(0,-5.8,-.5),(4.6,-4.6,-.55),(4.8,0,-.6),(-5,0,-.6),(0,-1,-.6)):
    l=lamp((x,y,z-.35),120,(.08,.62,1.),.10,root);l.visible_camera=False;l.visible_glossy=False;l.visible_transmission=False
for k in range(5):
    l=lamp((-22-19*k,14+5*k,.7),110,(.08,.62,1.),.2);l.visible_camera=False;l.visible_glossy=False;l.visible_transmission=False
r=np.random.default_rng(3);n=5200;px=r.uniform(-26,20,n);py=-20+26*r.random(n)**1.3;w=fbm(px*.22,py*.22,3);k=w>.47;px,py=px[k],py[k];s=.007+.016*r.random(len(px))**4;V=[];F=[]
for a,b,q in zip(px,py,s):
    i=len(V);V+=[(a-q,b-q,-.05),(a+q,b-q,-.05),(a+q,b+q,-.05),(a-q,b+q,-.05)];F.append((i,i+1,i+2,i+3))
m=N('bio');nz=m.noise(3.,m.pos(),0.,m.time(1.2));e=m.n('Emission');e.inputs[0].default_value=(.05,.55,1,1);m.set(e.inputs[1],m.math('MULTIPLY',m.ramp(nz,.48,.66),5.));mesh('bio',V,F,m.done(e.outputs[0]))
# 야자수 몇 그루와 먼 섬
P=[palm(8.4,1,23,46,.2),palm(7.2,2,22,46,.25)]
for o in P:o.location.z=-500
for i,(a,b,c,s,z) in enumerate(((0,27,24,1.1,.2),(1,32,27,1.,.4),(0,37,23,.95,.3),(1,24,31,1.1,.3),(0,43,29,1.2,.2),(1,29,35,1.2,.3))):inst(P[a],(b,c,z),(0,0,i*2.1),s)
u=np.linspace(-1,1,160);U,W=np.meshgrid(u,u,indexing='ij');grid('isl',U*26+38,W*13+31,-3+4.2*np.clip(1-U*U-W*W,0,1)**.5+.4*fbm(U*6,W*6,4),pbr('coast_sand_01',3.))
rg=random.Random(2)
camera((-13.5,-19.5,1.15),(-8.6,-16.6,1.75),(-3.3,2,5.2),(-1.2,2,4.7),lens=24)
go('s5')
