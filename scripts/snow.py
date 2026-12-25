# 눈 모듈: 재질, 땅, 어디에나 쌓이는 눈(위에서 광선을 쏴 높이를 재고 덮는다), 눈 덮인 나무, 내리는 눈, 고드름
from lib import *
import lib
from mathutils.bvhtree import BVHTree
def snow_mat(name='snow',sss=0.,tex=1.6,fine=60.,bst=.5,col=(.86,.885,.92),grain=1.):
    m=N(name);p=m.pos();t=tex_nodes(m,'snow_02',tex,0,p,.55,.05,world=True)
    n1=m.noise(fine,p,4.,None,0,.7);n2=m.noise(fine*.16,p,5.,None,.3,.6);h=m.math('MULTIPLY_ADD',n1,.10*grain,m.math('MULTIPLY',n2,.55))
    nr=m.bump(h,bst,.035,t['nor']);c=m.mix(m.ramp(n2,.25,.75),tuple(x*.93 for x in col),col)
    k=dict(Subsurface_Weight=sss,Subsurface_Radius=(1.,1.15,1.3),Subsurface_Scale=.006) if sss else {}
    return m.done(m.bsdf(c,.62,nor=nr,Specular_IOR_Level=.3,**k))
def edt(mask,R):  # 가장자리까지 거리(칸), R칸까지만
    d=np.where(mask,1e3,0.).astype('f4');P=[(1,0,1.),(-1,0,1.),(0,1,1.),(0,-1,1.),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
    d=np.pad(d,1)
    for _ in range(int(R)+2):
        for a,b,w in P:d=np.minimum(d,np.roll(d,(a,b),(0,1))+w)
        d[0]=d[-1]=0;d[:,0]=d[:,-1]=0
    return d[1:-1,1:-1]
def grow(M,Z,k):  # k칸 바깥으로 넓혀 처마처럼 살짝 튀어나오게
    for _ in range(k):
        M2=M.copy();Z2=Z.copy()
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            m=np.roll(M,(a,b),(0,1));z=np.roll(Z,(a,b),(0,1));f=m&~M2;Z2[f]=z[f]-.0;M2|=m
        M,Z=M2,Z2
    return M,Z
def settle(x0,x1,y0,y1,top,res,t,R,mat,skip=None,step=None,over=0,smooth=2,minz=-1e9,seed=0,lump=.25,only=None,keep=None,name='snowcap',flat=.35,wild=.6,wind=(.8,.6),big=None,slides=(),melt=()):
    """장면에 있는 물체 위에 눈을 쌓는다. t 두께, R 모서리 둥글기(m), over 튀어나옴(칸)
    wild 0..1 불규칙함: 바람 부는 쪽은 얇고 반대쪽은 두껍게, 가장자리는 들쭉날쭉, 군데군데 벗겨짐. big 큰 굴곡의 크기(m)
    slides [(x,y,반지름x,반지름y)] 미끄러져 떨어져 나간 자리, melt [(x,y,반지름)] 굴뚝 옆처럼 녹아 얇아진 자리"""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();xs=np.arange(x0,x1,res);ys=np.arange(y0,y1,res);X,Y=np.meshgrid(xs,ys,indexing='ij');Z=np.full(X.shape,-1e6,'f4');M=np.zeros(X.shape,bool);NZ=np.zeros(X.shape,'f4');dn=Vector((0,0,-1))
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):
            h,p,n,_,o,_m=lib.S.ray_cast(dg,Vector((x,y,top)),dn)
            if h and p.z>minz and (only is None or o.name.startswith(only)) and not(skip and o.name.startswith(skip)):Z[i,j]=p.z;NZ[i,j]=abs(n.z);M[i,j]=True
    M&=NZ>flat
    if keep is not None:M&=keep(X,Y,Z)
    step=step or res*2.2;E_=np.zeros_like(M)
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):E_|=(np.roll(Z,(a,b),(0,1))-Z>step)&M   # 높은 물체 옆의 낮은 면은 유지, 낮은 쪽으로 떨어지는 가장자리만 끊는다
    lowside=np.zeros_like(M)
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):lowside|=(Z-np.roll(Z,(a,b),(0,1))>step)
    C=M.copy()
    # 연결은 비슷한 높이끼리만: 경계 칸을 낮은 쪽에서 지운다
    C&=~E_
    big=big or max(R*4,min(x1-x0,y1-y0)*.45);wx,wy=np.array(wind,float)/(np.hypot(*wind)+1e-9);U_,V_=X*wx+Y*wy,-X*wy+Y*wx;lo=fbm(X/big+seed*5.1,Y/big+seed*2.7,3);rag=fbm(X/(R*1.7)+seed*3.3,Y/(R*1.7)-seed,4)
    for a,b,rx,ry in slides:C&=((X-a)/rx)**2+((Y-b)/ry)**2>.55+1.1*rag
    if wild:   # 가장자리를 들쭉날쭉하게 깎고, 얇은 곳은 아예 벗긴다
        d0=edt(C,R*2.4/res+2)*res;C&=~(d0<R*2.2*wild*np.clip((rag-.47)*3.2+(lo-.5)*2.2,0,1));C&=~((lo<.5-.62*(1-.55*wild))&(rag<.42))
    if wild or slides:   # 칸 단위 톱니를 없앤다: 이웃 다수결
        C0_=C.copy()
        for _ in range(5):
            s=sum(np.roll(C,(a,b),(0,1)).astype('i1') for a in(-1,0,1) for b in(-1,0,1));C=np.where(s>=5,C0_|C,False)&M
    if over:
        Zt=Z.copy();C,Z=grow(C,Z,over);Z=np.where(M&(np.abs(Zt-Z)<step),Zt,Z)   # 아래에 진짜 면이 있으면 그 높이를 쓴다(비탈에서 뜨지 않게)
    for _ in range(smooth):
        s=np.zeros_like(Z);w=np.zeros_like(Z)
        for a in(-1,0,1):
            for b in(-1,0,1):q=np.roll(C,(a,b),(0,1))&(np.abs(np.roll(Z,(a,b),(0,1))-Z)<step*1.5);s+=np.where(q,np.roll(Z,(a,b),(0,1)),0);w+=q
        Z=np.where(C&(w>0),s/np.maximum(w,1),Z)
    D=np.maximum(0,edt(C,R/res+2)-1)*res;k=np.clip(D/R,0,1);prof=np.sqrt(np.clip(1-(1-k)**2,0,1));nz=fbm(X/(R*3.2)+seed*7.3,Y/(R*3.2)+seed*3.1,4);T=t*prof*(1-lump+2*lump*nz)
    if wild:
        q=(U_-U_.min())/max(1e-6,np.ptp(U_));calm=sst(.42,.68,fbm(X/big*1.7+seed*8.8,Y/big*1.7+seed*6.1,3));stre=fbm(U_/(R*5)+seed,V_/(R*1.3)+seed*1.9,4)-.5;T=T*np.clip(1+wild*(2.6*(lo-.5)+.7*(q-.5)+1.1*calm*stre),.12,2.2)
        cl=fbm(X/(R*.75)+seed*9,Y/(R*.75)+seed*4,3);T+=t*wild*.38*np.clip((cl-.66)*5,0,1)*prof*calm   # 나무나 지붕 위에서 떨어진 덩어리
    for a,b,rr in melt:T*=.12+.88*sst(.45,1.25,np.hypot(X-a,Y-b)/rr+.5*(rag-.5))
    PX_,PY_=X+(fbm(X/res*.31,Y/res*.31,2)-.5)*res*.6,Y+(fbm(X/res*.31+9,Y/res*.31,2)-.5)*res*.6
    def lap(A,w,zero=False):   # 격자 계단을 눌러 준다
        s=np.zeros_like(A);c=np.zeros_like(A)
        for a_,b_ in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            q=np.roll(C,(a_,b_),(0,1));s+=np.where(q,np.roll(A,(a_,b_),(0,1)),0);c+=1 if zero else q
        return np.where(C,A*(1-w)+w*s/np.maximum(c,1),A)
    T=np.where(C,T,0);edge=(D<res*2.5).astype(float)
    for _ in range(3):T=lap(T,.6,True)*np.where(D<=0,.35,1)
    for _ in range(8):PX_=lap(PX_,.6*edge);PY_=lap(PY_,.6*edge)
    Zf=np.where(C,Z,np.nan);gx=np.nan_to_num((np.roll(Zf,-1,0)-np.roll(Zf,1,0))/(2*res));gy=np.nan_to_num((np.roll(Zf,-1,1)-np.roll(Zf,1,1))/(2*res));gx,gy=[np.where(np.abs(g)<1.5,g,0) for g in(gx,gy)]
    H_=Z+gx*(PX_-X)+gy*(PY_-Y)+T-min(.012,.05*t)*(k<=0);idx=-np.ones(C.shape,int);idx[C]=np.arange(C.sum());v=np.stack([PX_[C],PY_[C],H_[C]],-1)
    a,b,c,d=idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:];in_=np.stack([a,b,c,d])>=0;ok=in_.all(0);z4=np.stack([Z[:-1,:-1],Z[1:,:-1],Z[1:,1:],Z[:-1,1:]]);ok&=(z4.max(0)-z4.min(0)<step*2);f=np.stack([a[ok],b[ok],c[ok],d[ok]],-1).tolist();h3=(in_.sum(0)==3)&(np.where(in_,z4,-1e9).max(0)-np.where(in_,z4,1e9).min(0)<step*2)
    for q in range(4):   # 모서리 하나가 빈 칸은 삼각형으로 메운다(가장자리 톱니 구멍 방지)
        g=h3&~in_[q];f+=np.stack([[a,b,c,d][(q+i)%4][g] for i in(1,2,3)],-1).tolist()
    if not len(f):print('@@ settle: 면 없음',name);return None
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(mat);o=link(bpy.data.objects.new(name,me));print('@@ settle',name,len(f));return o
def icicles(x0,x1,y,z,n,mat,L=(.04,.38),seed=0,zf=None):
    rg=random.Random(seed);V=[];F=[]
    for i in range(n):
        x=rg.uniform(x0,x1);c=.35+.65*float(vn(np.array([x*1.7+seed]),np.array([3.3]))[0]);l=(L[0]+(L[1]-L[0])*rg.random()**2.2)*c*1.3;r=.006+l*.035;b=len(V);m=9;k=9;px=rg.uniform(-.02,.02);dy=rg.uniform(-.015,.015);z_=zf(x) if zf else z
        for q in range(m+1):
            u=q/m;rr=r*(1-u)**.75*(1+.16*math.sin(u*l*95+i))+.0006
            for j in range(k):a=6.2832*j/k;V.append((x+px*u*u+rr*math.cos(a),y+dy+rr*math.sin(a),z_+.015-l*u))
        for q in range(m):
            for j in range(k):F.append((b+q*k+j,b+(q+1)*k+j,b+(q+1)*k+(j+1)%k,b+q*k+(j+1)%k))
    return mesh('icicle',V,F,mat,ang=180)
def crystals(n,x0,x1,y0,y1,top,on='snowcap',size=(.0005,.0014),seed=1):   # 접사용: 눈 표면에 얹힌 결정. on 은 settle() 이름
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();rg=random.Random(seed);V=[];F=[]
    for i in range(n):
        h,p,_n,_,o,_m=lib.S.ray_cast(dg,Vector((rg.uniform(x0,x1),rg.uniform(y0,y1),top)),Vector((0,0,-1)))
        if not h or not o.name.startswith(on):continue
        r=rg.uniform(*size);b=len(V);tx,ty=rg.uniform(-.7,.7),rg.uniform(-.7,.7);a0=rg.uniform(0,1.);V.append(tuple(p+Vector((0,0,r*.6))))
        for j in range(12):q=r*(1 if j%2==0 else .38);a=a0+j*math.pi/6;V.append((p.x+q*math.cos(a),p.y+q*math.sin(a),p.z+r*.6+q*(math.cos(a)*tx+math.sin(a)*ty)))
        F+=[(b,b+1+j,b+1+(j+1)%12) for j in range(12)]
    if not V:print('@@ crystals: 눈 위에 얹힌 것 없음',on);return None
    m=N('cry');d=m.bsdf((.93,.95,.97),.28,Specular_IOR_Level=.6);t=m.n('BsdfTranslucent');t.inputs[0].default_value=(.9,.93,.97,1);x=m.n('MixShader');x.inputs[0].default_value=.4;m.set(x.inputs[1],d);m.set(x.inputs[2],t.outputs[0]);return mesh('cry',V,F,m.done(x.outputs[0]),smooth=False)
def ground(X,Y,fn,mat):return grid('ground',X,Y,fn(X,Y),mat)
# ── 눈 덮인 전나무 ──
def fir_snow(n_pad=1500,white=.85,seed=1):
    e=model('fir_sapling_medium');bpy.context.view_layer.update();out=[];rg=random.Random(seed);sm=snow_mat('padsnow',0,1.1,24.,.6)
    for o in [q for q in e.children_recursive if q.type=='MESH']:
        for mt in o.data.materials:
            t=mt.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');i=b.inputs['Base Color'];src=i.links[0].from_socket if i.links else None
            g=t.nodes.new('ShaderNodeNewGeometry');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(g.outputs['Normal'],sp.inputs[0]);nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=7.;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.72;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],nz.inputs['Vector'])
            a=t.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';t.links.new(nz.outputs[0],a.inputs[0]);a.inputs[1].default_value=2.4;t.links.new(sp.outputs[2],a.inputs[2]);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=1.35;r.inputs[2].default_value=1.75;r.inputs[4].default_value=white;t.links.new(a.outputs[0],r.inputs[0])
            x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';t.links.new(r.outputs[0],x.inputs[0])
            hs=t.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.6;hs.inputs['Value'].default_value=.75
            if src:t.links.new(src,hs.inputs['Color']);t.links.new(hs.outputs[0],x.inputs[6])
            x.inputs[7].default_value=(.84,.87,.91,1);t.links.new(x.outputs[2],i)
            if src:   # 바늘잎 결을 눈 위에도 남긴다
                bw=t.nodes.new('ShaderNodeRGBToBW');t.links.new(src,bw.inputs[0]);rr=t.nodes.new('ShaderNodeMapRange');rr.inputs[1].default_value=.0;rr.inputs[2].default_value=.10;rr.inputs[3].default_value=.42;t.links.new(bw.outputs[0],rr.inputs[0]);w=t.nodes.new('ShaderNodeMix');w.data_type='RGBA';w.blend_type='MULTIPLY';w.inputs[0].default_value=1;w.inputs[6].default_value=(.86,.89,.93,1);t.links.new(rr.outputs[0],w.inputs[7]);t.links.new(w.outputs[2],x.inputs[7])
        me=o.data;nv=len(me.vertices);co=np.empty(nv*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);bv=BVHTree.FromPolygons([tuple(c) for c in co],[tuple(p.vertices) for p in me.polygons]);cx,cy=np.median(co[:,0]),np.median(co[:,1]);hh=co[:,2].max();V=[];F=[];n=0;tr=0
        import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.verts.ensure_lookup_table();sv=np.array([v.co for v in bm.verts]);sf=[[v.index for v in f.verts] for f in bm.faces];bm.free()
        while n<n_pad and tr<n_pad*14:
            tr+=1;p=co[rg.randrange(nv)]
            if p[2]<.35:continue
            r=math.hypot(p[0]-cx,p[1]-cy)
            h=bv.ray_cast(Vector(p)+Vector((0,0,.10)),Vector((0,0,1)),1.3)
            if h[0] is not None and rg.random()<.93:continue
            an=math.atan2(p[1]-cy,p[0]-cx);s=(.030+.150*rg.random()**2.4)*(1.15-.5*p[2]/hh)+.008;L_=s*rg.uniform(1.,2.9);wd=s*rg.uniform(.7,1.1);th=s*rg.uniform(.30,.55);dr=-.35*rg.uniform(.4,1.3)
            sd=rg.uniform(0,99);w=sv*(1+1.1*(fbm(sv[:,0]*1.5+sd,sv[:,1]*1.5+sv[:,2]*1.9,4,.62)-.5))[:,None];xx,yy,zz=w[:,0]*L_,w[:,1]*wd,np.where(w[:,2]>0,w[:,2]*th,w[:,2]*th*.45)-dr*0
            zz=zz+xx*dr-(xx/L_)**2*th*.35;X_=p[0]+xx*math.cos(an)-yy*math.sin(an);Y_=p[1]+xx*math.sin(an)+yy*math.cos(an);b=len(V);V+=list(zip(X_,Y_,p[2]+zz+th*.15));F+=[[i_+b for i_ in f] for f in sf];n+=1
        pad=mesh('pad',V,F,sm,ang=180,loc=o.location);pad.parent=o.parent;pad.matrix_local=o.matrix_local.copy()
        c0=Vector((float(cx),float(cy),0));me.transform(Matrix.Translation(-c0));pad.data.transform(Matrix.Translation(-c0));o.parent=None;pad.parent=None
        for q in(o,pad):q.location=(0,0,-500);q.rotation_euler=(0,0,0);q.scale=(1,1,1)
        # glTF 축 변환이 부모에 걸려 있으므로 데이터는 이미 z-up
        out.append((o,pad,hh));print('@@ fir',o.name,round(float(hh),2),n,'pads')
    return out
def plant(firs,k,x,y,z,s=1.,rot=0.):
    o,p,h=firs[k%len(firs)]
    for q in(o,p):inst(q,(x,y,z),(0,0,rot),s)
# ── 내리는 눈 ──
def flakes(cam,look,n,dmin,dmax,lens,dur,v=1.1,wind=(.35,.1),size=(.0022,.0055),layers=9,seed=0,mat=None,power=1.4,far=1.6,half=.56,vh=.27,reject=None):
    """카메라 앞 시야 안에만 눈송이를 채운다. 층마다 속도와 흔들림이 다르다."""
    rg=np.random.default_rng(seed);f=Vector(look)-Vector(cam);f.z=0;f.normalize();f=np.array(f);r=np.array([f[1],-f[0],0]);T=dur;S=lib.S;fps=S.render.fps;k=36/lens*half
    if mat is None:
        m=N('flake');d=m.n('BsdfDiffuse');m.set(d.inputs[0],(.92,.94,.97));t=m.n('BsdfTranslucent');m.set(t.inputs[0],(.92,.94,.97));x=m.n('MixShader');m.set(x.inputs[0],.45);m.set(x.inputs[1],d.outputs[0]);m.set(x.inputs[2],t.outputs[0]);mat=m.done(x.outputs[0])
    base=np.array([(1,0,0),(-.5,.8,.1),(-.6,-.8,-.1),(.1,.1,.55),(-.1,0,-.5),(.45,.9,0),(.5,-.85,.05)],'f4');tri=np.array([(0,5,3),(5,1,3),(1,2,3),(2,6,3),(6,0,3),(5,0,4),(1,5,4),(2,1,4),(6,2,4),(0,6,4)])
    for L in range(layers):
        m=n//layers;d=(dmin**(power+1)+(dmax**(power+1)-dmin**(power+1))*rg.random(m))**(1/(power+1));vz=v*rg.uniform(.7,1.3);wx,wy=wind[0]*rg.uniform(.5,1.6),wind[1]*rg.uniform(.2,1.8);A_=rg.uniform(.05,.22);w1,w2=rg.uniform(.7,1.8,2);ph=rg.uniform(0,6.28,3)
        ex=abs(wx)*T+.6;sx=(rg.random(m)*2-1)*(d*k+ex);z=cam[2]+(rg.random(m))*(2*vh*36/lens*d+vz*T+.8)-vh*36/lens*d-.3+(look[2]-cam[2])/max(1e-3,math.dist(cam[:2],look[:2]))*d
        P=np.array(cam)[None]*np.array([1,1,0])+f[None]*d[:,None]+r[None]*sx[:,None];P[:,2]=z;s=rg.uniform(*size,m)*(1+(far-1)*np.clip(d/dmax,0,1))*rg.choice([.7,1.,1.,1.5],m)
        if reject is not None:q=~reject(P);P=P[q];s=s[q];m=len(P)
        b=base[None]*(1+rg.uniform(-.45,.45,(m,7,3)));q=rg.normal(size=(m,4));q/=np.linalg.norm(q,axis=1)[:,None];a,b1,c,e=q.T;R=np.stack([1-2*(c*c+e*e),2*(b1*c-e*a),2*(b1*e+c*a),2*(b1*c+e*a),1-2*(b1*b1+e*e),2*(c*e-b1*a),2*(b1*e-c*a),2*(c*e+b1*a),1-2*(b1*b1+c*c)],-1).reshape(m,3,3)
        V=(np.einsum('nij,nkj->nki',R,b)*s[:,None,None]+P[:,None]).reshape(-1,3).astype('f4');F=(tri[None]+np.arange(m)[:,None,None]*7).reshape(-1,3)
        me=bpy.data.meshes.new('flk');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.ravel().astype('i4'));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype='i4'));me.update(calc_edges=True);me.materials.append(mat);o=link(bpy.data.objects.new('flk',me));o.visible_shadow=False
        for i in range(-1,int(T*fps)+2):
            t=i/fps;o.location=(wx*t*r[0]+wy*t*f[0]+A_*math.sin(w1*t+ph[0]),wx*t*r[1]+wy*t*f[1]+A_*math.sin(w2*t+ph[1]),-vz*t+.04*math.sin(2.1*t+ph[2]));o.keyframe_insert('location',frame=i)
