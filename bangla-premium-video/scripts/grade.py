"""Camera look. Measures the footage (skin, black and white points, haze, colour cast) and builds one 3D LUT for it, so every video gets its own grade.
Skin is guided, never whitened: brightness only moves when the face is really under- or over-exposed.
"""
import numpy as np,cv2
lab=lambda x:cv2.cvtColor(x.astype('f'),cv2.COLOR_RGB2LAB);rgb=lambda x:np.clip(cv2.cvtColor(x.astype('f'),cv2.COLOR_LAB2RGB),0,1)
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);gam=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
smooth=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def measure(ims,masks,boxes):
  """ims: RGB 0..1 float, masks: person, boxes: head (x0,y0,x1,y1)"""
  al=np.concatenate([lab(i[::2,::2]).reshape(-1,3) for i in ims]);sk=[]
  for i,m,b in zip(ims,masks,boxes):
    x0,y0,x1,y1=b;q=lab(i[y0:y1,x0:x1]).reshape(-1,3);g=m[y0:y1,x0:x1].reshape(-1);h=np.degrees(np.arctan2(q[:,2],q[:,1]));c=np.hypot(q[:,1],q[:,2]);sk.append(q[g&(q[:,0]>22)&(q[:,0]<92)&(h>8)&(h<88)&(c>9)&(c<60)])
  sk=np.concatenate(sk) if sk else np.zeros((0,3));L=al[:,0];p=np.percentile(L,[.7,10,50,90,99.3]);c=np.hypot(al[:,1],al[:,2]);n=al[(c<13)&(L>25)&(L<93)]
  return dict(black=p[0],low=p[1],mid=p[2],high=p[3],white=p[4],skin=np.median(sk,0) if len(sk)>400 else None,neutral=n[:,1:].mean(0) if len(n)>len(al)*.12 else np.zeros(2),chroma=np.percentile(c,80))
def curve_for(m):
  sL=m['skin'][0] if m['skin'] is not None else m['mid'];gain=1.
  want=sL+.65*max(0,50-sL)-.5*max(0,sL-74);want=min(want,sL+10);f=lambda v:((v+16)/116)**3 if v>8 else v/903.3;gain=f(want)/f(max(sL,5))
  if m['skin'] is None:gain=np.clip(gain,.85,1.25)
  gain=float(np.clip(gain,.75,1.9));fl=lambda v:116*np.cbrt(np.maximum(v,.008856))-16
  k=np.clip((m['black']-3)*.75,0,14);spread=m['high']-m['low'];s=float(np.clip(.36-(spread-45)*.007,.10,.34));return gain,float(k),s
def build(m,strength=1.):
  """returns f(rgb 0..1 array) -> graded rgb"""
  gain,black,s=curve_for(m);wb=np.zeros(2)
  if m['skin'] is not None:
    a,b=m['skin'][1:];h=np.degrees(np.arctan2(b,a));c=np.hypot(a,b);t=np.radians(np.clip(h,46,60));wb=(np.array([np.cos(t),np.sin(t)])*c-np.array([a,b]))*.5
  wb=np.clip(wb-.45*m['neutral'],-5,5);piv=float(np.clip(m['skin'][0]+4 if m['skin'] is not None else 50,42,60))
  sk0=float(np.clip(m['skin'][0]+(10 if gain>1.03 else 0),30,80)) if m['skin'] is not None else None
  def tonecurve(L):
    u=np.clip((L-black)/(97.5-black),0,1);pv=piv/100;d=np.where(u<pv,pv*(u/pv)**(1+s*1.25),1-(1-pv)*((1-u)/(1-pv))**(1+s*.95));return 100*(u*.12+d*.88)
  # contrast must not cost the face its light: bend the middle so skin lands a little brighter than it came in
  bend=1.
  if sk0:goal=sk0+(3.5 if sk0<64 else 0);bend=float(np.clip(np.log(goal/100)/np.log(max(tonecurve(np.float64(sk0)),1)/100),.62,1.1))
  def f(x):
    x=np.asarray(x,'f');sh=x.shape;x=x.reshape(-1,1,3);y=lin(x)*gain
    if gain>1.03:  # highlights roll off like film instead of clipping, white stays white
      e=lambda y:np.where(y>.55,.55+.45*(1-np.exp(-(y-.55)/.45)),y);y=np.where(y>.55,.55+(e(y)-.55)*.45/(float(e(np.float32(gain)))-.55),y)
    q=lab(gam(y));L,a,b=[q[...,i].copy() for i in range(3)];h=np.degrees(np.arctan2(b,a))%360;c=np.hypot(a,b)
    skin=smooth(h,14,30)*(1-smooth(h,70,84))*smooth(c,6,14)*(1-smooth(c,58,75))
    mid=smooth(L,12,40)*(1-smooth(L,72,97));a+=wb[0]*(.35+.65*mid);b+=wb[1]*(.35+.65*mid)
    L=1.6+97.8*(np.clip(tonecurve(L),0,100)/100)**bend
    c=np.hypot(a,b);h=np.degrees(np.arctan2(b,a))%360
    v=1+.24*(1-smooth(c,18,52))*smooth(c,3,10);v=v*(1-skin)+(1+(v-1)*.35)*skin  # vibrance: pale colours gain, skin and strong colours hardly
    gr=smooth(h,92,112)*(1-smooth(h,150,175))*smooth(c,8,20);v*=1-.20*gr  # phone greens are too loud: calmer and a touch deeper
    L-=2.8*gr*mid;h=h+7*gr;bl=smooth(h,195,225)*(1-smooth(h,285,300))*smooth(c,1.5,5);v*=1+.75*bl*(1-smooth(c,10,32))  # a pale sky gets its blue back
    v*=1-.14*skin*smooth(c,30,44)  # phone skin is often too orange
    c*=v;a=c*np.cos(np.radians(h));b=c*np.sin(np.radians(h))
    dk=(1-smooth(L,8,46))*(1-skin)*smooth(L,1,9);hi=smooth(L,58,92)*(1-skin*.6)*(1-bl);a+=-1.2*dk+.5*hi;b+=-2.3*dk+2.0*hi  # cool shadows, warm light: the colour contrast of a graded film
    z=rgb(np.stack([L,a,b],-1));return (x*(1-strength)+z*strength).reshape(sh)
  f.info=dict(gain=round(gain,2),black=round(black,1),contrast=round(s,2),wb=[round(float(v),1) for v in wb],bend=round(bend,2));return f
def cube(f,path,n=33):
  g=np.linspace(0,1,n);B,G,R=np.meshgrid(g,g,g,indexing='ij');o=f(np.stack([R,G,B],-1).reshape(-1,3).astype('f'))
  open(path,'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(v) for v in o)+'\n')
