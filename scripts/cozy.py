# 실내와 밤 소품: 불꽃, 김(평면, 컵용), 굴뚝 연기(부피), 창 서리, 법랑 컵
from lib import *
import lib
def wob(t,s=0.):return .5*math.sin(t*5.1+s)+.3*math.sin(t*11.7+s*2.3)+.2*math.sin(t*23.+s*.7)
def flame_mat(st=3.4,name='flame',seed=0.):   # 아래는 푸르고 비치고, 심지 위는 어둑하고, 가운데가 밝고, 끝과 가장자리는 주황으로 흐려진다
    m=N(name);sp=m.n('SeparateXYZ');m.set(sp.inputs[0],m.n('TexCoord').outputs['Generated']);z=sp.outputs[2]
    cv=m.n('CombineXYZ');m.set(cv.inputs[0],m.math('MULTIPLY',sp.outputs[0],2.6));m.set(cv.inputs[1],sp.outputs[1]);m.set(cv.inputs[2],m.math('SUBTRACT',m.math('MULTIPLY',z,1.5),m.time(2.6)));n=m.noise(1.3,cv.outputs[0],2.,m.time(.8))   # 위로 흐르는 결
    lw=m.n('LayerWeight');lw.inputs[0].default_value=.5;fc=m.math('SUBTRACT',1.,lw.outputs['Facing']);zz=m.math('MULTIPLY_ADD',m.math('SUBTRACT',n,.5),.34,z)
    c=m.mix(m.ramp(zz,.05,.24),(.07,.16,1.),(1.,.23,.03));c=m.mix(m.math('MULTIPLY',m.ramp(zz,.16,.46),m.ramp(fc,.10,.75)),c,(1.,.56,.17));c=m.mix(m.ramp(zz,.62,1.),c,(1.,.30,.05))
    k=m.math('MULTIPLY',m.ramp(zz,.10,.48,.10,1.),m.ramp(zz,.66,1.05,1.,.22));k=m.math('MULTIPLY',k,m.math('MULTIPLY_ADD',n,.7,.65));a=m.math('MULTIPLY',m.ramp(fc,.02,.80),m.math('MULTIPLY',m.ramp(zz,.0,.40,.22,1.),m.ramp(zz,.74,1.04,1.,.12)))
    e=m.n('Emission');m.set(e.inputs[0],c);m.set(e.inputs[1],m.math('MULTIPLY',k,st));t=m.n('BsdfTransparent');x=m.n('MixShader');m.set(x.inputs[0],a);m.set(x.inputs[1],t.outputs[0]);m.set(x.inputs[2],e.outputs[0]);r=m.done(x.outputs[0]);r.cycles.emission_sampling='NONE';return r
def flame(p,r,h,w,st=3.4,flat=.45,col=(1,.50,.17),seed=0.,gust=None,rad=.008,refl=False,sway=1.):
    """심지 불꽃 + 점광. r 반너비, h 높이(m), w 와트, flat 앞뒤 두께 비율. refl=False 면 유리에 전구처럼 비치지 않는다. gust(t) 0..1 이면 그만큼 눕고 줄어든다
    sway 는 흔들리는 정도. 바람 없는 실내는 .4
    끝이 갈라지고 휘는 모양(셰이프키)을 서로 다른 박자로 섞는다. 매끈한 물방울 하나를 늘였다 줄이면 전구처럼 보인다"""
    nu,na=30,40;u=np.linspace(0,1,nu)[:,None];an=np.linspace(0,2*np.pi,na,endpoint=False)[None];R=r*(.62+.62*u-.1*u*u)*(1-u**2.1)**.8*(1-.16*np.exp(-((u-.10)/.09)**2));X=R*np.cos(an);Y=R*np.sin(an)*flat;q0=np.cos(an)*np.ones_like(u)
    def shape(tip=0.,split=0.,bend=0.,curl=0.,fat=0.):   # tip 봉우리가 치우친 쪽, split 두 갈래, bend 휨, curl S자, fat 배부름
        top=1+.10*q0*tip+split*(.26*np.exp(-((q0-.55)/.38)**2)-.20*np.exp(-((q0+.02)/.30)**2)+.05*np.exp(-((q0+.7)/.3)**2));x=X*(1+fat*.30*np.sin(np.pi*u)+split*.35*u**2)+r*(bend*1.5*u**2+curl*.8*np.sin(2*np.pi*u)*u);return np.stack([x,Y*(1+fat*.2*np.sin(np.pi*u)),h*u*(1+(top-1)*u**1.5)],-1).reshape(-1,3)
    V=shape(.5,.25,.12,.1);F=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(nu-1) for j in range(na)];o=mesh('flame',V,F,flame_mat(st,f'fl{seed}',seed),loc=p,ang=180);o.visible_shadow=False;o.visible_glossy=refl;o.shape_key_add(name='b')
    K=[]
    for n_,kw in(('tip',dict(tip=-1.6)),('split',dict(split=1.)),('bend',dict(bend=1.)),('curl',dict(curl=1.)),('fat',dict(fat=1.))):
        kb=o.shape_key_add(name=n_);d=dict(tip=.5,split=.25,bend=.12,curl=.1);d.update({a:d.get(a,0)+b for a,b in kw.items()});kb.data.foreach_set('co',shape(**d).astype('f4').ravel());kb.slider_min=-2;kb.slider_max=2;K.append(kb)
    l=lamp((p[0],p[1],p[2]+h*.55),w,col,rad,refl=refl);fps=S_().render.fps
    rs=np.random.RandomState(int(seed*97)%9973+1);ph=rs.uniform(0,40,8);nz=lambda t,k,f:float(fbm(np.array([t*f+ph[k]]),np.array([ph[k]*.37]),3)[0]-.5)*2   # 주기가 없는 흔들림
    for f in range(-1,S_().frame_end+2):
        t=f/fps;g=gust(t) if gust else 0.;q=1.5*nz(t,0,1.7)+.35*nz(t,1,6.)
        for kb,v in zip(K,(.5+1.1*nz(t,2,2.1),max(-.2,.1+1.5*nz(t,3,1.6)+.5*g),.9*sway*nz(t,4,1.3)+1.1*g,1.1*sway*nz(t,5,2.6),.9*nz(t,6,1.9))):kb.value=v;kb.keyframe_insert('value',frame=f)
        o.scale=(1+.25*g,1,(1+.22*q)*(1-.50*g));o.rotation_euler=(0,.05*sway*nz(t,7,.9)+.22*g,0);o.keyframe_insert('scale',frame=f);o.keyframe_insert('rotation_euler',frame=f)
        l.data.energy=w*(1+.16*q)*(1-.55*g);l.data.keyframe_insert('energy',frame=f);l.location=(p[0]+.004*q+.015*g,p[1],p[2]+h*.55*(1-.4*g));l.keyframe_insert('location',frame=f)
    return o,l
def S_():
    import lib;return lib.S
def steam(p,w,h,op=.16,col=(1,.93,.85),seed=0.,cam=(0,-1,0)):
    m=N('steam');uv=m.obj();sp=m.n('SeparateXYZ');m.set(sp.inputs[0],uv);X,Z=sp.outputs[0],sp.outputs[2]
    cx=m.n('CombineXYZ');m.set(cx.inputs[0],m.math('MULTIPLY',X,1/w));m.set(cx.inputs[1],m.math('SUBTRACT',m.math('MULTIPLY',Z,.62/w),m.time(.85)));m.set(cx.inputs[2],seed)
    wv=m.n('TexNoise');wv.inputs['Scale'].default_value=1.1;wv.inputs['Detail'].default_value=2.;m.set(wv.inputs['Vector'],cx);ad=m.n('VectorMath',operation='MULTIPLY_ADD');m.set(ad.inputs[0],wv.outputs[1]);ad.inputs[1].default_value=(1.3,1.3,1.3);m.set(ad.inputs[2],cx)
    n=m.noise(1.5,ad.outputs[0],5.,m.time(.35),0,.52);zz=m.math('MULTIPLY',Z,1/h);sway=m.math('MULTIPLY',m.math('SUBTRACT',m.noise(1.,m.n('CombineXYZ',Z=0).outputs[0],1.,m.time(.4)),.5),.4)
    xa=m.math('ABSOLUTE',m.math('ADD',m.math('MULTIPLY',X,2/w),m.math('MULTIPLY',sway,zz)));wd=m.math('MULTIPLY_ADD',zz,.55,.38);side=m.ramp(m.math('DIVIDE',xa,wd),1.,.0)
    d=m.math('MULTIPLY',m.math('MULTIPLY',m.ramp(n,.36,.78),side),m.math('MULTIPLY',m.ramp(zz,0.,.10),m.ramp(zz,1.,.18)));a=m.math('MULTIPLY',d,op)
    b=m.n('BsdfTranslucent');m.set(b.inputs[0],col);d2=m.n('BsdfDiffuse');m.set(d2.inputs[0],col);y=m.n('MixShader');m.set(y.inputs[0],.5);m.set(y.inputs[1],b.outputs[0]);m.set(y.inputs[2],d2.outputs[0]);t=m.n('BsdfTransparent');x=m.n('MixShader');m.set(x.inputs[0],a);m.set(x.inputs[1],t.outputs[0]);m.set(x.inputs[2],y.outputs[0]);mt=m.done(x.outputs[0])
    for i,dy in enumerate((-.012,.014)):
        o=mesh('steam',[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],mt,loc=(p[0],p[1]+dy,p[2]),rot=(0,0,math.atan2(cam[0],-cam[1])+i*.3));o.visible_shadow=False;o.visible_glossy=False;o.visible_diffuse=False
def frost_pane(x0,x1,y,z0,z1,w,h,nx=3,ny=2,amt=1.):   # 칸마다 모서리에서 자라는 서리와 김서림
    m=N('frost');p=m.pos();sp=m.n('SeparateXYZ');m.set(sp.inputs[0],p)
    def cell(v,a,b,n):q=m.math('FRACT',m.math('MULTIPLY',m.math('SUBTRACT',v,a),n/(b-a)));return m.math('ABSOLUTE',m.math('MULTIPLY_ADD',q,2.,-1.)),q
    ax,_=cell(sp.outputs[0],x0,x1,nx);az,qz=cell(sp.outputs[2],z0,z1,ny);e=m.math('MAXIMUM',m.math('POWER',ax,2.5),m.math('POWER',az,2.5));low=m.ramp(qz,.75,0.);n=m.noise(9.,p,6.,None,1.2,.65);cr=m.n('TexVoronoi',feature='DISTANCE_TO_EDGE');m.set(cr.inputs['Scale'],85.);wv=m.n('VectorMath',operation='MULTIPLY_ADD');nn=m.n('TexNoise');nn.inputs['Scale'].default_value=30.;m.set(nn.inputs['Vector'],p);m.set(wv.inputs[0],nn.outputs[1]);wv.inputs[1].default_value=(.03,.03,.03);m.set(wv.inputs[2],p);m.set(cr.inputs['Vector'],wv.outputs[0]);fe=m.ramp(cr.outputs[0],.16,.0)
    k=m.math('ADD',m.math('MULTIPLY',e,m.math('MULTIPLY_ADD',low,.55,.30)),m.math('MULTIPLY_ADD',n,.9,-.52));f=m.ramp(k,.22,.85);f=m.math('MULTIPLY',f,m.math('MULTIPLY_ADD',fe,.45,.5));f=m.math('MULTIPLY',f,amt)
    t=m.n('BsdfTransparent');t.inputs[0].default_value=(.92,.95,.94,1);g=m.n('BsdfGlossy');g.inputs['Roughness'].default_value=.015;fr=m.n('Fresnel');fr.inputs[0].default_value=1.5;lp=m.n('LightPath');x=m.n('MixShader');m.set(x.inputs[0],m.math('MULTIPLY',fr.outputs[0],m.math('SUBTRACT',1.,lp.outputs['Is Shadow Ray'])));m.set(x.inputs[1],t.outputs[0]);m.set(x.inputs[2],g.outputs[0])
    b=m.n('BsdfTranslucent');b.inputs[0].default_value=(.85,.9,.95,1);d=m.n('BsdfDiffuse');d.inputs[0].default_value=(.85,.9,.95,1);yy=m.n('MixShader');yy.inputs[0].default_value=.45;m.set(yy.inputs[1],b.outputs[0]);m.set(yy.inputs[2],d.outputs[0]);zz=m.n('MixShader');m.set(zz.inputs[0],f);m.set(zz.inputs[1],x.outputs[0]);m.set(zz.inputs[2],yy.outputs[0]);mt=m.done(zz.outputs[0])
    return mesh('fpane',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],mt)
def mug(loc,rot=0.,col=(.05,.10,.16),fill=(.03,.012,.005)):   # 이 빠진 법랑 컵 (지름 8.6cm, 높이 8cm)
    e=link(bpy.data.objects.new('mug',None));e.location=loc;e.rotation_euler=(0,0,rot);m=N('enamel');n=m.noise(38.,m.obj(),6.,None,.5,.6);sp=m.n('SeparateXYZ');m.set(sp.inputs[0],m.obj());rim=m.ramp(sp.outputs[2],.0755,.0785);chip=m.ramp(m.math('ADD',n,m.math('MULTIPLY',rim,.17)),.70,.715);sc=m.noise(170.,m.obj(),4.);c=m.mix(rim,m.mix(m.ramp(sc,.55,.8),col,tuple(x*1.6+.02 for x in col)),(.02,.022,.026));c=m.mix(chip,c,(.045,.022,.012));en=m.done(m.bsdf(c,m.math('MULTIPLY_ADD',chip,.5,.16),nor=m.bump(m.noise(14.,m.obj(),3.),.10,.004),Coat_Weight=.4,Coat_Roughness=.06))
    lathe([(0,.003),(.030,.003),(.036,.0),(.0395,.004),(.0415,.012),(.043,.074),(.0445,.078),(.0445,.080),(.0425,.080),(.0415,.076),(.0395,.012),(.034,.006),(0,.006)],en,n=96,par=e)
    a=np.linspace(-1.35,1.35,24);tube([(.041+.030*math.cos(t)**.7 if math.cos(t)>0 else .041,0,.042+.026*math.sin(t)) for t in a],[.0042]*24,en,e,n=12)
    lq=N('coffee');lathe([(0,.066),(.0400,.066),(.0413,.0668)],lq.done(lq.bsdf(fill,.04,nor=lq.bump(lq.noise(30.,lq.obj(),2.,lq.time(.5)),.05,.002),IOR=1.33)),n=64,par=e);return e
def plume(p,h=5.,w=2.4):   # 굴뚝 연기: 평면이 아니라 부피 (줄무늬 방지)
    m=N('plume');sp=m.n('SeparateXYZ');m.set(sp.inputs[0],m.obj());z=m.math('DIVIDE',sp.outputs[2],h);bend=m.math('MULTIPLY',m.math('POWER',z,1.5),-1.5);q=m.n('CombineXYZ');m.set(q.inputs[0],m.math('SUBTRACT',sp.outputs[0],bend));m.set(q.inputs[1],sp.outputs[1]);m.set(q.inputs[2],m.math('SUBTRACT',sp.outputs[2],m.time(.75)))
    nn=m.n('TexNoise');nn.inputs['Scale'].default_value=1.7;nn.inputs['Detail'].default_value=2;m.set(nn.inputs['Vector'],q);of=m.n('VectorMath',operation='SUBTRACT');m.set(of.inputs[0],nn.outputs[1]);of.inputs[1].default_value=(.5,.5,.5);o2=m.n('SeparateXYZ');m.set(o2.inputs[0],of.outputs[0]);am=m.math('MULTIPLY_ADD',z,1.7,.10)
    x=m.math('ADD',m.math('SUBTRACT',sp.outputs[0],bend),m.math('MULTIPLY',o2.outputs[0],am));y=m.math('ADD',sp.outputs[1],m.math('MULTIPLY',o2.outputs[1],am));r=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',x,x),m.math('MULTIPLY',y,y)));R=m.math('MULTIPLY_ADD',z,.95,.15)
    n=m.noise(3.2,q,5.,m.time(.12),.6,.6);d=m.math('MULTIPLY',m.ramp(m.math('DIVIDE',r,R),1.,.15),m.ramp(n,.34,.70));d=m.math('MULTIPLY',d,m.math('MULTIPLY',m.ramp(z,1.,.25),m.math('DIVIDE',.55,R)));v=m.n('VolumePrincipled');v.inputs['Color'].default_value=(.86,.86,.88,1);v.inputs['Anisotropy'].default_value=.35;m.set(v.inputs['Density'],m.math('MULTIPLY',d,.8));m.set(m.out.inputs['Volume'],v)
    V=[(a*w/2-(w*.35),b*w/2,c*h) for a in(-1.3,1) for b in(-1,1) for c in(0,1)];o=mesh('plume',V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m.m,smooth=False,loc=p);return o
