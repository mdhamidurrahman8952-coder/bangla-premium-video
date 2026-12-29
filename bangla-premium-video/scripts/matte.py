"""python3 matte.py PROJECT   cuts the speaker out for 'hero' and 'behind' scenes. Run render.py meta first. Resumes."""
import json,sys,time,cv2,numpy as np,onnxruntime as ort
from concurrent.futures import ThreadPoolExecutor
from common import *
p=Project(sys.argv[1]);lim=float(sys.argv[2]) if len(sys.argv)>2 else 1e9;D=p.data();F=D['fps'];M=json.loads((p.build/'meta.json').read_text());t0=time.time()
R=[]
for s in M['scenes']:
    if s['type'] in('hero','behind') or s.get('matte'):R.append([max(0,int((s['a']-.05)*F)),min(D['n'],int((s['b']+.5)*F)+1),bool(s.get('plate',s['type']=='behind'))])
for d in('fg','al','pl'):(p.build/d).mkdir(exist_ok=True)
q=ort.SessionOptions();q.intra_op_num_threads=os.cpu_count();S=ort.InferenceSession(str(MODELS/'rvm.onnx'),q);ex=ThreadPoolExecutor(2);W,H=D['FW'],D['FH'];B=p.build
G=np.array([.114,.587,.299],'f');EL=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15));ds=min(1,512/max(W,H)*1.12)
def inner(f,mask):  # colour of the solid person spread outwards: replaces sky/leaf colour in the hair fringe
    h=cv2.resize(f,(W//2,H//2),interpolation=3).astype('f');m=cv2.resize(mask,(W//2,H//2),interpolation=3);n=d=0
    for g,k in((3,1),(9,1e-3)):n=n+k*cv2.GaussianBlur(h*m[...,None],(0,0),g);d=d+k*cv2.GaussianBlur(m,(0,0),g)
    return cv2.resize(n/(d[...,None]+1e-7),(W,H)),cv2.resize((d>1e-5).astype('f'),(W,H))
def save(n,f,fg,a,plate):
    A=np.clip((a-.08)/.86,0,1);sol=np.clip((a-.92)/.07,0,1)[...,None];X=f*sol+fg*(1-sol);yy=np.arange(H,dtype='f')[:,None];hd=D['head'];top=D['top'][n]
    # rp: 1 in the hair zone, 0 from the ears down, so real scenery around the face stays untouched
    rp=np.clip((top+hd*1.25-yy)/(hd*.28),0,1)
    if plate:
        w,h=W//4,H//4;q=cv2.resize(f,(w,h),interpolation=3).astype('f');d=cv2.dilate(cv2.resize(A,(w,h),interpolation=3),EL);o=(d<.02).astype('f');N=np.zeros_like(q);E=np.zeros_like(o)
        for g,k in((4,1),(12,1e-2),(40,1e-4),(110,1e-6)):N+=k*cv2.GaussianBlur(q*o[...,None],(0,0),g);E+=k*cv2.GaussianBlur(o,(0,0),g)
        fill=cv2.resize(N/(E[...,None]+1e-9),(W,H));b=cv2.resize(cv2.GaussianBlur(cv2.dilate(d,np.ones((3,3))),(0,0),1.5),(W,H)).clip(0,1)*rp;P=f*(1-b[...,None])+fill*b[...,None]
        cv2.imwrite(str(B/f'pl/{n:06d}.jpg'),P.clip(0,255).astype('u1'),[1,92])
        # bright sky mistaken for hair: remove by brightness, but never warm (skin) pixels and never the solid core
        Ls=fill@G;Lf=cv2.GaussianBlur(f.astype('f'),(0,0),.7)@G;bl=cv2.GaussianBlur(f.astype('f'),(0,0),2);z=Ls[int(max(0,top)):int(max(0,top)+hd*.6)]
        y0=int(max(0,top));hz=Lf[y0:y0+int(hd*.4)];hm=A[y0:y0+int(hd*.4)]>.95
        # only when the hair is dark: a white cap, hijab or grey hair must not be keyed out
        if z.size and np.median(z)>140 and hm.any() and np.quantile(hz[hm],.6)<np.median(z)-60:
            k=np.clip((Ls-Lf-14)/48,0,1);k=k*k*(3-2*k);k=np.maximum(k,cv2.dilate(np.clip((bl[...,2]-bl[...,0]-18)/22,0,1),np.ones((5,5))));sm=cv2.resize(A,(w,h));e=max(9,int(hd*.075)|1)
            core=cv2.resize(cv2.GaussianBlur(cv2.erode(sm,cv2.getStructuringElement(2,(e,e)),borderValue=1),(0,0),2),(W,H)).clip(0,1);A=A*(1-rp)+np.minimum(A,np.maximum(k,core))*rp
    inn,ok=inner(f,(cv2.erode(A,np.ones((9,9)))>.95).astype('f'));bl=cv2.GaussianBlur(f.astype('f'),(0,0),2);warm=np.clip((bl[...,2]-bl[...,0]-18)/22,0,1)
    e=cv2.GaussianBlur(A,(0,0),4);m=(np.clip((.98-e)/.28,0,1)*.8*ok*(1-warm*rp))[...,None]
    if plate:m=m*rp[...,None]
    X=X*(1-m)+(np.minimum(X,inn) if plate else inn)*m;cv2.imwrite(str(B/f'fg/{n:06d}.jpg'),X.clip(0,255).astype('u1'),[1,95]);o=np.zeros((H,W,4),'u1');o[...,3]=A*255;cv2.imwrite(str(B/f'al/{n:06d}.png'),o,[16,1])
tot=sum(b-a for a,b,_ in R);done=0;J=[];stop=False
for a0,b0,pl in R:
    cold=5
    for n in range(a0,b0):
        done+=1
        if (B/f'al/{n:06d}.png').exists() and (not pl or (B/f'pl/{n:06d}.jpg').exists()):cold=5;continue
        if time.time()-t0>lim:stop=True;break
        f=cv2.imread(str(B/f'f/{n:06d}.jpg'));x=f[:,:,::-1].astype('f').transpose(2,0,1)[None]/255
        if cold or n in D['br']:r=[np.zeros((1,1,1,1),'f')]*4;cold=5
        for _ in range(max(1,cold)):g,a,*r=S.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([ds],'f')))
        cold=0;J.append(ex.submit(save,n,f,g[0].transpose(1,2,0)[:,:,::-1]*255,a[0,0].copy(),pl))
        while len(J)>6:J.pop(0).result()
    if stop:break
for j in J:j.result()
D['matte']=[[a,b] for a,b,_ in R];p.save(D);print(f'NOT FINISHED {done}/{tot}: run the same command again' if stop else f'MATTE DONE {tot} frames')
