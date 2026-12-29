"""Portrait explainer production using the existing archive and publication journal."""
import asyncio,math,shutil,time,hashlib,json,os,tempfile,urllib.request
from functools import lru_cache
from pathlib import Path
import numpy as np
from kids.explainer_catalog import TOPICS
from kids.explainer_visuals import DRAW,caption,render,lines_fit
from kids.audio import RATE,read_audio,wav,speech,retime,trim
from kids.language import language_for_day,check_language_text
from kids.common import today,atomic,checkpoint,safe_error
from kids.qa import check_text,prepublish

FORMAT='curiosity_explainer_v2'
def pick(history,language):
    used={e.get('topic_id') for e in history['episodes']}
    candidates=[]
    for slug,en,ta,english,tamil in TOPICS:
        key=f'explainer-{slug}-{language}'
        if key not in used:
            unseen=all(f'explainer-{slug}-{x}' not in used for x in ('en','ta'))
            candidates.append((not unseen,slug,en,ta,english,tamil,key))
    if not candidates:
        raise ValueError('Curated explainer catalogue exhausted; no repeated topic in the same language')
    _,slug,en,ta,english,tamil,key=min(candidates,key=lambda c:c[0])
    return {'id':key,'slug':slug,'en':en,'ta':ta,'language':language,'kind':'learning','format':FORMAT,'script':english if language=='en' else tamil}

def script_for(topic):
    language=topic['language'];check_language_text(topic[language],language)
    if topic['slug'] not in DRAW or len(topic['script'])!=6:raise ValueError('Missing exact six-scene demonstration plan')
    scenes=[];seen=set()
    for i,raw in enumerate(topic['script']):
        lines=raw.split('|')
        if len(lines)!=2:raise ValueError('Expected two separately voiced phrases')
        for line in lines:
            check_language_text(line,language);check_text(line)
            if line in seen or not 3<=len(line.split())<=23 or len(line)>200:raise ValueError('Caption phrase repeated or invalid length')
            seen.add(line);caption({'line':line})
        scenes.append({'index':i,'role':('hook','question','mechanism','demonstration','explanation','payoff')[i],'lines':lines})
    return scenes
@lru_cache(maxsize=1)
def kokoro_voice():
    # MIT runtime, Apache-2.0 model/voices. Asset versions fixed to the
    # upstream release linked by the official project.
    from kokoro_onnx import Kokoro
    folder=Path(os.getenv('RUNNER_TEMP',tempfile.gettempdir()))/'kuttysprout-kokoro-v1'
    folder.mkdir(parents=True,exist_ok=True)
    base='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/'
    for name,lo,hi in [('kokoro-v1.0.onnx',50_000_000,500_000_000),('voices-v1.0.bin',100_000,100_000_000)]:
        p=folder/name
        if p.exists() and lo<=p.stat().st_size<=hi:continue
        part=p.with_suffix(p.suffix+'.part')
        try:
            req=urllib.request.Request(base+name,headers={'User-Agent':'KuttySprout-Explainer/2.0'})
            with urllib.request.urlopen(req,timeout=120) as response,part.open('wb') as out:
                while True:
                    b=response.read(1024*1024)
                    if not b:break
                    out.write(b)
                    if out.tell()>hi:raise ValueError('Unexpected Kokoro model size')
            if not lo<=part.stat().st_size<=hi:raise ValueError('Incomplete Kokoro asset')
            part.replace(p)
        finally:part.unlink(missing_ok=True)
    engine=Kokoro(str(folder/'kokoro-v1.0.onnx'),str(folder/'voices-v1.0.bin'))
    # Some upstream ONNX exports declare a float speed input, while version
    # 0.4.9 of the runtime submits int32 for input_ids-style exports. Adapt
    # only this input to the type actually declared by the loaded model.
    class TypedSpeedSession:
        def __init__(self,session):
            self.session=session;self.speed=1.0
            self.kind=next(x.type for x in session.get_inputs() if x.name=='speed')
        def __getattr__(self,name):return getattr(self.session,name)
        def run(self,output_names,input_feed,*args,**kwargs):
            feed=dict(input_feed)
            if self.kind=='tensor(float)':feed['speed']=np.array([self.speed],dtype=np.float32)
            elif self.kind=='tensor(int32)':feed['speed']=np.array([max(1,round(self.speed))],dtype=np.int32)
            else:raise ValueError('Unexpected Kokoro speed-input type')
            return self.session.run(output_names,feed,*args,**kwargs)
    engine.sess=TypedSpeedSession(engine.sess)
    return engine

async def explainer_speech(line,lang,p,attempt,rate):
    if lang=='ta':
        await speech(line,lang,p,attempt,length_scale=rate)
        return read_audio(p)
    engine=kokoro_voice();engine.sess.speed=1.0/rate
    samples,sr=engine.create(line,voice='af_heart',speed=1.0/rate,lang='en-us')
    a=np.asarray(samples,dtype=np.float32).reshape(-1)
    if sr!=RATE or not np.all(np.isfinite(a)) or not len(a):raise ValueError('Kokoro produced an invalid sample')
    a=trim(a)
    if not .9<len(a)/RATE<18:raise ValueError('Kokoro phrase duration outside bounds')
    wav(p,a)
    return read_audio(p)

async def build_audio(topic,folder,attempt=0,pace=1.0,stretch=1.0):
    """Measure each actual neural-voice phrase; no fabricated word timings.
    Faster, conversation-led cadence, short pauses, no music or silence padding.
    """
    language=topic['language'];timeline=0;result=[]
    for s in script_for(topic):
        i=s['index'];phrases=[]
        for j,line in enumerate(s['lines']):
            p=folder/f'{i:02d}_{j}.wav'
            rate=min(1.40, (1.12,1.18,1.23)[attempt%3] * pace * (.97 if i==0 else 1.02 if i==3 else 1))
            # Independent full-utterance synthesis retains punctuation and natural phrase pauses.
            a=await explainer_speech(line,language,p,attempt,rate)
            if stretch>1:a=retime(a,1/stretch)
            if len(a)/RATE>10.0:a=retime(a,min(1.25,len(a)/RATE/8.7))
            phrases.append(a)
        speech_time=sum(len(a)/RATE for a in phrases)
        # A brief natural cut between phrases and scenes. Never pad to arbitrary video length.
        lead=.16; gap=.28;tail=.24
        ds=math.ceil((speech_time+lead+gap+tail)*24)/24
        if not 3<ds<22:raise ValueError(f'Scene narration duration invalid: {ds:.2f}')
        signal=np.zeros(round(ds*RATE),dtype=np.float32);cues=[];start=lead
        for j,a in enumerate(phrases):
            idx=round(start*RATE);end=idx+len(a)
            rms=float(np.sqrt(np.mean(a*a)))
            if rms<.006 or end>len(signal):raise ValueError('Narration silent or overrun')
            signal[idx:end]=a*min(3,.14/max(rms,.001))
            cues.append({'line':s['lines'][j],'lang':language,'start':idx/RATE,'end':end/RATE,'word':''})
            start=end/RATE+gap
        signal*=min(1,.89/max(.01,float(np.max(np.abs(signal)))))
        p=folder/f'{i:02d}.wav';wav(p,signal)
        result.append({**s,'language':language,'duration':ds,'start':timeline,'cues':cues,'audio':str(p)})
        timeline+=ds
    if timeline<36 and pace==1.0:
        # Regenerate natural speech rather than filling with empty frames.
        return await build_audio(topic,folder,attempt,min(1.27,38/max(1,timeline)))
    if timeline<36 and stretch==1.0:
        # A small pitch-preserving cadence adjustment for short synthetic
        # phrases; preserve continuous speech rather than insert dead air.
        factor=min(1.18, (37.0-4.2)/max(1,timeline-4.2))
        return await build_audio(topic,folder,attempt,pace,factor)
    if not 36<=timeline<=105:raise ValueError(f'Explainer duration outside target: {timeline:.2f}')
    return result

def metadata(topic,key):
    lang=topic['language'];ta=lang=='ta';name=topic[lang]
    title=f'{name} | '+('குட்டி அறிவியல்' if ta else 'Kids Science')+' #Shorts'
    marker=f'KuttySprout reference: {key}'
    desc=(f'{name} ஜாலியான தமிழ் பேச்சு, டாங்லிஷ் வார்த்தைகள், அசல் முப்பரிமாண அனிமேஷன் வழியா தெரிஞ்சுக்கலாம். குழந்தைகளுக்கான அறிவியல்.' if ta else f'{name} Discover the answer in a short original animated science explainer for curious kids.')
    tags=[name,'குழந்தைகளுக்கான அறிவியல்','தமிழ் அறிவியல்','குட்டி ஸ்ப்ரவுட் கிட்ஸ்'] if ta else [name,'science for kids','animated explainer','curiosity for kids','KuttySprout Kids']
    credits=("Tamil voice: tinisoft Piper Rasa Female medium, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); trained on AI4Bharat Rasa (Praveen Srinivasa Varadhan, Ashwin Sankar, Giri Raju and Mitesh M. Khapra, INTERSPEECH 2024; https://huggingface.co/datasets/ai4bharat/Rasa). Voice model: https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium. Synthetic speech; timing and levels adapted." if ta else "English voice: Kokoro-82M v1.0, af_heart (Apache-2.0; https://huggingface.co/hexgrad/Kokoro-82M), ONNX runtime: https://github.com/thewh1teagle/kokoro-onnx (MIT). Synthetic speech; timing and levels adapted.")
    desc+='\n\nOriginal procedural 3-D animation. No background music or third-party video footage.\n\n'+marker+'\nNarration credits: '+credits
    if len(title)>100:title=name[:78]+' #Shorts'
    return {'title':title,'description':desc,'tags':tags,'marker':marker,'language':lang}

def produce(topic,folder,attempt=0):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    scenes=asyncio.run(build_audio(topic,folder,attempt))
    video=render(topic,scenes,folder)
    q=prepublish(video,folder/'thumbnail.jpg','daily',scenes,portrait=True)
    atomic(folder/'qa.json',q)
    return q

def build_daily(h,key,folder):
    topic=pick(h,language_for_day(key));print('Explainer topic:',topic['slug'],'language:',topic['language'],flush=True)
    # This is a genuinely new production format. Existing day-level attempts and
    # upload intents are kept untouched. Process() still reconciles the exact
    # day marker with YouTube before generating and refuses duplicate inserts.
    attempt_key=key+'-'+FORMAT
    for attempt in range(h.setdefault('attempts',{}).get(attempt_key,0),3):
        h['attempts'][attempt_key]=attempt+1;checkpoint(h)
        try:
            if folder.exists():shutil.rmtree(folder)
            folder.mkdir(parents=True)
            q=produce(topic,folder,attempt)
            manifest={**metadata(topic,key),'key':key,'date':today(),'topic_id':topic['id'],'kind':'learning','format':FORMAT,'topic_en':topic['en'],'topic_ta':topic['ta'],'duration':q['duration'],'visual_source':'original-3d-mesh-animation','voice_model':'kokoro-af_heart' if topic['language']=='en' else 'piper-rasa-ta', 'script_provider':'curated-original-editorial','script_sha256':hashlib.sha256(json.dumps(topic['script'],ensure_ascii=False).encode()).hexdigest()}
            atomic(folder/'manifest.json',manifest);return manifest
        except Exception as e:
            print(f'Explainer attempt {attempt+1} failed: {safe_error(e)}',flush=True);time.sleep(4)
    raise RuntimeError('Explainer production attempts exhausted; no upload')
