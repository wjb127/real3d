from lib import *
_c={}
def lantern(x,y,z,r=0.,s=1.,w=5.,par=None):
    if not _c:_c.update(f=plain((.05,.035,.025),.35,.85),g=pane((.98,.97,.94)),k=plain((.85,.72,.52),.45,Subsurface_Weight=.6,Emission_Color=(1,.45,.14),Emission_Strength=1.2),e=emit((1,.50,.16),60))
    e=link(bpy.data.objects.new('lan',None),par);e.location=(x,y,z);e.rotation_euler=(0,0,r);e.scale=(s,)*3;a=.105
    box((0,0,.012),(.25,.25,.024),_c['f'],.004,e);box((0,0,.40),(.25,.25,.02),_c['f'],.004,e)
    for i in(-1,1):
        for j in(-1,1):box((i*a,j*a,.205),(.018,.018,.38),_c['f'],.002,e)
        mesh('g',[(i*a,-a,.03),(i*a,a,.03),(i*a,a,.39),(i*a,-a,.39)],[(0,1,2,3)],_c['g'],par=e);mesh('g',[(-a,i*a,.03),(a,i*a,.03),(a,i*a,.39),(-a,i*a,.39)],[(0,1,2,3)],_c['g'],par=e)
    rings([[(q*d*c,q*d*k,h) for c,k in((-1,-1),(1,-1),(1,1),(-1,1))] for d,h,q in((.115,.41,1),(.055,.47,1))],_c['f'],par=e);tube([(.05*math.cos(t),0,.47+.05*math.sin(t)) for t in np.linspace(0,math.pi,14)],.005,_c['f'],e)
    lathe([(0,.025),(.036,.025),(.036,.155),(.030,.16),(0,.152)],_c['k'],par=e);lathe([(0,.158),(.006,.168),(.0075,.178),(.004,.198),(0,.21)],_c['e'],n=12,par=e)
    l=lamp((0,0,.20),w,(1,.50,.18),.012,e);d=l.data.driver_add('energy').driver;d.expression=f'{w}*(.9+.08*sin(frame*.7+{x*3+y})+.05*sin(frame*1.9+{y*5}))';return e
# ── 수상 빌라 (몸체 7x6m, 데크 포함 약 12x10m). 바닥 z=0, 앞쪽 -y ──
def thatch_mat():
    m=N('thatch');t=tex_nodes(m,'reed_roof_03',1.6,0,None,1.,.05);n=m.noise(.8,m.obj(),5.);c=m.mix(m.ramp(n,.3,.7),(.62,.50,.36),(1.05,.92,.74));return m.done(m.bsdf(m.mix(1.,t['diff'],c,'MULTIPLY'),.9,nor=t['nor']))
def roof(hx,hy,z0,z1,ridge,mat,rg,strands=5200):
    # 여러 겹으로 쌓은 이엉 + 처마 끝 가닥
    P=[]
    nl=9
    for i in range(nl):
        k=i/nl;k2=(i+1.25)/nl;f=lambda q:(ridge+(hx-ridge)*(1-q),hy*(1-q)+.12*q)
        (ax,ay),(bx,by)=f(k),f(min(1,k2));za=z0+(z1-z0)*k;zb=z0+(z1-z0)*min(1,k2);n=46
        def ring(x,y,z,j):
            o=[]
            for s in range(4):
                for t in range(n):
                    u=-1+2*t/n;p=[(u*x,-y),(x,u*y),(-u*x,y),(-x,-u*y)][s];o.append((p[0]+rg.uniform(-j,j),p[1]+rg.uniform(-j,j),z+rg.uniform(-j,j)*.9))
            return o
        P.append(rings([ring(ax*.985,ay*.985,za-.02,.012),ring(ax+.05,ay+.05,za-.05,.028),ring(ax+.03,ay+.03,za+.07,.018),ring(bx,by,zb,.01)],mat,False,ang=180))
    V=[];F=[]
    for i in range(strands):
        s=rg.randrange(4);u=rg.uniform(-1,1);p=[(u*hx,-hy),(hx,u*hy),(-u*hx,hy),(-hx,-u*hy)][s];o=[(0,-1),(1,0),(0,1),(-1,0)][s];l=rg.uniform(.10,.34);q=rg.uniform(-.10,.05);w=.008;t=(-o[1],o[0]);b=len(V);dx=rg.uniform(-.05,.05);r=rg.uniform(0,.45)
        a=(p[0]-o[0]*r,p[1]-o[1]*r,z0+.02+r*(z1-z0)/hy);e=(p[0]+o[0]*(.05+l*.35)+t[0]*dx,p[1]+o[1]*(.05+l*.35)+t[1]*dx,z0-l*.75+q)
        V+=[(a[0]-t[0]*w,a[1]-t[1]*w,a[2]),(a[0]+t[0]*w,a[1]+t[1]*w,a[2]),(e[0]+t[0]*w*.4,e[1]+t[1]*w*.4,e[2]),(e[0]-t[0]*w*.4,e[1]-t[1]*w*.4,e[2])];F.append((b,b+1,b+2,b+3))
    P.append(mesh('fr',V,F,mat));return P
def villa(night=True,detail=True,seed=0):
    rg=random.Random(seed);O=[];dk=pbr('wood_floor_deck',2.,bump=.8,depth=.008,rmul=.85,hsv=(.525,.58,1.2));post=pbr('brown_planks_05',1.3,bump=.6,hsv=(.5,.9,.6));wal=pbr('oak_veneer_01',1.1,bump=.3,hsv=(.5,1.05,.7));th=thatch_mat();fl=pbr('american_walnut_veneer',1.5,bump=.2,rmul=.6);wh=pbr('crepe_satin',.6,hsv=(.5,0.,2.),bump=.5,depth=.004);gl=pane((.95,.97,.96));dm=plain((.03,.025,.02),.4,.7)
    a=O.append
    for i in range(int(12/.145)):a(box((-6+.0725+i*.145,-1.3,-.03),(.135,10.6,.05),dk,.006,seg=1))   # 데크 널
    for x in(-5.8,-2.9,0,2.9,5.8):
        a(box((x,-1.3,-.18),(.16,10.4,.22),post,.01,seg=1))
        for y in(-6.2,-3.,.4,3.6):a(tube([(x,y,-6),(x,y,-.1)],.15,post,n=14))
    a(box((0,.6,.03),(7.,6.,.06),fl,.005))
    for x in(-3.5,-1.17,1.17,3.5):
        for y in(-2.4,3.6):a(box((x,y,1.45),(.17,.17,2.9),post,.012))
    for x in(-3.5,3.5):a(box((x,.6,1.45),(.17,.17,2.9),post,.012))
    for y in(-2.4,3.6):a(box((0,y,2.82),(7.3,.2,.24),post,.012))
    for x in(-3.5,3.5):a(box((x,.6,2.82),(.2,6.2,.24),post,.012))
    a(box((0,3.6,1.4),(6.9,.10,2.7),wal,.004));a(box((3.5,2.1,1.4),(.10,2.9,2.7),wal,.004));a(box((-3.5,2.1,1.4),(.10,2.9,2.7),wal,.004))
    for x0,x1 in((-3.42,-1.25),(1.25,3.42)):   # 앞 유리, 가운데는 열림
        a(mesh('g',[(x0,-2.4,.08),(x1,-2.4,.08),(x1,-2.4,2.7),(x0,-2.4,2.7)],[(0,1,2,3)],gl));xm=(x0+x1)/2;a(box((xm,-2.4,1.4),(.045,.05,2.65),dm,.004));a(box((xm,-2.4,.10),(2.2,.06,.05),dm,.004))
    for sx in(-3.5,3.5):a(mesh('g',[(sx,-2.3,.08),(sx,.55,.08),(sx,.55,2.7),(sx,-2.3,2.7)],[(0,1,2,3)],gl));a(box((sx,-.9,1.4),(.05,.045,2.65),dm,.004))
    O+=roof(5.1,4.7,2.75,6.6,1.5,th,rg,9000 if detail else 1500)
    a(box((0,.6,2.98),(6.9,6.,.05),wal,.0))
    for o in O[-12:]:pass
    # 커튼
    for sx in(-1,1):
        for (x0,x1,yy) in((1.28,1.95,-2.18),(2.95,3.36,-2.18)):
            u=np.linspace(0,1,90);z=np.linspace(.07,2.66,22);U,Z=np.meshgrid(u,z,indexing='ij');g=.55+.45*(1-(Z/2.66))**.5;a(grid('cur',sx*(x0+(x1-x0)*U),yy+.055*np.sin(U*46+np.sin(Z*2)*.5)*g+.02*np.sin(U*17),Z,CUR()))
    # 침대
    a(box((0,2.2,.24),(2.3,2.3,.26),wal,.02));a(cushion((0,2.15,.50),(2.06,2.16,.34),wh,puff=.06));a(cushion((0,1.72,.60),(2.22,1.45,.24),wh,puff=.10,seed=5));a(box((0,3.45,.95),(3.6,.10,1.35),pbr('fabric_leather_01',.8,hsv=(.5,.5,1.2)),.03));thr=pbr('poly_wool_herringbone',.4,tint=(.35,.55,.58),hsv=(.5,.3,1.5));a(cushion((0,1.25,.66),(2.28,.62,.13),thr,puff=.05,seed=6))
    for x in(-.52,.52):a(cushion((x,3.02,.86),(.78,.24,.52),wh,rot=(-.28,0,0),puff=.4,seed=int(x*10)))
    a(cushion((0,2.78,.84),(.62,.20,.38),thr,rot=(-.35,0,0),puff=.5,seed=9))
    sh=N('shade');q=sh.bsdf((.85,.72,.55),.8,Emission_Color=(1,.60,.28),Emission_Strength=7. if night else .3);sh=sh.done(q)
    for x in(-1.55,1.55):a(box((x,3.1,.30),(.5,.45,.5),wal,.015));a(lathe([(0,.55),(.07,.55),(.09,.62),(.055,.75),(.018,.80),(.018,.88)],plain((.55,.5,.44),.35),loc=(x,3.1,0),n=24));a(lathe([(.17,.86),(.12,1.12)],sh,loc=(x,3.1,0),n=32))
    a(box((-2.4,-.6,.28),(1.5,.8,.34),wal,.03));a(cushion((-2.4,-.6,.50),(1.5,.8,.2),wh,puff=.1));a(cushion((-2.95,-.6,.72),(.2,.7,.42),thr,rot=(0,.2,0),puff=.4,seed=3))
    a(box((-2.0,3.53,1.75),(.02,.03,.02),dm,0));a(lathe([(.02,2.95),(.03,2.4),(.25,2.32),(.27,2.18),(.25,2.17),(.22,2.30)],sh,loc=(0,-.3,0),n=32))
    # 데크 가구, 풀, 계단
    lin=wh
    for x in(3.0,4.6):
        a(box((x,-4.6,.17),(.72,1.95,.08),wal,.012))
        for yy in(-5.4,-3.8):
            for sx in(-.3,.3):a(box((x+sx,yy,.07),(.06,.06,.15),wal,.006))
        a(cushion((x,-4.95,.27),(.68,1.3,.14),lin,puff=.12,seed=int(x)));a(cushion((x,-4.02,.45),(.68,.86,.14),lin,rot=(.62,0,0),puff=.12,seed=int(x)+3))
    a(box((-3.2,-4.9,.12),(3.7,2.7,.3),pbr('floor_tiles_06',1.6,tint=(.9,.82,.7)),.02))
    pw=N('vp');nn=pw.noise(3.,pw.pos(),2.,pw.time(.4) if detail else None);a(mesh('vpool',[(-4.85,-6.05,.275),(-1.55,-6.05,.275),(-1.55,-3.75,.275),(-4.85,-3.75,.275)],[(0,1,2,3)],pw.done(pw.bsdf((.02,.30,.34),.02,nor=pw.bump(nn,.25,.05),IOR=1.333,Emission_Color=(.05,.75,.80),Emission_Strength=.55 if night else 0.))))
    for i in range(6):a(box((1.2,-6.75-.30*i,-.24-.24*i),(1.3,.28,.06),dk,.008))
    for sx in(.55,1.85):a(tube([(sx,-6.55,-.12),(sx,-8.5,-1.7)],.05,post))
    return O
_cur=None
def CUR():
    global _cur
    try:
        if _cur and _cur.name:return _cur
    except ReferenceError:pass
    m=N('cur');c=m.bsdf((.86,.80,.70),.85);t=m.n('BsdfTranslucent');t.inputs[0].default_value=(.85,.72,.55,1);x=m.n('MixShader');x.inputs[0].default_value=.5;m.set(x.inputs[1],c);m.set(x.inputs[2],t);_cur=m.done(x.outputs[0]);return _cur
def villa_lights(par,k=1.):
    for x in(-1.55,1.55):lamp((x,3.05,1.0),26*k,(1,.62,.32),.10,par)
    lamp((0,-.3,2.1),42*k,(1,.66,.36),.15,par);lamp((-2.6,.3,2.4),16*k,(1,.64,.34),.12,par);lamp((2.6,.3,2.4),16*k,(1,.64,.34),.12,par)
    for x in(-2.9,0,2.9):lamp((x,-3.1,2.55),7*k,(1,.62,.30),.05,par)
