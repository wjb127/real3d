# 3. 밤. 난간 위 등불, 눈이 쌓인다. 바람이 한 번 스치면 불꽃이 눕고 뚜껑의 눈이 떨어진다
from snow import *;from cozy import *
from cabin import wood,put_log,window,curtain,cur_mat
S=reset(frames=84,spp=128,res=(1920,804))
sky('snowy_park_01',rot=60,st=.115,tint=(.47,.65,1.),sat=.5)
rl=wood('rail','weathered_planks',.9,(.5,.65,.55),1.,.006,False);lg=wood('logs','brown_planks_08',1.7,(.49,.8,.42),1.,.02)
box((0,0,1.0),(5.,.16,.045),rl,.006);box((0,.0,.88),(5.,.05,.10),rl,.005)
for x in(-1.4,1.25):box((x,.0,.55),(.12,.12,1.0),rl,.008)
for x in np.arange(-1.2,1.2,.15):box((x+.03,0,.55),(.04,.04,.75),rl,.004)
LX,LY,LZ=0.,.012,1.023
L=model('Lantern_01',(LX,LY,LZ),1.,.35)   # 유리는 model()이 바꾼다
gust=lambda t:.85*math.exp(-((t-1.55)/.20)**2)+.35*math.exp(-((t-2.05)/.16)**2)
flame((LX,LY,LZ+.078),.0070,.034,1.7,3.4,.55,seed=1.,gust=gust,rad=.010)
lathe([(0,0),(.0055,0),(.0055,.006),(0,.006)],plain((.02,.015,.01),.9),n=12,loc=(LX,LY,LZ+.074))
sm=snow_mat('macro',.55,.55,420.,.55,(.90,.91,.93),.55)
settle(-1.7,1.6,-.10,.10,1.6,.0042,.062,.045,sm,step=.012,over=2,seed=3,lump=.42,only='box',minz=.99,smooth=2,name='railsnow')
_ls=settle(-.075,.075,-.065,.085,1.6,.0013,.014,.011,sm,step=.0022,over=0,flat=.72,seed=9,lump=.45,only='Lantern_01',minz=LZ+.10,keep=lambda X,Y,Z:(Z<LZ+.222)&(np.hypot(X-LX,Y-LY)<.0325),smooth=3,name='lampsnow',wild=.12);_ls.location.z=.0018
crystals(26000,-.55,.65,-.1,.1,1.6,on=('railsnow','lampsnow'))
# 뚜껑에서 떨어지는 눈
rg=random.Random(5)
for q_ in range(4):
    V=[];F=[];dl=(0,.05,.02,.11)[q_];ox=(0,.012,-.010,.004)[q_];sp=(1.,.7,1.2,.8)[q_]
    for i in range((26,9,12,7)[q_]):
        r=(.0004+.0026*rg.random()**4)*(1.4 if i==0 else 1);c=(rg.gauss(0,.006),rg.gauss(0,.006),rg.gauss(0,.009));b=len(V);V+=[(c[0]+r*rg.uniform(.6,1.2)*q[0],c[1]+r*q[1],c[2]+r*rg.uniform(.6,1.1)*q[2]) for q in((1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1))];F+=[tuple(b+k for k in q) for q in((0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5))]
    cl=mesh('clump',V,F,sm,ang=180)
    for f in range(-1,86):
        t=max(0,f/24-1.62-dl);cl.location=(LX+.036+ox+.12*t*sp,LY-.030-.02*t,LZ+.150-4.6*t*t);s=.8+3.5*t*sp;cl.scale=(s if t>0 else .001,)*3;cl.keyframe_insert('location',frame=f);cl.keyframe_insert('scale',frame=f)
# 뒤: 통나무 벽과 불 켜진 창
WX=1.45;WY=2.25
for i in range(11):
    z=.15+i*.252
    if .95<z<2.2:put_log(-2.5,WX-.72,WY,z,.14,lg,i*3.1);put_log(WX+.72,6.,WY,z,.14,lg,i*4.7)
    else:put_log(-2.5,6.,WY,z,.14,lg,i*5.3)
window(WX,1.0,2.1,1.3,WY-.03,'x',rl,3,2);box((WX,WY+1.7,1.6),(4,.04,2.6),pbr('raw_plank_wall',2.),.0);cm=cur_mat();curtain(WX-.65,WX-.3,WY+.2,.95,2.2,cm,1);curtain(WX+.36,WX+.65,WY+.2,.95,2.2,cm,2);lamp((WX-.2,WY+.95,1.75),30,(1,.56,.24),.08);q=emit((1,.50,.18),1.1);lathe([(.13,0),(.08,.18)],q,n=24,loc=(WX+.12,WY+.95,1.45))
box((1.,1.15,.3),(9,2.1,.06),wood('deck','wood_planks_grey',1.4,(.5,.7,.5)),.002)
mesh('gr',[(-60,-60,-.2),(60,-60,-.2),(60,60,-.2),(-60,60,-.2)],[(0,1,2,3)],snow_mat('g',0))
C0=(-.42,-.98,1.235);C1=(-.385,-.90,1.225);T0=(.045,.05,1.158);T1=(.040,.05,1.156)
camera(C0,C1,T0,T1,lens=58,foc=math.dist(C0,(0,0,1.14))-.02,foc1=math.dist(C1,(0,0,1.14))-.02,f=3.2)
flakes(C0,T0,7000,.22,2.4,58,3.6,v=.95,wind=(.42,.1),size=(.0008,.0021),far=1.5,seed=8,layers=12,power=.6,reject=lambda P:(P[:,1]>2.0));flakes(C0,T0,9000,2.,12,58,3.6,v=1.1,wind=(.42,.1),size=(.002,.004),far=2.,seed=9,layers=8,reject=lambda P:(P[:,1]>2.0))
film((.5,40.))
go('snow_lantern')
