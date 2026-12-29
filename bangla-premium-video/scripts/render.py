"""python3 render.py PROJECT meta                      scene list + automatic layout check
   python3 render.py PROJECT preview [t1 t2 ...]       contact sheet at source seconds (default: end of every scene; h1.5 = second 1.5 of the finished video)
   python3 render.py PROJECT zoom t1 [t2 ...]          full size stills, to inspect hair edges
   python3 render.py PROJECT board                     storyboard pages for the user: number, time, picture, words and movement of every scene
   python3 render.py PROJECT video [--max-seconds N] [--only a-b]   chunks; run again to continue; --only redoes that source range
   python3 render.py PROJECT join OUT.mp4              add build/mix.m4a, no re-encode"""
import asyncio,hashlib,json,shutil,sys,time,cv2,numpy as np
from common import *
from playwright.async_api import async_playwright
p=Project(sys.argv[1]);cmd=sys.argv[2];a=sys.argv[3:];B=p.build;D=p.data();F=D['fps'];C=5*F
for k,ck in(('width','W'),('height','H'),('theme','theme')):
    if k in p.cfg:D[ck]=p.cfg[k]
D['enter']=p.cfg.get('enter');D['theme2']=p.cfg.get('theme2');D['lang']=p.cfg.get('lang','bn');D['currency']=p.cfg.get('currency');
if p.cfg.get('depth') and not D.get('depth'):print('note: "depth" is set but not made yet. Run depth.py before matte.py')
D['pace']=p.cfg.get('pace','normal');D['shots']=p.cfg.get('shots','off')
D['camera']=p.cfg.get('camera','normal')
if D['camera'] not in('soft','normal','strong','off'):sys.exit('camera must be soft, normal, strong or off')
if D['shots'] not in('auto','off'):sys.exit('shots must be auto or off')
if D['pace'] not in('normal','fast'):sys.exit('pace must be normal or fast')
if D['lang'] not in('bn','en'):sys.exit('lang must be bn or en')
TH=('blue','lime','green','yellow','orange','purple')
if D['theme'] not in (*TH,'cream') or D['theme2'] not in(None,*TH):sys.exit(f'theme must be cream or one of {TH}, theme2 one of {TH}')
p.save(D);shutil.copytree(SKILL/'assets/engine',B/'engine',dirs_exist_ok=True);shutil.copy(SKILL/'assets/engine/index.html',B/'index.html');shutil.copy(p.dir/'scenes.js',B/'scenes.js')
if (p.dir/'images').is_dir():shutil.copytree(p.dir/'images',B/'images',dirs_exist_ok=True)
def fonts():
    R=json.loads((SKILL/'assets/engine/fonts/fonts.json').read_text());o='';bn=p.cfg.get('font','hind-siliguri');en=p.cfg.get('font_en','outfit');f=lambda n,w,u:f"@font-face{{font-family:{n};font-weight:{w};src:url('{u}')}}\n";ff=p.cfg.get('font_files')
    if bn not in R['bangla'] or en not in R['english']:sys.exit(f"font must be one of {list(R['bangla'])}, font_en one of {list(R['english'])}, or use font_files")
    b=R['bangla'][bn]
    for i,w in enumerate((500,600,700)):o+=f('BNL',w,'engine/fonts/'+b['lat'][i])
    if ff:
        (B/'userfonts').mkdir(exist_ok=True)
        for k,ws in(('regular',(500,600)),('bold',(700,))):
            src=p.dir/ff.get(k,ff.get('regular') or ff.get('bold'))
            if not src.exists():sys.exit(f'font file not found: {src}')
            shutil.copy(src,B/'userfonts'/src.name);o+=''.join(f('BN',w,'userfonts/'+src.name) for w in ws)
    else:o+=''.join(f('BN',w,'engine/fonts/'+b['bn'][i]) for i,w in enumerate((500,600,700)))
    (B/'fonts.css').write_text(o+''.join(f('EN',w,'engine/fonts/'+R['english'][en]['lat'][i]) for i,w in enumerate((600,800))))
fonts()
async def page(pw,errs):
    b=await pw.chromium.launch(args=['--allow-file-access-from-files','--disable-web-security']);g=await b.new_page(viewport=dict(width=D['W'],height=D['H']))
    g.on('pageerror',lambda e:errs.append(str(e)));await g.goto((B/'index.html').as_uri())
    if errs:print('ERROR IN scenes.js:',*errs,sep='\n  ');sys.exit(1)
    
    try:await g.evaluate('window.ready()')
    except Exception as e:print('ERROR IN scenes.js:',str(e).split('\n')[0]);sys.exit(1)
    return b,g
async def meta():
    async with async_playwright() as pw:
        er=[];b,g=await page(pw,er);m=await g.evaluate('meta()');(B/'meta.json').write_text(json.dumps(m,ensure_ascii=False));print(len(m['scenes']),'scenes')
        for s in m['scenes']:print(f"  src {s['s0']:7.2f}  out {s['a']:6.2f}-{s['b']:6.2f}  {s['b']-s['a']:4.1f}s  {s['type']:7} {s['tr']:9}"+(f" background brightness {s['tone']}, {s['ink']} text" if s.get('tone') is not None else ''))
        L=[s['b']-s['a'] for s in m['scenes']];gs=sum(b for b,s in zip(L,m['scenes']) if s['type'] in('light','dark'));br=sum(b for b,s in zip(L,m['scenes']) if s['type']=='broll');print(f"pace: a new picture every {sum(L)/len(L):.1f}s on average, longest {max(L):.1f}s, speaker full screen {100-100*(gs+br)/sum(L):.0f}% of the time, {sum(not s['words'] for s in m['scenes'])} shot(s) without text"+(f", b-roll {100*br/sum(L):.0f}%" if br else ''));z=[s['size'] for s in m['scenes'] if s.get('size')]
        if z:print('shot sizes:',' '.join(z))
        for t,x,y in m['shrunk']:
            if y<x*.8:print(f'  shrunk {x}->{y}px to fit: "{t}" (split the line or shorten it)')
        i=await g.evaluate('check()')
        if await g.evaluate('window.missing') or any(x['matte'] or x['type'] in('hero','behind') for x in m['scenes']) and not D.get('matte'):print('Some speaker cutouts are not made yet: run matte.py')
        print('LAYOUT PROBLEMS:' if i else 'LAYOUT OK',*i,sep='\n  ');await b.close()
at=lambda t:float(t[1:]) if str(t).startswith('h') else tmap(D,float(t))  # h1.5 = second 1.5 of the finished video, for the hook
async def stills(ts,zoom):
    m=json.loads((B/'meta.json').read_text())['scenes']
    N=[int(at(t)*F) for t in ts] if ts else [max(0,int((min(s['b'],D['total']/F)-.45)*F)) for s in m];I=[]
    async with async_playwright() as pw:
        er=[];b,g=await page(pw,er)
        for n in N:
            await g.evaluate(f"render({min(n,D['total']-1)})");x=cv2.imdecode(np.frombuffer(await g.screenshot(type='jpeg',quality=92),'u1'),1);I.append(x)
        await b.close()
    if zoom:
        for t,x in zip(ts,I):cv2.imwrite(str(B/f'zoom_{t}.jpg'),x);print(B/f'zoom_{t}.jpg')
        return
    c=4 if D['W']>D['H'] else 7;w=2400//c;I=[cv2.resize(x,(w,w*D['H']//D['W']),interpolation=3) for x in I]
    for k in range(0,len(I),c*5):
        J=I[k:k+c*5]
        while len(J)%c:J.append(J[0]*0)
        f=B/f'preview_{k//(c*5)+1}.jpg';cv2.imwrite(str(f),np.vstack([np.hstack(J[i:i+c]) for i in range(0,len(J),c)]));print('look at',f)
MV=dict(cut='সোজা কাট',circle='গোল হয়ে খোলে',left='পাশ থেকে ঢোকে',up='নিচ থেকে ওঠে',sweep='আলোর ঝাপটা',ripple='ঢেউ',leak='আলোর ঝলক',flash='সাদা ফ্ল্যাশ',diagonal='কোনাকুনি পর্দা',ring='রিং ঘোরে',blurzoom='ঝাপসা জুম',burn='ফিল্ম বার্ন',whip='দ্রুত টান',**{'up-out':'আগেরটা উঠে যায়'})
KD=dict(video='আপনি + লেখা',behind='মাথার পেছনে লেখা',hero='আপনি + রঙিন পেছন',light='সাদা গ্রাফিক',dark='গাঢ় গ্রাফিক',broll='ক্লিপ',hook='হুক',end='শেষ দৃশ্য')
KE=dict(video='Speaker + text',behind='Text behind the head',hero='Speaker on colour',light='Light graphic',dark='Dark graphic',broll='Clip',hook='Hook',end='End card')
async def board():
    import base64,html
    en=D['lang']=='en' and '--bn' not in a;num=(lambda x:str(x)) if en else (lambda x:str(x).translate(str.maketrans('0123456789','০১২৩৪৫৬৭৮৯')))
    for f in B.glob('board_*.jpg'):f.unlink()
    v=D['H']>D['W'];cols,rowsn=(3,2) if v else (2,3);cw=1500//cols-36;ih=round(cw*D['H']/D['W']);tc=lambda t:num(f"{int(t)//60}:{t%60:04.1f}")
    async with async_playwright() as pw:
        er=[];b,g=await page(pw,er);R=await g.evaluate('board()');Z=[]
        for s in R:
            # the last moment of the scene, all words in place, without the transition that already starts to cover it
            await g.evaluate(f"render({max(0,min(int(s['b']*F)-2,D['total']-1))}).then(()=>{{$('fx').innerHTML='';$('stagein').style.cssText=''}})");s['say']=(await g.evaluate('board()'))[len(Z)]['say'];Z.append(base64.b64encode(await g.screenshot(type='jpeg',quality=88)).decode())
        css=(B/'fonts.css').read_text();q=await b.new_page(viewport=dict(width=1500,height=900));n=cols*rowsn
        for k in range(0,len(R),n):
            C=''
            for i,s in enumerate(R[k:k+n],k):
                mv=s['tr'] if en else MV.get(s['tr'],s['tr']);kd=(KE if en else KD)[s['type']]
                C+=f"<div class=c><div class=i><img src='data:image/jpeg;base64,{Z[i]}'><b>{num(i+1)}</b></div><p class=t>{tc(s['a'])} – {tc(s['b'])}<span>{kd}</span></p><p class=s>{html.escape(s['say']) or '—'}</p><p class=m>{mv}</p></div>"
            doc=f"<!doctype html><meta charset=utf-8><style>{css}*{{box-sizing:border-box;margin:0}}body{{background:#eef2f9;font-family:EN,BN,BNL;padding:18px;width:1500px}}main{{display:grid;grid-template-columns:repeat({cols},1fr);gap:22px}}.c{{background:#fff;border-radius:22px;padding:14px;box-shadow:0 8px 24px rgba(20,40,90,.12)}}.i{{position:relative}}img{{width:100%;height:{ih}px;object-fit:cover;border-radius:14px;display:block}}.i b{{position:absolute;left:12px;bottom:16px;min-width:76px;height:76px;padding:0 14px;border-radius:38px;background:#ffc928;color:#1b1500;font:700 46px/80px EN,BN;text-align:center;box-shadow:0 6px 18px rgba(0,0,0,.35)}}p{{font-weight:600;color:#15223f}}.t{{font-size:27px;margin-top:12px;display:flex;justify-content:space-between;gap:10px}}.t span{{color:#1262ee}}.s{{font-size:30px;font-weight:700;line-height:1.35;margin-top:4px}}.m{{font-size:25px;color:#66738f;margin-top:4px}}</style><main>{C}</main>"
            h=B/'board.html';h.write_text(doc,encoding='utf-8');await q.goto(h.as_uri());await q.evaluate('document.fonts.ready');f=B/f'board_{k//n+1}.jpg';await q.screenshot(path=str(f),full_page=True,type='jpeg',quality=88);print('storyboard page',f)
        h.unlink();await b.close()
async def chunk(pw,i,dl):
    s,e=i*C,min(D['total'],(i+1)*C);o=B/f'chunks/{i:04d}.mp4';t=o.with_suffix('.part.mp4');er=[];b,g=await page(pw,er)
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(F),'-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','16','-threads','2',str(t)],stdin=subprocess.PIPE);ok=True
    for n in range(s,e):
        if time.time()>dl:ok=False;break
        await g.evaluate(f'render({n})');ff.stdin.write(await g.screenshot(type='jpeg',quality=94))
    ff.stdin.close();ff.wait();miss=await g.evaluate('window.missing');await b.close()
    if miss:t.unlink(missing_ok=True);print('Cutouts are missing. Run matte.py until it prints MATTE DONE, then render again.');os._exit(1)
    if ok:t.rename(o);print(f'chunk {i} done',flush=True)
    else:t.unlink(missing_ok=True)
async def video():
    c=B/'chunks';c.mkdir(exist_ok=True);n=-(-D['total']//C);h=hashlib.md5()
    for f in[B/'scenes.js',B/'data.js',B/'fonts.css',*sorted((B/'engine').glob('*.*s*'))]:h.update(f.read_bytes())
    h=h.hexdigest();hf=c/'hash';only=a[a.index('--only')+1] if '--only' in a else None
    if only:
        x,y=[at(v)*F for v in only.split('-')];[(c/f'{i:04d}.mp4').unlink(missing_ok=True) for i in range(max(0,int((x-F)//C)),int((y+F)//C)+1)]
    elif hf.exists() and hf.read_text()!=h:[f.unlink() for f in c.glob('*.mp4')];print('scenes changed: rendering everything (use --only a-b to redo one part)')
    hf.write_text(h);todo=[i for i in range(n) if not(c/f'{i:04d}.mp4').exists()];dl=time.time()+float(a[a.index('--max-seconds')+1]) if '--max-seconds' in a else 1e18;w=max(1,min(4,os.cpu_count() or 2))
    async with async_playwright() as pw:
        async def work():
            while todo and time.time()<dl:await chunk(pw,todo.pop(0),dl)
        await asyncio.gather(*[work() for _ in range(w)])
    k=len([1 for i in range(n) if(c/f'{i:04d}.mp4').exists()]);print('RENDER DONE' if k==n else f'NOT FINISHED {k}/{n}: run the same command again')
def join():
    c=B/'chunks';n=-(-D['total']//C);(c/'l.txt').write_text(''.join(f"file '{i:04d}.mp4'\n" for i in range(n)));sh(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(c/'l.txt'),'-i',str(B/'mix.m4a'),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',a[0]])
    v=probe(a[0]);print(f"{a[0]}: {v['w']}x{v['h']} {v['dur']:.1f}s {os.path.getsize(a[0])/1e6:.0f} MB")
if cmd=='meta':asyncio.run(meta())
elif cmd in('preview','zoom'):asyncio.run(stills(a,cmd=='zoom'))
elif cmd=='board':asyncio.run(board())
elif cmd=='video':asyncio.run(video())
elif cmd=='join':join()
else:sys.exit(__doc__)
