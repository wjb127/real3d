# 실사 렌더 공용 모듈 (Blender 5.1, Cycles). 단위 m, z 위쪽.
import bpy,sys,os,math,random,numpy as np
from mathutils import Vector,Matrix
H=os.environ.get('REAL3D_DIR') or os.getcwd()  # 작업 폴더 (render.sh가 넘긴다). 출력은 여기 아래로
A=os.environ.get('REAL3D_ASSETS') or os.path.expanduser('~/.cache/real3d/assets').replace(os.sep,'/')  # 여러 작업이 같이 쓰는 자산
def need(p,what):
    if not os.path.exists(p):raise FileNotFoundError(f'@@ Error 자산 없음: {p}  받기: fetch.py {what}')
    return p
S=None
def pick_gpu():   # 쓸 수 있는 그래픽카드 방식을 순서대로 찾는다. 없으면 CPU
    p=bpy.context.preferences.addons['cycles'].preferences
    for k in('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:p.compute_device_type=k
        except TypeError:continue
        p.get_devices();ds=[d for d in p.devices if d.type==k]
        if ds:
            for d in p.devices:d.use=d.type==k
            return k
    print('@@ 그래픽카드를 못 찾아 CPU로 렌더한다(느림)')
def reset(fps=24,frames=144,spp=128,res=(1920,804)):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';gpu=pick_gpu();c=S.cycles;c.device='GPU' if gpu else 'CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.015;c.adaptive_min_samples=24;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=bool(gpu);c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=12;c.transmission_bounces=10;c.transparent_max_bounces=64;c.glossy_bounces=5;c.diffuse_bounces=3;c.sample_clamp_indirect=6;c.sample_clamp_direct=0;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.5
    S.render.use_persistent_data=True;S.render.resolution_x,S.render.resolution_y=res;S.render.fps=fps;S.frame_start=0;S.frame_end=frames-1;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_depth='16';S.render.image_settings.exr_codec='DWAA';S.view_settings.view_transform='Standard'
    S.world=bpy.data.worlds.new('w');return S
def film(mist=(2.,120.),shutter=.5,light=True):
    """go() 바로 앞에서 부른다. 움직임 흐림 + 거리 안개용 mist 패스(시작 m, 깊이 m). light=True면 반사 횟수와 잡음 기준을 낮춰 빠르게"""
    S.render.use_motion_blur=True;S.render.motion_blur_shutter=shutter;S.view_layers[0].use_pass_mist=True
    if not S.world:S.world=bpy.data.worlds.new('w')
    q=S.world.mist_settings;q.start,q.depth=mist;q.falloff='LINEAR';i=S.render.image_settings;i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';i.exr_codec='DWAA'
    if light:c=S.cycles;c.adaptive_min_samples=12;c.adaptive_threshold=.04;c.transparent_max_bounces=96;c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=4;c.sample_clamp_indirect=3
def link(o,par=None):
    S.collection.objects.link(o)
    if par:o.parent=par
    return o
# ── 재질 ──
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('OutputMaterial')
    def n(s,k,**kw):
        q=s.t.nodes.new('ShaderNode'+k)
        for a,b in kw.items():
            if hasattr(q,a):setattr(q,a,b)
            else:s.set(q.inputs[a.replace('_',' ')],b)
        return q
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,i)
        elif isinstance(v,bpy.types.Node):s.t.links.new(v.outputs[0],i)
        else:
            if hasattr(i.default_value,'__len__') and len(i.default_value)==4 and len(v)==3:v=(*v,1)
            i.default_value=v
    def math(s,op,a,b=0.,c=None):
        q=s.n('Math',operation=op);s.set(q.inputs[0],a);s.set(q.inputs[1],b)
        if c is not None:s.set(q.inputs[2],c)
        return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.n('Mix',data_type='RGBA',blend_type=mode);s.set(q.inputs[0],f);s.set(q.inputs[6],a);s.set(q.inputs[7],b);return q.outputs[2]
    def ramp(s,f,a,b,ca=0.,cb=1.):
        q=s.n('MapRange',interpolation_type='SMOOTHSTEP');s.set(q.inputs[0],f);s.set(q.inputs[1],a);s.set(q.inputs[2],b);s.set(q.inputs[3],ca);s.set(q.inputs[4],cb);return q.outputs[0]
    def noise(s,scale,vec=None,detail=4.,w=None,dist=0.,rough=.5):
        q=s.n('TexNoise');s.set(q.inputs['Scale'],scale);s.set(q.inputs['Detail'],detail);s.set(q.inputs['Distortion'],dist);s.set(q.inputs['Roughness'],rough)
        if w is not None:q.noise_dimensions='4D';s.set(q.inputs['W'],w)
        if vec is not None:s.set(q.inputs['Vector'],vec)
        return q.outputs[0]
    def obj(s):return s.n('TexCoord').outputs['Object']
    def pos(s):return s.n('NewGeometry').outputs['Position']
    def bump(s,h,st=.3,d=.02,nor=None):
        q=s.n('Bump');s.set(q.inputs['Strength'],st);s.set(q.inputs['Distance'],d);s.set(q.inputs['Height'],h)
        if nor is not None:s.set(q.inputs['Normal'],nor)
        return q.outputs[0]
    def attr(s,name):return s.n('Attribute',attribute_name=name).outputs['Fac']
    def bsdf(s,col=(.8,.8,.8),rough=.5,metal=0.,nor=None,**kw):
        b=s.n('BsdfPrincipled');s.set(b.inputs['Base Color'],col);s.set(b.inputs['Roughness'],rough);s.set(b.inputs['Metallic'],metal)
        if nor is not None:s.set(b.inputs['Normal'],nor)
        for k,v in kw.items():s.set(b.inputs[k.replace('_',' ')],v)
        return b.outputs[0]
    def done(s,sh):s.set(s.out.inputs['Surface'],sh);return s.m
    def time(s,rate):  # 초당 rate만큼 커지는 값
        v=s.n('Value');d=v.outputs[0].driver_add('default_value').driver;d.expression=f'frame*{rate/S.render.fps}';return v.outputs[0]
def tex_nodes(m,name,scale=1.,rot=0.,co=None,bump=.6,depth=.01,blend=.25,world=False):
    mp=m.n('Mapping');m.set(mp.inputs['Vector'],co if co is not None else (m.pos() if world else m.obj()));mp.inputs['Scale'].default_value=(1/scale,)*3;mp.inputs['Rotation'].default_value=(0,0,rot)
    r={};need(f'{A}/tex/{name}_diff.jpg','tex:'+name)
    for k in('diff','rough','disp'):
        p=f'{A}/tex/{name}_{k}.jpg'
        if not os.path.exists(p):continue
        im=bpy.data.images.load(p,check_existing=True);im.colorspace_settings.name='sRGB' if k=='diff' else 'Non-Color';q=m.n('TexImage',image=im,projection='BOX',projection_blend=blend);m.set(q.inputs[0],mp);r[k]=q.outputs[0]
    r['nor']=m.bump(r['disp'],bump,depth) if 'disp' in r else None;return r
def pbr(name,scale=1.,tint=None,rot=0.,bump=.6,depth=.01,rmul=1.,radd=0.,world=False,hsv=None,**kw):
    m=N(name);t=tex_nodes(m,name,scale,rot,None,bump,depth,world=world);c=t['diff']
    if hsv:
        q=m.n('HueSaturation');q.inputs['Hue'].default_value,q.inputs['Saturation'].default_value,q.inputs['Value'].default_value=hsv;m.set(q.inputs['Color'],c);c=q.outputs[0]
    if tint:c=m.mix(1.,c,tint,'MULTIPLY')
    return m.done(m.bsdf(c,m.math('MULTIPLY_ADD',t['rough'],rmul,radd),nor=t['nor'],**kw))
def plain(col,rough=.5,metal=0.,**kw):m=N('p');return m.done(m.bsdf(col,rough,metal,**kw))
def emit(col,st):
    m=N('e');e=m.n('Emission');m.set(e.inputs[0],col);m.set(e.inputs[1],st);return m.done(e.outputs[0])
def glass(col=(1,1,1),ior=1.45,rough=0.,nor=None,m=None,shadow=(1,1,1)):  # 그림자 광선은 통과시켜 잡티를 없앤다
    m=m or N('glass');g=m.n('BsdfGlass');m.set(g.inputs['Color'],col);m.set(g.inputs['IOR'],ior);m.set(g.inputs['Roughness'],rough)
    if nor is not None:m.set(g.inputs['Normal'],nor)
    t=m.n('BsdfTransparent');m.set(t.inputs[0],shadow);x=m.n('MixShader');lp=m.n('LightPath');m.set(x.inputs[0],m.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']));m.set(x.inputs[1],g.outputs[0]);m.set(x.inputs[2],t.outputs[0]);return m.done(x.outputs[0])
def pane(tint=(.9,.95,.95),refl=1.):  # 얇은 유리판: 굴절 없이 반사만
    m=N('pane');t=m.n('BsdfTransparent');m.set(t.inputs[0],tint);g=m.n('BsdfGlossy');m.set(g.inputs['Roughness'],.01);f=m.n('Fresnel');f.inputs[0].default_value=1.5;x=m.n('MixShader');lp=m.n('LightPath');m.set(x.inputs[0],m.math('MULTIPLY',m.math('MULTIPLY',f.outputs[0],refl),m.math('SUBTRACT',1.,lp.outputs['Is Shadow Ray'])));m.set(x.inputs[1],t.outputs[0]);m.set(x.inputs[2],g.outputs[0]);return m.done(x.outputs[0])
# ── 하늘 ──
def sun_at(name):
    """HDRI에서 가장 밝은 곳의 (방위각, 고도) 도. 방위각은 +x에서 +y 쪽으로 잰다"""
    im=bpy.data.images.load(need(f'{A}/hdri/{name}.hdr','hdri:'+name),check_existing=True);w,h=im.size;a=np.empty(w*h*4,'f4');im.pixels.foreach_get(a);a=a.reshape(h,w,4)[...,:3].sum(-1);k=max(1,w//512);a=a[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k).mean((1,3));j,i=np.unravel_index(a.argmax(),a.shape)
    return (.5-(i+.5)/a.shape[1])*360,((j+.5)/a.shape[0]-.5)*180
def sky(name,rot=0.,st=1.,tint=None,cam=None,sat=1.,tilt=0.,con=1.,sun_az=None):
    if sun_az is not None:s=sun_at(name);rot=s[0]-sun_az;print(f'@@ 해 방위각 {sun_az:.0f}, 고도 {s[1]:.0f}, rot={rot:.0f}')   # 해를 원하는 방위각으로 돌린다
    w=S.world;w.use_nodes=True;t=w.node_tree;t.nodes.clear();L=t.links.new
    tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(math.radians(tilt),0,math.radians(rot));e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(need(f'{A}/hdri/{name}.hdr','hdri:'+name),check_existing=True)
    L(tc.outputs['Generated'],mp.inputs[0]);L(mp.outputs[0],e.inputs[0]);h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;L(e.outputs[0],h.inputs['Color']);c=h.outputs[0]
    if con!=1:g=t.nodes.new('ShaderNodeGamma');g.inputs[1].default_value=con;L(c,g.inputs[0]);c=g.outputs[0]
    if tint:
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(c,x.inputs[6]);x.inputs[7].default_value=(*tint,1);c=x.outputs[2]
    b=t.nodes.new('ShaderNodeBackground');L(c,b.inputs[0]);b.inputs[1].default_value=st;o=t.nodes.new('ShaderNodeOutputWorld');sh=b.outputs[0]
    if cam:  # 카메라에 보이는 밝기만 따로
        b2=t.nodes.new('ShaderNodeBackground');L(c,b2.inputs[0]);b2.inputs[1].default_value=cam;lp=t.nodes.new('ShaderNodeLightPath');x=t.nodes.new('ShaderNodeMixShader');L(lp.outputs['Is Camera Ray'],x.inputs[0]);L(sh,x.inputs[1]);L(b2.outputs[0],x.inputs[2]);sh=x.outputs[0]
    L(sh,o.inputs[0]);w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=2048
def sun(d,st,col=(1,.95,.88),ang=.6):  # d: 태양이 있는 방향
    l=bpy.data.lights.new('sun','SUN');l.energy=st;l.color=col;l.angle=math.radians(ang);o=link(bpy.data.objects.new('sun',l));o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler();return o
def lamp(p,st,col=(1,.62,.3),r=.05,par=None,refl=True):   # refl=False: 유리에 전구처럼 비치지 않게
    l=bpy.data.lights.new('l','POINT');l.energy=st;l.color=col;l.shadow_soft_size=r;o=link(bpy.data.objects.new('l',l),par);o.location=p;o.visible_glossy=refl;return o
def area(p,to,size,st,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.energy=st;l.color=col;l.shape='RECTANGLE';l.size,l.size_y=size;o=link(bpy.data.objects.new('a',l));o.location=p;o.rotation_euler=(Vector(p)-Vector(to)).to_track_quat('Z','Y').to_euler();o.visible_camera=False;return o
def camera(p0,p1,t0,t1,lens=35,foc=None,f=2.8,ease=.6,foc1=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_width=36;c.clip_end=60000;c.clip_start=.02;o=link(bpy.data.objects.new('cam',c));S.camera=o
    if foc:c.dof.use_dof=True;c.dof.aperture_fstop=f
    n=S.frame_end+1
    for i in range(n):
        k=i/max(1,n-1);k=k*(1-ease)+ease*k*k*(3-2*k);p=Vector(p0).lerp(Vector(p1),k);t=Vector(t0).lerp(Vector(t1),k)
        s=i/S.render.fps;p=p+Vector((math.sin(s*1.3)+.5*math.sin(s*2.9),math.sin(s*1.7+1),math.sin(s*1.1+2)+.4*math.sin(s*3.3)))*(p-t).length*.0004
        o.location=p;o.rotation_euler=(p-t).to_track_quat('Z','Y').to_euler();o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_euler',frame=i)
        if foc:c.dof.focus_distance=foc+((foc1 or foc)-foc)*k;c.dof.keyframe_insert('focus_distance',frame=i)
    return o
# ── 형태 ──
def mesh(name,v,f,mat=None,smooth=True,par=None,loc=(0,0,0),rot=(0,0,0),bev=0.,seg=3,ang=40,sub=0,scale=(1,1,1),add=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]);me.validate();me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if mat:me.materials.append(mat)
    o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=rot;o.scale=scale
    if add:link(o,par)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(35);b.harden_normals=True
    elif smooth and not sub:me.set_sharp_from_angle(angle=math.radians(ang))
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def grid(name,X,Y,Z,mat=None,par=None,**k):  # 배열로 격자 면
    r,c=X.shape;me=bpy.data.meshes.new(name);n=r*c;co=np.stack([X,Y,Z],-1).reshape(-1,3).astype('f4');i=np.arange(n).reshape(r,c);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1)
    me.vertices.add(n);me.vertices.foreach_set('co',co.ravel());m=len(q)//4;me.loops.add(m*4);me.loops.foreach_set('vertex_index',q.astype('i4'));me.polygons.add(m);me.polygons.foreach_set('loop_start',np.arange(0,m*4,4,dtype='i4'));me.polygons.foreach_set('use_smooth',np.ones(m,bool));me.update(calc_edges=True)
    if mat:me.materials.append(mat)
    return link(bpy.data.objects.new(name,me),par)
def setattr_f(o,name,a):
    t=o.data.attributes.get(name) or o.data.attributes.new(name,'FLOAT','POINT');t.data.foreach_set('value',np.asarray(a,'f4').ravel())
def box(c,s,mat,bev=.01,par=None,rot=(0,0,0),seg=3,**k):  # 중심, 전체 크기
    x,y,z=[q/2 for q in s];v=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];return mesh('box',v,f,mat,par=par,loc=c,rot=rot,bev=min(bev,min(x,y,z)*.95),seg=seg,**k)
def cushion(c,s,mat,par=None,rot=(0,0,0),puff=.25,seed=0):  # 눌린 쿠션
    nx,ny=26,26;u=np.linspace(-1,1,nx);U,V=np.meshgrid(u,u,indexing='ij');e=(1-np.abs(U)**6)*(1-np.abs(V)**6);e=np.clip(e,0,1)**.42;w=fbm(U*2+seed*7,V*2+seed*3,3)-.5
    h=s[2]/2*e*(1+puff*(1-U*U)*(1-V*V)+w*.16);R=1-.035*(U*U*V*V)**2
    v=[];f=[]
    for sg in(1,-1):
        b=len(v);v+=list(np.stack([U*s[0]/2*R,V*s[1]/2*R,sg*h],-1).reshape(-1,3))
        for i in range(nx-1):
            for j in range(ny-1):
                a=b+i*ny+j;q=(a,a+ny,a+ny+1,a+1);f.append(q if sg>0 else q[::-1])
    return mesh('cush',v,f,mat,par=par,loc=c,rot=rot,ang=180)
def tube(pts,r,mat,par=None,n=8,closed=False,**k):
    P=np.array(pts,float);m=len(P);v=[];f=[];d_=np.abs(np.diff(P,axis=0)).sum(0);up=np.array([1.,0,0]) if d_[2]>.75*max(d_[0],d_[1],1e-9) and not closed else np.array([0,0,1.])
    rr=r if hasattr(r,'__len__') else [r]*m
    for i in range(m):
        a=P[(i-1)%m] if(closed or i>0) else P[i];b=P[(i+1)%m] if(closed or i<m-1) else P[i];t=b-a;t/=np.linalg.norm(t)+1e-9;s=np.cross(t,up if abs(t@up)<.985 else np.array([0,1.,0]));s/=np.linalg.norm(s);u=np.cross(s,t)
        for j in range(n):an=2*math.pi*j/n;v.append(P[i]+rr[i]*(math.cos(an)*s+math.sin(an)*u))
    for i in range(m if closed else m-1):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j))
    if not closed:f+=[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    return mesh('tube',v,f,mat,par=par,**k)
def lathe(prof,mat,n=64,par=None,loc=(0,0,0),**k):  # [(r,z)...]
    v=[];f=[]
    for r,z in prof:
        for j in range(n):an=2*math.pi*j/n;v.append((r*math.cos(an),r*math.sin(an),z))
    for i in range(len(prof)-1):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    k.setdefault('ang',50);return mesh('lathe',v,f,mat,par=par,loc=loc,**k)
def rings(L,mat,cap=True,par=None,**k):  # 같은 점 개수의 닫힌 고리들을 이어 붙임
    n=len(L[0]);v=[p for r in L for p in r];f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(L)-1) for j in range(n)]
    if cap:f+=[tuple(range(n))[::-1],tuple(range((len(L)-1)*n,len(L)*n))]
    return mesh('rings',v,f,mat,par=par,**k)
def join(obs,name):  # 여러 개를 하나로 (인스턴스용)
    dg=bpy.context.evaluated_depsgraph_get();obs=[o for o in obs if o.type=='MESH'];new=[]
    for o in obs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);q=bpy.data.objects.new('j',me);S.collection.objects.link(q);new.append(q)
    with bpy.context.temp_override(active_object=new[0],selected_editable_objects=new,selected_objects=new):bpy.ops.object.join()
    for o in obs:bpy.data.objects.remove(o)
    new[0].name=name;return new[0]
def messy(obs,pos=.01,rot=4.,size=.03,seed=0):  # 가지런한 물건을 흐트러뜨린다: 자리(m), 각도(도), 크기 비율
    rg=random.Random(seed)
    for o in obs:o.location+=Vector((rg.gauss(0,pos),rg.gauss(0,pos),0));o.rotation_euler.z+=math.radians(rg.gauss(0,rot));o.scale*=1+rg.gauss(0,size)
    return obs
def inst(o,loc,rot=(0,0,0),s=1.,par=None):
    q=bpy.data.objects.new(o.name+'_i',o.data);q.location=loc;q.rotation_euler=rot;q.scale=(s,)*3 if not hasattr(s,'__len__') else s;return link(q,par)
def model(k,loc=(0,0,0),s=1.,rot=0.,glass=True):  # Poly Haven glTF. 등잔 유리는 안쪽 빛을 막으므로 얇은 유리로 바꾼다(두꺼운 유리병이면 glass=False)
    b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=need(f'{A}/model/{k}/{k}.gltf','model:'+k));n=[o for o in bpy.data.objects if o not in b];e=link(bpy.data.objects.new(k,None))
    for o in n:
        if o.parent is None:o.parent=e
        if glass and o.type=='MESH':
            for i,q in enumerate(o.material_slots):
                if 'glass' in o.name.lower() or (q.material and 'glass' in q.material.name.lower()):q.material=pane((.96,.95,.91),.6);print('@@ 유리 교체',k,o.name)
    e.location=loc;e.scale=(s,)*3;e.rotation_euler=(0,0,rot);return e
# ── 잡음 ──
def _h(i,j):
    n=(i.astype('i8')*374761393+j.astype('i8')*668265263)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffffff)/16777215.
def vn(x,y):
    i=np.floor(x);j=np.floor(y);f=x-i;g=y-j;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);i=i.astype('i8');j=j.astype('i8');return (_h(i,j)*(1-f)+_h(i+1,j)*f)*(1-g)+(_h(i,j+1)*(1-f)+_h(i+1,j+1)*f)*g
def fbm(x,y,o=5,g=.5):
    a=1.;s=0.;w=0.
    for _ in range(o):s=s+a*vn(x,y);w+=a;x,y=(.8*x-.6*y)*2.03+17.1,(.6*x+.8*y)*2.03+9.2;a*=g
    return s/w
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def spread(c,half,d,far,grow=1.045):  # 가운데는 촘촘, 멀수록 성기게
    v=list(np.arange(0,half,d));s=d
    while v[-1]<far:s*=grow;v.append(v[-1]+s)
    v=np.array(v);return c+np.concatenate([-v[:0:-1],v])
# ── 바다 ──
def ocean(X,Y,mat,z=0.,wind=6.,amp=1.,size=180,chop=1.,res=22,seed=1,speed=1.,wind_dir=.6,second=True):
    o=grid('sea',X,Y,np.zeros_like(X),mat);o.location.z=z
    for q,(sz,a,sd) in enumerate([(size,amp,seed),(int(size*.31),amp*.35,seed+5)][:2 if second else 1]):
        m=o.modifiers.new(f'o{q}','OCEAN');m.geometry_mode='DISPLACE';m.spatial_size=sz;m.resolution=m.viewport_resolution=res;m.wave_scale=a;m.wind_velocity=wind;m.choppiness=chop;m.random_seed=sd;m.wave_alignment=.35;m.wave_direction=wind_dir;m.wave_scale_min=.02;m.depth=200
        for f in(0,1000):m.time=f/S.render.fps*speed;m.keyframe_insert('time',frame=f)
        for fc in curves(o):
            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    return o
def curves(o):
    a=o.animation_data.action
    try:return a.fcurves
    except AttributeError:return [f for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
def sea_mat(deep=(.0015,.013,.026),teal=(.006,.075,.085),foam=False,ripple=.10,scale=2.2,rough=.035):
    m=N('sea');p=m.pos();sp=m.n('SeparateXYZ');m.set(sp.inputs[0],p);cd=m.n('CameraData').outputs['View Distance']
    f=m.math('DIVIDE',1.,m.math('MULTIPLY_ADD',cd,.012,1.));n1=m.noise(scale,p,5.,m.time(.55));n2=m.noise(scale*4.3,p,3.,m.time(.9));h=m.math('MULTIPLY_ADD',n2,.22,n1);nr=m.bump(h,m.math('MULTIPLY',f,ripple*4),.10)
    c=m.mix(m.ramp(sp.outputs[2],-.3,1.3),deep,teal);b=m.bsdf(c,m.math('ADD',rough,m.math('MULTIPLY',m.ramp(cd,60.,1500.),.10)),nor=nr,IOR=1.333)
    if not foam:return m.done(b)
    a=m.attr('foam');v=m.n('TexVoronoi',feature='DISTANCE_TO_EDGE');m.set(v.inputs['Scale'],1.5);wp=m.n('VectorMath',operation='ADD');m.set(wp.inputs[0],p);ns=m.n('TexNoise');m.set(ns.inputs['Scale'],1.1);m.set(ns.inputs['Vector'],p);m.set(wp.inputs[1],ns.outputs[1]);m.set(v.inputs['Vector'],wp.outputs[0])
    lace=m.ramp(v.outputs[0],.16,.02);nz=m.noise(3.2,p,7.,None,.6,.65);q=m.math('ADD',m.math('MULTIPLY',a,1.25),m.math('MULTIPLY_ADD',nz,.9,-.62));q=m.math('ADD',q,m.math('MULTIPLY',m.math('MULTIPLY',lace,.30),m.ramp(a,.05,.4)));k=m.math('MULTIPLY',m.ramp(q,.34,.78),m.ramp(a,.02,.12))
    fb=m.bsdf((.86,.90,.92),.65,nor=m.bump(nz,.7,.12),Subsurface_Weight=.3);c2=m.mix(m.ramp(a,.0,.7),c,(.03,.26,.29));b2=m.bsdf(c2,.06,nor=nr,IOR=1.333);x=m.n('MixShader');m.set(x.inputs[0],k);m.set(x.inputs[1],b2);m.set(x.inputs[2],fb);return m.done(x.outputs[0])
# ── 코코야자 ──
_leaf=None
def leaf_mat():
    global _leaf
    try:
        if _leaf and _leaf.name:return _leaf
    except ReferenceError:pass
    m=N('leaf');r=m.n('ObjectInfo').outputs['Random'];a=m.attr('age');n=m.noise(3.,m.obj(),3.);c=m.mix(m.ramp(m.math('ADD',a,m.math('MULTIPLY_ADD',n,.5,-.25)),.45,1.05),m.mix(r,(.035,.105,.012),(.065,.15,.018)),(.26,.20,.05));b=m.bsdf(c,.38,Specular_IOR_Level=.45);t=m.n('BsdfTranslucent');m.set(t.inputs[0],m.mix(.5,c,(.22,.36,.03)));x=m.n('MixShader');m.set(x.inputs[0],.38);m.set(x.inputs[1],b);m.set(x.inputs[2],t.outputs[0]);_leaf=m.done(x.outputs[0]);return _leaf
def frond(L,elev,droop,rg,V,F,Ag,age,az,org,dens=58):
    ca,sa=math.cos(az),math.sin(az);n=dens;pts=[];x=z=0.;an=elev;st=L/n
    for i in range(n+1):pts.append((x,z,an));an-=droop/n*(.35+1.5*i/n);x+=math.cos(an)*st;z+=math.sin(an)*st
    def put(p,q):V.append((org[0]+ca*p[0]-sa*p[1],org[1]+sa*p[0]+ca*p[1],org[2]+p[2]));Ag.append(q)
    for i in range(n):  # 잎줄기
        b=len(V);w=.028*(1-i/n)+.004;w2=.028*(1-(i+1)/n)+.004;(x,z,a),(x2,z2,a2)=pts[i],pts[i+1]
        for (xx,zz,ww) in((x,z,w),(x2,z2,w2)):put((xx,-ww,zz),age+.3);put((xx,ww,zz),age+.3);put((xx,0,zz-ww*1.2),age+.3)
        F+=[(b,b+3,b+4,b+1),(b+1,b+4,b+5,b+2),(b+2,b+5,b+3,b)]
    tw=rg.uniform(-.25,.25)
    for i in range(int(n*.13),n):
        k=i/n;x,z,a=pts[i];ln=L*.235*math.sin(math.pi*min(1,(k*.92+.06))**.72)**.75*rg.uniform(.86,1.1)+.05;fw=.95+k*.55
        for sd in(-1,1):
            if rg.random()<.035:continue
            d0=a+rg.uniform(-.1,.1);dr=rg.uniform(.75,1.35)*(1+age*.7);w=.024*rg.uniform(.8,1.2);p=[x,0.,z];sp=math.pi/2-.62*fw+rg.uniform(-.09,.09);lift=.35+tw*sd+rg.uniform(-.13,.13);b=len(V);m=4
            for j in range(m+1):
                t=j/m;ww=w*(1-t**2.2)+.0015;cx,cy=math.cos(sp),math.sin(sp)
                nx,nz=math.cos(a),math.sin(a);put((p[0]-nx*ww,p[1]*sd,p[2]-nz*ww+.0),age+t*.35);put((p[0]+nx*ww,p[1]*sd,p[2]+nz*ww-ww*.5),age+t*.35)
                sl=lift-dr*t*1.55;st2=ln/m;p[0]+=st2*cx*math.cos(a);p[1]+=st2*cy*math.cos(sl);p[2]+=st2*(cx*math.sin(a)+cy*math.sin(sl))
            for j in range(m):q=b+j*2;F.append((q,q+2,q+3,q+1) if sd>0 else (q+1,q+3,q+2,q))
def palm(hh=9.,seed=0,nf=24,dens=58,lean=.18,bark=None,big=1.):
    rg=random.Random(seed);V=[];F=[];Ag=[];az0=rg.uniform(0,6.28);tp=[]
    for i in range(41):
        k=i/40;b=lean*hh*(k**1.8);tp.append((b*math.cos(az0),b*math.sin(az0),hh*k))
    r=[(.17*hh/9)*(1+.9*math.exp(-k*14)-.42*k)*(1+.035*(q%2)) for q,k in enumerate(np.linspace(0,1,41))];tr=tube(tp,r,bark or pbr('palm_tree_bark',1.2,depth=.03,bump=.9),n=16);top=tp[-1]
    for i in range(nf):
        k=i/nf;frond(rg.uniform(3.6,4.5)*big*(.78+.22*min(1,k*3)),1.35-1.75*k**.85+rg.uniform(-.1,.1),rg.uniform(.95,1.35)*(.75+.4*k),rg,V,F,Ag,max(0,(k-.72)*2.4),i*2.39996+rg.uniform(-.2,.2),(top[0],top[1],top[2]+.08*(1-k)),dens)
    c=mesh('crown',V,F,leaf_mat(),ang=180);setattr_f(c,'age',Ag);co=[]
    m=N('coco');cm=m.done(m.bsdf(m.mix(m.noise(4.,m.obj()),(.10,.16,.02),(.22,.13,.04)),.5))
    for i in range(rg.randint(4,8)):
        a=rg.uniform(0,6.28);bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.13,location=(top[0]+.26*math.cos(a),top[1]+.26*math.sin(a),top[2]-.22-rg.random()*.15));q=bpy.context.object;q.scale=(1,1,1.2);q.data.materials.append(cm);q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons));co.append(q)
    bpy.context.view_layer.update();return join([tr,c]+co,f'palm{seed}')
# ── 출력 ──
def go(name,handler=None):
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];opt=dict(x.split('=') for x in a if '=' in x)
    if 'spp' in opt:S.cycles.samples=int(opt['spp'])
    if 'pct' in opt:S.render.resolution_percentage=int(opt['pct'])
    fs=[int(x) for x in opt['f'].split(',')] if 'f' in opt else range(int(opt.get('from',0)),int(opt.get('to',S.frame_end+1)),int(opt.get('step',1)))
    if os.environ.get('CPU'):S.cycles.device='CPU';S.cycles.denoising_use_gpu=False   # 그래픽카드가 바쁠 때 구도 확인용
    d=os.path.join(H,opt.get('dir',f'out/{name}'));os.makedirs(d,exist_ok=True);import time
    for f in fs:
        p=f'{d}/{f:04d}.exr'
        if os.path.exists(p) and 'f' not in opt:continue
        t=time.time();S.frame_set(f)
        if handler:handler(f)
        q=f'{d}/_part_{f:04d}.exr';S.render.filepath=q;bpy.ops.render.render(write_still=True);os.replace(q,p);print(f'@@ {name} {f} {time.time()-t:.1f}s',flush=True)
