import asyncio, math, wave, hashlib
from pathlib import Path
import numpy as np
from kids.common import run,duration
VOICE={'en':['en-IN-NeerjaNeural','en-US-JennyNeural','en-GB-SoniaNeural'],'ta':['ta-IN-PallaviNeural','ta-IN-ValluvarNeural']}
RATE=24000
async def speech(text,lang,out,attempt):
    import edge_tts
    voice=VOICE[lang][attempt%len(VOICE[lang])]
    boundaries=[]; media=0
    async with asyncio.timeout(65):
        with open(out,'wb') as f:
            async for chunk in edge_tts.Communicate(text,voice,rate='-8%',pitch='+2Hz',boundary='WordBoundary').stream():
                if chunk['type']=='audio':
                    f.write(chunk['data']); media+=len(chunk['data'])
                elif chunk['type']=='WordBoundary':
                    boundaries.append({'start':chunk['offset']/1e7,'end':(chunk['offset']+chunk['duration'])/1e7,'word':chunk['text']})
    if media<1200 or not boundaries: raise ValueError('Missing voice or word timing')
    d=duration(out)
    if not 1<d<18: raise ValueError('Narration duration out of bounds')
    if boundaries[0]['start']<0 or boundaries[-1]['end']>d+0.4 or any(a['start']>b['start'] for a,b in zip(boundaries,boundaries[1:])): raise ValueError('Invalid word alignment')
    import re,unicodedata
    def chars(x): return ''.join(c.lower() for c in unicodedata.normalize('NFC',x) if c.isalnum() or unicodedata.category(c).startswith('M'))
    expected=chars(text); actual=chars(''.join(x['word'] for x in boundaries))
    from difflib import SequenceMatcher
    if SequenceMatcher(None,expected,actual).ratio()<0.82: raise ValueError('Word boundary coverage too low')
    return d,boundaries
def read_audio(p):
    import subprocess
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-f','f32le','-ac','1','-ar',str(RATE),'-'])
    a=np.frombuffer(raw,dtype='<f4').copy()
    if not len(a) or float(np.sqrt(np.mean(a*a)))<0.006: raise ValueError('Silent narration')
    return a
def wav(path,a):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def melody(seconds,seed):
    """Original procedural synthesis, no MIDI/sample libraries and no third-party recordings."""
    import random
    rng=random.Random(seed); beats=.52+rng.random()*.07; n=int(seconds*RATE)
    out=np.zeros(n,np.float32); scale=[60,62,64,67,69]; pattern=[rng.choice(scale) for _ in range(8)]
    for i,st in enumerate(np.arange(0,seconds,beats)):
        note=pattern[i%8] + (12 if i%8==7 else 0); length=min(int(beats*.85*RATE),n-int(st*RATE))
        if length<=0: continue
        t=np.arange(length)/RATE; freq=440*2**((note-69)/12)
        env=np.minimum(t/.02,1)*np.exp(-t*5)*np.minimum((length/RATE-t)/.06,1)
        tone=(np.sin(2*np.pi*freq*t)+.20*np.sin(4*np.pi*freq*t))*env
        out[int(st*RATE):int(st*RATE)+length]+=tone*.045
    return out
async def build_audio(data,topic,folder,attempt):
    folder=Path(folder); scenes=[]; pieces=[]; timeline=0
    for i,s in enumerate(data['scenes']):
        voice=[]; start=.45; cues=[]
        for language in ('en','ta'):
            p=folder/f'{i:02d}_{language}.mp3'
            d,b=await speech(s[language],language,p,attempt)
            a=read_audio(p); actual=len(a)/RATE
            voice.append((start,a)); cues.extend(dict(lang=language,word=x['word'],start=start+x['start'],end=start+x['end'],line=s[language]) for x in b)
            start+=actual+.9
        ds=max(12.2, start+1.1)
        ds=math.ceil(ds*24)/24
        if ds>18: raise ValueError('Scene too long')
        signal=np.zeros(int(ds*RATE), dtype=np.float32)  # Narration only; no generated background music.
        for offset,a in voice:
            idx=int(offset*RATE); end=idx+len(a)
            if end>len(signal): raise ValueError('Narration overrun')
            rms=np.sqrt(np.mean(a*a)); a=a*min(3,.13/max(float(rms),.001))
            signal[idx:end]+=a
        peak=max(float(np.max(np.abs(signal))),.01); signal*=min(1,.90/peak)
        p=folder/f'{i:02d}.wav'; wav(p,signal)
        scenes.append({'index':i,'role':s['role'],'duration':ds,'start':timeline,'cues':cues,'en':s['en'],'ta':s['ta'],'audio':str(p)})
        timeline+=ds; pieces.append(signal)
    if not 120<=timeline<=180: raise ValueError('Daily duration outside 2–3 minutes')
    return scenes
