"""python3 clips.py PROJECT   makes the b-roll in proj/clips/ ready: frames at the project's fps, colours moved towards the main footage. Run after prepare.py (and again after adding a clip).
project.json "clips": {"desk.mp4": {"start": 2.5, "len": 6, "match": 0.5}}   all optional. match 0 leaves the colours alone (screen recordings, logos), 1 is strongest. Sound of the clip is not used."""
import json,re,shutil,sys,cv2,numpy as np
from common import *
import grade as G
p=Project(sys.argv[1]);D=p.data();F=D['fps'];B=p.build;src=p.dir/'clips';O=B/'clips';O.mkdir(exist_ok=True);cfg=p.cfg.get('clips',{});out={};old=D.get('clips') or {}
V=sorted(x for x in src.glob('*') if x.suffix.lower() in('.mp4','.mov','.m4v','.webm','.mkv','.avi')) if src.is_dir() else []
if not V:sys.exit(f'no video clips in {src}')
for k in cfg:
    if not (src/k).exists():sys.exit(f'project.json "clips" names {k}, but it is not in {src}')
lab=lambda I:np.concatenate([G.lab(i[::3,::3]).reshape(-1,3) for i in I])
def rd(f):return cv2.imread(str(f),cv2.IMREAD_REDUCED_COLOR_4)[:,:,::-1].astype('f')/255
main=lab([rd(B/f'f/{n:06d}.jpg') for n in np.linspace(0,D['n']-1,12).astype(int)]);mm=main.mean(0)
for f in V:
    c=cfg.get(f.name,{});v=probe(f);key=re.sub(r'\W+','_',f.stem)
    if key in out:sys.exit(f'two clips are called {f.stem}: rename one')
    st=f.stat();tag=[st.st_size,int(st.st_mtime),c,F,D['W'],D['H']];d=O/key
    if old.get(key,{}).get('tag')==tag and d.exists():out[key]=old[key];print(f'{f.name}: ready');continue
    a=float(c.get('start',0));L=min(float(c.get('len',20)),v['dur']-a)
    if L<.3:sys.exit(f'{f.name}: start {a} leaves nothing of a {v["dur"]:.1f}s clip')
    k=min(1.5,max(D['W']/v['w'],D['H']/v['h'])*1.06);w,h=[int(round(x*k/2)*2) for x in(v['w'],v['h'])]
    if max(D['W']/v['w'],D['H']/v['h'])>1.6:print(f'  note: {f.name} is only {v["w"]}x{v["h"]}, it will look soft full screen. Use it inside a card, laptop or phone')
    shutil.rmtree(d,ignore_errors=True);d.mkdir();tone='zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable,zscale=p=bt709:t=bt709:m=bt709,format=yuv420p,' if v['trc'] in('arib-std-b67','smpte2084') else ''
    m=float(c.get('match',.5));lut=''
    if m>0:
        sh(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(L),'-i',str(f),'-an','-vf',f'{tone}fps={max(.5,8/L):.3f},scale=320:-2',str(d/'s%03d.png')]);I=[cv2.imread(str(x))[:,:,::-1].astype('f')/255 for x in sorted(d.glob('s*.png'))]
        for x in d.glob('s*.png'):x.unlink()
        q=lab(I).mean(0);sL=float(np.clip((mm[0]-q[0])*.22*m*2,-6,6));sab=np.clip((mm[1:]-q[1:])*.35*m*2,-5,5)
        def fn(x,sL=sL,sab=sab,m=m):  # a clip that is dark on purpose stays dark: only a small nudge, strongest in the middle tones
            y=G.lab(np.asarray(x,'f').reshape(-1,1,3));t=G.smooth(y[...,0],4,40)*(1-G.smooth(y[...,0],75,99));y[...,0]+=sL*t;y[...,1]+=sab[0]*t;y[...,2]+=sab[1]*t;dk=1-G.smooth(y[...,0],8,46);y[...,2]-=2*dk*m*G.smooth(y[...,0],1,9);return G.rgb(y).reshape(np.shape(x))
        G.cube(fn,B/'clip.cube');lut=",lut3d=file='"+str(B/'clip.cube').replace('\\','/').replace(':','\\:').replace("'","")+"':interp=trilinear"
    sh(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(L),'-i',str(f),'-an','-vf',f'{tone}fps={F},scale={w}:{h}:flags=lanczos{lut}','-q:v','2','-start_number','0',str(d/'%05d.jpg')])
    n=len(list(d.glob('*.jpg')));out[key]=dict(n=n,w=w,h=h,tag=tag);print(f'{f.name}: {n/F:.1f}s, {v["w"]}x{v["h"]}, use it as "{key}"')
for d in O.iterdir():
    if d.name not in out:shutil.rmtree(d)
D['clips']=out;p.save(D);print('CLIPS DONE')
