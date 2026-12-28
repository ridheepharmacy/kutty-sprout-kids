"""Offline Piper speech; no synthesized music or fabricated word timestamps."""
import asyncio, math, os, shutil, tempfile, urllib.request, wave, subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np

RATE=24000
VOICES={
    'en':('https://huggingface.co/rhasspy/piper-voices/resolve/217ddc79818708b078d0d14a8fae9608b9d77141/en/en_US/ljspeech/medium/','en_US-ljspeech-medium'),
    'ta':('https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium/resolve/89e15edafc8b31e66ddf25f2adbe3bd3f20a9496/','ta_IN-rasa_female-medium'),
}
@lru_cache(maxsize=2)
def voice(lang):
    from piper_tts import PiperVoice
    base,name=VOICES[lang]
    folder=Path(os.getenv('RUNNER_TEMP',tempfile.gettempdir()))/'kuttysprout-piper-pinned'
    folder.mkdir(parents=True,exist_ok=True)
    model=folder/(name+'.onnx')
    for suffix,minimum,maximum in (('.onnx',10000000,100000000),('.onnx.json',1000,100000)):
        target=folder/(name+suffix)
        if target.exists() and minimum<=target.stat().st_size<=maximum: continue
        partial=target.with_suffix(target.suffix+'.part')
        try:
            req=urllib.request.Request(base+name+suffix,headers={'User-Agent':'KuttySprout-Piper/1.0'})
            with urllib.request.urlopen(req,timeout=120) as response, partial.open('wb') as handle:
                while True:
                    block=response.read(1024*1024)
                    if not block: break
                    handle.write(block)
                    if handle.tell()>maximum: raise ValueError('Voice download exceeds expected size')
            if partial.stat().st_size<minimum: raise ValueError('Incomplete pinned voice download')
            partial.replace(target)
        finally:
            partial.unlink(missing_ok=True)
    return PiperVoice.load(str(model),use_cuda=False)

def read_audio(p):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-f','f32le','-ac','1','-ar',str(RATE),'-'],timeout=90)
    a=np.frombuffer(raw,dtype='<f4').copy()
    if not len(a) or not np.all(np.isfinite(a)) or float(np.sqrt(np.mean(a*a)))<.006: raise ValueError('Silent or invalid narration')
    return a

def wav(path,a):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())

def trim(a):
    active=np.flatnonzero(np.abs(a)>.004)
    if not len(active): raise ValueError('Silent utterance')
    pad=int(.07*RATE)
    return a[max(0,active[0]-pad):min(len(a),active[-1]+pad+1)]

async def speech(text,lang,out,attempt,length_scale=None):
    from piper_tts import SynthesisConfig
    if lang not in VOICES or not text.strip(): raise ValueError('Invalid narration input')
    config=SynthesisConfig(length_scale=length_scale if length_scale is not None else (1.14,1.04,1.23)[attempt%3],sentence_silence=.12)
    with wave.open(str(out),'wb') as handle:
        voice(lang).synthesize_wav(text,handle,syn_config=config)
    a=trim(read_audio(out)); d=len(a)/RATE
    if not 1<d<18: raise ValueError('Narration duration out of bounds')
    wav(out,a)
    # The model does not emit word timestamps. Use actual full-utterance duration.
    return d,[{'start':0.0,'end':d,'word':''}]

def retime(a,tempo):
    if abs(tempo-1)<.001:return a
    raw=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(RATE),'-ac','1','-i','-','-af',f'atempo={tempo:.6f}','-f','f32le','-ar',str(RATE),'-ac','1','-'],input=a.astype('<f4').tobytes(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=90).stdout
    return trim(np.frombuffer(raw,dtype='<f4').copy())

async def build_audio(data,topic,folder,attempt):
    folder=Path(folder); scenes=[]; timeline=0
    for i,s in enumerate(data['scenes']):
        voices=[]
        language=topic.get('language')
        if language in ('en','ta'):
            from kids.language import check_language_text
            if len(s['lines'])!=2:raise ValueError('Expected two selected-language utterances')
            utterances=[(language,check_language_text(line,language)) for line in s['lines']]
        else:utterances=[(lang,s[lang]) for lang in ('en','ta')]
        for j,(lang,line) in enumerate(utterances):
            p=folder/f'{i:02d}_{lang}_{j}.wav'
            await speech(line,lang,p,attempt)
            a=read_audio(p)
            voices.append((lang,line,a))
        total=sum(len(a)/RATE for _,_,a in voices)
        if topic.get('story') and (total<7.8 or total>17.5):
            # Adapt the native voice's speaking rate, rather than stretching silence
            # or weakening the duration, loudness, silence or caption gates.
            baseline=(1.14,1.04,1.23)[attempt%3]
            target_native=10.4 if total<7.8 else 14.8
            rate=max(.80,min(1.55,baseline*target_native/total))
            rebuilt=[]
            for j,(lang,line,_) in enumerate(voices):
                p=folder/f'{i:02d}_{lang}_{j}.wav'
                await speech(line,lang,p,attempt,length_scale=rate)
                rebuilt.append((lang,line,read_audio(p)))
            voices=rebuilt
            total=sum(len(a)/RATE for _,_,a in voices)
        target=min(15.4,max(8.9,total)); tempo=total/target
        if not .68<=tempo<=1.40:
            raise ValueError(f'Narration pacing outside safe bounds, scene {i+1}, spoken duration {total:.2f}s')
        if abs(tempo-1)>.001: voices=[(lang,line,retime(a,tempo)) for lang,line,a in voices]
        total=sum(len(a)/RATE for _,_,a in voices)
        ds=math.ceil(max(12.2,total+2.0)*24)/24
        if ds>18 or ds-total>3.8: raise ValueError('Scene duration or narration pauses out of bounds')
        gap=ds-total
        # Distribute measured pauses across languages and neighboring scenes. No
        # background tone masks silence; preserve original silence QA.
        start=.23*gap; cues=[]
        signal=np.zeros(int(ds*RATE),dtype=np.float32)
        for lang,line,a in voices:
            idx=int(start*RATE); end=idx+len(a)
            if end>len(signal):raise ValueError('Narration overrun')
            rms=float(np.sqrt(np.mean(a*a)))
            if rms<.006:raise ValueError('Silent narration')
            signal[idx:end]+=a*min(3,.13/max(rms,.001))
            cues.append(dict(lang=lang,word='',start=idx/RATE,end=end/RATE,line=line))
            start=end/RATE+.54*gap
        peak=max(float(np.max(np.abs(signal))),.01); signal*=min(1,.90/peak)
        p=folder/f'{i:02d}.wav'; wav(p,signal)
        text_fields={'language':language,'lines':s['lines']} if language in ('en','ta') else {'en':s['en'],'ta':s['ta']}
        scenes.append({'index':i,'role':s['role'],'duration':ds,'start':timeline,'cues':cues,'audio':str(p),**text_fields})
        timeline+=ds
    if not 120<=timeline<=180:raise ValueError('Daily duration outside 2–3 minutes')
    return scenes
