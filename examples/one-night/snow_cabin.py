# 1. 해 진 뒤 푸른 저녁, 산장 바깥. 눈이 내린다
from cabin import *
import lib
S=reset(frames=96,spp=96,res=(1920,804))
sky('snowy_park_01',rot=150,st=.30,tint=(.60,.77,1.),sat=.5)
def gz(X,Y):
    X=np.asarray(X,float);Y=np.asarray(Y,float);z=(fbm(X*.11+3,Y*.11,5)-.5)*1.0+(fbm(X*.55,Y*.55+4,4)-.5)*.30+(fbm(X*1.7,Y*1.3,4)-.5)*.07
    r=np.hypot(np.maximum(np.abs(X)-4,0),np.maximum(np.abs(Y-1.4)-4.6,0));z=z*sst(0,7,r)+.10*(1-sst(0,6,r))+.10*np.exp(-r*r*2)
    z+=sst(16,70,np.hypot(X,Y))*2.2+np.maximum(0,Y-8)*.03
    px=.68+.9*np.sin((-Y-3.2)*.22);d=np.abs(X-px);w=np.exp(-(d/.42)**2)*(Y<-3.0);z=z-.22*w*(1+.6*(fbm(X*3.1,Y*3.1,3)-.5))+.09*np.exp(-((d-.66)/.2)**2)*(Y<-3.0)
    # 반쯤 메워진 발자국
    for i in range(34):
        fy=-3.5-i*.36;fx=.68+.9*math.sin((-fy-3.2)*.22)+(.13 if i%2 else -.13);z=z-.15*np.exp(-(((X-fx)/.10)**2+((Y-fy)/.16)**2)**1.5)
    return z
sm=cabin(lit=3.4,lantern=1.3,snow=.34)
C0=(-8.3,-14.6,1.6);C1=(-7.95,-13.95,1.6);T0=(.35,0,2.55)
xs=spread(-1.5,9,.05,90,1.06);ys=spread(-7,7,.05,100,1.06);X,Y=np.meshgrid(xs,ys,indexing='ij');ground(X,Y,gz,snow_mat('gsnow',0,2.6,26.,.6))
F=fir_snow(1300)
rg=random.Random(11)
def tree(k,x,y,s):plant(F,k,x,y,float(gz(x,y))-.1,s,rg.uniform(0,6.28))
for k,x,y,s in((0,-8.6,5.6,1.25),(1,-6.3,9.6,1.45),(0,5.6,6.6,1.5),(2,6.1,-.2,.95),(1,8.2,3.2,1.3),(0,1.5,10,1.6),(1,-2.8,10.6,1.5),(2,-12.4,3.6,1.2),(2,-5.2,-3.6,.32),(1,10.5,-1.5,1.2)):tree(k,x,y,s)
for i in range(75):
    a=rg.uniform(-.75,.75);d=rg.uniform(14,60);x=d*math.sin(a)+ -1+ .55*d*0;y=6+d*math.cos(a);tree(rg.randrange(3),x*1.25,y,rg.uniform(1.1,2.0))
camera(C0,C1,T0,(.4,0,2.57),lens=33,foc=16,f=2.8)
flakes(C0,T0,90000,.8,34,33,4.1,v=1.25,wind=(.55,.15),size=(.0045,.0095),far=2.4,power=1.0,seed=4,reject=lambda P:(np.abs(P[:,0])<4.3)&(P[:,1]>-2.6)&(P[:,1]<5.9)&(P[:,2]<4.))
film((2.,120.))
go('snow_cabin')
