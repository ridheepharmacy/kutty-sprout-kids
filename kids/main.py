"""Entrypoint for scheduled render, QA, archive, public upload and recovery."""
import argparse,asyncio,datetime,json,os,shutil,time
from pathlib import Path
from dotenv import load_dotenv
from kids.common import ROOT,HISTORY,today,load,atomic,checkpoint,require,run,safe_error,digest,duration
from kids.curriculum import select
from kids.language import language_for_day,choose_weekly
from kids.story import story_title

def choose_story_weekly(h):
    return choose_weekly({**h,'episodes':[e for e in h['episodes'] if e.get('format')=='sprouty_story_v1']})

def choose_explainer_weekly(h):
    return choose_weekly({**h,'episodes':[e for e in h['episodes'] if e.get('format')=='curiosity_explainer_v2']})
from kids.providers import script,illustration
from kids.explainer import build_daily
from kids.audio import build_audio
from kids.visuals import render,centered,rect
from kids.qa import prepublish
from kids import publish
from PIL import Image,ImageDraw,ImageOps
def metadata(topic,key,kind='daily',chapters=None,language=None):
    language=language or (topic or {}).get('language')
    if language not in ('en','ta'): raise ValueError('Publication language required')
    ta=language=='ta'
    if kind=='daily':
        name=story_title(topic) if topic.get('story') else topic[language]
        suffix=('குட்டி கதை' if ta else 'Story for Kids') if topic.get('story') else ({'rhyme':'குழந்தைப் பாடல்','learning':'கற்றல்','craft':'வரைதல்'} if ta else {'rhyme':'Kids Rhyme','learning':'Kids Learning','craft':'Kids Drawing'})[topic['kind']]
        title=f"{name} | {suffix}"
        if len(title)>95:title=f"{suffix} | {'குட்டி ஸ்பிரவுட் கிட்ஸ்' if ta else 'KuttySprout Kids'}"
        desc=(f"இன்றைய பயிற்சி: {name}.\nஎளிய தமிழ் உரை, அசைவுப் படங்கள் மற்றும் மகிழ்ச்சியான பயிற்சி. மூன்று முதல் ஆறு வயதுக் குழந்தைகளுக்காக." if ta else f"Today's activity: {name}.\nLearn through clear English narration, original animated examples and gentle practice. For ages three to six.")
        tags=([name,suffix,'குழந்தைகளுக்கான தமிழ்','தமிழ் கல்வி','குட்டி ஸ்பிரவுட் கிட்ஸ்'] if ta else [name,suffix,'preschool English','early learning','KuttySprout Kids'])
        if topic.get('story'):
            desc=(f'ஸ்ப்ரூட்டியோட சின்ன அட்வென்ச்சர்: {topic["ta"]}. கதை, டாங்லிஷ் கலந்த இயல்பான தமிழ் பேச்சு, அசைவுப் படங்கள், ஜாலியான கேள்விகள். மூன்று முதல் ஆறு வயசு குட்டீஸுக்கு.' if ta else f'Join Sprouty on a little story adventure about {topic["en"]}. A playful mystery, animated discovery and a happy ending for ages three to six.')
    else:
        title='ஐந்து குட்டி அறிவியல் கதைகள்' if ta else '5 Amazing Science Discoveries | Weekly Compilation'
        desc=('ஐந்து குட்டி அறிவியல் கதைகள். இயல்பான தமிழ் பேச்சு, கொஞ்சம் டாங்லிஷ் கலந்து ஜாலியா கத்துக்கலாம்.\n\n' if ta else 'Five original animated science explainers in English for curious children.\n\n')+(chapters or '')
        tags=(['குழந்தைகளுக்கான தமிழ்','தமிழ் கற்றல்','வாராந்திரத் தொகுப்பு','குட்டி ஸ்பிரவுட் கிட்ஸ்'] if ta else ['English preschool compilation','kids learning','weekly preschool review','KuttySprout Kids'])
    marker=f'KuttySprout reference: {key}'
    credits=("Tamil voice: tinisoft Piper Rasa Female medium, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); trained on AI4Bharat Rasa (Praveen Srinivasa Varadhan, Ashwin Sankar, Giri Raju and Mitesh M. Khapra, INTERSPEECH 2024; https://huggingface.co/datasets/ai4bharat/Rasa). Voice model: https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium. Synthetic speech; audio timing and levels adapted." if ta else "English voice: Piper LJSpeech medium (Rhasspy, MIT model repository; public-domain LJSpeech corpus). Synthetic speech; audio timing and levels adapted.")
    if kind=='weekly' and not ta:credits='English voice: Kokoro-82M v1.0, af_heart (Apache-2.0; https://huggingface.co/hexgrad/Kokoro-82M); kokoro-onnx (MIT). Synthetic speech; timing and levels adapted.'
    desc+=('\n\nஅசல் அசைவுப் படங்கள், செயற்கை நுண்ணறிவு உதவியுடன் உருவாக்கப்பட்ட உரை மற்றும் குரல். பின்னணி இசை இல்லை.' if ta else '\n\nOriginal procedural animation, AI-assisted script and narration, selected decorative illustration. No background music.')
    desc+='\n\n'+marker+'\nNarration credits: '+credits
    return {'title':title,'description':desc,'tags':tags,'marker':marker,'language':language}

def build_legacy_daily(h,key,folder):
    kind=('rhyme','learning','craft')[len(h['episodes'])%3]
    language=language_for_day(key)
    topic={**select(h,kind,language), "language":language, "story":True}
    print("Episode language:",language)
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
            manifest={**metadata(topic,key),'key':key,'date':today(),'topic_id':topic['id'],'kind':kind,'format':'sprouty_story_v1','topic_en':topic['en'],'topic_ta':topic['ta'],'duration':qa['duration'],'visual_source':'cloudflare+procedural' if got else 'procedural-original','script_provider':provider,'script_sha256':__import__('hashlib').sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()}
            atomic(folder/'qa.json',qa);atomic(folder/'manifest.json',manifest)
            return manifest
        except Exception as e:
            last=e;print(f'Attempt {attempt+1} failed: {safe_error(e)}');time.sleep(10)
    raise RuntimeError('All three production attempts failed; no upload') from None
def stamp(seconds):
    s=int(seconds);return f'{s//60:02d}:{s%60:02d}'
def build_weekly(h,key,folder):
    choice=choose_explainer_weekly(h)
    if not choice:raise ValueError('Need five previously uncompiled episodes in a single language')
    language,selected=choice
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
                if m.get('format')!='curiosity_explainer_v2' or m.get('language')!=language or q['caption_samples']!={l:12 if l==language else 0 for l in ('en','ta')}:raise ValueError('Source single-language caption gate missing')
                chapter.append(f'{stamp(offset)} {m["topic_"+language]}')
                p=sub/'episode.mp4';paths.append(p);thumbs.append(sub/'thumbnail.jpg');offset+=duration(p)
            listing=folder/'concat.txt';listing.write_text(''.join(f"file '{p.resolve()}'\n" for p in paths))
            out=folder/'episode.mp4'
            run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',listing,'-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:a','aac','-b:a','128k','-ar','48000','-ac','2','-movflags','+faststart',out])
            im=Image.new('RGB',(1280,720),'#FFF4D7');d=ImageDraw.Draw(im)
            centered(d,'ஐந்து அறிவியல் கதைகள்' if language=='ta' else '5 Amazing Science Discoveries',(640,66),1160,52)
            centered(d,'தமிழ் தொகுப்பு' if language=='ta' else 'English Compilation',(640,128),1160,45,'#3C9B73')
            for i,p in enumerate(thumbs):
                box=ImageOps.fit(Image.open(p).convert('RGB'),(206,366))
                x=54+i*242;y=175
                im.paste(box,(x,y))
            centered(d,'குட்டி ஸ்பிரவுட் கிட்ஸ் - வாரப் பயிற்சி' if language=='ta' else 'KuttySprout Kids - Weekly Review',(640,668),1140,35)
            im.save(folder/'thumbnail.jpg','JPEG',quality=89)
            qa=prepublish(out,folder/'thumbnail.jpg','weekly',portrait=True)
            manifest={**metadata(None,key,'weekly','\n'.join(chapter),language=language),'key':key,'date':today(),'kind':'weekly','episode_keys':[x['key'] for x in selected],'duration':qa['duration']}
            atomic(folder/'qa.json',qa);atomic(folder/'manifest.json',manifest)
            return manifest
        except Exception as e:
            print(f'Compilation attempt {attempt+1} failed: {safe_error(e)}');time.sleep(10)
    raise RuntimeError('Three compilation attempts failed; no upload')
def process(h,key,kind,folder):
    completed=h['episodes'] if kind=='daily' else h['compilations']
    if any(x['key']==key for x in completed):print('Already published today/this week; no duplicate.');return
    intent=h['intents'].get(key)
    if kind=='weekly' and not intent and not choose_explainer_weekly(h):
        print('Waiting for five unused portrait explainer episodes in one language; no mixed-language compilation.');return
    yt,playlist=publish.youtube()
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
        if kind=='daily':
            manifest['date']=key.removeprefix('day-').removesuffix('-extra')
            atomic(folder/'manifest.json',manifest)
        publish.archive(key,folder)
        # Validate GitHub archive bytes before writing durable intent.
        verify=folder.parent/(folder.name+'_verify');publish.download(key,verify)
        h['intents'][key]={'topic_id':manifest.get('topic_id'),'language':manifest.get('language'),'created':today(),'state':'requested'}
        checkpoint(h)  # must push successfully BEFORE any upload
        intent=h['intents'][key]
        vid=publish.upload(yt,manifest,folder/'episode.mp4')
        intent['video_id']=vid;checkpoint(h)
    try:publish.verify_finish(yt,vid,folder/'thumbnail.jpg',allow_republish=intent.get('state')=='rollback')
    except publish.FinishError as e:
        if e.rolled_back:intent['state']='rollback'
        checkpoint(h);raise
    item={'key':key,'date':manifest['date'],'video_id':vid,'duration':manifest['duration'],'title':manifest['title']}
    if manifest.get('language') in ('en','ta'):item['language']=manifest['language']
    if kind=='daily':
        item['topic_id']=manifest['topic_id'];item['kind']=manifest['kind']
        if manifest.get('format'):item['format']=manifest['format']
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
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['daily','weekly','preflight']);p.add_argument('--episode-date',type=datetime.date.fromisoformat,help='Publish the selected daily date (today or tomorrow, IST)');args=p.parse_args()
    if args.episode_date and args.mode!='daily':p.error('--episode-date is only for daily publication')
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
    current_date=datetime.date.fromisoformat(today())
    date=args.episode_date or current_date
    if date not in (current_date,current_date+datetime.timedelta(days=1)):p.error('Daily episode date must be today or tomorrow (IST)')
    iso=date.isocalendar()
    key=f'day-{date}' if args.mode=='daily' else f'week-{iso.year}-{iso.week:02}'
    # One additional episode requested for 30 December because its original
    # Tamil gears episode was published early on 29 December. Preserve the
    # original video ID, marker, archive and journal; both daily retries use
    # this same extra key and become no-ops after verified publication.
    if args.mode=='daily' and date==datetime.date(2026,12,30) and any(e.get('key')==key and e.get('video_id')=='u1orLDNp8sE' for e in h['episodes']):
        key+='-extra'
    folder=ROOT/'work'/key;folder.parent.mkdir(exist_ok=True)
    h['runs'].append({'key':key,'status':'started','at':datetime.datetime.now(datetime.timezone.utc).isoformat()});h['runs']=h['runs'][-100:];checkpoint(h)
    try:
        process(h,key,args.mode,folder)
        prune(h);h['runs'][-1]['status']='success'
    except Exception as e:
        h['runs'][-1]['status']='failed';h['runs'][-1]['error']=safe_error(e);print('FAIL CLOSED:',safe_error(e));raise
    finally:checkpoint(h)
if __name__=='__main__':main()
