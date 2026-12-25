# 통나무 산장. 앞벽 y=0, 뒤 y=5.2, x -3.6..3.6, 앞쪽(-y)에 베란다
from snow import *
import lib
def wood(name,tex,scale,hsv,bump=.8,depth=.012,rand=True,snowy=0.):
    m=N(name);co=m.obj()
    if rand:
        r=m.n('ObjectInfo').outputs['Random'];v=m.n('VectorMath',operation='ADD');m.set(v.inputs[0],co);x=m.n('CombineXYZ')
        for i,k in enumerate((37.,19.,11.)):m.set(x.inputs[i],m.math('MULTIPLY',r,k))
        m.set(v.inputs[1],x);co=v.outputs[0]
    t=tex_nodes(m,tex,scale,0,co,bump,depth);q=m.n('HueSaturation');q.inputs['Hue'].default_value,q.inputs['Saturation'].default_value,q.inputs['Value'].default_value=hsv;m.set(q.inputs['Color'],t['diff']);c=q.outputs[0]
    if rand:c=m.mix(1.,c,m.mix(m.n('ObjectInfo').outputs['Random'],(.7,.68,.66),(1.15,1.1,1.05)),'MULTIPLY')
    n=m.noise(1.3,m.pos(),6.);c=m.mix(1.,c,m.mix(m.ramp(n,.35,.7),(.62,.62,.64),(1.05,1.03,1.)),'MULTIPLY')
    if snowy:   # 바람에 날려 붙은 눈가루
        g=m.n('SeparateXYZ');m.set(g.inputs[0],m.n('NewGeometry').outputs['Normal']);h=m.math('MULTIPLY_ADD',m.noise(9.,m.pos(),8.,None,.4,.7),1.2,g.outputs[2]);c=m.mix(m.ramp(h,1.25-snowy,1.5-snowy),c,(.8,.84,.89))
    return m.done(m.bsdf(c,m.math('MULTIPLY_ADD',t['rough'],.8,.15),nor=t['nor'],Specular_IOR_Level=.35))
def log(x0,x1,r,mat,seed=0,n=18):
    rg=random.Random(seed);m=max(4,int((x1-x0)/.16));V=[];F=[];xs=np.linspace(x0,x1,m+1);sd=rg.uniform(0,90);bx=(vn(xs*.6+sd,xs*0+1.)-.5)*.035;bz=(vn(xs*.6+sd,xs*0+7.)-.5)*.02
    for i,x in enumerate(xs):
        for j in range(n):
            a=6.28318*j/n;rr=r*(1+.10*(float(vn(np.array([x*1.1+sd]),np.array([math.cos(a)*1.2+math.sin(a)*2+sd]))[0])-.5));V.append((x,bx[i]+rr*math.cos(a),bz[i]+rr*math.sin(a)))
    for i in range(m):
        for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(range(n)),tuple(range(m*n,(m+1)*n))[::-1]];return V,F
def put_log(x0,x1,y,z,r,mat,seed,axis='x',name='log'):
    V,F=log(x0,x1,r,mat,seed);return mesh(name,V,F,mat,loc=(0,y,z) if axis=='x' else (y,0,z),rot=(0,0,0 if axis=='x' else math.pi/2),ang=50)
def window(cx,z0,z1,w,at,axis,frame,nx=3,ny=2,sash=.035,fh=None):  # 벽 at 위치. axis x: 앞벽
    e=link(bpy.data.objects.new('win',None));e.location=(cx,at,0) if axis=='x' else (at,cx,0);e.rotation_euler=(0,0,0 if axis=='x' else -math.pi/2);h=z1-z0;zc=(z0+z1)/2
    for s in(-1,1):box((s*(w/2+.05),-.02,zc),(.11,.34,h+.22),frame,.008,e);box((0,-.02,zc+s*(h/2+.05)),(w+.22,.36 if s>0 else .40,.11),fh or frame,.008,e)
    for i in range(nx+1):box((-w/2+w*i/nx,-.05,zc),(sash if 0<i<nx else .07,.04,h),frame,.004,e)
    for i in range(ny+1):box((0,-.05,z0+h*i/ny),(w,.04,sash if 0<i<ny else .07),fh or frame,.004,e)
    mesh('pane',[(-w/2,-.05,z0),(w/2,-.05,z0),(w/2,-.05,z1),(-w/2,-.05,z1)],[(0,1,2,3)],pane((.93,.95,.93)),par=e);return e
def cur_mat():
    m=N('curt');n=m.noise(60.,m.obj(),2.);c=m.mix(n,(.62,.50,.36),(.75,.64,.48));a=m.bsdf(c,.9);t=m.n('BsdfTranslucent');m.set(t.inputs[0],(.72,.52,.32));x=m.n('MixShader');m.set(x.inputs[0],.5);m.set(x.inputs[1],a);m.set(x.inputs[2],t.outputs[0]);return m.done(x.outputs[0])
def curtain(x0,x1,y,z0,z1,mat,seed=0,par=None):
    u=np.linspace(0,1,120);z=np.linspace(z0,z1,18);U,Z=np.meshgrid(u,z,indexing='ij');return grid('curt',x0+(x1-x0)*U,y+(.020+.030*vn(U*5+seed,Z*.4))*np.sin(U*24+seed+3.2*vn(U*4+seed*3,Z*.7)+np.sin(Z*2.3+seed)*.35)+.030*vn(U*3+seed,Z*1.6),Z,mat,par)
ROOF=dict(ridge=(2.6,5.05),eave=(-.45,3.12),porch=(-2.45,2.52),back=(5.85,3.0))
def cabin(lit=1.,lantern=1.,snow=.34,sm=None,inside=True,seed=3,porch_snow=True,res=.032,smat=None,wild=.7,slides=((-2.9,-2.3,.55,.8),(2.75,-2.5,.8,.5))):
    rg=random.Random(seed);lg=wood('logs','brown_planks_08',1.7,(.49,.80,.62),1.,.02,snowy=.10);fr=wood('frame','weathered_planks',1.1,(.5,.7,.75),.7,.006);dk=wood('deck','wood_planks_grey',1.4,(.5,.7,.5),.8,.01);pl=wood('gable','weathered_planks',1.9,(.5,.7,.5),1.,.015,False);st=pbr('rustic_stone_wall_02',1.5,bump=1.,depth=.05,hsv=(.5,.5,.42));iw=pbr('raw_plank_wall',2.2,bump=.6,hsv=(.5,.95,.75));R=.140;dz=.252;z0=.45+R
    OPX=[(.15,1.15,.45,2.48),(-2.55,-1.05,1.25,2.35),(1.95,3.05,1.25,2.35)];OPY=[(1.75,3.25,1.25,2.35)]
    def row(a,b,z,ops):
        s=[(a,b)]
        for o in ops:
            if o[2]-.10<z<o[3]+.10:s=[q for p in s for q in((p[0],o[0]-.06),(o[1]+.06,p[1])) if p[0]<o[0] and p[1]>o[1]] if len(s)==1 else [q for p in s for q in(((p[0],o[0]-.06),(o[1]+.06,p[1])) if p[0]<o[0]<p[1] else (p,))]
        return s
    for i in range(10):
        z=z0+i*dz;zy=z+dz/2
        for a,b in row(-3.6-rg.uniform(.26,.36),3.6+rg.uniform(.26,.36),z,OPX):put_log(a,b,0,z,R*rg.uniform(.95,1.06),lg,rg.random()*99)
        put_log(-3.95,3.95,5.2,z,R,lg,rg.random()*99)
        for a,b in row(-.3-rg.uniform(.0,.08),5.5,zy,OPY):put_log(a,b,-3.6,zy,R*rg.uniform(.95,1.06),lg,rg.random()*99,'y')
        put_log(-.32,5.5,3.6,zy,R,lg,rg.random()*99,'y')
    box((0,2.6,.2),(7.5,5.5,.55),st,.03);ry,rz=ROOF['ridge'];ey,ez=ROOF['eave'];py,pz=ROOF['porch'];by,bz=ROOF['back']
    for sx in(-3.62,3.62):mesh('gab',[(sx,-.1,2.9),(sx,5.3,2.9),(sx,ry,rz-.05)],[(0,1,2)],pl)
    def slab(ya,za,yb,zb,x0,x1,t,mat):
        dy,dz_=yb-ya,zb-za;L=math.hypot(dy,dz_);return box(((x0+x1)/2,(ya+yb)/2,(za+zb)/2),(x1-x0,L,t),mat,.008,rot=(math.atan2(dz_,dy),0,0),seg=1)
    X0,X1=-4.25,4.25;rf=wood('roofw','wood_planks_grey',1.4,(.5,.7,.5),.8,.01,snowy=-.12)   # 눈이 벗겨진 자리에 보이는 지붕널
    slab(ey,ez,ry,rz,X0,X1,.07,rf);slab(ry,rz,by,bz,X0,X1,.07,rf);slab(py,pz,ey-.02,ez-.02,X0,X1,.06,rf)
    for sx in(X0-.02,X1+.02):slab(ey,ez-.06,ry,rz-.06,sx-.025,sx+.025,.22,fr);slab(ry,rz-.06,by,bz-.06,sx-.025,sx+.025,.22,fr);slab(py,pz-.05,ey,ez-.05,sx-.025,sx+.025,.18,fr)
    for x in np.linspace(-4.0,4.0,12):slab(py-.10+rg.uniform(-.02,.02),pz-.13,ey+.3,ez-.05,x-.045,x+.045,.13,fr)
    for y,z in((ry,rz-.22),(1.1,3.95),(4.2,3.95)):put_log(-4.15,4.15,y,z,.10,lg,y)
    # 베란다
    for i in range(16):box((0,-.18-i*.142,.40+rg.uniform(-.004,.004)),(7.5,.134,.05),dk,.006,seg=1)
    for x in(-3.55,3.55):box((x,-1.2,.26),(.16,2.3,.22),fr,.01)
    box((0,-2.36,.28),(7.4,.06,.2),fr,.008);put_log(-4.0,4.0,-2.12,2.42,.085,lg,5.5)
    PX=[-3.4,-1.35,-.1,1.45,3.4]
    for x in PX:tube([(x+.004*math.sin(z*5),-2.12,z) for z in np.linspace(.38,2.38,9)],[.075*(1+.05*math.sin(z*7+x)) for z in range(9)],lg,n=14)
    for a,b in((-3.4,-1.35),(-1.35,-.1),(1.45,3.4)):
        box(((a+b)/2,-2.12,1.30),(b-a-.08,.15,.045),fr,.008);box(((a+b)/2,-2.12,.62),(b-a-.08,.06,.07),fr,.008)
        for x in np.arange(a+.2,b-.1,.155):box((x,-2.12,.95),(.045,.045,.66),fr,.004,seg=1)
    for i in range(3):box((.68,-2.52-.28*i,.24-.15*i),(1.45,.30,.06),dk,.01);
    for s in(-.02,1.38):box((s,-2.8,.12),(.06,1.,.34),fr,.01)
    # 문, 창
    box((.65,.02,1.47),(1.0,.07,2.04),pbr('dark_wooden_planks',1.3,rot=math.pi/2,bump=.9,hsv=(.5,.8,.5)),.006)
    for s in(-1,1):box((.65+s*.55,-.03,1.48),(.11,.34,2.16),fr,.008)
    box((.65,-.03,2.55),(1.25,.36,.12),fr,.008);box((.65,-.06,.47),(1.1,.4,.05),fr,.01)
    ir=plain((.03,.028,.026),.45,.9);tube([(1.02,-.05,1.35),(1.02,-.10,1.36),(1.02,-.10,1.56),(1.02,-.05,1.57)],.011,ir)
    for z in(.85,2.1):box((.42,-.022,z),(.5,.012,.05),ir,.002)
    window(-1.8,1.25,2.35,1.5,-.03,'x',fr,3,2);window(2.5,1.25,2.35,1.1,-.03,'x',fr,2,2);window(2.5,1.25,2.35,1.5,-3.63,'y',fr,3,2)
    cm=cur_mat()
    for a,b,s in((-2.55,-2.2,1),(-1.38,-1.05,2),(1.95,2.25,3),(2.78,3.05,4)):curtain(a,b,.22,1.2,2.42,cm,s)
    e=link(bpy.data.objects.new('ce',None));e.location=(-3.38,0,0);e.rotation_euler=(0,0,-math.pi/2)
    for a,b,s in((-3.25,-2.92,5),(-2.1,-1.75,6)):curtain(a,b,0,1.2,2.42,cm,s,e)
    if inside:   # 안쪽: 뒷벽, 바닥, 천장, 가구 몇 개
        box((0,4.95,1.7),(6.9,.04,2.7),iw,.002);box((3.4,2.6,1.7),(.04,4.9,2.7),iw,.002);box((0,2.6,.47),(7,5,.03),pbr('old_wood_floor',2.,hsv=(.5,.9,.7)),.001);box((0,2.6,3.02),(7,5,.04),iw,.002)
        model('Rockingchair_01',(-2.3,1.5,.40),1.,2.6);model('wooden_table_02',(2.4,1.1,.48),1.,.1);box((-1.2,4.75,1.9),(1.5,.24,.04),fr,.004);model('book_encyclopedia_set_01',(-1.75,4.75,1.92),1.)
        box((-1.2,4.75,1.45),(1.5,.24,.04),fr,.004)
        if lit:
            for p,w in(((-1.6,2.7,2.15),95),((2.3,1.5,1.9),55),((-2.6,3.6,1.7),30)):
                l=lamp(p,w*lit,(1,.56,.24),.09);d=l.data.driver_add('energy').driver;d.expression=f'{w*lit}*(1+.035*sin(frame*.43+{p[0]})+.03*sin(frame*1.13+{p[1]})+.02*sin(frame*2.3))'
    # 굴뚝
    box((-1.9,3.7,4.9),(.72,.62,2.6),st,.03);box((-1.9,3.7,6.22),(.84,.74,.10),st,.02)
    # 장작
    pb=pbr('pine_bark',.6,bump=1.,depth=.02,hsv=(.5,.7,.5));cut=pbr('wood_table_worn',.5,hsv=(.52,.7,1.3),bump=.4)
    for r in range(6):
        for c in range(11-(r%2)):
            x=2.05+c*.118+(r%2)*.059;z=.49+r*.104;rr=rg.uniform(.046,.060);L=rg.uniform(.36,.42);V,F=log(-L/2,L/2,rr,pb,rg.random()*50,12);o=mesh('fw',V,F,pb,loc=(x,-.42+rg.uniform(-.02,.02),z),rot=(rg.uniform(0,6),0,math.pi/2));o.data.materials.append(cut);n=len(o.data.polygons);o.data.polygons[n-1].material_index=1;o.data.polygons[n-2].material_index=1
    if lantern:
        LN=.28
        L_=model('Lantern_01',(LN,-1.98,1.80),1.25);tube([(LN,-2.1,2.36),(LN,-1.98,2.37),(LN,-1.98,2.17)],.006,ir)
        for o in L_.children_recursive:
            if o.type=='MESH' and 'glass' in o.name:o.data.materials.clear();o.data.materials.append(pane((.97,.95,.9)))
        if lantern>0:lamp((LN,-1.98,1.915),9*lantern,(1,.52,.2),.02);q=lathe([(0,0),(.010,.008),(.013,.018),(.008,.036),(0,.050)],emit((1,.45,.12),14),n=12,loc=(LN,-1.98,1.89))
    smat=smat or snow_mat('roofsnow',0,1.9,34.,.55)
    if snow:
        settle(-4.4,4.4,-2.6,6.0,7,res,snow,.20,smat,over=2,step=.10,minz=2.2,seed=2,lump=.14,name='roofcap',smooth=3,wild=wild,slides=slides,melt=((-1.9,3.7,.75),),keep=lambda X,Y,Z:(Y>-2.44)&(np.abs(X)<4.26))
        if porch_snow:
            settle(-3.6,3.6,-2.36,-1.95,1.6,.014,snow*.45,.06,smat,step=.05,minz=1.2,over=1,seed=5,wild=wild,name='railcap',only='box')
            settle(-.1,1.45,-3.35,-2.38,.6,.022,snow*.5,.10,smat,step=.05,minz=-.2,over=1,seed=6,wild=wild,name='stepcap',only='box',keep=lambda X,Y,Z:(X>.03)&(X<1.33))
            settle(-3.7,3.7,-2.42,-1.2,.9,.03,snow*.35,.30,smat,step=.04,minz=.35,seed=8,name='deckcap',only='box',keep=lambda X,Y,Z:(Y<-1.95+.45*fbm(X*1.1,Y*2.,4))&(np.abs(X-.68)>.0))
    ic=glass((.93,.97,1.),1.31,.03)
    icicles(-4.2,4.2,-2.50,2.50,95,ic,(.05,.42),seed);icicles(-4.2,-2.6,ey-2.05,2.50,10,ic,(.1,.5),seed+1)
    return smat
