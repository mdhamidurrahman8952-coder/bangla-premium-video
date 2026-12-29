"""python3 audio.py PROJECT   voice clean-up, original music that follows the story, sound effects -> build/mix.m4a
project.json: "music": [[source_seconds,"mood"],...]  moods: tension problem calm warm lift groove climax ; "music_db" (default -33.6 against the voice: quiet on purpose, raise only when asked), "bpm", "music":"off"
"voice": studio (default) | natural | off, see voice.py
"sfx_style": smart (default: every event gets the sound that fits it: pencil, counting, stamp, paper, shutter, coin, click, and the same sound never twice in a row) | boot (one bubble pop on words and cards, whoosh and thud on scene changes) | boot-only | classic (whooshes on words too)
"sfx": light | medium (default) | strong | off ; "sfx_db" shifts the chosen level
"""
import json,sys,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
from common import *
p=Project(sys.argv[1]);cfg=p.cfg;D=p.data();M=json.loads((p.build/'meta.json').read_text());F=D['fps'];SR=48000;N=D['total']*SR//F;rng=np.random.default_rng(3);W=p.build
T=lambda s:tmap(D,s)
import voice;vm=cfg.get('voice','studio')
if vm not in('studio','natural','off'):sys.exit('voice must be studio, natural or off')
a=voice.clean(p);v=np.zeros(N);fd=int(.012*SR)
for c in ([D['hook']] if D.get('hook') else [])+D['cuts']:
  i,j,o=[int(c[k]*SR/F) for k in 'ijo'];s=a[i:j].copy()[:max(0,N-o)]
  if len(s)<2*fd:continue
  r=np.linspace(0,1,fd);s[:fd]*=r;s[-fd:]*=r[::-1];v[o:o+len(s)]+=s
v=voice.polish(v,vm);sf.write(W/'v3.wav',v,SR,subtype='FLOAT');v=np.pad(v,(0,max(0,N-len(v))))[:N]
t=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def put(L,x,at,g,p=0):
  i=int(max(0,at)*SR)
  if i>=len(L):return
  x=x[:len(L)-i];L[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.414;L[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.414
BPM=cfg.get('bpm',104);b=60/BPM;f=lambda m:440*2**((m-69)/12)
def pad(ms,d,br=5):
  x=t(d+.8);y=np.zeros((len(x),2))
  for m in ms:
    for ch,dt in((0,-.07),(1,.07),(0,.03),(1,-.03)):
      ph=2*np.pi*f(m+dt)*x+rng.uniform(0,6);y[:,ch]+=sum(np.sin(k*ph)/k**1.5 for k in range(1,br))
  en=np.minimum(1,x/.5)*np.minimum(1,(d+.8-x)/.8);return y*en[:,None]/len(ms)
def pluck(m,br=1.):x=t(.7);w=2*np.pi*f(m)*x;return np.sin(w+br*2.2*np.exp(-x*14)*np.sin(2*w))*np.exp(-x*6.5)*np.minimum(1,x/.004)
def bass(m,d):x=t(d);w=2*np.pi*f(m)*x;return (np.sin(w)+.45*np.sin(2*w)+.18*np.sin(3*w))*np.minimum(1,x/.006)*np.exp(-x*3.2)*np.minimum(1,(d-x)/.02)
def kick():x=t(.36);return np.sin(2*np.pi*(46*x+(118/34)*(1-np.exp(-34*x))))*np.exp(-x*8.5)
def clap():x=t(.22);n=bp(rng.standard_normal(len(x)),900,5200);return n*(np.exp(-x*24)+.6*np.exp(-np.abs(x-.012)*220))
def hat(o=0):x=t(.16 if o else .05);return bp(rng.standard_normal(len(x)),7000,15000)*np.exp(-x*(22 if o else 75))
def tick():x=t(.04);return np.sin(2*np.pi*2300*x)*np.exp(-x*190)+.5*bp(rng.standard_normal(len(x)),3000,8000)*np.exp(-x*260)
def heart():x=t(.3);return np.sin(2*np.pi*(44*x+.9*(1-np.exp(-30*x))))*np.exp(-x*13)
def riser(d):x=t(d);k=x/d;return .3*np.sin(2*np.pi*(180*x+260*x*x/d))*k**3
def impact():x=t(1.8);return np.sin(2*np.pi*(36*x+2.6*(1-np.exp(-16*x))))*np.exp(-x*2.8)
A,Fm,C_,G,Em,Dm=[57,60,64],[53,57,60],[55,60,64],[55,59,62],[52,56,59],[50,53,57]
R={id(A):33,id(Fm):29,id(C_):36,id(G):31,id(Em):28,id(Dm):26}
ten=[A,A,Fm,Em];prob=[A,Fm,Dm,Em];lift=[Fm,G,A,C_];clim=[Fm,C_,G,A];soft=[C_,G,A,Fm]
end=N/SR
MOOD=dict(tension=(ten,1),problem=(prob,2),calm=([A,Fm],0),lift=(lift,3),groove=(clim,4),climax=(clim,5),warm=(soft,2.5))
heroes=[x['a'] for x in M['scenes'] if x['type']=='hero']
ms=cfg.get('music')
if ms=='off':sec=[(0,[A],-2)]
elif ms:sec=[(T(x),)+MOOD[m] for x,m in ms]
else:  # default arc: problem, thinking pause, solution, big finish
  sec=[(0,)+MOOD['tension'],(end*.16,)+MOOD['problem'],(end*.4,)+MOOD['calm'],(end*.52,)+MOOD['lift'],(end*.68,)+MOOD['groove'],(end*.86,)+MOOD['climax']]
sec[0]=(0,)+tuple(sec[0][1:]);off=ms=='off';lifts=[s0 for (s0,_,l),(_,_,q) in zip(sec[1:],sec) if l>=3>q]
if not off:sec.append((end-1.5,[C_],-1))
bar=4*b;qs=[(round(s0/b)*b,c,l) for s0,c,l in sec];P=np.zeros((N,2));PL=np.zeros((N,2));DR=np.zeros((N,2));BS=np.zeros((N,2));K=[]
KK,CC,HH,HO,TK,HB=kick(),clap(),hat(),hat(1),tick(),heart()
for n,(s0,ch,lv) in enumerate(qs):
  e0=qs[n+1][0] if n+1<len(qs) else end;tt=s0;k=0
  if lv<0:break
  while tt<e0-.01:
    c=ch[k%len(ch)];d=min(bar,e0-tt);y=pad([m for m in c]+([c[0]+12] if lv>=3 else []),d,9 if lv>=3 else 5);i=int(tt*SR);y=y[:N-i];P[i:i+len(y)]+=y*(.5 if lv else .75)
    ro=R[id(c)]
    for q in range(16):
      at=tt+q*b/4
      if at>=e0-.01:break
      if lv in(1,2):
        if q%2==0:put(BS,bass(ro,.26),at,.75 if q%4 else .95)
        if lv==1 and q%4==0:put(DR,TK,at,.16,.3*(-1)**(q//4))
        if q%8==0:put(DR,KK,at,.7);K.append(at)
      if lv==2:
        pass
        pass
      if lv in(1,2,2.5):
        if q%4 in(0,3) or q%8==6:put(PL,pluck(c[[0,2,1,2,0,1,2,1][q//2]]+12,.7),at,.2,.5*(-1)**q)
      if lv==0:
        if q%8 in(0,2):put(DR,HB,at,.8 if q%8==0 else .5)
        if q%4==0:put(DR,TK,at,.2,.4*(-1)**(q//4))
        if q in(0,6,12):put(PL,pluck(c[(q//6)%3]+12,.4),at,.22)
      if lv==2.5:
        if q%8==0:put(BS,bass(ro+12,.9),at,.6)
        pass
        if q%8==0:put(DR,KK,at,.45);K.append(at)
      if lv>=3:
        if q%4==0:put(DR,KK,at,.95);K.append(at)
        pass
        if 0:pass
        elif 0:pass
        if q%2==0 or q%4==3:put(BS,bass(ro+(12 if q%8==6 else 0),.2),at,.85)
        ar=[c[0],c[1],c[2],c[0]+12,c[2],c[1],c[2],c[0]+12];put(PL,pluck(ar[q%8]+12,1),at,.19,.6*np.sin(q))
        if lv==5 and q in(0,3,6,10,12):put(PL,pluck([c[2],c[0]+12,c[1]+12,c[2],c[0]+12][[0,3,6,10,12].index(q)]+12,1.4),at,.3)
    tt+=bar;k+=1
if not off:y=pad([48,55,60,64,67],1.9,8);i=int(qs[-1][0]*SR);y=y[:N-i];P[i:i+len(y)]+=y
sc=np.ones(N);kx=t(.3);kd=1-.25*np.exp(-kx*11)
for at in K:
  i=int(at*SR);m=min(len(kd),N-i);sc[i:i+m]=np.minimum(sc[i:i+m],kd[:m])
dl=int(.75*b*SR);PD=PL.copy();PD[dl:]+=.38*PL[:-dl][:,::-1];PD[2*dl:]+=.16*PL[:-2*dl]
ir=rng.standard_normal((int(1.8*SR),2))*np.exp(-np.arange(int(1.8*SR))/SR*3.6)[:,None];ir=sosfilt(butter(2,[250,6000],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(.35*P[:,c]+PD[:,c],ir[:,c])[:N] for c in(0,1)],1)
P=sosfilt(butter(2,[110,3800],'band',fs=SR,output='sos'),P,axis=0)
mu=(P*1.05+PD*2.1)*sc[:,None]+wet*.8+BS*.34*sc[:,None]+DR*.6
for at in sorted(set(lifts+heroes)):d=min(2.4,max(.8,at));put(mu,riser(d),at-d,.22);put(mu,impact(),at,.5)
if not off:put(mu,impact(),qs[-1][0],.5)
# keep mids clear for the voice
mu-=.35*sosfilt(butter(1,[900,3200],'band',fs=SR,output='sos'),mu,axis=0)
mu=sosfilt(butter(4,[45,4200],'band',fs=SR,output='sos'),mu,axis=0)
fade=np.minimum(1,(end-np.arange(N)/SR)/1.2);mu*=fade[:,None]
env=np.sqrt(fftconvolve(v**2,np.ones(int(.12*SR))/int(.12*SR),'same').clip(0));at=np.clip(env/.05,0,1);at=fftconvolve(at,np.hanning(int(.3*SR))/np.hanning(int(.3*SR)).sum(),'same');mu*=(1-.25*at)[:,None]
S=np.zeros((N,2))
def whoosh(d=.45):x=t(d);n=rng.standard_normal(len(x));k=x/d;return (bp(n,250,900)*(1-k)+bp(n,1500,6000)*k)*np.sin(np.pi*k)**2
def popx():x=t(.12);return np.sin(2*np.pi*(360*x+900*x*x))*np.exp(-x*38)
def click():x=t(.05);return bp(rng.standard_normal(len(x)),1800,7000)*np.exp(-x*160)*1.6+np.sin(2*np.pi*1900*x)*np.exp(-x*120)*.4
def ding(q=1320):x=t(.9);return sum(np.sin(2*np.pi*q*m*x)*np.exp(-x*(5+3*m))/m for m in(1,2,3.01))*.5
def buzz():x=t(.26);return np.tanh(3*np.sin(2*np.pi*150*x))*np.exp(-x*10)
def eng():x=t(1.3);w=2*np.pi*(55*x+70*x*x*np.exp(-x*.9));return (np.tanh(2*np.sin(w))+.6*np.sin(2*w+.5))*np.minimum(1,x/.1)*np.minimum(1,(1.3-x)/.6)
def sweepn(d,f0,f1,q=.35):  # noise whose pitch travels: the base of every movement sound
  x=t(d);n=rng.standard_normal(len(x));k=x/d;o=np.zeros(len(x))
  for i in range(6):c=f0*(f1/f0)**(i/5);o+=bp(n,c*.8,min(c*1.3,20000))*np.exp(-((k-i/5)/q)**2*4)
  return o/np.abs(o).max()*np.sin(np.pi*k)**1.3
def bell(fs,d=.9,dec=6):x=t(d);return sum(np.sin(2*np.pi*f*x)*np.exp(-x*dec*(1+.5*i))/(i+1) for i,f in enumerate(fs))*.5*np.minimum(1,x/.003)
def seqs(z,gap):o=np.zeros(int((len(z)-1)*gap*SR)+max(map(len,z)));[o.__iadd__(np.pad(y,(int(i*gap*SR),len(o)-int(i*gap*SR)-len(y)))) for i,y in enumerate(z)];return o
draw=lambda:bp(rng.standard_normal(int(.36*SR)),1800,6500)*(.55+.45*np.sin(2*np.pi*23*t(.36)))*np.sin(np.pi*t(.36)/.36)*.7
FX=dict(pop=(popx,.1),type=(lambda:seqs([popx()*g for g in(.7,.8,.9,1)],.05),.05),swish=(lambda:sweepn(.26,900,5200),.08),whoosh2=(lambda:sweepn(.32,300,2600),.1),tick=(lambda:TK,.12),click=(click,.3),buzz=(buzz,.07),
 ding=(lambda:bell([1320,2640,3970]),.12),msg=(lambda:seqs([bell([880,1760],.3,14),bell([1320,2640],.5,9)],.08),.11),engine=(eng,.12),coin=(lambda:seqs([bell([1980,3960],.12,24),bell([2640,5280],.4,11)],.05),.05),pin=(lambda:np.pad(popx(),(0,9000))*1.1+np.pad(bell([660,1320],.3,16),(0,max(0,len(popx())+9000-int(.3*SR))))[:len(popx())+9000],.12),
 shutter=(lambda:seqs([click(),click()*.7],.07),.24),draw=(draw,.09),sparkle=(lambda:seqs([bell([f],.45,9) for f in(2093,2637,3136,3951,4186)],.06),.07),count=(lambda:seqs([TK*g for g in np.linspace(.4,1,16)],.05),.1),pop3=(lambda:np.pad(popx(),(0,4000))+np.pad(sweepn(.18,300,1400)*.6,(0,max(0,len(popx())+4000-int(.18*SR))))[:len(popx())+4000],.13),
 burn=(lambda:sweepn(.8,160,1500)*1.1+.3*bell([196,294],.8,3),.16),whip=(lambda:sweepn(.34,500,3600),.17),sweep=(lambda:sweepn(.45,350,5200),.15),leak=(lambda:sweepn(.6,250,7500)+.25*bell([523,784,1046],.6,4)[:int(.6*SR)],.13),flash=(lambda:np.r_[sweepn(.3,400,9000),impact()[:int(.8*SR)]*.8],.17),diagonal=(lambda:seqs([sweepn(.3,250,2200),sweepn(.34,500,4200)],.24),.16),ring=(lambda:sweepn(.6,600,3400)*(.7+.3*np.sin(2*np.pi*9*t(.6))),.14),blurzoom=(lambda:sweepn(.36,180,1500),.17),ripple=(lambda:sweepn(.55,5000,250),.16))
# ---- how loud, how many, and where. Levels are dB against the voice, so they hold for any recording
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);sp=v[np.abs(v)>.01]
if not len(sp):sys.exit('no speech found in the kept parts')
vr=rms(sp)
if off:mu*=0
else:mu*=10**((vr+cfg.get('music_db',-33.6)-rms(mu))/20)
LV=dict(light=(-9,-11.5,-19),medium=(-5,-8,-16.5),strong=(-1.5,-4.5,-14));lvl=cfg.get('sfx','medium')
if lvl!='off' and lvl not in LV:sys.exit('sfx must be light, medium, strong or off')
w50=int(.05*SR);win=lambda x,n,m='same':fftconvolve(x**2,np.ones(n)/n,m).clip(1e-12)
loud=lambda x:10*np.log10(win(x,w50,'full').max());vl=10*np.log10(np.median(win(v,w50)[np.abs(v)>.01]))
def layers(*z):  # layers: (sound, delay s, gain)
  n=max(int(d*SR)+len(y) for y,d,g in z);o=np.zeros(n)
  for y,d,g in z:i=int(d*SR);o[i:i+len(y)]+=y/np.abs(y).max()*g
  return o
def thud(f0=52,dec=7):  # body with harmonics so small phone speakers carry it too
  x=t(.7);y=np.sin(2*np.pi*(f0*x+3.2*(1-np.exp(-28*x))));return np.tanh(2.6*y*np.exp(-x*dec))*np.minimum(1,x/.002)
def snap():x=t(.06);return bp(rng.standard_normal(len(x)),900,5000)*np.exp(-x*90)
def tail(y,d=.9,g=.22):
  x=t(d);r=bp(rng.standard_normal(len(x)),300,4500)*np.exp(-x*6);q=fftconvolve(y,r);q=q/np.abs(q).max()*np.abs(y).max()*g;q[:len(y)]+=y;return q
def air(d,a,b):return sweepn(d,a,b)
def rpop():x=t(.16);return np.sin(2*np.pi*(240*x+1500*x*x))*np.exp(-x*26)*np.minimum(1,x/.003)
# name: (class, sound, seconds before the visual hit)
big,mid,small='big','mid','small'
def hit():return tail(layers((air(.42,280,4200),0,.8),(thud(),.36,1),(snap(),.36,.45)))
def soft():return tail(layers((air(.42,260,3600),0,1),(thud(70,12),.32,.45)),.6,.15)
X=dict(pop=(mid,lambda:layers((rpop(),0,1),(snap(),0,.25)),.0),pop3=(mid,lambda:tail(layers((air(.2,300,2400),0,.5),(rpop(),.12,1)),.5,.15),.12),
 whoosh2=(mid,lambda:air(.36,260,3400),.1),swish=(mid,lambda:air(.28,700,5200),.08),draw=(mid,FX['draw'][0],0),click=(mid,lambda:layers((click(),0,1),(click(),.09,.6)),0),shutter=(mid,FX['shutter'][0],0),msg=(mid,FX['msg'][0],0),coin=(mid,FX['coin'][0],0),pin=(mid,FX['pin'][0],0),
 ding=(mid,lambda:tail(FX['ding'][0](),.8,.2),0),sparkle=(mid,lambda:tail(FX['sparkle'][0](),.8,.2),0),buzz=(big,lambda:tail(layers((buzz(),0,1),(thud(48,8),0,.8)),.6,.15),0),engine=(mid,eng,0),
 tick=(small,FX['tick'][0],0),type=(small,FX['type'][0],0),count=(small,FX['count'][0],0),
 slam=(big,hit,.38),flash=(big,hit,.38),burn=(big,lambda:tail(FX['burn'][0]()),.36),leak=(big,lambda:tail(FX['leak'][0]()),.3),diagonal=(big,lambda:tail(FX['diagonal'][0](),.6,.15),.4),ring=(big,lambda:tail(FX['ring'][0](),.6,.15),.3),
 blurzoom=(big,soft,.3),whip=(big,lambda:tail(layers((air(.34,500,4200),0,1),(snap(),.24,.35)),.5,.12),.2),sweep=(big,soft,.3),ripple=(big,lambda:tail(air(.55,5000,250),.7,.2),.16))
# "boot" (default): words, cards and pop-ups get one short round bubble pop, a gliding tone with no noise in it; whoosh and thud belong to scene changes only.
# "boot-only": pops, scene changes too. "classic": whooshes and dings on words and cards as well
style=cfg.get('sfx_style','smart')
if style not in('smart','boot','boot-only','classic'):sys.exit('sfx_style must be smart, boot, boot-only or classic')
CNT=[0]
def boot(low=1.):
  CNT[0]+=1;x=t(.075);f=(240+810*np.exp(-x/.010))*[1,1.06,.95,1.03][CNT[0]%4]*low;y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*52)*np.minimum(1,x/.0025)*np.minimum(1,(.075-x)/.012);return np.tanh(2.2*y)/np.tanh(2.2)
OLD=dict(shutterdown='pop3',shutterup='pop3',stamp='pop3',flag='pop',paper='pop',news='pop',card='pop',locked='pop',unlock='ding',tip='pop3',door='pop',climb='draw',countup='count',roll='pop3')   # story objects in the older styles
if style!='smart':X.update({k:X[v] for k,v in OLD.items()})
if style in('boot','boot-only'):
  CH={k:X[k] for k in('flash','burn','leak','diagonal','ring','blurzoom','whip','sweep','ripple')} if style=='boot' else {}
  X={k:(mid,(lambda:boot(.82)) if k in('whoosh2','buzz','engine') else boot,0) for k in('pop','pop3','slam','swish','type','whoosh2','click','msg','pin','coin','shutter','buzz','ding',*(k for k,v in OLD.items() if v in('pop','pop3','ding')))};X.update(CH)
ev=[] if style=='smart' else [(e[0],e[1])+X[e[1]] for e in M['sf'] if e[1] in X]
if style=='boot-only':  # a scene change without words of its own gets one lower pop, never a whoosh
  ev+=[(x['a'],'move',mid,lambda:boot(.72),0) for x in M['scenes'][1:] if x['tr']!='cut' and all(abs(x['a']-e[0])>.4 for e in ev)]
for x in M['scenes'][1:] if style in('boot','classic') else []:
  if x['tr'] in('circle','left','up','up-out'):ev.append((x['a'],'move',big if x['type']=='hero' else mid,soft,.3))
  if x['type']=='hero' and x['tr']!='flash':ev.append((x['a']+.02,'hero',big,hit,.38))
# strongest first: a weaker sound too close to a stronger one is dropped, so the big moments stand out
rank={big:0,mid:1,small:2};gap={(big,big):.7,(big,mid):.22,(big,small):.4,(mid,mid):.26,(mid,small):.3,(small,small):.45};gap[(big,mid)]=.22 if style=='classic' else .1;keep=[]
for e in sorted(ev,key=lambda e:(rank[e[2]],e[0])):
  if lvl!='off' and all(abs(e[0]-q[0])>=gap[(q[2],e[2])] for q in keep):keep.append(e)
ve=win(v,int(.2*SR));duck=np.ones(N)
for at,k,c,fn,ld in sorted(keep,key=lambda e:e[0]):
  y=fn();y=y*10**((vl+LV[lvl][rank[c]]+cfg.get('sfx_db',0)-(2.5 if style=='boot' and (c==big or k=='move') else 0)-loud(y))/20);i=min(N-1,int(at*SR))
  if c!=small and ve[i]>10**((vl-6)/10):y=y*.85   # it lands on a spoken syllable
  put(S,y,at-ld,1,0 if c==big else rng.uniform(-.3,.3))
  if c==big:j=max(0,i-2000);duck[j:j+int(.5*SR)]=.5
if style=='smart' and lvl!='off':
  import sounds;kept,nev=sounds.place(M,cfg,S,duck,ve,vl,LV[lvl],rng,style);keep,ev=kept,range(nev)
duck=fftconvolve(duck,np.hanning(4800)/np.hanning(4800).sum(),'same')
sf.write(W/'mix.wav',(v[:,None]+np.tanh(mu*1.2)/1.2*duck[:,None]+S)*.5,SR,subtype='FLOAT')
r=subprocess.run(['ffmpeg','-hide_banner','-i',str(W/'mix.wav'),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(r.rsplit('I:',1)[1].split()[0])
# one fixed gain to -14 LUFS and a limiter: automatic levelling would pull the effects and the voice around
sh(['ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af',f'volume={-14-I}dB,alimiter=limit=0.82:attack=3:release=60:level=0,aresample=48000','-c:a','aac','-b:a','256k',str(W/'mix.m4a')])
print(f'effects: {len(keep)} of {len(ev)} kept, level {lvl}');print('AUDIO DONE',p.build/'mix.m4a')
