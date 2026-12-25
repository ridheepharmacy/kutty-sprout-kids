"""Entrypoint for scheduled render, QA, archive, public upload and recovery."""
import argparse,asyncio,datetime,json,os,shutil,time
from pathlib import Path
from dotenv import load_dotenv
from kids.common import ROOT,HISTORY,today,load,atomic,checkpoint,require,run,safe_error,digest,duration
from kids.curriculum import select
from kids.providers import script,illustration
from kids.audio import build_audio
from kids.visuals import render,centered,rect
from kids.qa import prepublish
from kids import publish
from PIL import Image,ImageDraw,ImageOps
def metadata(topic,key,kind='daily',chapters=None):
    if kind=='daily':
        suffix={'rhyme':'Rhyme','learning':'Learn','craft':'Drawing'}[topic['kind']]
        # Codepoint count below 100; avoid cutting Tamil grapheme clusters by use of shorter fallback.
        title=f"{topic['en']} | {topic['ta']} | Tamil & English"
        if len(title)>95:title=f"{topic['en']} | {suffix} in Tamil & English"
        if len(title)>95:title=f"{suffix}: {topic['en'][:50]} | Tamil & English"
        desc=f"Today's activity: {topic['en']} — {topic['ta']}.\n{topic['goal']}\nLearn through simple English and Tamil narration, animated examples, and gentle practice."
        tags=['Tamil English for kids','Tamil preschool','bilingual preschool',topic['en'],suffix+' for kids','குழந்தைகளுக்கான தமிழ்','தமிழ் ஆங்கிலம்','KuttySprout Kids']
    else:
        title='5 Tamil + English Learning Activities | Kids Weekly Review | தமிழ் ஆங்கிலம்'
        desc='Five original bilingual preschool episodes in one weekly review. Pause between activities and practise the words or drawing together.\n\n'+chapters
        tags=['Tamil English preschool compilation','Tamil learning for kids','bilingual kids activities','weekly preschool review','KuttySprout Kids','தமிழ் ஆங்கிலம்']
    marker=f'KuttySprout reference: {key}'
    desc+='\n\nFor ages 3–6 with family support. Original procedural animation; AI-assisted script, bilingual narration and selected decorative illustrations; no background music.\n'+marker
    desc+='\n\nNarration credits: '+ 'Tamil voice: tinisoft Piper Rasa Female medium, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); trained on AI4Bharat Rasa (Praveen Srinivasa Varadhan, Ashwin Sankar, Giri Raju and Mitesh M. Khapra, INTERSPEECH 2024; https://huggingface.co/datasets/ai4bharat/Rasa). Voice model: https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium. English voice: Piper LJSpeech medium (Rhasspy, MIT model repository; public-domain LJSpeech corpus). Both are synthetic speech; audio timing and levels are adapted for this video.'
    return {'title':title,'description':desc,'tags':tags,'marker':marker}
def build_daily(h,key,folder):
    kind=('rhyme','learning','craft')[len(h['episodes'])%3]
    topic=select(h,kind)
    last=None
    for attempt in range(h.setdefault('attempts',{}).get(key,0),3):
        h['attempts'][key]=attempt+1;checkpoint(h)
        try:
            if folder.exists():shutil.rmtree(folder)
            folder.mkdir(parents=True)
            provider=('gemini','groq','gemini')[attempt]
            print(f'Production attempt {attempt+1}: {provider}, {kind}')
            try: data=script(topic,provider)
            except RuntimeError as e:
                if provider!='groq' or str(e)!='Provider HTTP 403': raise
                print('Groq access denied; using existing Gemini editorial fallback.')
                provider='gemini';data=script(topic,provider)
            art=folder/'illustration.jpg'
            got=illustration(topic,art)
            scenes=asyncio.run(build_audio(data,topic,folder,attempt))
            video=render(topic,scenes,folder,art if got else None)
            qa=prepublish(video,folder/'thumbnail.jpg','daily',scenes)
            manifest={**metadata(topic,key),'key':key,'date':today(),'topic_id':topic['id'],'kind':kind,'topic_en':topic['en'],'topic_ta':topic['ta'],'duration':qa['duration'],'visual_source':'cloudflare+procedural' if got else 'procedural-original','script_provider':provider,'script_sha256':__import__('hashlib').sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()}
            atomic(folder/'qa.json',qa);atomic(folder/'manifest.json',manifest)
            return manifest
        except Exception as e:
            last=e;print(f'Attempt {attempt+1} failed: {safe_error(e)}');time.sleep(10)
    raise RuntimeError('All three production attempts failed; no upload') from None
def stamp(seconds):
    s=int(seconds);return f'{s//60:02d}:{s%60:02d}'
def build_weekly(h,key,folder):
    used={x for c in h['compilations'] for x in c['episode_keys']}
    selected=[x for x in h['episodes'] if x['key'] not in used and not x.get('archive_pruned')][-5:]
    if len(selected)!=5:raise ValueError('Need five previously uncompiled successful episodes')
    last=None
    for attempt in range(h.setdefault('attempts',{}).get(key,0),3):
        h['attempts'][key]=attempt+1;checkpoint(h)
        try:
            if folder.exists():shutil.rmtree(folder)
            folder.mkdir(parents=True);paths=[];chapter=[];offset=0; thumbs=[]
            for i,x in enumerate(selected):
                sub=folder/f'ep{i}'
                m=publish.download(x['key'],sub)
                if m['key']!=x['key']:raise ValueError('Wrong archived episode')
                # Revalidate archive hash and prepublish measurement.
                q=load(sub/'qa.json')
                if q['caption_samples']!={'en':10,'ta':10}:raise ValueError('Source caption gate missing')
                chapter.append(f'{stamp(offset)} {m["topic_en"]} — {m["topic_ta"]}')
                p=sub/'episode.mp4';paths.append(p);thumbs.append(sub/'thumbnail.jpg');offset+=duration(p)
            listing=folder/'concat.txt';listing.write_text(''.join(f"file '{p.resolve()}'\n" for p in paths))
            out=folder/'episode.mp4'
            run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',listing,'-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:a','aac','-b:a','128k','-ar','48000','-ac','2','-movflags','+faststart',out])
            im=Image.new('RGB',(1280,720),'#FFF4D7');d=ImageDraw.Draw(im)
            centered(d,'5 Bilingual Learning Activities',(640,66),1160,52)
            centered(d,'தமிழ் + ஆங்கிலம்',(640,128),1160,45,'#3C9B73')
            for i,p in enumerate(thumbs):
                box=ImageOps.fit(Image.open(p).convert('RGB'),(380,214))
                x=[55,450,845,253,648][i];y=175 if i<3 else 400
                im.paste(box,(x,y))
            centered(d,'KuttySprout Kids  •  Weekly Review',(640,668),1140,35)
            im.save(folder/'thumbnail.jpg','JPEG',quality=89)
            qa=prepublish(out,folder/'thumbnail.jpg','weekly')
            manifest={**metadata(None,key,'weekly','\n'.join(chapter)),'key':key,'date':today(),'kind':'weekly','episode_keys':[x['key'] for x in selected],'duration':qa['duration']}
            atomic(folder/'qa.json',qa);atomic(folder/'manifest.json',manifest)
            return manifest
        except Exception as e:
            print(f'Compilation attempt {attempt+1} failed: {safe_error(e)}');time.sleep(10)
    raise RuntimeError('Three compilation attempts failed; no upload')
def process(h,key,kind,folder):
    completed=h['episodes'] if kind=='daily' else h['compilations']
    if any(x['key']==key for x in completed):print('Already published today/this week; no duplicate.');return
    yt,playlist=publish.youtube()
    intent=h['intents'].get(key)
    # Always reconcile YouTube before sending a new video, even if history missed a prior write.
    marker=f'KuttySprout reference: {key}'
    existing=None
    if intent and intent.get('video_id'):
        records=yt.videos().list(part='snippet,status',id=intent['video_id']).execute()['items']
        if records:
            if marker not in records[0]['snippet']['description'].splitlines():raise ValueError('Journal video ID mismatch')
            existing=records[0]
    if not existing:existing=publish.lookup(yt,playlist,marker)
    if intent:
        manifest=publish.download(key,folder)
        if manifest['marker']!=marker:raise ValueError('Archive metadata mismatch')
        if not existing:
            # An upload request may already have been accepted. No second insert.
            raise RuntimeError('Uncertain previous upload; no duplicate insert. Check YouTube uploads or wait for indexing.')
        vid=existing['id']
        intent['video_id']=vid;checkpoint(h)
    else:
        if existing:raise ValueError('Existing video without upload journal; refusing duplicate')
        manifest=build_daily(h,key,folder) if kind=='daily' else build_weekly(h,key,folder)
        publish.archive(key,folder)
        # Validate GitHub archive bytes before writing durable intent.
        verify=folder.parent/(folder.name+'_verify');publish.download(key,verify)
        h['intents'][key]={'topic_id':manifest.get('topic_id'),'created':today(),'state':'requested'}
        checkpoint(h)  # must push successfully BEFORE any upload
        intent=h['intents'][key]
        vid=publish.upload(yt,manifest,folder/'episode.mp4')
        intent['video_id']=vid;checkpoint(h)
    try:publish.verify_finish(yt,vid,folder/'thumbnail.jpg',allow_republish=intent.get('state')=='rollback')
    except publish.FinishError as e:
        if e.rolled_back:intent['state']='rollback'
        checkpoint(h);raise
    item={'key':key,'date':manifest['date'],'video_id':vid,'duration':manifest['duration'],'title':manifest['title']}
    if kind=='daily':item['topic_id']=manifest['topic_id'];item['kind']=manifest['kind']
    else:item['episode_keys']=manifest['episode_keys']
    completed.append(item);h['intents'].pop(key,None);checkpoint(h)
    print('Verified Public:',vid)
def prune(h):
    # GitHub Releases are temporary weekly compilation archive, not indefinite video hosting.
    # Retain uncompiled last 35 days and any unresolved intent; old published material remains on YouTube.
    cutoff=(datetime.date.fromisoformat(today())-datetime.timedelta(days=35)).isoformat()
    for x in h['episodes']+h['compilations']:
        if x['date']<cutoff and x['key'] not in h['intents'] and not x.get('archive_pruned'):
            try:
                if publish.release_exists(x['key']):publish.gh(['release','delete',x['key'],'--yes','--cleanup-tag'])
                x['archive_pruned']=True
            except Exception:print('Archive cleanup deferred.')
def main():
    load_dotenv(ROOT/'.env')
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['daily','weekly','preflight']);args=p.parse_args()
    require('GEMINI_API_KEY','GROQ_API_KEY','CLOUDFLARE_ACCOUNT_ID','CLOUDFLARE_API_TOKEN','GH_TOKEN','GITHUB_REPOSITORY')
    if os.getenv('PUBLISH_MODE','public') not in ('public','staged'):raise ValueError('Invalid publication mode')
    if args.mode=='preflight':
        yt,_=publish.youtube();print('OAuth and channel verified; no upload performed.')
        # Only checks provider reachability through harmless JSON calls, plus real multilingual TTS.
        from kids.providers import gemini,groq
        assert gemini('Return only JSON {"ok":true}').get('ok') is True
        print('Gemini text endpoint verified.')
        try:
            assert groq('Return only JSON {"ok":true}').get('ok') is True
            print('Groq text endpoint verified.')
        except RuntimeError as e:
            if str(e)!='Provider HTTP 403':raise
            print('Groq unavailable (HTTP 403); Gemini fallback remains active.')
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            from kids.audio import speech
            for lang,s in [('en','A bright blue circle is round.'),('ta','இது ஒரு அழகான நீல வட்டம்.')]:
                asyncio.run(speech(s,lang,Path(t)/f'{lang}.wav',0))
        print('Offline neural Tamil and English speech and measured utterance timings verified.')
        from kids.curriculum import catalog
        from kids.providers import illustration
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            print('Cloudflare approved image:',illustration(next(catalog('rhyme')),Path(t)/'art.jpg'))
        return
    if os.getenv('GITHUB_ACTIONS')!='true':raise ValueError('Publishing must run on GitHub Actions with durable journal; use preflight locally')
    h=load(HISTORY)
    date=datetime.date.fromisoformat(today()); iso=date.isocalendar()
    key=f'day-{date}' if args.mode=='daily' else f'week-{iso.year}-{iso.week:02}'
    folder=ROOT/'work'/key;folder.parent.mkdir(exist_ok=True)
    h['runs'].append({'key':key,'status':'started','at':datetime.datetime.now(datetime.timezone.utc).isoformat()});h['runs']=h['runs'][-100:];checkpoint(h)
    try:
        process(h,key,args.mode,folder)
        prune(h);h['runs'][-1]['status']='success'
    except Exception as e:
        h['runs'][-1]['status']='failed';h['runs'][-1]['error']=safe_error(e);print('FAIL CLOSED:',safe_error(e));raise
    finally:checkpoint(h)
if __name__=='__main__':main()
