import json,os,subprocess,sys
from pathlib import Path
SKILL=Path(__file__).resolve().parent.parent
MODELS=Path(os.environ.get('BPV_MODELS',Path.home()/'.cache/bangla-premium-video'))
def sh(c):subprocess.run(c,check=True)
def probe(v):
    o=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(v)],capture_output=True,text=True,check=True).stdout)
    s=next(x for x in o['streams'] if x['codec_type']=='video');w,h=s['width'],s['height']
    rot=0
    for d in s.get('side_data_list',[]):rot=abs(int(d.get('rotation',0)))or rot
    rot=rot or abs(int(s.get('tags',{}).get('rotate',0)))
    if rot in(90,270):w,h=h,w
    a,b=map(int,s['avg_frame_rate'].split('/'));f=a/b if b else 30
    return dict(w=w,h=h,fps=f,dur=float(o['format']['duration']),trc=s.get('color_transfer',''),audio=any(x['codec_type']=='audio' for x in o['streams']))
class Project:
    def __init__(s,d):
        s.dir=Path(d).resolve();s.cfg=json.loads((s.dir/'project.json').read_text());s.build=s.dir/'build';s.build.mkdir(exist_ok=True)
        v=Path(s.cfg['video']);s.video=v if v.is_absolute() else s.dir/v
    def data(s):return json.loads((s.build/'data.json').read_text())
    def save(s,D):
        (s.build/'data.json').write_text(json.dumps(D));(s.build/'data.js').write_text('const D='+json.dumps(D))
def tmap(D,t):
    F=D['fps']
    for c in D['cuts']:
        if t*F<c['j']:return (c['o']+max(0,t*F-c['i']))/F
    return D['n']/F
