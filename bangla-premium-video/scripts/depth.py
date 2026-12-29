"""python3 depth.py PROJECT [seconds]   lens look: the speaker stays sharp, the background goes softly out of focus. Run after prepare.py, before matte.py. Resumes.
project.json "depth": true, or 0.4 (slight) to 1.5 (strong)"""
import sys,time,shutil,cv2,numpy as np,onnxruntime as ort
from concurrent.futures import ThreadPoolExecutor
from common import *
p=Project(sys.argv[1]);lim=float(sys.argv[2]) if len(sys.argv)>2 else 1e9;D=p.data();amt=p.cfg.get('depth');B=p.build;t0=time.time()
if not amt:sys.exit('add "depth": true to project.json first')
if D.get('depth'):sys.exit('DEPTH already done. To change it, run prepare.py again first')
amt=.9 if amt is True else float(amt);N=D['n'];(B/'f2').mkdir(exist_ok=True);cv2.setNumThreads(1)
def disc(r):k=np.zeros((2*r+1,2*r+1),'f');cv2.circle(k,(r,r),r,1,-1,cv2.LINE_AA);return k/k.sum()
def soft(n,im,al):
  """blurred in linear light so bright points bloom like in a lens; the person is left out of the blur, so no halo"""
  h,w=al.shape;al=np.clip((al-.06)/.9,0,1);q=3;sm=(cv2.resize(im,(w//q,h//q),interpolation=cv2.INTER_AREA).astype('f')/255)**2.2;a=cv2.resize(al,(w//q,h//q),interpolation=cv2.INTER_AREA);m=1-cv2.dilate(a,np.ones((5,5)));r=max(2,round(min(w,h)/q*.013*amt));k=disc(r)
  x=cv2.filter2D(sm*m[...,None],-1,k);d=cv2.filter2D(m,-1,k);R=r*4;s4=lambda z:cv2.resize(cv2.GaussianBlur(cv2.resize(z,None,fx=.25,fy=.25,interpolation=3),(0,0),R/4*1.5),(z.shape[1],z.shape[0]));x2=s4(sm*m[...,None]);d2=s4(m)
  bg=(x+.02*x2/np.maximum(d2,1e-4)[...,None])/(d+.02)[...,None];bg=cv2.resize(np.clip(bg,0,1)**(1/2.2),(w,h),interpolation=cv2.INTER_CUBIC);al=al[...,None]
  t=B/f'f2/{n:06d}.tmp.jpg';cv2.imwrite(str(t),np.clip(im*al+bg*255*(1-al)+.5,0,255).astype('u1'),[1,95]);t.rename(B/f'f2/{n:06d}.jpg')
q=ort.SessionOptions();q.intra_op_num_threads=os.cpu_count();S=ort.InferenceSession(str(MODELS/'rvm.onnx'),q);ex=ThreadPoolExecutor(2);ds=np.array([min(1,512/max(D['FW'],D['FH'])*1.12)],'f');J=[];cold=6;stop=False
for n in range(N):
  if (B/f'f2/{n:06d}.jpg').exists():cold=6;continue
  if time.time()-t0>lim:stop=True;break
  f=cv2.imread(str(B/f'f/{n:06d}.jpg'));x=f[:,:,::-1].astype('f').transpose(2,0,1)[None]/255
  if cold or n in D['br']:r=[np.zeros((1,1,1,1),'f')]*4;cold=6
  for _ in range(max(1,cold)):_,a,*r=S.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=ds))
  cold=0;J.append(ex.submit(soft,n,f,a[0,0].copy()))
  while len(J)>4:J.pop(0).result()
for j in J:j.result()
if stop:print(f'NOT FINISHED {n}/{N}: run the same command again');sys.exit()
shutil.rmtree(B/'f');(B/'f2').rename(B/'f')
for d in('al','fg','pl'):shutil.rmtree(B/d,ignore_errors=True)
D['depth']=amt;D['matte']=[];p.save(D);print(f'DEPTH DONE {N} frames')
