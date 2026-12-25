# 새 장면 뼈대: 노을 바다 앞 나무 데크 위의 잔과 등롱. render.sh 로 돌린다.
from lib import *;from props import lantern
S=reset(fps=24,frames=48,spp=96,res=(1920,804))     # 반드시 S= 로 받는다
sky('the_sky_is_on_fire',rot=215,st=1.1)
wood=pbr('wood_floor_deck',2.2,bump=.7,depth=.006,rmul=.75)
box((0,0,-.05),(6,4,.1),wood,.01)
lathe([(0,.002),(.033,.002),(.036,.01),(.040,.15),(.038,.15),(.034,.014),(0,.012)],glass(),loc=(-.12,-.6,0))
lantern(.18,-.45,0,.4)
yy=3+np.cumsum(.05*1.012**np.arange(620));xx=np.linspace(-1,1,600)
Y=np.repeat(yy[None],600,0);X=xx[:,None]*(6+Y*.95)
ocean(X,Y,sea_mat((.004,.012,.020),(.01,.05,.06),ripple=.12,scale=.9),z=-1.2,wind=5,amp=.4,size=120)
camera((.25,-2.3,.42),(-.05,-2.1,.46),(0,0,.22),(0,0,.22),lens=40,foc=1.75,f=2.8)
def each(f):pass                                      # 프레임마다 메시를 바꿀 때 쓴다
go('template',each)
