# EXR 연번 -> 색보정(빛번짐, ACES, 비네트, 입자), 자막 -> mp4.  사용법은 SKILL.md "마무리"
#   post.py film.json                 전체 (장면별 mp4 + 합본)
#   post.py film.json still 1@20 2@0  견본 PNG -> prev/post_<장면>_<프레임>.png
#   post.py film.json shot 2          그 장면만 다시, 이어서 합본
import sys,os,json,subprocess,numpy as np,moderngl,OpenEXR
from PIL import Image,ImageDraw,ImageFont
J=os.path.abspath(sys.argv[1]);C=json.load(open(J,encoding='utf8'));os.chdir(os.path.dirname(J));os.makedirs('prev',exist_ok=True);os.makedirs('out',exist_ok=True)
SH=C['shots'];FPS=C.get('fps',24);STILL=len(sys.argv)>3 and sys.argv[2]=='still'
FM=C.get('look')=='film';DF=dict(grain=.03,soft=.75,lift=.006,dim=.05,ts=54) if FM else dict(grain=.018,soft=0.,lift=0.,dim=.45,ts=64);SZ={}   # look 이 없으면 예전 결과와 같다
def rd(p,s=None):   # 다층 EXR: 색 + 거리(mist)로 공기 원근을 입힌다
    c={k:v for q in OpenEXR.File(p).parts for k,v in q.channels.items() if 'Noisy' not in k};g=lambda *n:next((c[k].pixels for k in c for q in n if k.endswith(q)),None)
    a=g('Combined','Combined.RGBA','RGBA','Combined.RGB','RGB')
    if a is None:a=np.stack([g('Combined.R'),g('Combined.G'),g('Combined.B')],-1)
    a=np.nan_to_num(a[...,:3].astype('f4'));m=g('Mist.Z','Mist.V','Mist.X','Mist')
    if s and not STILL and SZ.setdefault(s['dir'],a.shape[:2])!=a.shape[:2]:sys.exit(f'{p}: 같은 장면 안에 크기가 다른 프레임이 섞여 있다. 견본을 지우고 render.sh를 다시 돌려라')
    if s and s.get('fog') and m is None:sys.exit(f'{p}: fog를 쓰려면 장면 파일에서 go() 전에 film()을 불러 다시 렌더해야 한다')
    if s and s.get('fog') and m is not None:
        f=s['fog'];m=np.clip(m.astype('f4').reshape(a.shape[:2]),0,1);d=m*f.get('depth',120);k=f.get('max',1.)*(1-np.exp(-np.maximum(0,d-f.get('start',0))/f['len']));sk=m>.985;h=np.linspace(1,0,a.shape[0],dtype='f4')[:,None]
        k=np.where(sk,k*f.get('sky',.6)*np.clip(1-(h-f.get('h0',.5))/f.get('h1',.5),0,1),k);a=a*(1-k[...,None])+np.array(f['col'],'f4')*k[...,None]
    if s is not None and a.shape[:2]!=(H,W):a=np.stack([np.asarray(Image.fromarray(np.log1p(np.maximum(a[...,k],0))).resize((W,H),Image.LANCZOS)) for k in range(3)],-1);a=np.expm1(np.maximum(a,0))   # 작게 뽑은 장면은 키운다
    return a.astype('f4')
def cnt(s):
    n=0
    while os.path.exists(f"{s['dir']}/{n:04d}.exr"):n+=1
    if not n:sys.exit(f"프레임 없음: {s['dir']}/0000.exr")
    if s.get('frames') and n<s['frames']:sys.exit(f"{s['dir']}: {s['frames']}장 중 {n}장까지만 이어져 있음. render.sh를 다시 돌려라")
    return s.get('frames') or n
first=next(f'{s["dir"]}/{f}' for s in SH for f in sorted(os.listdir(s['dir'])) if f[:4].isdigit() and f.endswith('.exr'))
W,H=C.get('render') or max([rd(f"{SH[int(a.split('@')[0])-1]['dir']}/{int(a.split('@')[1]):04d}.exr").shape[1::-1] for a in sys.argv[3:]] if STILL else [rd(first).shape[1::-1]]);OW,OH=C.get('size') or (W+W%2,H+H%2)
x=moderngl.create_standalone_context(require=430);VS="#version 430\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}"
def prog(f):p=x.program(vertex_shader=VS,fragment_shader=f);return p,x.vertex_array(p,[])
def run(P,fb,texs,**k):
    fb.use()
    for i,(n,t) in enumerate(texs):
        t.use(i)
        if n in P[0]:P[0][n].value=i
    for a,b in k.items():
        if a in P[0]:P[0][a].value=b
    P[1].render(vertices=3)
def tex(w,h):t=x.texture((w,h),4,dtype='f4');t.repeat_x=t.repeat_y=False;t.filter=(moderngl.LINEAR,)*2;return t,x.framebuffer([t])
F="#version 430\nout vec4 O;uniform sampler2D A,B,C;uniform vec2 R;"
dn=prog(F+"void main(){vec2 u=gl_FragCoord.xy/R,e=.5/R;vec3 c=vec3(0);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)c+=texture(A,u+vec2(x,y)*e*1.5).rgb*(x==0?2.:1.)*(y==0?2.:1.)/16.;O=vec4(c,1);}")
up=prog(F+"void main(){vec2 u=gl_FragCoord.xy/R,e=1./vec2(textureSize(B,0));vec3 c=vec3(0);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)c+=texture(B,u+vec2(x,y)*e).rgb*(x==0?2.:1.)*(y==0?2.:1.)/16.;O=vec4(texture(A,u).rgb+c*.95,1);}")
post=prog(F+"""uniform vec3 LG,HG;uniform float ZM,TT,TB,SO,LI,GM,EX,FD,SD,TA,BL,SC,GR,SA;
vec3 tm(vec3 x){mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
 x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081);return clamp(b*x,0.,1.);}
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec2 u0=gl_FragCoord.xy/R,q=u0-.5,u=.5+q/ZM-vec2(.5-.5/ZM,0.);vec3 c;float k=.0011*dot(q,q)*4.;c=vec3(0);vec2 e=SO/R;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){float w=(i==0?2.:1.)*(j==0?2.:1.)/16.;vec2 o=vec2(i,j)*e;c+=w*vec3(texture(A,u+q*k+o).r,texture(A,u+o).g,texture(A,u-q*k+o).b);}
 c=mix(c,texture(B,u).rgb*.19,BL);c*=EX*1.55*(1.-.55*pow(length(q*vec2(1.,.75))*1.25,2.6));c=pow(tm(c),vec3(1./2.2));
 c=mix(c,c*c*(3.-2.*c),.18);c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,SA)*FD;
 vec2 z=(u-vec2(.085,.115))*vec2(5.5,4.2);c*=1.-SC*TA*exp(-dot(z,z));
 u=u0;vec2 v=vec2(u.x,1.-u.y);c*=1.-.11*TT*exp(-pow((v.y-TB)/.30,2.));c*=1.-.35*texture(C,v+vec2(-.0006,-.0012)).a*TA;c=mix(c,vec3(1.,.97,.92),texture(C,v).a*TA);
 c=c*(1.-LI)+LI;float lu=dot(c,vec3(.3,.6,.1));c=mix(c*LG,c*HG,smoothstep(.05,.7,lu));vec2 g0=gl_FragCoord.xy/1.35,g1=floor(g0),g2=fract(g0);g2=g2*g2*(3.-2.*g2);vec3 G;for(int i=0;i<3;i++){float sd=SD*61.+float(i)*173.;G[i]=mix(mix(h(g1+sd),h(g1+vec2(1,0)+sd),g2.x),mix(h(g1+vec2(0,1)+sd),h(g1+vec2(1,1)+sd),g2.x),g2.y)-.5;}G=mix(vec3(G.g),G,.45);c+=GM>.5?G*GR*(.55+1.5*sqrt(max(lu,0.))*(1.-lu)):vec3((h(gl_FragCoord.xy+SD*61.)-.5)*GR);O=vec4(c,1);}""")
acc,_=tex(W,H);NM=max(3,min(7,int(np.log2(min(W,H)))-2));mips=[tex(max(W>>k,2),max(H>>k,2)) for k in range(1,NM+1)];ups=[tex(max(W>>k,2),max(H>>k,2)) for k in range(1,NM+1)];outF=x.framebuffer([x.texture((W,H),3)])
FD_=['C:/Windows/Fonts','/System/Library/Fonts','/System/Library/Fonts/Supplemental','/Library/Fonts','/usr/share/fonts/truetype/noto','/usr/share/fonts/opentype/noto','/usr/share/fonts/truetype/nanum','/usr/share/fonts/truetype/dejavu']
def pick(*n):   # film.json 의 "font" 에 글꼴 파일을 적으면 그것을 쓴다
    if C.get('font'):return C['font']
    return next((f'{d}/{f}' for f in n for d in FD_ if os.path.exists(f'{d}/{f}')),None) or sys.exit('글꼴을 못 찾았다. film.json 에 "font": "글꼴파일.ttf" 를 적어라')
K=H/804;TY=C.get('title_y',.34)
def font(s,z):
    kr=any(ord(c)>0x1100 for c in s);f=ImageFont.truetype(pick('NotoSerifKR-VF.ttf','batang.ttc','malgun.ttf','AppleSDGothicNeo.ttc','NotoSerifCJK-Regular.ttc','NotoSansCJK-Regular.ttc','NanumMyeongjo.ttf') if kr else pick('pala.ttf','georgia.ttf','Palatino.ttc','Georgia.ttf','NotoSerif-Regular.ttf','DejaVuSerif.ttf'),int(z*K))
    try:f.set_variation_by_axes([500])
    except Exception:pass
    return f
def put(d,X,Y,s,z,sp,mid=False):
    f=font(s,z);sp*=K;X-=(sum(d.textlength(c,font=f)+sp for c in s)-sp)/2 if mid else 0
    for c in s:d.text((X,Y),c,font=f,fill=(255,)*4);X+=d.textlength(c,font=f)+sp
CP={}
def cap(kind,a,b):
    if (kind,a,b) not in CP:
        im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
        if kind=='title':
            put(d,W/2,H*TY,a,C.get('title_size',DF['ts']),12,True)
            if b:d.line((W/2-34*K,H*TY+112*K,W/2+34*K,H*TY+112*K),fill=(255,255,255,200));put(d,W/2,H*TY+134*K,b,22,9,True)
        else:put(d,84*K,H-128*K,a,42,3);put(d,86*K,H-72*K,b,25,3)
        t=x.texture((W,H),4,im.tobytes());t.filter=(moderngl.LINEAR,)*2;t.repeat_x=t.repeat_y=False;CP[kind,a,b]=t
    return CP[kind,a,b]
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(max((t-a)/max(b-a,1e-6),0),1))
def frame(i,f,n):
    s=SH[i];a=rd(f"{s['dir']}/{f:04d}.exr",s)[::-1];acc.write(np.concatenate([np.clip(a,0,60),np.ones(a.shape[:2]+(1,),'f4')],-1).astype('f4').tobytes());src=acc
    for m,fb in mips:run(dn,fb,[('A',src)],R=(float(m.width),float(m.height)));src=m
    for k in range(NM-2,-1,-1):m,fb=ups[k];run(up,fb,[('A',mips[k][0]),('B',src)],R=(float(m.width),float(m.height)));src=m
    t=f/FPS;D=n/FPS;fd=(ss(0,s['fade_in'],t) if s.get('fade_in') else 1)*(1-ss(D-s['fade_out'],D-.15,t) if s.get('fade_out') else 1);c=cap('cap','','');ta=0.;sc=0.;T=s.get('title')
    if T and t>=T[2]:c=cap('title',T[0],T[1]);ta=ss(T[2],T[2]+1,t);fd*=1-C.get('title_dim',DF['dim'])*ta
    elif s.get('caption'):e=min(D,T[2]) if T else D;c=cap('cap',*s['caption']);ta=ss(.5,1.3,t)*(1-ss(e-1.3,e-.6,t));sc=s.get('shade',0.)
    run(post,outF,[('A',acc),('B',src),('C',c)],R=(W,H),EX=s.get('ex',1.),BL=s.get('bloom',.08),SA=s.get('sat',1.06),GR=s.get('grain',DF['grain']),GM=float(FM),ZM=s.get('zoom',1.),TT=ta if (FM and T and t>=T[2]) else 0.,TB=TY+.04,SO=s.get('soft',DF['soft']),LI=s.get('lift',DF['lift']),LG=tuple(s.get('lo',(1,1,1))),HG=tuple(s.get('hi',(1,1,1))),FD=fd,SD=float((f+i*150)%977),TA=ta,SC=sc)
    return np.frombuffer(outF.read(components=3,alignment=1),'u1').reshape(H,W,3)[::-1]
if STILL:
    for a in sys.argv[3:]:i,f=map(int,a.split('@'));p=f'prev/post_{i}_{f}.png';Image.fromarray(frame(i-1,f,SH[i-1].get('frames') or f+1000)).save(p);print(p)
    sys.exit()
N=[cnt(s) for s in SH]
for i in ([int(a)-1 for a in sys.argv[3:]] if len(sys.argv)>3 else range(len(SH))):
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf',f'scale={OW}:{OH}:force_original_aspect_ratio=decrease:force_divisible_by=2:out_color_matrix=bt709:out_range=tv,pad={OW}:{OH}:-1:-1:black','-c:v','libx264','-crf',str(C.get('crf',14)),'-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'out/shot{i+1}.mp4'],stdin=subprocess.PIPE)
    for f in range(N[i]):ff.stdin.write(frame(i,f,N[i]).tobytes())
    ff.stdin.close()
    if ff.wait():sys.exit('ffmpeg 실패')
    print('shot',i+1,N[i],'장',flush=True)
open('out/list.txt','w').write(''.join(f"file 'shot{i+1}.mp4'\n" for i in range(len(SH))));o=C.get('out','out/final.mp4');c=['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','out/list.txt']
af=C.get('af','alimiter=limit=0.84:level=false')
if C.get('audio') and C.get('lufs') is not None:   # 크기를 재서 목표 음량으로 맞춘다
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-t',str(sum(N)/FPS),'-i',C['audio'],'-vn','-af','ebur128','-f','null','-'],capture_output=True,text=True,encoding='utf8',errors='replace').stderr;I=float([l for l in e.splitlines() if l.strip().startswith('I:')][-1].split()[1]);af=f"volume={C['lufs']-I:.2f}dB,"+af;print('음량',I,'->',C['lufs'],'LUFS')
if C.get('audio'):c+=['-i',C['audio'],'-map','0:v','-map','1:a','-af',af,'-ar','48000','-c:a','aac','-b:a','256k','-t',str(sum(N)/FPS)]
if subprocess.run(c+['-c:v','copy','-movflags','+faststart',o]).returncode:sys.exit('합치기 실패')
print(o,round(sum(N)/FPS,2),'초')
