# Poly Haven(CC0) 자산 받기 -> ~/.cache/real3d/assets (REAL3D_ASSETS 로 바꿀 수 있다)
#   fetch.py find hdris sunset        이름 찾기 (hdris, textures, models)
#   fetch.py hdri:the_sky_is_on_fire@8k tex:wood_floor_deck model:fern_02
import json,os,re,sys,urllib.request as U,concurrent.futures as F
UA={'User-Agent':'asset-fetch/1.0'};A=os.environ.get('REAL3D_ASSETS') or os.path.expanduser('~/.cache/real3d/assets')
j=lambda p:json.load(U.urlopen(U.Request('https://api.polyhaven.com/'+p,headers=UA),timeout=60))
def width(p):   # 이미 받은 파일의 해상도(K). 모르면 0
    try:
        if p.endswith('.hdr'):return int(re.search(rb'\+X (\d+)',open(p,'rb').read(4096))[1])/1024
        if p.endswith('.jpg'):
            from PIL import Image
            return Image.open(p).size[0]/1024
        if p.endswith('.gltf'):return max(map(int,re.findall(r'_(\d+)k\.',open(p,encoding='utf8').read())),default=0)
    except Exception:pass
    return 0
def dl(u,p,want=0):   # want: 직접 적은 해상도. 더 작은 것이 있을 때만 다시 받는다(여러 작업이 같이 쓰므로 줄이지 않는다)
    p=os.path.join(A,p)
    if os.path.exists(p) and os.path.getsize(p)>0:
        w=width(p) if want else 0
        if not(0<w<want):
            if want and w>want:print(f'  이미 {w:g}k가 있어 그대로 둠: {p}')
            return
    os.makedirs(os.path.dirname(p),exist_ok=True);d=U.urlopen(U.Request(u,headers=UA),timeout=300).read()
    with open(p+'.part','wb') as f:f.write(d)
    os.replace(p+'.part',p)
def jobs(a):
    kind,k=a.split(':');k,_,res=k.partition('@');i=j('files/'+k)
    if kind=='hdri':return [(i['hdri'][res or '4k']['hdr']['url'],f'hdri/{k}.hdr')]
    if kind=='tex':return [(i[m][res or '2k']['jpg']['url'],f'tex/{k}_{n}.jpg') for m,n in(('Diffuse','diff'),('Rough','rough'),('Displacement','disp')) if m in i]
    g=i['gltf'][res or '1k']['gltf'];return [(g['url'],f'model/{k}/{k}.gltf')]+[(v['url'],f'model/{k}/{p}') for p,v in g['include'].items()]
if len(sys.argv)<2:sys.exit(open(__file__,encoding='utf8').read().split('import')[0])
if sys.argv[1]=='find':
    q=[x.lower() for x in sys.argv[3:]]
    for k,v in j('assets?t='+sys.argv[2]).items():
        t=' '.join([k,v.get('name','')]+v.get('tags',[])+v.get('categories',[])).lower()
        if all(x in t for x in q):print(k,'-',', '.join(v.get('tags',[])[:7]))
else:
    bad=0
    with F.ThreadPoolExecutor(8) as ex:
        for a,r in [(a,ex.submit(jobs,a)) for a in sys.argv[1:]]:
            try:
                k=a.partition('@')[2];k=int(k[:-1]) if k[:-1].isdigit() else 0
                for t in [ex.submit(dl,*x,k) for x in r.result()]:t.result()
                print('ok',a)
            except Exception as e:bad=1;print('실패',a,repr(e))
    sys.exit(bad)
