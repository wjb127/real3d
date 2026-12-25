from lib import *
# 길이 55m 슈퍼요트. +x가 뱃머리, z=0이 수면
XA=-27.;HT=5.2
def sheer(x):return 4.6+2.3*np.clip((x+4)/32,0,1)**1.8
def xbow(h):return 22.6+5.6*np.clip(h/6.9,-.25,1)**1.25 if np.ndim(h)==0 else 22.6+5.6*np.sign(h)*np.abs(h/6.9)**1.25
def half(u,q):  # u:0 선미~1 뱃머리, q:높이비 0~1
    p=1.75+1.0*q;return (4.35+.65*q)*(1-np.clip((u-.40)/.60,0,1)**p)**(.92-.18*q)*(.93+.07*sst(0,.15,u))
def hullpt(u,h):  # 면 위의 점
    q=np.clip(h/6.9,0,1);xb=22.6+5.6*np.sign(h)*np.abs(h/6.9)**1.25;x=XA+u*(xb-XA)+np.maximum(0,1-u*6)*(h*-.10);b=half(u,q);k=np.clip((h+2.2)/2.2,0,1);return x,b*np.where(h<0,k**.45,1),h
def outline(xa,xf,w,n=64,p=2.6,na=.30,xm=None):  # 앞이 둥근 갑판 윤곽
    xm=xa+(xf-xa)*na if xm is None else xm;o=[]
    t=np.linspace(0,1,n);xs=np.concatenate([np.linspace(xa,xm,8,endpoint=False),xm+(xf-xm)*np.sin(t*np.pi/2)]);y=w*np.where(xs>xm,np.clip(1-np.clip((xs-xm)/(xf-xm),0,1)**p,0,1)**(1/2.1),1.)
    return np.array([(x,-b) for x,b in zip(xs,y)]+[(x,b) for x,b in list(zip(xs,y))[::-1][1:]])
def slab(o,z0,z1,mat,par,bev=.08,shr=.0,**k):
    c=o.mean(0);r=lambda s,z:[(c[0]+(x-c[0])*s,y*s,z) for x,y in o];return rings([r(1-shr,z0),r(1,z0+(z1-z0)*.35),r(1,z0+(z1-z0)*.75),r(.996,z1)],mat,par=par,bev=bev,seg=4,**k)
def yacht(night=False):
    E=link(bpy.data.objects.new('yacht',None));m=N('gel');fl=m.noise(900.,m.obj(),1.);white=m.done(m.bsdf((.83,.84,.84) if not night else (.80,.80,.80),.22,Coat_Weight=1.,Coat_Roughness=.02));navy=plain((.004,.010,.024),.12,Coat_Weight=1.,Coat_Roughness=.01)
    g=N('gls');gk=dict(Emission_Color=(1,.52,.20),Emission_Strength=0.);
    if night:
        o=g.obj();sx=g.n('SeparateXYZ');g.set(sx.inputs[0],o);v=g.n('TexVoronoi',voronoi_dimensions='1D',feature='F1');g.set(v.inputs['W'],sx.outputs[0]);v.inputs['Scale'].default_value=.30;cc=g.n('SeparateColor');g.set(cc.inputs[0],v.outputs[1]);n=g.noise(1.6,o,3.);gk['Emission_Strength']=g.math('MULTIPLY',g.math('MULTIPLY_ADD',cc.outputs[0],.8,.35),g.math('ADD',.20,g.math('MULTIPLY',g.math('MAXIMUM',g.math('MULTIPLY',g.ramp(sx.outputs[2],5.5,6.8),g.math('LESS_THAN',sx.outputs[2],7.)),g.math('MAXIMUM',g.math('MULTIPLY',g.ramp(sx.outputs[2],8.5,9.65),g.math('LESS_THAN',sx.outputs[2],9.9)),g.ramp(sx.outputs[2],10.9,11.85))),1.5)))
    dark=g.done(g.bsdf((.006,.008,.010),.03,Coat_Weight=.5,**gk));teak=pbr('wood_floor_deck',1.5,bump=.5,depth=.004,hsv=(.515,.62,1.5));chrome=plain((.75,.76,.78),.12,1.);uph=pbr('poly_wool_herringbone',.5,hsv=(.5,.08,1.8),bump=.3);grey=plain((.10,.11,.12),.35,.3)
    # 선체
    U=np.concatenate([np.linspace(0,.1,14),np.linspace(.1,1,150)[1:]]);Q=np.linspace(0,1,34);u,q=np.meshgrid(U,Q,indexing='ij');xs=XA+u*52;top=sheer(xs);h=-2.2+(top+2.2)*q;x,y,z=hullpt(u,h)
    for sg in(1,-1):grid('hull',x,sg*y,z,white,E)
    # 물선 띠와 아랫부분
    for sg in(1,-1):
        u2,h2=np.meshgrid(U,np.linspace(-2.1,.42,10),indexing='ij');x2,y2,z2=hullpt(u2,h2);grid('boot',x2,sg*(y2+.012),z2,navy,E)
        u2,h2=np.meshgrid(np.linspace(.0,.985,160),np.linspace(0,1,7),indexing='ij');hh=sheer(XA+u2*52)-.62+.16*h2;x2,y2,z2=hullpt(u2,hh);grid('rub',x2,sg*(y2+.05*np.sin(h2*np.pi)),z2,chrome,E)
        for a,b,z0,z1 in((.20,.315,1.75,2.75),(.335,.45,1.80,2.80),(.47,.575,1.88,2.86),(.60,.68,2.05,2.9),(.70,.76,2.25,2.95),(.055,.085,2.0,2.5),(.10,.13,2.0,2.5)):
            uu=np.linspace(a,b,30);w=np.linspace(-1,1,12);A,B=np.meshgrid(uu,w,indexing='ij');e=np.clip(1-np.abs((A-(a+b)/2)/((b-a)/2))**9,0,1)**.35;hh=(z0+z1)/2+(z1-z0)/2*B*e;x2,y2,z2=hullpt(A,hh);grid('hw',x2,sg*(y2+.02),z2,dark,E)
    # 선미판, 갑판
    n=30;yb=half(0.,1.)
    hh=np.linspace(-2.2,sheer(XA),34);xx,yy,zz=hullpt(np.zeros_like(hh),hh);T=np.linspace(-1,1,20);grid('tr',np.repeat(xx[:,None],20,1),yy[:,None]*T[None],np.repeat(zz[:,None],20,1),white,E)
    uu=np.linspace(0,.985,120);zt=sheer(XA+uu*52);xx,yy,zz=hullpt(uu,zt);grid('deck',np.repeat(xx[:,None],16,1),yy[:,None]*np.linspace(-.965,.965,16)[None],np.repeat(zz[:,None]-.75,16,1),teak,E)
    for sg in(1,-1):grid('blw',np.stack([xx]*3,1),sg*np.stack([yy,yy*.965-.02,yy*.965-.04],1),np.stack([zz,zz+.01,zz-.76],1),white,E)
    box((-28.4,0,.75),(3.2,7.6,.28),white,.08,E);box((-28.4,0,.90),(3.,7.3,.03),teak,.005,E);box((-27.25,0,2.2),(.12,4.2,1.7),dark,.02,E,rot=(0,-.1,0))
    for sg in(1,-1):
        for i in range(8):box((-27.1+i*.30,sg*3.55,1.05+i*.36),(.36,1.1,.12),teak,.01,E)
    # 상부 구조
    D=[(-15.5,14.8,3.95,4.0,6.85,7.05),(-13.,9.6,3.75,7.35,9.7,9.9),(-9.,4.,3.2,10.2,11.9,12.1)]
    S0=[(-23.5,15.6,4.75,6.85,7.3),(-19.5,10.6,4.35,9.7,10.15),(-13.,5.2,3.75,11.95,12.35)]
    for i,(xa,xf,w,z0,z1,_) in enumerate(D):
        rk=(2.6,2.4,2.)[i];o0=outline(xa,xf,w,xm=xa+(xf-xa)*.45);o1=outline(xa+.2,xf-rk,w-.25,xm=xa+(xf-xa)*.45)
        lv=lambda k,s=1.:[(a[0]+(b[0]-a[0])*k,(a[1]+(b[1]-a[1])*k)*s,z0+(z1-z0)*k) for a,b in zip(o0,o1)]
        rings([lv(0),lv(.20)],white,par=E);rings([lv(.20,.995),lv(1.,.995)],dark,par=E);rings([lv(.185,1.004),lv(.215,1.004)],chrome,False,E)
        half_=np.array(lv(.2))[:len(o0)//2+1];sl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(half_,axis=0),axis=1))]);js=sorted({int(np.argmin(np.abs(sl-s))) for s in np.arange(2.4,sl[-1]-.8,2.4)})
        for j in js:   # 창살
            for jj in(j,len(o0)-1-j):p,r=np.array(lv(.2)[jj]),np.array(lv(1.)[jj]);tube([p,r],.035,grey,E,n=6)
    for i,(xa,xf,w,z0,z1) in enumerate(S0):
        o=outline(xa,xf,w,xm=xa+(xf-xa)*.5);slab(o,z0,z1,white,E,.10,.05)
        if i<2:
            slab(outline(xa+.35,xf-3.,w-.3,xm=xa+(xf-xa)*.5),z1-.02,z1+.03,teak,E,.0);rail(outline(xa+.25,xa+(xf-xa)*(.52 if i==0 else .45),w-.18,p=9.,na=.99),z1,E,chrome)
        # 옆 날개벽
        for sg in(1,-1):
            zt2=z0;zb=(4.4,7.3,10.1)[i];xx=xa+(3.5,3.,1.5)[i];mesh('fin',[(xx+2.8,sg*(w-.45),zb),(xx+4.,sg*(w-.45),zb),(xx+1.6,sg*(w-.35),zt2+.1),(xx-.6,sg*(w-.35),zt2+.1)],[(0,1,2,3)],white,par=E).modifiers.new('s','SOLIDIFY').thickness=.16
        if night:
            q=outline(xa+.5,xf-3.2,w-.5,xm=xa+(xf-xa)*.5);tube([(x,y,z0-.03) for x,y in q],.035,emit((1,.62,.30),9),E,n=6,closed=True)
    # 상부 갑판 가구
    for x,y,s in((-20.,0,(2.6,5.4,.45)),(-16.8,2.6,(2.,1.,.42)),(-16.8,-2.6,(2.,1.,.42))):box((x,y,7.35+s[2]/2),s,white,.08,E);cushion((x,y,7.35+s[2]+.08),(s[0]*.96,s[1]*.96,.22),uph,E,puff=.08)
    for y in(-1.8,0,1.8):cushion((-17.3,y,10.45),(2.0,1.4,.28),uph,E,puff=.1)
    lathe([(1.35,0),(1.5,.02),(1.5,.72),(1.2,.75),(1.15,.2),(0,.2)],white,par=E,loc=(-14.6,0,10.15));lathe([(0,.62),(1.18,.62)],plain((.05,.45,.5),.03,IOR=1.33,Emission_Color=(.1,.8,.9),Emission_Strength=1.5 if night else 0.),par=E,loc=(-14.6,0,10.15))
    for x in(17.5,19.8):cushion((x,0,sheer(x)-.4),(2.,4.6-(x-17.5)*.6,.3),uph,E,puff=.08)
    # 마스트와 레이더
    for sg in(1,-1):tube([(-7.6,sg*2.3,12.2),(-6.6,sg*1.6,13.9),(-6.2,sg*.8,14.4),(-6.2,0,14.45)],[.34,.27,.2,.18],white,E,n=14)
    box((-6.3,0,14.55),(1.5,3.4,.16),white,.07,E);lathe([(.45,0),(.62,.12),(.66,.5),(.5,.95),(.2,1.15),(0,1.18)],white,par=E,loc=(-6.6,1.1,14.62));lathe([(.45,0),(.62,.12),(.66,.5),(.5,.95),(.2,1.15),(0,1.18)],white,par=E,loc=(-6.6,-1.1,14.62));tube([(-6.1,0,14.6),(-6.1,0,17.4)],[.09,.03],white,E);box((-5.7,0,15.25),(.22,2.3,.16),white,.05,E)
    for y in(-.8,.8,.3):tube([(-8.,y*2.2,12.3),(-8.6,y*2.2,16.2)],.018,grey,E,n=6)
    # 뱃머리 난간
    uu=np.linspace(.60,.992,46);zz=sheer(XA+uu*52);xx,yy,zz=hullpt(uu,zz)
    for k in(.95,.62,.32):tube(list(zip(xx,yy*.985,zz+k))+list(zip(xx[::-1],-yy[::-1]*.985,zz[::-1]+k)),.026 if k>.9 else .010,chrome,E,n=8)
    for i in range(0,46,3):
        for sg in(1,-1):tube([(xx[i],sg*yy[i]*.985,zz[i]-.02),(xx[i],sg*yy[i]*.985,zz[i]+.95)],.018,chrome,E,n=6)
    for sg in(1,-1):lathe([(0,0),(.16,0),(.16,.35),(.10,.4),(.10,.6),(.18,.66),(0,.68)],chrome,par=E,loc=(22.,sg*.8,sheer(22.)-.75),n=20)
    return E
def rail(o,z,par,mat):
    n=len(o);P=[(x,y,z) for x,y in o]
    for k,r in((1.02,.028),(.68,.009),(.36,.009)):tube([(x,y,zz+k) for x,y,zz in P],r,mat,par,n=8,closed=True)
    d=0.;last=-9
    q=np.array(P)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.vstack([q,q[:1]]),axis=0),axis=1))]);Q=np.vstack([q,q[:1]])
    for s in np.arange(0,L[-1],1.35):p=[np.interp(s,L,Q[:,i]) for i in range(3)];tube([p,(p[0],p[1],p[2]+1.02)],.018,mat,par,n=6)
