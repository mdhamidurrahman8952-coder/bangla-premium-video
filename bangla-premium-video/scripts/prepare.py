"""python3 prepare.py PROJECT   cuts silences and bad takes, extracts frames, tracks the speaker.
project.json: video, width, height, theme, fps?, drops [[from,to],..], hook [from,to], min_silence, silence_db, tail, grade"""
import re,shutil,sys,cv2,numpy as np
from common import *
import onnxruntime as ort
p=Project(sys.argv[1]);c=p.cfg;v=probe(p.video)
if not v['audio']:sys.exit('This video has no sound track, there is nothing to time the text to.')
F=int(c.get('fps') or (60 if v['fps']>45 else 25 if abs(v['fps']-25)<.6 else 30));db=c.get('silence_db',-34);ms=c.get('min_silence',.33)
k=min(1,1080/min(v['w'],v['h']));FW,FH=[int(round(x*k/2)*2) for x in(v['w'],v['h'])]
o=subprocess.run(['ffmpeg','-hide_banner','-i',str(p.video),'-af',f'aresample=async=1:first_pts=0,silencedetect=n={db}dB:d={ms}','-vn','-f','null','-'],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',o)];se=[float(x) for x in re.findall(r'silence_end: (-?[\d.]+)',o)]+[v['dur']]
# word endings in Bangla are soft, so keep .12s after speech and .08s before the next word
gaps=[(0 if a<=.05 else a+.12,v['dur'] if b>=v['dur']-.05 else b-.08) for a,b in zip(ss,se)]+[tuple(x) for x in c.get('drops',[])]
if 'start' in c:gaps.append((0,c['start']))
if 'end' in c:gaps.append((c['end'],v['dur']))
gaps=sorted(g for g in gaps if g[1]-g[0]>=.08);S=[];t=0
for a,b in gaps:
    if a-t>.15:S.append((t,a))
    t=max(t,b)
if v['dur']-t>.15:S.append((t,v['dur']-1/F))
cuts=[];n=0;hook=None
if c.get('hook'):
    ha,hb=c['hook']
    if not(0<=ha<hb<=v['dur'] and .8<=hb-ha<=5):sys.exit('hook must be [from,to] in source seconds, inside the video, 0.8 to 5 seconds long')
    hook=dict(i=round(ha*F),j=min(round(hb*F),int(v['dur']*F)-1),o=0);n=hook['j']-hook['i']
hn=n;old=json.loads((p.build/'data.json').read_text()) if (p.build/'data.json').exists() else {}
for a,b in S:
    i,j=round(a*F),round(b*F);cuts.append(dict(i=i,j=j,o=n));n+=j-i
f=p.build/'f';shutil.rmtree(f,ignore_errors=True);shutil.rmtree(p.build/'f2',ignore_errors=True);f.mkdir()
tone='zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable,zscale=p=bt709:t=bt709:m=bt709,format=yuv420p,' if v['trc'] in('arib-std-b67','smpte2084') else ''
sel=lambda q:'+'.join(f"between(n\\,{x['i']}\\,{x['j']-1})" for x in q);LOOK={'natural':'eq=contrast=1.08:saturation=1.06','clean':'eq=contrast=1.03','cinematic':'eq=contrast=1.14:saturation=.9:gamma=.96,colorbalance=rs=-.03:bs=.05:rh=.04:bh=-.04','warm':'eq=contrast=1.08:saturation=1.08,colorbalance=rm=.05:bm=-.05'}
keep={'blue':'g+y','lime':'b+c+m','green':'b+m','yellow':'g+c+b+m','orange':'g+c+b+m','purple':'g+y+c'}.get(c.get('theme','blue'),'g+c+b+m')  # red and skin always stay
LOOK['accent']=f'huesaturation=saturation=-.88:colors={keep}:strength=1,eq=contrast=1.12:gamma=.95'
look=c.get('look','pro')
if look not in (*LOOK,'pro') and not c.get('grade'):sys.exit('look must be one of '+', '.join(['pro',*LOOK]))
if look=='pro' and not c.get('grade'):
    import grade as G  # measures this footage and builds its own colour table
    kk=[(x['i']+u)/F for x in cuts for u in range(0,x['j']-x['i'],max(1,F//2))];kk=kk[::max(1,len(kk)//14)][:16];r0=ort.InferenceSession(str(MODELS/'rvm.onnx'));I=[];A=[];X0=[]
    for i,at in enumerate(kk):
        q=p.build/'smp.png';sh(['ffmpeg','-v','error','-y','-ss',f'{at:.3f}','-i',str(p.video),'-frames:v','1','-vf',f"{tone}scale={'480:-2' if FW>FH else '-2:480'}",str(q)]);im=cv2.imread(str(q))
        if im is None:continue
        im=im[:,:,::-1].astype('f')/255;z=[np.zeros((1,1,1,1),'f')]*4
        for _ in range(3):o=r0.run(None,dict(src=im.transpose(2,0,1)[None].copy(),r1i=z[0],r2i=z[1],r3i=z[2],r4i=z[3],downsample_ratio=np.array([.8],'f')));z=o[2:]
        a=o[1][0,0]>.5;ys=np.where(a.sum(1)>a.shape[1]*.03)[0]
        if not len(ys):I.append(im);A.append(a);X0.append((0,0,2,2));continue
        t=int(ys[0]);b=a[t:t+max(4,int(a.shape[0]*.12))];w=int(b.sum(1).max());cx=int(np.median(np.where(b)[1]));I.append(im);A.append(a);X0.append((max(0,cx-w//2),t,cx+w//2+1,min(a.shape[0],t+int(w*1.3)+2)))
    q=p.build/'smp.png';q.unlink(missing_ok=True)
    if not I:sys.exit('no frame of the video could be read')
    fn=G.build(G.measure(I,A,X0),float(c.get('grade_strength',1)));cu=p.build/'look.cube';G.cube(fn,cu);print('camera look:',fn.info)
    esc=str(cu).replace('\\','/').replace(':','\\:').replace("'","");LOOK['pro']=f"hqdn3d=1.2:1:2:2,unsharp=7:7:0.55:3:3:0,vignette=PI/11,lut3d=file='{esc}':interp=trilinear"
grade=c.get('grade') or LOOK[look]
for q,n0 in(([hook],0),(cuts,hn)):
  if q[0]:sh(['ffmpeg','-v','error','-y','-i',str(p.video),'-an','-vf',f"fps={F}:start_time=0,select='{sel(q)}',setpts=N/{F}/TB,{tone}scale={FW}:{FH}:flags=lanczos,{grade}",'-r',str(F),'-q:v','2','-start_number',str(n0),str(f/'%06d.jpg')])
got=len(list(f.glob('*.jpg')))
if got<n:n=got;cuts[-1]['j']=cuts[-1]['i']+n-cuts[-1]['o']
q=ort.SessionOptions();q.intra_op_num_threads=os.cpu_count();s=ort.InferenceSession(str(MODELS/'rvm.onnx'),q);z4=[np.zeros((1,1,1,1),'f')]*4;r=z4
allc=([hook] if hook else [])+cuts;br={x['o'] for x in allc};K=[];X=[];Y=[];Wd=[];Fc=[];Lu={k:[] for k in('left','right','top','bottom')};prev=None;st=max(1,F//20);pj=0
for m in range(0,n,st):
    im=cv2.imread(str(f/f'{m:06d}.jpg'),cv2.IMREAD_REDUCED_COLOR_4);x=im[:,:,::-1].astype('f').transpose(2,0,1)[None]/255
    if m%max(1,F//4)<st:
        y=im@np.array([.114,.587,.299]);h,w=y.shape
        for k,z in(('left',y[:,:w*2//5]),('right',y[:,w*3//5:]),('top',y[:h//4]),('bottom',y[h*3//5:h*4//5])):Lu[k].append(round(float(z.mean())))
    d=0 if prev is None else np.abs(x-prev).mean();prev=x
    hist=(hist+[d])[-12:] if m else [];jump=d>max(.085,2.6*float(np.median(hist or [0])))
    if jump:  # camera change inside a take: find the exact frame
        best=max(range(max(1,m-st+1),m+1),key=lambda u:cv2.absdiff(cv2.imread(str(f/f'{u:06d}.jpg'),cv2.IMREAD_REDUCED_COLOR_8),cv2.imread(str(f/f'{u-1:06d}.jpg'),cv2.IMREAD_REDUCED_COLOR_8)).mean());br.add(best);r=z4
    _,a,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.8],'f')));a=a[0,0]>.5;w=a.shape[1]
    ys=np.where(a.sum(1)>w*.03)[0];t=int(ys[0]) if len(ys) else (Y[-1]//4 if Y else 30);b=np.where(a[t:t+int(a.shape[0]*.09)])[1]
    hd=a[t+int(a.shape[0]*.05):t+int(a.shape[0]*.12)].sum(1);K.append(m);X.append(float(np.median(b))*4 if len(b) else (X[-1] if X else FW/2));Y.append(t*4)
    if len(hd) and hd.max():Wd.append(float(np.median(hd))*4)
    wd=np.convolve(a[t:].sum(1),np.ones(5)/5,'valid');mx=0  # head = widest row before the body narrows at the neck
    for y,u in enumerate(wd):
        if u<.9*mx and mx>w*.05 and y>mx*.6:Fc.append((float(mx)*4,y*4.));break
        if u>mx:mx=u;
        if y>mx*2.2 and mx>w*.05:break
cu0={x['o'] for x in allc};q0=sorted(br);br={b for i,b in enumerate(q0) if b in cu0 or not any(0<c-b<F*.4 for c in q0)}  # a quick fade or whip in the raw file is one change, not five
bs=sorted(br)+[n]
def sm(V):
    g=np.interp(range(n),K,V);o=[]
    for a,b in zip(bs,bs[1:]):
        w=min(F//2*2+1,61);h=np.hanning(w+2)[1:-1];o+=list(np.convolve(np.pad(g[a:b],w//2,'edge'),h/h.sum(),'valid').round(1))
    return o
tail=round(c.get('tail',1.5)*F);D=dict(fps=F,W=c['width'],H=c['height'],FW=FW,FH=FH,theme=c.get('theme','blue'),cuts=cuts,hook=hook and dict(hook,n=hn),n=n,tail=tail,total=n+tail,br=sorted(br),cx=[float(x) for x in sm(X)],top=[float(x) for x in sm(Y)],head=float(np.median(Wd)) if Wd else FW*.18,face=[float(x) for x in np.median(Fc,0)] if len(Fc)>=5 else None,matte=[],luma=Lu,clips=old.get('clips') or {});p.save(D)
if old and (old.get('depth') or old['cuts']!=cuts or old.get('hook')!=D['hook'] or old['fps']!=F):
    for d in('al','fg','pl'):shutil.rmtree(p.build/d,ignore_errors=True)  # frame numbers moved
if hook:print(f"hook: source {ha}-{hb}s plays first ({hn/F:.1f}s), then the whole video from its start")
print(f"source {v['w']}x{v['h']} {v['dur']:.1f}s -> edit {n/F:.1f}s at {F}fps, {len(cuts)} pieces, output {D['W']}x{D['H']}")
print('kept (source seconds):',[(round(x['i']/F,2),round(x['j']/F,2)) for x in cuts])
print('camera changes at source:',[round(next((x['i']+u-x['o'])/F for x in allc if x['o']<=u<x['o']+x['j']-x['i']),2) for u in sorted(br-{x['o'] for x in allc})])
print('head top (share of height) min/median/max:',[round(float(np.quantile(D['top'],u))/FH,2) for u in(0,.5,1)])
m=[]  # contact sheet, one frame a second, labelled with SOURCE time
for u in range(0,n,F):
    im=cv2.imread(str(f/f'{u:06d}.jpg'),cv2.IMREAD_REDUCED_COLOR_4);h=300;im=cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h));x=next(x for x in allc if x['o']<=u<x['o']+x['j']-x['i']);l=('hook ' if x is hook else '')+f"{(x['i']+u-x['o'])/F:.1f}"
    cv2.putText(im,l,(6,32),0,1,(0,0,0),6);cv2.putText(im,l,(6,32),0,1,(0,255,255),2);m.append(im)
c0=8 if FW>FH else 14
while len(m)%c0:m.append(m[0]*0)
cv2.imwrite(str(p.build/'contact.jpg'),np.vstack([np.hstack(m[i:i+c0]) for i in range(0,len(m),c0)]));print('look at',p.build/'contact.jpg')
