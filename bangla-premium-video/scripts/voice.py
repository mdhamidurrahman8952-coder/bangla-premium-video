"""Studio voice. clean(p) -> the whole source track without noise (cached). polish(v) -> the edited voice, mic-close and even.
Order matters: noise first, then tone, then compression, then level. Tone before noise removal would lift the noise too.
project.json "voice": studio (default) | natural (noise removal and light levelling only) | off (untouched)
"""
import json,sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,stft,istft,firwin2,fftconvolve
from common import *
SR=48000;MODEL='dpdfnet2_48khz_hr.onnx'
db=lambda x:10*np.log10(np.maximum(x,1e-14))
def frames(x,ms=50):w=int(SR*ms/1000);n=len(x)//w;return db((x[:n*w].reshape(n,w)**2).mean(1))
def clean(p):
  mode=p.cfg.get('voice','studio');W=p.build;out=W/'voice_clean.wav';tag=W/'voice_clean.json';st=p.video.stat();key=[mode!='off',st.st_size,int(st.st_mtime),3]
  if out.exists() and tag.exists() and json.loads(tag.read_text())==key:return sf.read(out)[0]
  sh(['ffmpeg','-v','error','-y','-i',str(p.video),'-vn','-ac','1','-ar',str(SR),'-af','aresample=async=1:first_pts=0','-c:a','pcm_f32le',str(W/'v.wav')]);x,_=sf.read(W/'v.wav')
  if mode=='off':sf.write(out,x,SR,subtype='FLOAT');tag.write_text(json.dumps(key));return x
  hot=int((np.abs(x)>.985).sum())
  if hot>40:  # recorded too loud: rebuild the flattened peaks first
    sh(['ffmpeg','-v','error','-y','-i',str(W/'v.wav'),'-af','volume=-4dB,adeclip=t=6','-c:a','pcm_f32le',str(W/'vd.wav')]);x=sf.read(W/'vd.wav')[0];print(f'voice: {hot} clipped samples repaired as far as possible')
  x=sosfiltfilt(butter(2,68,'high',fs=SR,output='sos'),x);n0=np.percentile(frames(x),12)
  if not (MODELS/MODEL).exists():sys.exit('noise removal model missing: run setup.sh again')
  import sherpa_onnx as so
  c=so.OfflineSpeechDenoiserConfig();c.model.num_threads=os.cpu_count() or 2;c.model.dpdfnet.model=str(MODELS/MODEL);d=so.OfflineSpeechDenoiser(c)
  pk=max(1e-4,np.abs(x).max());g=.7/pk;y=np.zeros(len(x));L=60*SR;ov=SR  # one-minute pieces with a one second overlap, so long videos fit in memory
  for a in range(0,len(x),L):
    s=max(0,a-ov);z=np.array(d.run((x[s:a+L]*g).astype('f'),SR).samples)/g;z=np.pad(z,(0,max(0,len(x[s:a+L])-len(z))));z=z[a-s:] if a==0 else z[ov//2:]
    b=a if a==0 else a-ov//2;z=z[:len(x)-b]
    if a:k=ov//4;r=np.linspace(0,1,k);y[b:b+k]=y[b:b+k]*(1-r)+z[:k]*r;y[b+k:b+len(z)]=z[k:]
    else:y[:len(z)]=z
  y=echo(consonants(x,y));sf.write(out,y,SR,subtype='FLOAT');tag.write_text(json.dumps(key))
  print(f'voice: background noise {n0:.0f} dB -> {max(-90,np.percentile(frames(y),12)):.0f} dB');return y
def consonants(x,y,keep=.85):
  """noise removal can take part of a soft s, sh or t for noise. Where the recording really had more there than its own noise, right next to speech, it is put back"""
  q=dict(fs=SR,nperseg=1024,noverlap=768);g,_,A=stft(x,**q);_,_,B=stft(y,**q);P=np.abs(A)**2;R=np.abs(B)**2;b=(g>=2300)&(g<=10000)
  act=db(R[(g>150)&(g<4000)].sum(0));on=(act>np.percentile(act,90)-28).astype(float);on=np.convolve(on,np.ones(33),'same')>0;quiet=~on if (~on).sum()>40 else db(P.sum(0))<np.percentile(db(P.sum(0)),15)
  N=np.percentile(P[:,quiet],80,axis=1)[:,None];k=np.ones(5)/5;Ps=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),0,P);W=np.maximum(Ps-2.2*N,0)/np.maximum(Ps,1e-14);T=np.abs(A)*W*keep;M=np.abs(B);up=(T>M)&b[:,None]&on[None]
  Z=np.where(up,A/np.maximum(np.abs(A),1e-9)*T,B);return np.pad(istft(Z,**q)[1],(0,1024))[:len(y)]
def echo(x):
  """softens the room: energy that is only the tail of what was said 60 ms ago is turned down, at most 7 dB"""
  h=480;_,_,Z=stft(x,SR,nperseg=1920,noverlap=1440);P=np.abs(Z)**2;R=np.zeros_like(P);k=6;a=.80;t=np.zeros(P.shape[0])
  for i in range(k,P.shape[1]):t=np.maximum(t*a,P[:,i-k]);R[:,i]=t*.10
  G=np.sqrt(np.clip(1-R/np.maximum(P,1e-14),.2,1));G[:,1:]=.6*G[:,1:]+.4*G[:,:-1];y=istft(Z*G,SR,nperseg=1920,noverlap=1440)[1];return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]
# average spectrum of a voice close to a good microphone, dB in third octaves (long-term average speech, a little less mud, a little more presence)
FQ=np.array([100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000])
TG=np.array([53,57,57,58.5,58,58,60.5,61.5,60,57,54.5,54,53.5,51.5,51.5,51,50,48.5,47,45.5,43,39.5,34.])
UP=np.array([3,3,3,3,2,2,2,3,3,4,5,5,6,7,8.5,10,11,11,10.5,9,7,5,3.])
def spectrum(x):
  g,_,Z=stft(x,SR,nperseg=4096);P=np.abs(Z)**2;E=P.sum(0);P=P[:,E>np.percentile(E,55)].mean(1);return np.array([db(P[(g>=q/1.122)&(g<q*1.122)].sum()) for q in FQ])
def tone(v):
  s=spectrum(v);m=slice(5,11);gain=np.clip(.8*((TG-TG[m].mean())-(s-s[m].mean())),-6,UP);gain=np.convolve(np.pad(gain,1,'edge'),[.25,.5,.25],'valid')
  fr=np.r_[0,60,FQ,20000,SR/2];gg=np.r_[gain[0]-6,gain[0]-2,gain,gain[-1]-4,-30];h=firwin2(4097,fr,10**(gg/20),fs=SR);y=fftconvolve(v,h,'same')
  s2=spectrum(y);lack=(TG[18:21]-TG[m].mean()-(s2[18:21]-s2[m].mean())).mean()
  if lack>5:  # the recording has no air left up there: grow it from the consonants below, never from noise
    b=sosfilt(butter(4,[2200,6000],'band',fs=SR,output='sos'),y);e=np.sqrt(fftconvolve(b**2,np.ones(480)/480,'same').clip(1e-12));q=np.tanh(1.8*b/(e+1e-4))*e
    q=sosfilt(butter(6,[5600,13500],'band',fs=SR,output='sos'),np.abs(q)*np.sign(b)+.5*q**2/(e+1e-4));sq=spectrum(q+1e-9);want=s2[18:21].mean()+min(lack,20)*.5
    y=y+q*10**((want-sq[18:21].mean())/20)
  print('voice tone, dB at 200 / 1000 / 3150 / 5000 / 8000 Hz:',' / '.join(f'{gain[list(FQ).index(k)]:+.0f}' for k in(200,1000,3150,5000,8000)),f'| added air {max(0,min(lack,20))*.5:.0f} dB' if lack>5 else '');return y
def calm(x):
  """takes the ring out: first narrow peaks that are always there (room, phone microphone), then moments where one small band sticks out"""
  from scipy.signal import medfilt
  lg=np.geomspace(180,11000,400)
  for _ in range(3):
    g,_,Z=stft(x,SR,nperseg=8192);P=np.abs(Z)**2;E=P.sum(0);l=np.interp(lg,g,db(P[:,E>np.percentile(E,50)].mean(1)))
    e=np.convolve(np.pad(l-medfilt(np.pad(l,30,'edge'),61)[30:-30],1,'edge'),np.ones(3)/3,'valid');cut=-np.clip(e-1,0,6);x=fftconvolve(x,firwin2(8193,np.r_[0,150,lg,12500,SR/2],10**(np.r_[0,0,cut,0,0]/20),fs=SR),'same')
  q=dict(fs=SR,nperseg=768,noverlap=576);g,_,Z=stft(x,**q);M=db(np.abs(Z)**2);b=np.where((g>=1700)&(g<=9500))[0];k=np.hanning(19)[1:-1];k/=k.sum();S=np.apply_along_axis(lambda v:np.convolve(np.pad(v,8,'edge'),k,'valid'),0,M)
  G=np.zeros_like(M);G[b]=np.clip((M[b]-S[b]-3.5)*.6,0,6);kt=np.array([.15,.35,.35,.15]);G=np.apply_along_axis(lambda v:np.convolve(v,kt,'same'),1,G);G=np.apply_along_axis(lambda v:np.convolve(v,[.25,.5,.25],'same'),0,G)
  return np.pad(istft(Z*10**(-G/20),**q)[1],(0,768))[:len(x)]
def limit(x,top):
  """look-ahead limiter: the gain is already down when the peak arrives and moves slowly, so nothing is clipped or buzzes"""
  from scipy.ndimage import minimum_filter1d
  n=int(.005*SR)|1;g=np.minimum(1,top/np.maximum(np.abs(x),1e-9));g=minimum_filter1d(g,2*n-1);w=48;m=len(g)//w+1;q=np.pad(g,(0,m*w-len(g)),'edge').reshape(m,w).min(1);o=np.ones(m);c=1.;R=np.exp(-1/70)
  for i,v in enumerate(q):c=v if v<c else v+(c-v)*R;o[i]=c
  g=np.minimum(g,np.interp(np.arange(len(g)),np.arange(m)*w+w/2,o));k=np.hanning(n+2)[1:-1];return x*fftconvolve(np.pad(g,n//2,'edge'),k/k.sum(),'valid')
def tails(x):
  """compression lifts the room between words; this lets it fall away again"""
  w=240;n=len(x)//w+1;e=db((np.pad(x,(0,n*w-len(x))).reshape(n,w)**2).mean(1));e=np.convolve(np.pad(e,1,'edge'),np.ones(3)/3,'valid');t=np.percentile(e,88)-19;r=np.clip((t-e)*.55,0,12);o=np.zeros(n);c=0;A=np.exp(-1/14);R=np.exp(-1/1.2)
  for i,q in enumerate(r):c=q+(c-q)*(A if q>c else R);o[i]=c
  o=np.minimum(o,np.r_[o[2:],o[-1:],o[-1:]]);return x*10**(-np.interp(np.arange(len(x)),np.arange(n)*w+w/2,o)/20)
def deess(x):
  g,_,Z=stft(x,SR,nperseg=1024,noverlap=768);P=np.abs(Z)**2;b=(g>=4800)&(g<=11000);S=db(P[b].sum(0));B=db(P[(g>300)&(g<4000)].sum(0));T=np.maximum(np.percentile(B,75)-7,B);G=10**(-np.clip((S-T)*.65,0,9)/20);G=np.minimum(G,np.r_[G[1:],1]);G=np.convolve(np.pad(G,1,'edge'),[.25,.5,.25],'valid')
  Z[b]*=G;return np.pad(istft(Z,SR,nperseg=1024,noverlap=768)[1],(0,1024))[:len(x)]
def comp(x,th,ratio,att,rel):
  """feed-forward compressor on a 1 ms envelope. A slower attack lets the start of each word through: that is the snap of a close mic"""
  w=48;n=len(x)//w+1;e=db((np.pad(x,(0,n*w-len(x))).reshape(n,w)**2).max(1));r=np.maximum(0,(e-th)*(1-1/ratio));o=np.zeros(n);c=0;A=np.exp(-1/att);R=np.exp(-1/rel)
  for i,q in enumerate(r):c=q+(c-q)*(A if q>c else R);o[i]=c
  return x*10**(-np.interp(np.arange(len(x)),np.arange(n)*w+w/2,o)/20)
def polish(v,mode='studio'):
  """evens out loud and soft sentences, shapes the tone, tames s sounds, compresses. Returns the voice at -16 LUFS"""
  if mode=='off':return level(v)
  on=np.abs(v)>1e-4;fr=frames(v,30);sp=np.percentile(fr,85) if len(fr) else -30
  act=(fr>sp-22).astype(float);k=np.hanning(67);lv=np.convolve(10**(fr/10)*act,k,'same')/np.maximum(np.convolve(act,k,'same'),.5);ok=np.convolve(act,k,'same')>1
  ref=np.median(db(lv[ok])) if ok.any() else -20;gd=np.where(ok,np.clip((ref-db(lv))*.8,-7,7),0.);v=v*10**(np.interp(np.arange(len(v)),np.arange(len(gd))*1440+720,np.convolve(np.pad(gd,8,'edge'),np.ones(17)/17,'valid'))/20)
  if mode=='studio':v=deess(calm(tone(v)))
  v=level(v,-18);th=db(np.percentile(v[np.abs(v)>.003]**2,90)) if (np.abs(v)>.003).any() else -12
  if mode=='studio':v=comp(v,th-7,3.2,14,110);v=comp(level(v,-17),th-1,4,3,50)
  else:v=comp(v,th-3,2,18,160)
  v=tails(v)
  for _ in range(2):v=limit(level(v),.62)  # room left for the final level, so the last limiter hardly works
  return v
def level(x,to=-16):
  import subprocess,tempfile
  with tempfile.TemporaryDirectory() as d:
    sf.write(d+'/x.wav',x,SR,subtype='FLOAT');r=subprocess.run(['ffmpeg','-hide_banner','-i',d+'/x.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
  I=float(r.rsplit('I:',1)[1].split()[0]);return x*10**((to-I)/20) if I>-69 else x
