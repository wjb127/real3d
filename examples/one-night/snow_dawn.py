# 4. 새벽. 눈이 그쳤다. 발자국은 지워졌고 굴뚝에 가는 연기만 남았다. 제목
from cabin import *
from cozy import plume
S=reset(frames=96,spp=96,res=(1920,804))
AZ=133.;sky('stierberg_sunrise',sun_az=AZ,st=.55,sat=1.15)
def gz(X,Y):
    X=np.asarray(X,float);Y=np.asarray(Y,float);z=(fbm(X*.11+3,Y*.11,5)-.5)*1.0+(fbm(X*.5,Y*.5+4,4)-.5)*.20+(fbm(X*1.6+.8*Y,Y*.7,4)-.5)*.055
    r=np.hypot(np.maximum(np.abs(X)-4,0),np.maximum(np.abs(Y-1.4)-4.6,0));z=z*sst(0,7,r)+.22*(1-sst(0,6,r))+.16*np.exp(-r*r*2)
    return z-sst(14,60,np.hypot(X,Y))*.9
cabin(lit=.35,lantern=-1,snow=.52,seed=3)
xs=spread(2.,9,.05,120,1.06);ys=spread(-7,7,.05,140,1.06);X,Y=np.meshgrid(xs,ys,indexing='ij');ground(X,Y,gz,snow_mat('gsnow',0,2.6,26.,.7))

F=fir_snow(1500,.85);rg=random.Random(21)
def tree(k,x,y,s):plant(F,k,x,y,float(gz(x,y))-.1,s,rg.uniform(0,6.28))
for k,x,y,s in((0,6.4,6.2,1.35),(1,8.6,3.6,1.2),(2,5.9,-.9,.75),(1,-3.6,9.6,1.5),(0,1.6,10.2,1.6),(2,-7.2,7.,1.1),(1,10.5,8,1.5),(0,-11.5,5.5,1.0),(2,-5.6,-4.6,.30),(1,9.3,-2.6,.55)):tree(k,x,y,s)
for i in range(45):x=rg.uniform(-46,40);y=rg.uniform(16,48);(tree(rg.randrange(3),x,y,rg.uniform(1.1,1.9)) if abs(math.degrees(math.atan2(y+14,x-6.5))-AZ)>6 else None)
plume((-1.9,3.7,6.25))
C0=(7.8,-17.2,1.15);C1=(7.8,-17.2,1.55);T0=(-1.6,0,4.3)
camera(C0,C1,T0,(-1.6,0,4.5),lens=29,foc=18,f=4.)
flakes(C0,T0,2600,1.,20,31,4.1,v=.55,wind=(.25,.1),size=(.002,.004),far=1.6,seed=14,layers=8)
film((2.,160.))
go('snow_dawn')
