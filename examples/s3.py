import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from yacht import *
reset(frames=144,spp=96);S=bpy.context.scene
ROT=float(os.environ.get('ROT',90));sky('kloofendal_48d_partly_cloudy_puresky',rot=ROT,st=1.,sat=1.25)
E=yacht();V=7.5
X,Y=np.meshgrid(spread(0,62,.17,9000,1.035)[None][0],spread(0,26,.17,9000,1.04),indexing='ij');print('@@ 바다 정점',X.size)
o=ocean(X,Y,sea_mat((.0018,.020,.046),(.006,.10,.13),foam=True,ripple=.13,scale=1.5),wind=8.,amp=.95,size=150,res=24,speed=.9,wind_dir=2.4)
N1=None
def wake(f):
    t=f/24;px=V*t-22;E.location=(px,0,.10+.10*math.sin(t*1.05));E.rotation_euler=(.010*math.sin(t*.8),-.020-.008*math.sin(t*1.05+.6),0)
    x=X-px;y=np.abs(Y);bow=24.2-x;b=np.where((x>XA)&(x<23.5),half(np.clip((x-XA)/(23.5-XA),0,1),.05)*.985,0);d=y-b
    s=np.zeros_like(X);al=(x>XA)&(x<23.6);s=np.where(al,np.exp(-np.maximum(d,0)/(.35+1.7*sst(0,45,bow)))*(.55+.4*sst(0,12,bow)),s)
    arm=.30*bow+.5;w=.35+.05*bow;V1=np.where(bow>0,np.exp(-((y-arm)/w)**2)*np.exp(-bow*.017)*sst(0,3,bow),0);s=np.maximum(s,V1*.95)
    inn=np.where(bow>3,sst(arm+.5,arm*.5,y)*.42*np.exp(-bow*.012),0);s=np.maximum(s,inn)
    a=XA-x;tr=np.where(a>-.5,sst(4.6+a*.06+1.3,4.0+a*.06-1.6,y)*np.exp(-np.maximum(a,0)*.0085),0);s=np.maximum(s,tr)
    tb=fbm(X*.35,Y*.35,3);s=s*(.62+.75*tb);h=.62*V1*(.7+.6*tb)-.25*np.where(al,np.exp(-np.maximum(d,0)/2.2),0)*sst(6,16,bow)+.75*np.where(al,np.exp(-np.maximum(d,0)/.7)*np.exp(-(bow-2.5)**2/9),0)
    h+=np.where(a>0,.55*np.exp(-((a-7)/5)**2)*sst(4,0,y)+.16*(fbm(X*.9,Y*.9,3)-.5)*tr*2,0)
    ins=(x>XA+.3)&(x<22)&(y<b-.25);h=np.where(ins,-1.2,h)
    o.data.vertices.foreach_set('co',np.stack([X,Y,h],-1).astype('f4').ravel());setattr_f(o,'foam',np.clip(s,0,1));o.data.update()
# 뱃머리 물보라
sm=glass((1,1,1),1.33);sp=mesh('spray',[(0,0,0)],[],plain((.9,.94,.96),.3,Subsurface_Weight=.3));ico=None
def spray(f):
    t=f/24;px=V*t-22;r=np.random.default_rng(5);n=5200;ph=r.random(n);life=.5+.6*r.random(n);k=(t/life+ph)%1;a=k*life;sg=np.where(r.random(n)<.5,-1,1);v0=1.4+2.3*r.random(n)**2;x=px+23.2-r.random(n)*3.2-a*2.2;y=sg*(.35+ (px+23.4-x)*.16+a*(1.2+1.6*r.random(n)));z=.2+v0*a-4.6*a*a;s=(.008+.030*r.random(n)**3)*(1-k*.4)
    T=np.array([(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)],float);C=np.stack([x,y,z],-1);vv=(C[:,None]+T[None]*s[:,None,None]).reshape(-1,3);b=np.arange(n)[:,None]*4;ff=np.concatenate([b+[0,1,2],b+[0,3,1],b+[0,2,3],b+[1,3,2]]);me=bpy.data.meshes.new('sp');me.from_pydata(vv.tolist(),[],ff.tolist());me.materials.append(sp.data.materials[0]);old=sp.data;sp.data=me;bpy.data.meshes.remove(old)
def h(f):wake(f);spray(f)
D=V*6
camera((33,-46,7.5),(D+2,-44,15.5),(-15,0,5.5),(D-24,0,4.8),lens=32,ease=.3)
go('s3',h)
