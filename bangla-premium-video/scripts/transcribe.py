"""python3 transcribe.py PROJECT [--srt file.srt]
Writes build/transcript.json (words with start times in source seconds) and prints two independent readings.
Neither reading is perfect. Compare them and write the correct Bangla yourself; keep the times."""
import argparse,json,re,sys,numpy as np
from common import *
ap=argparse.ArgumentParser();ap.add_argument('project');ap.add_argument('--srt');A=ap.parse_args();p=Project(A.project)
wav=p.build/'asr.wav';sh(['ffmpeg','-v','error','-y','-i',str(p.video),'-vn','-ac','1','-ar','16000','-af','aresample=async=1:first_pts=0',str(wav)])
import soundfile as sf
a,sr=sf.read(wav,dtype='float32');words=[]
if A.srt:
    ts=lambda x:sum(float(v)*m for v,m in zip(x.replace(',','.').split(':'),(3600,60,1)))
    for b in re.split(r'\n\s*\n',open(A.srt,encoding='utf-8-sig').read().replace('\r','').strip()):
        m=re.search(r'([\d:,.]+)\s*-->\s*([\d:,.]+)[^\n]*\n(.*)',b,re.S)
        if not m:continue
        s,e=ts(m[1]),ts(m[2]);w=m[3].split();L=sum(len(x)+1 for x in w);c=0
        for x in w:words.append([x,round(s+(e-s)*c/L,2)]);c+=len(x)+1
        print(f'{s:.2f}-{e:.2f}  {" ".join(w)}')
    print('\nSRT word times are estimated inside each cue. For exact timing also run without --srt and use those times.')
elif p.cfg.get('lang')=='en':
    import sherpa_onnx as so
    E=str(MODELS/'sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8')+'/'
    if not os.path.exists(E+'tokens.txt'):sys.exit('English speech model missing: run setup.sh en')
    r=so.OfflineRecognizer.from_transducer(encoder=E+'encoder.int8.onnx',decoder=E+'decoder.int8.onnx',joiner=E+'joiner.int8.onnx',tokens=E+'tokens.txt',num_threads=os.cpu_count() or 2,model_type='nemo_transducer')
    n=800;e=np.array([np.sqrt((a[i:i+n]**2).mean()) for i in range(0,len(a)-n,n)]);c=[0]
    while len(e)-c[-1]>500:  # 15 to 25 second pieces, cut at the quietest point
        lo,hi=c[-1]+300,min(len(e),c[-1]+500);c.append(lo+int(np.convolve(e,np.ones(7)/7,'same')[lo:hi].argmin()))
    c.append(len(e))
    for i,j in zip(c,c[1:]):
        g=a[i*n:j*n]
        if np.abs(g).max()<.004:continue
        x=r.create_stream();x.accept_waveform(sr,np.concatenate([np.zeros(4800,'f'),g*min(8,.6/np.abs(g).max()),np.zeros(8000,'f')]).astype('f'));r.decode_stream(x);W=[]
        for t,u in zip(x.result.tokens,x.result.timestamps):
            if t.startswith((' ','\u2581')) or not W:W.append([t.strip(' \u2581'),round(max(0,i*.05-.3+u),2)])
            else:W[-1][0]+=t
        W=[w for w in W if w[0]];words+=W;print(f'== {i*.05:.2f}-{j*.05:.2f}\n '+' '.join(f'{w}@{t}' for w,t in W),flush=True)
else:
    import sherpa_onnx as so
    Z=str(MODELS/'sherpa-onnx-streaming-zipformer-bn-vosk-2026-02-09')+'/';O=str(MODELS/'sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12')+'/'
    r=so.OnlineRecognizer.from_transducer(tokens=Z+'tokens.txt',encoder=Z+'encoder.onnx',decoder=Z+'decoder.onnx',joiner=Z+'joiner.onnx',num_threads=2)
    om=so.OfflineRecognizer.from_omnilingual_asr_ctc(model=O+'model.int8.onnx',tokens=O+'tokens.txt',num_threads=2)
    n=800;e=np.array([np.sqrt((a[i:i+n]**2).mean()) for i in range(0,len(a)-n,n)]);c=[0]
    while len(e)-c[-1]>180:
        lo,hi=c[-1]+80,min(len(e),c[-1]+180);c.append(lo+int(np.convolve(e,np.ones(5)/5,'same')[lo:hi].argmin()))
    c.append(len(e))
    import voice;from scipy.signal import resample_poly
    cl=resample_poly(voice.clean(p),1,3).astype('f');cl=np.pad(cl,(0,max(0,len(a)-len(cl))))  # reading A hears the cleaned voice, B the original: noise and cleaning make different mistakes
    for i,j in zip(c,c[1:]):
        g=a[max(0,i-3)*n:(j+3)*n]
        if np.abs(g).max()<.004:continue
        g=g*min(8,.6/np.abs(g).max());g=np.concatenate([np.zeros(3200,'f'),g,np.zeros(12000,'f')]).astype('f');b=max(0,i-3)*.05-.2
        h=cl[max(0,i-3)*n:(j+3)*n];h=h*min(12,.6/max(1e-4,np.abs(h).max()));x=om.create_stream();x.accept_waveform(sr,h);om.decode_stream(x);st=r.create_stream();st.accept_waveform(sr,g);st.input_finished()
        while r.is_ready(st):r.decode_stream(st)
        q=r.get_result_all(st);W=[]
        for t,u in zip(q.tokens,q.timestamps):
            if t.startswith((' ','\u2581')) or not W:W.append([t.strip(' \u2581'),round(max(0,b+u),2)])
            else:W[-1][0]+=t
        W=[w for w in W if w[0]];words+=W;print(f'== {i*.05:.2f}-{j*.05:.2f}\n A: {x.result.text}\n B: '+' '.join(f'{w}@{t}' for w,t in W),flush=True)
(p.build/'transcript.json').write_text(json.dumps(words,ensure_ascii=False));print(f'\n{len(words)} words')
