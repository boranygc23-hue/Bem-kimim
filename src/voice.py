"""Seslendirme: voice.py <model klasörü> <ses adı> <bölüm>. Her cümleyi birkaç kez okutur, ses tanımayla en anlaşılırını seçer.
Sesler: Piper tr_TR fettah / fahrettin (kayıtlar CC0). Çıktılar voice/<bölüm>/NN.wav olarak saklanır.
Kendi sesin için aynı adlarla 48 kHz mono 16 bit WAV koyman yeterli."""
import sys,glob,json,re,difflib,wave,os,random
import numpy as np, sherpa_onnx as so
from piper import PiperVoice,SynthesisConfig
S,v,e=sys.argv[1:4]; d=S+"/asr/sherpa-onnx-whisper-base/base"
r=so.OfflineRecognizer.from_whisper(encoder=d+"-encoder.int8.onnx",decoder=d+"-decoder.int8.onnx",tokens=d+"-tokens.txt",language="tr",num_threads=1)
t=PiperVoice.load(glob.glob(f"{S}/{v}/*/*.onnx")[0]); SR=t.config.sample_rate
def rs(x,n):
    f=np.fft.rfft(x);g=np.zeros(n//2+1,complex);q=min(len(f),len(g));g[:q]=f[:q];return np.fft.irfft(g,n)*n/len(x)
n=lambda s:re.sub(r"[^\wçğıöşü]","",s.lower().replace("i̇","i")); sim=lambda a,b:difflib.SequenceMatcher(None,n(a),n(b)).ratio()
o=f"{S}/best-{v}-{e}"; os.makedirs(o,exist_ok=True); T=[]
for i,c in enumerate(json.load(open(f"{S}/{e}.json"))["cues"]):
    room=c["end"]-c["start"]-.45; B=(-1,)
    for k in range(7):
        sp=[.92,.86,.95,.9,.84,.98,.88][k]
        x=np.concatenate([a.audio_float_array for a in t.synthesize(c["say"],SynthesisConfig(length_scale=1/sp,noise_scale=[.4,.55,.667][k%3],noise_w_scale=[.5,.7,.8][k%3]))])
        z=np.where(np.abs(x)>.01)[0]; x=x[max(0,z[0]-400):z[-1]+1500]; D=len(x)/SR
        if D>room: continue
        s=r.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(4000),rs(x,int(D*16000)),np.zeros(8000)]).astype("f4")); r.decode_stream(s); h=s.result.text
        q=max(sim(c["say"],h),sim(c["tr"],h))
        if q>B[0]: B=(q,x,D,h)
        if q>.99: break
    q,x,D,h=B; y=rs(x,int(D*48000)); y*=.11/np.sqrt((y[np.abs(y)>.01]**2).mean()); y=np.tanh(y*1.4)/1.4
    with wave.open(f"{o}/{i:02d}.wav","wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
    T.append(q); print(f"{v} {q:.2f} {D:.1f}s {c['say'][:48]} => {h}")
print("ORT",v,e,round(float(np.mean(T)),3),"min",round(min(T),2))
