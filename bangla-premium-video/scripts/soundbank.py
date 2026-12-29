"""Short sounds made in code (own work, free to use and to sell). Every name is one function without input. sounds.py picks from them.
python3 soundbank.py OUT_DIR writes all of them as wav files to listen to."""
import numpy as np
from scipy.signal import butter,sosfilt
SR=48000
t=lambda d:np.arange(int(d*SR))/SR
def flt(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def noise(d,a,b,dec,seed=1,att=.0006):x=t(d);return flt(np.random.default_rng(seed).standard_normal(len(x)),a,b)*np.exp(-x*dec)*np.minimum(1,x/att)
def modes(d,M,att=.0008):x=t(d);return sum(g*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,k,g in M)*np.minimum(1,x/att)   # a struck body: frequency, damping, level
def glide(d,f0,f1,tau,dec,att=.002):x=t(d);f=f1+(f0-f1)*np.exp(-x/tau);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*dec)*np.minimum(1,x/att)
def mix(*z):
  o=np.zeros(max(int(d*SR)+len(y) for y,d,g in z))
  for y,d,g in z:i=int(d*SR);o[i:i+len(y)]+=y/np.abs(y).max()*g
  return o
def body(x,c=1.5):return np.tanh(c*x/np.abs(x).max())
def swoosh(d,pk,lo,hi,seed,down=False,w=1.6):   # moving band of air for scene changes, loudest at pk (0..1)
  x=t(d);u=x/d;r=np.random.default_rng(seed).standard_normal(len(x));bands=np.geomspace(lo,hi,9);o=0;c=(1-u if down else u)*8
  for i,f in enumerate(bands):o=o+flt(r,f*.75,f*1.33)*np.exp(-((c-i)/w)**2)
  e=np.where(u<pk,(u/pk)**2.2,np.maximum(0,(1-u)/(1-pk))**1.7);return o*e
S={
 # ---- text: dry and short, no hiss
 'bubble_up':lambda:body(glide(.09,330,820,.022,42)),'bubble_down':lambda:body(glide(.1,760,250,.02,38)),
 'bubble_two':lambda:mix((glide(.07,320,700,.018,48),0,.8),(glide(.08,430,980,.018,44),.075,1)),
 'wood_high':lambda:mix((modes(.12,[(1120,60,1),(2870,95,.35),(4900,140,.12)]),0,1),(noise(.01,1500,6000,500,2),0,.25)),
 'wood_low':lambda:mix((modes(.16,[(520,42,1),(1390,70,.4),(2500,110,.15)]),0,1),(noise(.01,900,4000,450,3),0,.25)),
 'knock':lambda:mix((modes(.16,[(190,34,1),(410,48,.6),(890,80,.25)]),0,1),(noise(.012,500,2600,380,4),0,.4)),
 'knock_two':lambda:mix((modes(.13,[(240,40,1),(520,60,.5)]),0,.75),(modes(.15,[(205,36,1),(460,55,.5)]),.105,1),(noise(.01,500,2600,400,5),.105,.3)),
 'snap':lambda:mix((noise(.05,1300,4200,110,6),0,1),(modes(.05,[(1750,95,1),(2600,130,.5)]),.001,.8)),
 'tongue':lambda:mix((glide(.05,1500,900,.008,85,.0008),0,1),(modes(.04,[(2300,150,1)]),0,.25)),
 'cork':lambda:mix((glide(.09,260,620,.012,50),.004,1),(noise(.02,700,3200,260,7),0,.4)),
 'drop':lambda:body(glide(.13,1250,560,.012,26)*.5+glide(.13,540,1240,.035,34),1.1),
 'key_thock':lambda:mix((modes(.09,[(300,60,1),(780,85,.5),(1650,140,.2)]),0,1),(noise(.014,1800,6500,330,8),0,.45),(noise(.01,1500,5000,420,9),.052,.2)),
 'key_two':lambda:mix((modes(.07,[(340,70,1),(900,100,.5)]),0,.8),(noise(.012,1800,6500,360,10),0,.4),(modes(.08,[(290,62,1),(760,90,.5)]),.092,1),(noise(.012,1800,6500,360,11),.092,.4)),
 'pen':lambda:mix((modes(.03,[(2900,190,1),(4700,260,.5)]),0,.8),(modes(.035,[(2250,170,1),(3900,240,.5)]),.07,1)),
 'switch':lambda:mix((modes(.05,[(980,110,1),(2100,150,.6)]),0,1),(noise(.008,1500,7000,600,12),0,.5),(modes(.04,[(620,120,1)]),.018,.5)),
 'rubber':lambda:body(glide(.13,150,330,.03,26)+.3*glide(.13,300,660,.03,34),1.3),
 'plastic':lambda:mix((modes(.08,[(690,75,1),(1540,90,.7),(2730,130,.35)]),0,1),(noise(.008,1200,5000,500,13),0,.3)),
 'stone':lambda:mix((modes(.07,[(1480,90,1),(2210,110,.7),(3620,150,.4)]),0,1),(modes(.09,[(310,60,1)]),0,.45)),
 'tabla_na':lambda:mix((modes(.24,[(392,17,1),(784,24,.55),(1176,34,.3),(1568,48,.12)]),0,1),(noise(.012,1200,5200,380,14),0,.3)),
 'tabla_ge':lambda:body(glide(.26,150,92,.05,13)+.25*modes(.26,[(210,28,1)]),1.4),
 # ---- cards and objects that arrive
 'card_tap':lambda:mix((noise(.03,700,3800,150,15),0,.7),(modes(.08,[(260,55,1),(610,80,.4)]),.002,1)),
 'deck':lambda:mix(*[(noise(.02,900,4200,230,20+i),i*.032,.45+.13*i) for i in range(4)],(modes(.08,[(230,50,1)]),.13,1)),
 'box_set':lambda:mix((modes(.17,[(120,28,1),(260,40,.6),(570,70,.25)]),0,1),(noise(.02,300,1800,210,25),0,.35)),
 'latch':lambda:mix((modes(.05,[(1350,120,1),(3050,170,.6)]),0,.7),(modes(.09,[(420,60,1),(1100,95,.7)]),.055,1)),
 'magnet':lambda:mix((modes(.04,[(1900,150,1),(3300,200,.6)]),0,1),(glide(.09,180,95,.02,40),.002,.8)),
 'marble':lambda:mix((modes(.1,[(1960,70,1),(3120,90,.5)]),0,1),(modes(.08,[(1960,85,1),(3120,100,.5)]),.085,.45),(modes(.06,[(1960,95,1)]),.135,.22)),
 'book':lambda:mix((modes(.18,[(98,24,1),(205,36,.6)]),0,1),(noise(.04,250,1600,95,26),0,.4)),
 'drawer':lambda:mix((noise(.09,350,1700,22,27,.02),0,.35),(modes(.12,[(170,36,1),(390,55,.5),(1000,95,.25)]),.085,1)),
 'triple':lambda:mix((glide(.06,300,560,.016,55),0,.65),(glide(.06,360,700,.016,55),.06,.8),(glide(.08,430,880,.016,45),.12,1)),
 # ---- very small ones: numbers, list rows
 'bead':lambda:modes(.05,[(1700,130,1),(2950,170,.4)]),'watch':lambda:mix((modes(.025,[(3300,260,1),(5200,330,.4)]),0,1),(modes(.03,[(900,170,1)]),0,.5)),
 'nail':lambda:mix((modes(.035,[(760,160,1),(1900,210,.6)]),0,1),(noise(.006,2000,7000,700,28),0,.3)),'felt':lambda:modes(.07,[(230,70,1),(480,95,.4)],.002),
 # ---- something is finished
 'kalimba':lambda:mix((modes(.5,[(523,9,1),(1570,22,.18),(2820,40,.06)]),0,.8),(modes(.7,[(784,7.5,1),(2350,20,.16)]),.1,1)),
 'marimba':lambda:mix((modes(.35,[(392,14,1),(1560,38,.22)]),0,.8),(modes(.4,[(523,13,1),(2080,36,.2)]),.085,.9),(modes(.5,[(659,11,1),(2620,34,.18)]),.17,1)),
 'glass_tap':lambda:modes(.6,[(1244,9,1),(2870,14,.35),(4630,22,.14)],.0015),'wood_yes':lambda:mix((modes(.1,[(700,55,1),(1850,85,.3)]),0,.8),(modes(.13,[(1050,48,1),(2750,80,.3)]),.095,1)),
 # ---- scene changes
 'swoosh_soft':lambda:swoosh(.5,.55,220,2600,31),'swoosh_low':lambda:swoosh(.6,.5,120,1100,32,w=1.9),'swoosh_down':lambda:swoosh(.48,.42,260,3400,33,True),
 'swoosh_quick':lambda:swoosh(.27,.6,500,4600,34),'page':lambda:mix((swoosh(.3,.45,700,4200,35,w=2.2)*(1+.6*np.sin(2*np.pi*31*t(.3))),0,1),(noise(.03,500,2500,140,36),.24,.35)),
 'swoosh_two':lambda:mix((swoosh(.26,.55,350,2700,37),0,.6),(swoosh(.32,.5,450,3900,38,True),.16,1)),
 # ---- heavy landings
 'thump':lambda:body(glide(.42,120,46,.045,9),1.6),'drum':lambda:mix((glide(.5,165,68,.05,8.5),0,1),(noise(.03,300,2200,130,39),0,.35)),'slam_wood':lambda:mix((modes(.3,[(82,14,1),(175,22,.7),(380,40,.35)]),0,1),(noise(.05,250,2400,75,40),0,.5)),
}
def ticks(d,n,f,seed):r=np.random.default_rng(seed);return mix(*[(modes(.045,[(f*r.uniform(.94,1.07),130,1),(f*2.3,190,.4)]),i*d/n,.7+.3*r.random()) for i in range(n)])
def pencil(d=.9,seed=50):   # short strokes of a soft pencil on paper
  r=np.random.default_rng(seed);x=t(d);y=flt(r.standard_normal(len(x)),1100,4600)*(.75+.25*np.sin(2*np.pi*170*x));e=np.zeros(len(x));p=0
  while p<d-.05:w=r.uniform(.07,.13);i,j=int(p*SR),min(len(x),int((p+w)*SR));e[i:j]=np.sin(np.pi*np.linspace(0,1,j-i))**.6*r.uniform(.6,1);p+=w*.92
  return y*e
def rustle(d=.3,seed=60):
  r=np.random.default_rng(seed);return mix(*[(noise(r.uniform(.02,.06),700,5200,r.uniform(60,130),seed+i,.003),r.uniform(0,d-.07),r.uniform(.35,1)) for i in range(14)])
S.update({
 # ---- the base set
 'pop_a':lambda:body(glide(.08,300,760,.014,46)),'pop_b':lambda:body(glide(.11,170,420,.02,34)),'pop_multi':lambda:mix(*[(glide(.07,280+60*i,640+110*i,.014,50),i*.055,.7+.1*i) for i in range(4)]),
 'click_a':lambda:mix((modes(.05,[(660,95,1),(1580,140,.4)]),0,1),(noise(.006,1500,6000,650,41),0,.35)),'click_b':lambda:mix((modes(.05,[(1040,100,1),(2350,150,.35)]),0,1),(noise(.006,1500,6000,650,42),0,.3)),
 'click_soft':lambda:modes(.045,[(820,130,1),(1900,190,.3)],.0015),'count_long':lambda:ticks(1.2,20,1250,43),'count_short':lambda:ticks(.5,9,1250,44),
 'done':lambda:mix((modes(.4,[(659,11,1),(1980,26,.2)]),0,.75),(modes(.6,[(988,8.5,1),(2960,24,.16)]),.09,1)),
 'hit':lambda:mix((glide(.3,190,62,.03,13),0,1),(noise(.035,300,3000,120,45),0,.55)),'boom_soft':lambda:np.r_[np.zeros(int(.03*SR)),body(glide(1.6,74,38,.12,2.6,.03),1.2)],
 'writing':pencil,'paper':rustle,
 'whoosh_a':lambda:swoosh(.45,.5,300,3000,51),'whoosh_b':lambda:swoosh(.34,.58,420,4200,52),'whoosh_c':lambda:swoosh(.52,.45,200,2100,53,True),'whoosh_d':lambda:swoosh(.4,.62,340,3600,54,w=1.2),
 'whoosh_e':lambda:swoosh(.56,.4,180,2900,55,w=2.3),'whoosh_wind':lambda:swoosh(.8,.5,150,1500,56,w=2.4),'whoosh_swoosh2':lambda:mix((swoosh(.3,.6,380,3200,57),0,1),(swoosh(.3,.4,260,1900,58,True),.12,.6)),
})
def make(n):x=S[n]();m=min(480,len(x)//4);x[-m:]*=np.linspace(1,0,m);return x/np.abs(x).max()
if __name__=='__main__':
  import sys,soundfile as sf;from pathlib import Path;o=Path(sys.argv[1]);o.mkdir(parents=True,exist_ok=True)
  for n in S:sf.write(o/f'{n}.wav',make(n)*.8,SR)
  print(len(S),'sounds in',o)
