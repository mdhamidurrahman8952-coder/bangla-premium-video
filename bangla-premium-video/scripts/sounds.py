"""Smart sound effects: what happens on screen decides the sound. Used by audio.py when "sfx_style" is smart.
All sounds are made in code in soundbank.py, there are no recordings. A user's own files in proj/sfx/ (wav, mp3, flac) with the same name replace them."""
import subprocess,numpy as np
from pathlib import Path
from scipy.signal import butter,sosfilt,fftconvolve
import soundbank
SR=48000;C={};OWN=[None];rng=np.random.default_rng(7)
t=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def load(n):
  if n not in C:
    own=[q for q in (OWN[0].glob(n+'.*') if OWN[0] and OWN[0].is_dir() else [])]
    if own:
      x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(own[0]),'-af','highpass=f=35,lowpass=f=12000','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f').astype(float);k=np.where(np.abs(x)>np.abs(x).max()*.03)[0];x=x[max(0,k[0]-100):k[-1]+200]
    else:x=soundbank.make(n)
    C[n]=x/np.abs(x).max()
  return C[n].copy()
def ends(x,a=.002,b=.03):n,m=int(a*SR),min(int(b*SR),len(x));x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m);return x
def pitch(x,k):n=int(len(x)/k);return np.interp(np.arange(n)*k,np.arange(len(x)),x)
def fit(n,d,xf=.03):   # make a running sound exactly as long as the movement on screen
  x=load(n);N=int(max(.12,d)*SR);o=x[:N].copy();c=int(xf*SR)
  while len(o)<N:y=x.copy();r=np.linspace(0,1,c);o[-c:]=o[-c:]*r[::-1]+y[:c]*r;o=np.r_[o,y[c:]]
  return ends(o[:N],.004,.1)
def mix(*z):
  o=np.zeros(max(int(d*SR)+len(y) for y,d,g in z))
  for y,d,g in z:i=int(d*SR);o[i:i+len(y)]+=y/np.abs(y).max()*g
  return o
def bell(fs,d,dec):x=t(d);return sum(np.sin(2*np.pi*f*x)*np.exp(-x*dec*(1+.5*i))/(i+1) for i,f in enumerate(fs))*np.minimum(1,x/.003)
def rattle(d,up):   # metal slats running over the guide, then the bar hits the floor
  z=[];n=int(d*30)
  for i in range(n):x=t(.05);y=bp(rng.standard_normal(len(x)),700,3800)*np.exp(-x*85)+.5*np.sin(2*np.pi*(310+rng.uniform(-40,40))*x)*np.exp(-x*70);z.append((y,d*(i/n)**(1.15 if up else .8),.4+.35*(i/n if not up else 1-i/n)))
  if not up:z.append((load('hit'),d*.78,1))
  return mix(*z)
def steps():return mix(*[(pitch(load('click_soft'),1+.12*(i%2)),i*.085,1-.11*i) for i in range(7)])
def creak(d=.5):x=t(d);f=150+70*x/d+12*np.sin(2*np.pi*7*x);y=np.sin(2*np.pi*np.cumsum(f)/SR);return bp(np.sign(y)*np.abs(y)**.3,250,2600)*np.sin(np.pi*x/d)
def boot():x=t(.075);f=240+810*np.exp(-x/.010);y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*52)*np.minimum(1,x/.0025)*np.minimum(1,(.075-x)/.012);return np.tanh(2.2*y)
def mouse():x=t(.03);y=lambda:bp(rng.standard_normal(len(x)),1500,6500)*np.exp(-x*230);return mix((y(),0,1),(y(),.085,.65))
def keys(d):return mix(*[(pitch(load('click_soft'),1.5+.25*rng.random()),i*.055,.6+.4*rng.random()) for i in range(max(3,int(d/.055)))])
def gears():return mix(*[(pitch(load('click_a'),1.35 if i%2 else 1.05),i*.22,1-.15*i) for i in range(4)])
def wrong():x=t(.13);y=lambda f:np.tanh(1.6*(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)))*np.minimum(1,x/.004)*np.minimum(1,(.13-x)/.03);return mix((y(196),0,1),(y(155),.15,1))
def engine():x=t(1.2);w=2*np.pi*(55*x+70*x*x*np.exp(-x*.9));return (np.tanh(2*np.sin(w))+.5*np.sin(2*w+.5))*np.minimum(1,x/.1)*np.minimum(1,(1.2-x)/.6)
L=load
# key: (class, trim dB, [choices]) ; each choice gets the length of the movement. big mid small set the priority and the base level
# pools: one of them is taken each time, the least used first
TEXT=['click_b','boot','wood_low','cork','key_thock','bubble_up','knock','snap','pop_b','plastic','tabla_na','switch','drop','wood_high','rubber','stone','key_two','bubble_down','tongue','knock_two','click_a','pen','tabla_ge','bubble_two']
CARD=['card_tap','pop_a','box_set','latch','deck','magnet','triple','book','marble','drawer','pop_multi','boot']
TINY=['bead','click_soft','nail','felt','watch'];DONE=['done','kalimba','wood_yes','marimba','glass_tap'];HEAVY=['hit','thump','slam_wood','drum']
P=lambda names:[(n,(lambda d,n=n:boot() if n=='boot' else L(n))) for n in names]
K=dict(
 word=('mid',0,P(TEXT)),word2=('small',2,P(TINY)),number=('small',2,P(TINY)),type=('mid',-3,[('keys',lambda d:keys(d or .3))]),
 slam=('big',1,P(HEAVY)),
 card=('mid',0,P(CARD)),group=('mid',0,[('pop many',lambda d:L('pop_multi'))]),
 roll=('mid',-1,[('reel',lambda d:mix(*[(pitch(L('click_soft'),1.25-.05*i),.045*i+.004*i*i,.55+.06*i) for i in range(6)],(L('pop_b'),.36,1)))]),
 tick=('small',4,P(TINY)),
 pencil=('mid',-2,[('pencil',lambda d:fit('writing',d or .5))]),strike=('mid',-1,[('pencil',lambda d:pitch(fit('writing',.36),1.12))]),climb=('mid',-3,[('pencil',lambda d:fit('writing',d or 1))]),
 count=('mid',-2,[('counting',lambda d:fit('count_long',d or 1))]),drain=('mid',-2,[('counting down',lambda d:pitch(fit('count_long',(d or 1)*.85),.85))]),reach=('mid',-3,P(DONE)),
 stamp=('big',2,[('stamp',lambda d:mix((L('hit'),0,1),(L('paper'),.01,.25)))]),paper=('mid',0,[('paper',lambda d:L('paper'))]),
 shutterdown=('big',0,[('shutter',lambda d:rattle(d or .6,0))]),shutterup=('big',-2,[('shutter',lambda d:rattle(d or .6,1))]),flipsign=('mid',-3,[('flip',lambda d:mix((L('click_a'),0,1),(L('click_soft'),.09,.8)))]),
 flag=('big',-1,[('flag',lambda d:mix((L('pop_a'),0,1),(L('done'),.06,.6)))]),leave=('mid',-3,[('footsteps',lambda d:steps())]),
 locked=('mid',0,[('lock',lambda d:mix((mouse(),0,1),(pitch(L('click_a'),.8),.02,.8),(mouse(),.36,.5)))]),unlock=('mid',1,[('unlock',lambda d:mix((mouse(),0,1),(L('click_b'),.05,.8),(L('done'),.12,.6)))]),
 tip=('mid',1,[('weight',lambda d:mix((pitch(L('hit'),.8),0,1),(creak(.4),.05,.18)))]),door=('mid',0,[('door',lambda d:mix((mouse(),0,.8),(creak(.6),.1,.45)))]),thunk=('mid',1,[('box',lambda d:pitch(L('hit'),1.2))]),dart=('mid',0,[('dart',lambda d:mix((L('click_soft'),.3,.3),(pitch(L('hit'),1.5),.35,1)))]),
 mouse=('mid',0,[('mouse click',lambda d:mouse())]),button=('mid',0,P(['magnet','bubble_two','switch','pop_a','latch','cork'])),
 camera=('mid',0,[('camera',lambda d:mix((mouse(),0,1),(mouse(),.12,.7)))]),clock=('mid',-3,[('clock',lambda d:gears())]),
 coin=('mid',-3,[('coin',lambda d:mix((bell([1980,3960],.12,24),0,.8),(bell([2640,5280],.4,11),.05,1)))]),bell=('mid',-4,[('bell',lambda d:bell([1320,2640,3970],.8,6))]),
 ding=('mid',-3,P(DONE)),win=('mid',-2,[('win',lambda d:mix((L('done'),0,1),(pitch(L('done'),1.26),.12,.9)))]),buzz=('mid',-2,[('wrong',lambda d:wrong())]),
 msg=('mid',-3,[('message',lambda d:mix((L('pop_a'),0,1),(bell([880,1760],.3,14),.05,.4)))]),sparkle=('mid',-6,[('sparkle',lambda d:mix(*[(bell([f],.4,9),i*.06,1) for i,f in enumerate((1568,2093,2637,3136))]))]),engine=('mid',0,[('engine',lambda d:engine())]))
# keys written by the engine -> the sound that belongs to them
MAP=dict(pop='card',pop3='card',swish='card',whoosh2='card',draw='pencil',click='mouse',shutter='camera',pin='button',countup='count',news='paper')
W=['whoosh_swoosh2','whoosh_b','whoosh_a','whoosh_c','whoosh_wind','whoosh_d','whoosh_e','swoosh_soft','swoosh_low','swoosh_down','swoosh_quick','page','swoosh_two']
FIT=dict(whip=[1,10,0],sweep=[2,7,4],leak=[4,8,6],flash=[0,12],diagonal=[5,3,12],ring=[6,4,8],blurzoom=[0,2,7],burn=[4,6,8],ripple=[6,4,7],circle=[5,2,9],left=[3,1,11],up=[2,3,10],**{'up-out':[9,11,5]})
db=lambda x:10*np.log10(fftconvolve(x**2,np.ones(2400)/2400,'full').clip(1e-12).max())
def place(M,cfg,S,duck,ve,vl,LV,rn,style):
  from common import Project;import sys;OWN[0]=Project(sys.argv[1]).dir/'sfx'
  E=[];sc=M['scenes'];rank={'big':0,'mid':1,'small':2};bad=set()
  for e in M['sf']:
    o=e[2] if len(e)>2 and e[2] else {};k=o.get('r') or e[1]
    if e[1] in FIT:continue
    k=MAP.get(k,k)
    if k not in K:bad.add(k);continue
    E.append((e[0],k,K[k][0],o.get('d')))
  if bad:print('note: no sound called',', '.join(sorted(bad)))
  # every video gets its own order of sounds, and no sound may come back too often: 3 times in the first minute, one more per half minute
  dur=sc[-1]['b'];cap=max(2,3+int((dur-60)//30)) if dur>25 else 2;sh=np.random.default_rng(int(sum(x['a'] for x in sc)*1000)%2**31);PL={k:[v[2][i] for i in sh.permutation(len(v[2]))] for k,v in K.items()}
  # scene changes: a whoosh whose loudest point sits on the cut, never the same one twice running
  last=None;uw={};tr=[];hv=list(sh.permutation(HEAVY));hi=0
  for x in sc[1:]:
    c=[W[i] for i in FIT.get(x['tr'],[])]
    if c:
      n=min((q for q in c+W if q!=last),key=lambda q:(uw.get(q,0)-(.5 if q in c else 0),c.index(q) if q in c else 9));uw[n]=uw.get(n,0)+1;last=n;tr.append((x['a'],n,x['tr']=='flash' or x['type']=='hero'))
    elif x['type']=='hero':tr.append((x['a'],None,True))
  n=len(S);log={};N0=len(E)+len(tr)
  def put(x,at,lv,p,cap=1.,lead=0):
    x=x*10**((vl+lv+cfg.get('sfx_db',0)-db(x))/20);m=10**((vl+13)/20)*cap;a=np.abs(x).max();x=x*min(1,m/a) if a>m else x
    i=int(max(0,at-lead)*SR);x=x[:max(0,n-i)]
    if len(x):S[i:i+len(x),0]+=x*np.sqrt((1-p)/2)*1.414;S[i:i+len(x),1]+=x*np.sqrt((1+p)/2)*1.414
  def dk(at,g,d=.45):j=max(0,int(at*SR)-2000);duck[j:j+int(d*SR)]=np.minimum(duck[j:j+int(d*SR)],g)
  kept=[]
  for a,w,h in tr:
    if w:
      x=load(w);e=np.convolve(np.abs(x),np.ones(480)/480,'same');put(x,a,LV[0]-3,0,lead=np.argmax(e)/SR);log[w]=log.get(w,0)+1
    if h:
      hn=str(hv[hi%len(hv)]);hi+=1;put(L(hn),a+.02,LV[0]-1.5,0);log[hn]=log.get(hn,0)+1
      if log.get('boom',0)<cap-1:b=ends(L('boom_soft')[:int(1.6*SR)],.002,.9);put(b,a,LV[0]-3,0,lead=.1);log['boom']=log.get('boom',0)+1;
      kept.append((a,'boom','big'))
    dk(a,.5);kept.append((a,'tr','tr'))
  gap={('big','big'):.35,('big','mid'):.14,('big','small'):.2,('mid','mid'):.17,('mid','small'):.14,('small','small'):.12,('tr','big'):0,('tr','mid'):.12,('tr','small'):.15}
  G=lambda a,b:gap.get((a,b),gap.get((b,a),.1));long={'pencil','climb','count','drain','keys'};ok=[]
  for e in sorted(E,key=lambda e:(rank[e[2]],e[0])):
    # silence is part of the rhythm: a word sounds only when nothing else has just sounded, and small taps stay rare
    if e[1]=='word' and any(abs(e[0]-q[0])<(1.5 if q[1]=='word' else .45) for q in ok):continue
    if e[1] in('word2','number') and any(abs(e[0]-q[0])<(4 if q[1] in('word2','number') else .5) for q in ok):continue
    if all(abs(e[0]-q[0])>=G(q[2],e[2]) for q in kept+ok) and not(e[2]=='small' and any(q[1] in long and q[0]<=e[0]<=q[0]+(q[3] or .4) for q in ok)):ok.append(e)
  # choose: rotate through the choices, never the sound that was just heard; a quick row of the same event climbs in pitch
  ok.sort();prev=[];pk=None;pt=-9;run=0;cnt={};done=[]
  for a,k,c,d in ok:
    if k=='type' and log.get('keys',0)>=2:k='word'     # typing twice is enough
    ch=PL[k];row=k==pk and a-pt<.75 and k in('card','tick','group')
    if row:run+=1;nm,f=prev_c
    else:
      run=0;fresh=[q for q in ch if q[0] not in prev] or ch;nm,f=min(fresh,key=lambda q:cnt.get(q[0],0))
      if cnt.get(nm,0)>=cap and k in('word','word2','number'):continue
      cnt[nm]=cnt.get(nm,0)+1;prev_c=(nm,f)
    x=f(d)
    if row:x=pitch(x,1.06**min(run,7))
    lv=LV[rank[c]]+K[k][1]-(2 if c=='big' else 0);i=min(len(ve)-1,int(a*SR))
    if c=='mid' and ve[i]>10**((vl-6)/10):lv-=1.5     # it lands on a spoken syllable
    put(x,a,lv,0 if c=='big' else float(rn.uniform(-.3,.3)))
    if c=='big':dk(a,.55)
    prev=(prev+[nm])[-4:];pk=k;pt=a;done.append((a,k,c,d));log[nm]=log.get(nm,0)+(0 if row else 1)
  print(len(log),'different sounds:',', '.join(f'{k} {v}' for k,v in sorted(log.items(),key=lambda q:-q[1])));return kept+done,N0
