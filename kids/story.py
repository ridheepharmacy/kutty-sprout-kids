"""Original Sprouty story format; Tamil code-switch words are phonetic Tamil script."""
import re
NAME={'ta':'ஸ்ப்ரூட்டி','en':'Sprouty'}
LOANWORDS=('ரெடி','கேம்','சூப்பர்','ஐடியா','மிஷன்','சர்ப்ரைஸ்','ஹெல்ப்','கலர்','ஷேப்','ட்ரை','ஓகே','ட்ராயிங்','பேப்பர்','கிரேயான்','ஹாப்பி','வாவ்','ஹேய்','ஹாய்','சாலஞ்ச்','நம்பர்','டீம்')
COLLOQUIAL=('இன்னைக்கு','இப்போ','நம்ம','பாரு','பாருங்க','போற','வருது','வந்துட','பண்ண','ரொம்ப','என்ன','இங்க','அடடா','சரியா','வாங்க','இருக்கு','தெரியுதா','நெனச்ச','சொல்லு','சொல்லுங்க','கிடைச்ச','ஆச்சு','அப்புறம்','முடிச்ச','கொஞ்சம்','பாக்கலாம்','கண்டுபிடிக்கலாம்')
ALIASES={'Red':'ரெட்','Blue':'ப்ளூ','Yellow':'யெல்லோ','Green':'கிரீன்','Orange':'ஆரஞ்சு','Purple':'பர்ப்பிள்','Pink':'பிங்க்','Brown':'பிரவுன்','Circle':'சர்க்கிள்','Square':'ஸ்கொயர்','Triangle':'ட்ரையாங்கிள்','Rectangle':'ரெக்டாங்கிள்','Star':'ஸ்டார்','Heart':'ஹார்ட்'}
def spoken_label(en,ta,lang):
    return ALIASES.get(en,ta) if lang=='ta' else en
def story_title(topic):
    ta=topic['language']=='ta'
    name=NAME[topic['language']]
    kind=topic['kind']; mode=topic.get('mode')
    if kind=='learning':
        if mode=='count':
            shape=spoken_label(*topic['shape'][:2],topic['language'])
            return f'{name}யோட {topic["n"]} {shape} சாலஞ்ச்' if ta else f'Sprouty Counts {topic["n"]} {shape} Shapes'
        if mode in ('color','shape','animals'):
            pair=topic[{'color':'colors','shape':'shapes','animals':'animals'}[mode]]
            a,b=[spoken_label(x[0],x[1],topic['language']) for x in pair]
            return f'{name}யோட மிஸ்டரி: {a} ஆ, {b} ஆ?' if ta else f'Sprouty and the {a} or {b} Mystery'
        return f'Sprouty and the Letter {topic["letter"]} Mystery'
    if kind=='rhyme':
        return f'{name}யோட கதை: {topic["ta"]}' if ta else f'Sprouty and the {topic["animal"][0]} in the {topic["place"][0]}: {topic["action"][0]}'
    return f'{name}யோட ட்ராயிங்: {topic["ta"].replace(" வரைவோம்","")}' if ta else f'Sprouty’s Drawing Adventure: {topic["en"].removeprefix("Draw ")}'
def story_beats(topic):
    from kids.curriculum import plan
    base=plan(topic)
    if topic['kind']=='rhyme':
        beats=['Cold open: Sprouty sees the first animal in the pretend setting; a small emotional puzzle or question.','Sprouty notices what the single animal needs or hopes for.','A second same-type animal arrives; show a friendly greeting.','The friends decide together how to tackle the gentle challenge.','The moving star represents a helpful idea or act of friendship.','They take turns, visibly moving forward.','They try the idea together; invite a simple prediction.','Resolve the puzzle with their repeated gentle movement.','A heart shows the learned value; celebrate the kind action.','A satisfying warm ending, no lesson-list or call to action.']
    elif topic['kind']=='craft':
        beats=['Cold open: Sprouty has a small goal and wants to make this pictured drawing; ask a friendly question.']
        for i,scene in enumerate(base[1:-1],1):
            if scene['role']=='materials':
                beats.append('Sprouty gets paper and crayons ready for the drawing.')
            elif scene['role'].startswith('step'):
                beats.append('Advance the adventure through the exact shown drawing addition. Sprouty tries one small step toward the goal. No other material or object.')
            elif scene['role']=='finish':
                beats.append('The drawing is complete; Sprouty is delighted that the goal is almost solved.')
            elif scene['role']=='practice':
                beats.append('Sprouty asks a gentle question about the finished drawing; invite a guess.')
            else:
                beats.append('Answer the question and celebrate the achieved goal, with only visible drawing facts.')
        beats.append('Resolve Sprouty’s drawing adventure happily and recap the exact visible result.')
    else:
        beats=['Cold open: Sprouty has a little mystery to solve using the exact objects shown; ask a question right away.','Sprouty notices the relevant objects and explains the real goal in a playful way.','Sprouty has a curious discovery; name the visible concept accurately.','Sprouty considers the choices or counting strategy. A tentative question is fine, never state a wrong fact as true.','Sprouty tries a useful idea using the visible objects; invite a simple response.','Sprouty makes another step toward solving the mystery, with accurate visual facts.','A real prediction question; let the child guess using the visible objects.','Reveal the right answer and solve the original mystery.','Celebrate the discovery naturally and recap what helped.','Finish the same story with a happy resolution, not a classroom summary or call to action.']
    assert len(base)==len(beats)==10
    return [{**s,'story_beat':b} for s,b in zip(base,beats)]
def validate_story(data,topic):
    lang=topic['language']
    texts=[' '.join(s['lines']) for s in data['scenes']]
    whole=' '.join(texts)
    if sum(NAME[lang].lower() in x.lower() for x in texts)<3:
        raise ValueError('Recurring character is missing from story')
    if '?' not in texts[0] or sum('?' in x for x in texts)<2:
        raise ValueError('Missing immediate story hook and guessing moment')
    if lang=='ta':
        if sum(word in whole for word in LOANWORDS)<2:
            raise ValueError('Tamil story needs familiar spoken Tanglish loanwords')
        if sum(word in whole for word in COLLOQUIAL)<3:
            raise ValueError('Tamil story needs colloquial spoken phrasing')
    return data
def generate_story(topic,provider):
    from kids.providers import call_provider,validate_single_script,gemini
    import json
    ta=topic['language']=='ta'
    language='colloquial spoken Tamil with moderate Tanglish' if ta else 'natural conversational English'
    spec={'topic':topic,'scenes':story_beats(topic),'character':NAME[topic['language']],'visual_character':'Friendly original little green seed-sprout character. Animated expressions and pointing. No other unlisted physical props.'}
    tamil_rule="""Write the way a warm Tamil-speaking parent in present-day Tamil Nadu naturally talks to a 3-6 year old. Not formal literary or textbook Tamil. Use everyday phrases such as இன்னைக்கு, இப்போ, நம்ம, பாரு, பாக்கலாம், என்ன ஆச்சு, இங்க, ரொம்ப, போறோம், பண்ணலாம், வாங்க, இருக்கு, சரியா. Sprinkle familiar English loanwords where natural, at least two different ones across the episode, e.g. ரெடி, கேம், சூப்பர், ஐடியா, கலர், ஷேப், ட்ரை, ஓகே, சாலஞ்ச், வாவ். Use Tamil SCRIPT even for code-switched English sounds (Tamil Piper voice and font); do not use Latin letters. Keep Tamil dominant, no English translation or parallel sentences. Use the exact character name ஸ்ப்ரூட்டி in at least three separate scenes. Example style only, not reusable script: ஹேய் குட்டீஸ், ஸ்ப்ரூட்டிக்கு இன்னைக்கு ஒரு சின்ன கேம் இருக்கு! நம்ம ரெடியா? Use spoken Tamil 9-13 words per utterance (shorter filler lines are not allowed); write proper punctuation for lively natural pauses.""" if ta else """Write like a warm picture-book storyteller, using lively short spoken English, contractions, simple playful exclamations and questions. No Tamil or bilingual translations. Use the exact character name Sprouty in at least three separate scenes. Each utterance should be 12-16 words."""
    prompt=f"""You are an experienced preschool story writer. Write a delightful original tiny adventure for ages 3-6 in {language}. {tamil_rule}
Make children care about what happens next, not merely repeat facts. Start immediately with a hook and a question in the first scene. There is a small safe relatable problem or mystery, a genuine goal, attempts and a discovery, a prediction question, a satisfying answer and happy ending. Sprouty is the familiar original protagonist. Maintain a continuous plot across ALL ten scenes. Use the provided chronological story beats and exact visual constraints; no claim that unlisted props, people or objects are actually visible. You may make the premise imaginative in the narration but the answer must use the displayed objects. Keep it kind, gentle, fun, and accurate. No frightening stakes, violence, advertising, personal-data requests, existing copyrighted stories, songs or characters, unsafe advice or false statements. No stage directions, lists, placeholders, redundant lecture or generic praise every scene. The drawing steps and displayed quantities/concepts must stay precise. Avoid mentioning other countable objects or numbers in count episodes. For animal episodes, avoid unverified real-world habitat/diet facts.
Return ONLY JSON object {{"scenes":[{{"role":"exact supplied role","lines":["first spoken utterance","second distinct spoken utterance"]}}]}}. Exactly 10 scenes, exactly two distinct coherent utterances in each, in the supplied roles and order. At least one question mark in scene 1 and at least one later guessing question. Two utterances should be natural dialogue/story narration with no speaker label and each fit a two-line caption. Specification: """+json.dumps(spec,ensure_ascii=False)
    schema={'type':'OBJECT','properties':{'scenes':{'type':'ARRAY','minItems':10,'maxItems':10,'items':{'type':'OBJECT','properties':{'role':{'type':'STRING'},'lines':{'type':'ARRAY','minItems':2,'maxItems':2,'items':{'type':'STRING'}}},'required':['role','lines']}}},'required':['scenes']}
    if provider=='gemini':
        try:raw=gemini(prompt,schema=schema)
        except RuntimeError as e:
            if str(e)!='Provider HTTP 400':raise
            raw=call_provider(provider,prompt)
    else:raw=call_provider(provider,prompt)
    data=validate_story(validate_single_script(raw,topic),topic)
    reviewer='groq' if provider=='gemini' else 'gemini'
    review=f"""Review this exact children's story as a fluent preschool editor. Approve ONLY if it is engaging, age-appropriate, original, with a continuous clear storyline (immediate question, relatable goal, attempts, discovery/guess, satisfying resolution), consistent character, safe, no promotional/unsafe content, and factual against the exact supplied visual facts and roles. Avoid claims unlisted objects are visible, or incorrect drawing/counting/animal facts. Two coherent utterances each scene. Language: {language}. For Tamil, natural informal present-day Tamil Nadu speech is REQUIRED, moderate familiar English words written phonetically in Tamil script are encouraged. Reject literary/formal lecture or literal translation, unnatural word order, excessive English, any Latin letters, or a parallel second-language version. For English, reject Tamil/mixed-language words. Do not require the imagined premise itself to be depicted if it is clearly a story, but all claims about the education visuals must be accurate. Return only JSON {{"approved":true/false,"reasons":["..."]}}. Data: """+json.dumps({'spec':spec,'script':data},ensure_ascii=False)
    try: result=call_provider(reviewer,review)
    except Exception:result=call_provider(provider,review)
    if result.get('approved') is not True:raise ValueError('Story editorial gate rejected script')
    return data

def story_scene(im,topic,s,t,thumb=False):
    """Place the original animated learning art inside a picture-book adventure set."""
    from PIL import Image,ImageDraw
    from kids.visuals import centered,rect,shape,INK,GREEN
    import math
    # Existing illustration is retained and resized with safe margins, no new factual props.
    subject=im.crop((90,200,1190,570)).resize((812,273),Image.Resampling.LANCZOS)
    lang=topic['language'];ta=lang=='ta';i=s['index']
    chapters=(0,0,1,1,2,2,3,3,4,4)
    ch=chapters[i]
    stage_en=('What happened?','Let’s find out','Try an idea','Guess the answer','We did it!')
    stage_ta=('என்ன ஆச்சு?','பாக்கலாம்!','ஒரு ஐடியா!','கெஸ் பண்ணலாமா?','சூப்பர்!')
    stage=(stage_ta if ta else stage_en)[ch]
    colors=('#FFF0CA','#DBF3ED','#F3E8FD','#DAEDFF','#FFE1D5')
    accent=('#DF9C42','#66A992','#9D80C4','#5488BB','#DD9579')[ch]
    d=ImageDraw.Draw(im)
    rect(d,(35,24,1245,146),'#FFFFFF',28)
    centered(d,story_title(topic),(640,60),1145,40,INK)
    centered(d,stage,(640,113),1115,34,GREEN)
    rect(d,(73,166,1207,579),colors[ch],33)
    rect(d,(343,209,1182,556),'#FFFEF8',25)
    im.paste(subject,(357,251));d=ImageDraw.Draw(im)
    # Story beat progress along the stage, not inside the educational counting panel.
    for j in range(5):
        x=373+j*34
        d.rounded_rectangle((x,226,x+24,235),4,fill=accent if j<=ch else '#E3E7EA')
    # Sprouty is an original seed-sprout mascot, changing expressions and pointing
    # with the story. It is separated from the objects being counted.
    x=205+8*math.sin(t*1.4);y=360+9*math.sin(t*2.1+i*.7)
    d.ellipse((102,491,302,530),fill='#ADC7B2')
    d.line((x-62,y+28,x-94,y+67),fill=INK,width=12)
    d.line((x+61,y+22,x+106+9*math.sin(t*2.3),y-30+8*math.cos(t*2)),fill=INK,width=12)
    d.ellipse((x-103,y+57,x-85,y+75),fill='#F5CF83',outline=INK,width=3)
    d.ellipse((x+96+9*math.sin(t*2.3),y-40+8*math.cos(t*2),x+116+9*math.sin(t*2.3),y-20+8*math.cos(t*2)),fill='#F5CF83',outline=INK,width=3)
    for off in (-35,35):
        d.line((x+off,y+72,x+off+4,y+118),fill=INK,width=12)
        d.ellipse((x+off-24,y+111,x+off+24,y+137),fill='#FFB864',outline=INK,width=4)
    d.ellipse((x-73,y-69,x+73,y+83),fill='#75B979',outline='#315B53',width=5)
    d.ellipse((x-58,y-58,x+38,y+58),fill='#92D196')
    d.line((x,y-66,x,y-104),fill='#315B53',width=6)
    sway=math.sin(t*2.5)*4
    d.ellipse((x-61,y-124-sway,x-1,y-90),fill='#4C9D6C',outline='#315B53',width=3)
    d.ellipse((x+1,y-136+sway,x+65,y-93),fill='#85D37F',outline='#315B53',width=3)
    blink=(t%4.4)<.13
    for off in (-27,27):
        if blink:d.line((x+off-11,y-9,x+off+11,y-9),fill=INK,width=4)
        else:
            d.ellipse((x+off-12,y-24,x+off+12,y+4),fill='white',outline=INK,width=3)
            d.ellipse((x+off-4,y-18,x+off+6,y-3),fill=INK)
        d.ellipse((x+off-16,y+12,x+off+15,y+23),fill='#F5A9A5')
    talking=not thumb and any(c['start']<=t<c['end'] for c in s['cues'])
    if ch==0 or (talking and math.sin(t*11)>.1):
        d.ellipse((x-12,y+20,x+12,y+42),fill=INK)
    elif ch==3:
        d.arc((x-21,y+18,x+21,y+43),180,360,fill=INK,width=4)
    else:
        d.arc((x-24,y+13,x+24,y+46),0,180,fill=INK,width=5)
    # Expressive little question/idea bubble; no extra objects in count card.
    d.ellipse((243,211,312,280),fill='white',outline=accent,width=4)
    centered(d,'?' if ch in (0,3) else '!' if ch in (1,2) else '✓',(277,245),50,35,INK)
    rect(d,(95,540,315,570),'#FFFFFF',12)
    centered(d,NAME[lang],(205,555),205,25,INK)
    return im
