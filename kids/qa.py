"""Fail-closed technical QA. This does not certify human educational quality."""
import json,re,subprocess,math
from pathlib import Path
from PIL import Image,ImageStat
import numpy as np
from kids.common import probe,duration,digest,run
from kids.visuals import font,tamil,caption_tile,W,H
from fontTools.ttLib import TTFont
from functools import lru_cache
@lru_cache(maxsize=2)
def glyphs(ta):
    return TTFont(font(31,ta).path).getBestCmap()
def check_text(s):
    for ch in s:
        if ch.isspace(): continue
        if ord(ch) not in glyphs(tamil(s)):raise ValueError('Missing glyph in caption font')
def thumb_check(path,portrait=False):
    with Image.open(path) as im:
        im.load()
        if im.size!=((720,1280) if portrait else (1280,720)) or im.mode!='RGB':raise ValueError('Thumbnail dimensions or colour')
        if min(ImageStat.Stat(im).stddev)<12 or Path(path).stat().st_size>2*1024*1024:raise ValueError('Blank or oversized thumbnail')
def sample_frame(video,t,width=W,height=H):
    cmd=['ffmpeg','-v','error','-ss',str(max(0,t)),'-i',str(video),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    raw=subprocess.check_output(cmd)
    if len(raw)!=width*height*3:raise ValueError('Cannot decode inspected frame')
    return np.frombuffer(raw,np.uint8).reshape(height,width,3)
def prepublish(video,thumb,kind,scenes=None,portrait=False):
    p=probe(video); d=float(p['format']['duration']); low,high=((36,105) if kind=='daily' else (180,525)) if portrait else ((120,180) if kind=='daily' else (600,900))
    width,height=(720,1280) if portrait else (1280,720)
    if not low<=d<=high:raise ValueError(f'Unexpected duration {d:.2f}')
    v=next((s for s in p['streams'] if s['codec_type']=='video'),None);a=next((s for s in p['streams'] if s['codec_type']=='audio'),None)
    if not v or not a or v['width']!=width or v['height']!=height or v['codec_name']!='h264' or a['codec_name']!='aac':raise ValueError('Invalid media streams')
    if abs(float(v.get('duration',d))-float(a.get('duration',d)))>0.7:raise ValueError('Audio/video duration mismatch')
    thumb_check(thumb,portrait=portrait and kind=='daily')
    # Decode every frame and audio sample; FFmpeg exits on hard decode errors.
    proc=subprocess.run(['ffmpeg','-hide_banner','-v','info','-xerror','-i',str(video),'-vf','blackdetect=d=0:pix_th=0.10:pic_th=0.90','-af','silencedetect=n=-48dB:d=2.5,ebur128=peak=true','-f','null','-'],capture_output=True,text=True,timeout=800)
    if proc.returncode:raise ValueError('Media decode failed')
    if 'black_start:' in proc.stderr:raise ValueError('Black frames detected')
    if 'silence_start:' in proc.stderr:raise ValueError('Extended silence detected')
    loud=re.findall(r'I:\s*(-?[\d.]+)\s+LUFS',proc.stderr)
    peaks=re.findall(r'Peak:\s*(-?[\d.]+)\s+dBFS',proc.stderr)
    if not loud or not -20<=float(loud[-1])<=-12 or not peaks or float(peaks[-1])>-.2:raise ValueError('Loudness or peak outside target')
    # Continuous motion gate: downsample at 1 fps, require change in each rolling 5 sec.
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(video),'-vf','fps=1,scale=160:90','-f','rawvideo','-pix_fmt','rgb24','-'],timeout=800)
    samples=np.frombuffer(raw,np.uint8).reshape(-1,90,160,3).astype(np.int16)
    if len(samples)<low-2:raise ValueError('Insufficient decoded frames')
    delta=np.mean(np.abs(np.diff(samples,axis=0)),axis=(1,2,3))
    if any(np.max(delta[i:i+4])<.12 for i in range(0,max(0,len(delta)-4))):raise ValueError('Frozen visual region')
    if portrait:
        # Isolate the actual demonstration from titles, progress and captions.
        center=samples[:,23:68,:,:]
        central=np.mean(np.abs(np.diff(center,axis=0)),axis=(1,2,3))
        if any(np.max(central[i:i+4])<.10 for i in range(max(0,len(central)-4))):raise ValueError('Frozen explainer mechanism')
    checked={'en':0,'ta':0}
    if kind=='daily':
        if not scenes or len(scenes)!=(6 if portrait else 10):raise ValueError('Missing caption timeline')
        from kids.language import check_language_text
        language=scenes[0].get('language')
        if language and language not in ('en','ta'):raise ValueError('Unknown episode language')
        for s in scenes:
            if language:
                cues=s['cues']
                if s.get('language')!=language or len(cues)!=2 or [c['line'] for c in cues]!=s['lines'] or any(c['lang']!=language or c['end']-c['start']<.12 for c in cues):
                    raise ValueError('Mixed-language episode or missing utterance caption')
                for cue in cues:check_language_text(cue['line'],language)
            else:
                cues=[]
                for lang in ('en','ta'):
                    if s.get('language'):raise ValueError('Mixed legacy and selected-language scenes')
                    words=[c for c in s['cues'] if c['lang']==lang and c['end']-c['start']>=.12]
                    if not words:raise ValueError('Missing language captions')
                    cues.append(max(words,key=lambda x:x['end']-x['start']))
            for cue in cues:
                check_text(cue['line'])
                if portrait:
                    from kids.explainer_visuals import caption,CAP
                    x,y,x2,y2=CAP
                    actual=sample_frame(video,s['start']+(cue['start']+cue['end'])/2,width,height)[y+8:y2-8,x+8:x2-8]
                    expected=np.asarray(caption(cue))[8:-8,8:-8]
                else:
                    actual=sample_frame(video,s['start']+(cue['start']+cue['end'])/2)[608:700,78:1202]
                    expected=np.array(caption_tile(cue).convert('RGB'))[14:106,18:1142]
                diff=np.mean(np.abs(actual.astype(np.int16)-expected.astype(np.int16)))
                textmask=np.max(expected,axis=-1)>170
                if textmask.sum()<150 or diff>15 or np.mean(np.abs(actual[textmask].astype(np.int16)-expected[textmask].astype(np.int16)))>65:raise ValueError('Rendered caption differs from intended text')
                checked[cue['lang']]+=1
        if language and checked!={lang:(12 if portrait else 20) if lang==language else 0 for lang in ('en','ta')}:raise ValueError('Selected-language caption gate incomplete')
    return {'duration':d,'integrated_lufs':float(loud[-1]),'peak_dbfs':float(peaks[-1]),'caption_samples':checked,'sha256':digest(video),'thumbnail_sha256':digest(thumb),'motion_min_window':float(min(np.max(delta[i:i+4]) for i in range(len(delta)-4)))}