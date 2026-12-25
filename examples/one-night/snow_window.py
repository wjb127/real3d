# 2. 밤이 깊어 간다. 산장 안 창가. 초점이 바깥 눈에서 등잔으로 옮겨 온다
from snow import *;from cozy import *
from cabin import wood,put_log,window,curtain,cur_mat
S=reset(frames=84,spp=128,res=(1920,804))
sky('snowy_park_01',rot=200,st=.30,tint=(.40,.62,1.),sat=.5)
lg=wood('ilogs','brown_planks_08',1.5,(.49,.95,.62),.9,.016);fr=wood('frame','weathered_planks',.9,(.5,.85,.75),.7,.004)
W,Z0,Z1=1.35,1.02,2.1
fh=wood('frameh','weathered_planks',1.6,(.5,.85,.75),.7,.004)
for q in fh.node_tree.nodes:   # 가로대는 나뭇결도 가로로
    if q.type=='MAPPING':q.inputs['Rotation'].default_value=(0,math.pi/2,0)
for i in range(12):
    z=.12+i*.252
    for a,b in(((-3.,-W/2-.08),(W/2+.08,3.)) if Z0-.1<z<Z1+.1 else ((-3.,3.),)):put_log(a,b,.05,z,.14,lg,i*3.7+a)
window(0,Z0,Z1,W,0,'x',fr,3,2,fh=fh)
for o in list(bpy.data.objects):
    if o.name.startswith('pane'):bpy.data.objects.remove(o)
frost_pane(-W/2,W/2,-.052,Z0,Z1,W,Z1-Z0,3,2)
for x in(-3.,3.):
    for i in range(12):put_log(-4.,0,x,.0+i*.252,.14,lg,i*2.9+x,'y')
box((0,-2.2,-.03),(7,5,.06),pbr('old_wood_floor',2.,hsv=(.5,.9,.7)),.001);box((0,-4.6,1.5),(7,.05,3.2),pbr('raw_plank_wall',2.2,hsv=(.5,.95,.6)),.001);box((0,-2.2,2.95),(7,5,.05),pbr('raw_plank_wall',2.2,hsv=(.5,.95,.6)),.001)
cm=cur_mat();curtain(-.98,-.60,-.17,.90,2.35,cm,1);curtain(.64,1.0,-.17,.90,2.35,cm,5);tube([(-1.1,-.17,2.33),(1.1,-.17,2.33)],.011,plain((.03,.025,.02),.4,.9))
T=.799;tb=model('wooden_table_02',(.05,-.52,0),1.,.02)
LX,LY=.36,-.44
L=model('vintage_oil_lamp',(LX,LY,T),.92,.5)
for o in list(L.children_recursive):
    if 'flame' in o.name:bpy.data.objects.remove(o)
    elif 'glass' in o.name and o.type=='MESH':o.data.materials.clear();o.data.materials.append(pane((.96,.95,.91),.45))
flame((LX,LY,T+.468*.92),.0105,.050,3.0,4.0,.45,seed=2.,rad=.012,sway=.4)
mg=mug((-.10,-.56,T),-.6);steam((-.10,-.56,T+.068),.13,.27,.30,cam=(-.2,-1.5,0))
B=[o for o in model('book_encyclopedia_set_01',(0,0,-50)).children_recursive if o.type=='MESH']
def lay(o,x,y,z,rz):   # 책을 눕힌다
    v=np.array([q.co for q in o.data.vertices]);M=o.matrix_world.to_3x3();v=v@np.array(M).T;c=(v.max(0)+v.min(0))/2;t=v[:,0].max()-v[:,0].min();o.parent=None;o.matrix_world=Matrix.Translation((x,y,z+t/2))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Translation(-Vector(c))@M.to_4x4();return z+t
bpy.context.view_layer.update();z=T
for i,rz in((12,.25),(7,.05),(2,.42)):z=lay(B[i],-.42,-.40,z,rz)
for i,o in enumerate(B):
    if i not in(12,7,2):bpy.data.objects.remove(o)
# 창밖
sm=snow_mat('sill',.3,.7,200.,.6);settle(-.72,.72,.03,.21,1.5,.007,.060,.045,sm,step=.02,over=2,seed=4,lump=.5,only='box',minz=.93,name='sillsnow')
xs=spread(0,6,.10,60,1.08);ys=.3+np.cumsum(.08*1.035**np.arange(110));X,Y=np.meshgrid(xs,ys,indexing='ij');gz=lambda X,Y:.35+(fbm(X*.3,Y*.3,5)-.5)*.5+sst(8,50,Y)*2.;ground(X,Y,gz,snow_mat('g',0,2.6,26.,.6))
F=fir_snow(1100);rg=random.Random(6)
for k,x,y,s in((0,-3.2,12.5,1.),(1,2.6,14,1.1),(2,.2,19,1.2),(1,-5,14,1.3),(0,5.5,13,1.4)):plant(F,k,x,y,.3,s,rg.uniform(0,6))
for i in range(30):y=rg.uniform(17,45);plant(F,i,rg.uniform(-.6,.6)*y,y,1.,rg.uniform(1.1,1.8),rg.uniform(0,6))
# 화면 밖 벽난로 불빛
l=area((-2.3,-1.9,.55),(.1,-.4,1.),(.7,.5),26,(1,.46,.18));l.visible_glossy=False
for f in range(-1,86):t=f/24;l.data.energy=105*(1+.22*wob(t*.8,4.)+.14*wob(t*1.9,1.));l.data.keyframe_insert('energy',frame=f)
l2=area((1.6,-3.2,2.5),(0,-.4,1.),(1.2,1.2),22,(1,.64,.38));l2.visible_glossy=False
C0=(-.34,-2.62,1.46);C1=(-.27,-2.44,1.43);T0=(.03,-.3,1.135)
c=camera(C0,C1,T0,(.035,-.3,1.13),lens=36,foc=2.,f=2.0)
for f in range(84):
    k=float(sst(20,50,f));d1=(Vector((LX,LY,1.2))-Vector(C1)).dot((Vector(T0)-Vector(C1)).normalized());a=1/7.;b=1/d1;c.data.dof.focus_distance=1/(a+(b-a)*k);c.data.dof.keyframe_insert('focus_distance',frame=f)
flakes(C0,T0,30000,2.75,20,36,3.6,v=1.15,wind=(.35,.05),size=(.005,.011),far=2.2,seed=12,layers=10,reject=lambda P:P[:,1]<.30)
flakes(C0,T0,11000,2.8,8,36,3.6,v=1.1,wind=(.30,.05),size=(.006,.012),far=1.3,seed=31,layers=10,power=.6,reject=lambda P:P[:,1]<.30)
film((2.,120.))
go('snow_window')
