import os,json,urllib.request,urllib.error,base64,time,re,hashlib
from pathlib import Path
from PIL import Image,ImageStat,ImageOps
from kids.curriculum import plan
def request(url,body,key,header='Authorization',timeout=100):
    h={'Content-Type':'application/json','Accept':'application/json',header:key}
    req=urllib.request.Request(url,data=json.dumps(body,ensure_ascii=False).encode(),headers=h,method='POST')
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response: return response.read(),response.headers.get('Content-Type','')
    except urllib.error.HTTPError as e: raise RuntimeError('Provider HTTP '+str(e.code)) from None
def gemini(prompt, image=None, schema=None):
    model=os.getenv('GEMINI_MODEL','gemini-3.1-flash-lite')
    parts=[{'text':prompt}]
    if image is not None: parts.append({'inlineData':{'mimeType':'image/jpeg','data':base64.b64encode(image).decode()}})
    body={'contents':[{'role':'user','parts':parts}],'generationConfig':{'responseMimeType':'application/json','temperature':0.65,'maxOutputTokens':7000}}
    if schema is not None:body['generationConfig']['responseSchema']=schema
    raw,_=request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',body,os.environ['GEMINI_API_KEY'],'x-goog-api-key')
    data=json.loads(raw)
    texts=[p['text'] for p in data['candidates'][0]['content']['parts'] if 'text' in p and not p.get('thought')]
    return json.loads(''.join(texts))
def groq(prompt):
    model=os.getenv('GROQ_MODEL','openai/gpt-oss-120b')
    body={'model':model,'messages':[{'role':'user','content':prompt}],'response_format':{'type':'json_object'},'temperature':0.55,'max_completion_tokens':6000}
    raw,_=request('https://api.groq.com/openai/v1/chat/completions',body,'Bearer '+os.environ['GROQ_API_KEY'])
    return json.loads(json.loads(raw)['choices'][0]['message']['content'])
def call_provider(name,prompt):
    return (gemini if name=='gemini' else groq)(prompt)
def validate_script(data,topic):
    if topic.get("language") in ("en","ta"):return validate_single_script(data,topic)
    if not isinstance(data,dict) or not isinstance(data.get('scenes'),list) or len(data['scenes'])!=10: raise ValueError('Expected ten scenes')
    expected=plan(topic); unique=set()
    for e,s in zip(expected,data['scenes']):
        if s.get('role')!=e['role']: raise ValueError('Scene roles out of order')
        for lang,patt,lo,hi in [('en',r'[A-Za-z]',7,21),('ta',r'[\u0B80-\u0BFF]',5,20)]:
            val=s.get(lang,'')
            if not isinstance(val,str) or not re.search(patt,val) or not lo<=len(val.split())<=hi or len(val)>220 or re.search(r'[<>\[\]{}\\\n\r]',val): raise ValueError('Invalid narration length or language')
            if 'http' in val.lower(): raise ValueError('Link in script')
        en=s['en'].lower()
        if re.search(r'\b(buy|subscribe|click|password|address|phone number|knife|scissors|fire|matches|gun|blood|sexy|kill|suicide|poison|choke)\b',en): raise ValueError('Prohibited language')
        key=(s['en'],s['ta'])
        if key in unique: raise ValueError('Duplicate scene')
        unique.add(key)
    return data
def validate_single_script(data,topic):
    from kids.language import check_language_text
    from kids.qa import check_text
    from kids.visuals import caption_tile
    lang=topic['language']
    if not isinstance(data,dict) or set(data)!={'scenes'} or not isinstance(data['scenes'],list) or len(data['scenes'])!=10:
        raise ValueError('Expected exactly ten single-language scenes')
    seen=set()
    for expected,scene in zip(plan(topic),data['scenes']):
        if not isinstance(scene,dict) or set(scene)!={'role','lines'} or scene['role']!=expected['role'] or not isinstance(scene['lines'],list) or len(scene['lines'])!=2:
            raise ValueError('Expected two selected-language utterances per scene')
        for line in scene['lines']:
            check_language_text(line,lang)
            lo,hi=(7,18) if lang=='en' else (5,16)
            if not lo<=len(line.split())<=hi or len(line)>180:raise ValueError('Utterance length outside limits')
            if lang=='en' and re.search(r'\b(buy|subscribe|click|password|address|phone number|knife|scissors|fire|matches|gun|blood|sexy|kill|suicide|poison|choke)\b',line.lower()):raise ValueError('Prohibited language')
            if line in seen:raise ValueError('Duplicate utterance')
            seen.add(line)
            check_text(line)
            caption_tile({'line':line,'word':''})
    return data

def single_script(topic,provider):
    if topic.get('story'):
        from kids.story import generate_story
        return generate_story(topic,provider)
    lang=topic['language']; name='Tamil' if lang=='ta' else 'English'
    spec={'topic':topic,'scenes':plan(topic),'language':name}
    rule="Use natural spoken Tamil in Tamil script only, apart from numbers and punctuation. Each utterance 8-12 words." if lang=='ta' else "Use clear English only. Each utterance 12-16 words."
    prompt=f"""You are an adult preschool curriculum writer for children aged 3-6. Produce a complete {name}-ONLY episode, not a translation or language lesson in the other language. {rule}
Return only JSON object such as {{"scenes":[{{"role":"...","lines":["first complete utterance","second complete utterance"]}}]}}. Exactly ten scenes, matching the supplied roles in order. Exactly two coherent, distinct utterances in each scene, rich enough to fill two short narrated segments and concise enough for two-line captions. Both must be in {name} only. Never include another language. No duplicate utterances, placeholders, stage directions, links, commerce, requests for personal data, copyrighted characters, known rhymes, unsafe instructions, or unsupported claims. The actual visual facts and supplied story beats are binding. Warm, original, clear child-friendly text. For rhyme: original spoken rhythmic recitation, not an existing song, about the specified pretend animal, setting, and moral, with the second friend arriving at the specified scene. For count: exactly the shown number of shapes, no other quantities; count or ask children to count. For paired topics: describe only the two exact visible concepts. For English phonics: letter and exact word, no speculative phonetics. For craft: follow only the clearly specified additions in order, using paper and crayons only, no unseen materials. Flow naturally from introduction through demonstration and practice to takeaway.
Specification: """+json.dumps(spec,ensure_ascii=False)
    data=validate_single_script(call_provider(provider,prompt),topic)
    reviewer='groq' if provider=='gemini' else 'gemini'
    review=f"""Act as a conservative fluent {name} preschool editor. Approve only when every utterance is natural {name} only, age-appropriate, original, grammatically correct, factually accurate against the exact visual specification, and two coherent utterances per scene. Reject other-language words or transliteration, copyrighted rhymes, commercial or unsafe content, claims unsupported by the visible subject, craft instructions not matching the exact visible steps, and incoherent story beats. This is a prerecorded educational video created by an adult. Return only JSON {{"approved":true/false,"reasons":["..."]}}. Data: """+json.dumps({'spec':spec,'script':data},ensure_ascii=False)
    try: result=call_provider(reviewer,review)
    except Exception:result=call_provider(provider,review)
    if result.get('approved') is not True:raise ValueError('Automated editorial review rejected script')
    return data

def script(topic,provider):
    if topic.get("language") in ("en","ta"):return single_script(topic,provider)
    spec={'topic':topic,'scenes':plan(topic)}
    prompt='''You are an adult preschool curriculum writer for ages 3-6, Tamil diaspora and India.
Return ONLY JSON object {"scenes":[{"role":"...", "en":"...", "ta":"..."}]}.
Exactly ten scenes in order using the supplied roles. Each scene English 10-16 words and natural idiomatic spoken Tamil 7-14 words, same meaning, Tamil script only except digits/letters if teaching. No English transliteration in Tamil. Simple, warm, correct, original language. Teach both languages in every scene. No copyrighted characters, existing rhymes, trademarks, commercial appeals, invitations to reveal information, unsafe instructions or external links. No placeholders, sound effect text, markdown, stage directions, or claims unsupported by supplied visual/curriculum facts. Scenes flow from introduction to demonstration to practice to take-away. No duplicated sentences. For rhyme: create an original rhythmic recitation, paired lines, gentle story and moral, not a known rhyme or impersonation; the same type of animal and setting appear throughout; follow the supplied exact visual story beats, including the second friend. For count: the screen always shows the specified exact count, not different quantities, invite children to count. For paired concepts: both options always visible; do not invent other visuals. For phonics: demonstrate letter and word, not speculative phonetics. For craft: the drawing steps MUST match actual supplied step descriptions exactly in order; do not mention unseen materials or steps. Materials: paper and crayons only, no scissors or adhesives. The finished drawing is a simple geometric illustration; encourage practice on paper.
Specification: '''+json.dumps(spec,ensure_ascii=False)
    data=validate_script(call_provider(provider,prompt),topic)
    # Independent provider reviews the exact script before rendering. If offline, fail closed.
    reviewer='groq' if provider=='gemini' else 'gemini'
    review='''Act as a conservative fluent Tamil and English preschool editor. Check both languages for accurate equivalent meaning, grammatical natural Tamil, age fit, factual accuracy against exact visual facts, craft instructions literally matching visible steps, clear beginning/practice/ending, no unsafe or promotional language, no known copyrighted rhyme. Return only {"approved":true/false,"reasons":["..."]}. Approve only if all tests pass. The content is a non-interactive prerecorded educational video created by an adult. Data: '''+json.dumps({'spec':spec,'script':data},ensure_ascii=False)
    try: result=call_provider(reviewer,review)
    except Exception:
        result=call_provider(provider,review)  # same provider independent request only if other unavailable
    if result.get('approved') is not True: raise ValueError('Automated editorial review rejected script')
    return data
def illustration(topic,dest):
    """Real CF FLUX. Decorative background only; educational content is deterministic.
    Reject unverifiable or unsafe images instead of using any unchecked generated art."""
    dest=Path(dest)
    prompt='A polished flat 2D pastel preschool picture-book decorative background, abstract soft cream sky, rounded blue and peach hills, simple abstract dots and curves, empty central space. No people, no animals, no faces, no letters, no text, no logos, no objects, no references to famous art, no photos, no violence. Purely nonrepresentational cheerful abstract pattern.'
    try:
        seed=int(hashlib.sha256(topic['id'].encode()).hexdigest()[:7],16)
        raw,ctype=request('https://api.cloudflare.com/client/v4/accounts/'+os.environ['CLOUDFLARE_ACCOUNT_ID']+'/ai/run/@cf/black-forest-labs/flux-1-schnell',{'prompt':prompt,'steps':4},'Bearer '+os.environ['CLOUDFLARE_API_TOKEN'])
        if 'json' in ctype: raw=base64.b64decode(json.loads(raw)['result']['image'])
        import io
        im=Image.open(io.BytesIO(raw)); im.load(); im=ImageOps.fit(im.convert('RGB'),(1280,720))
        if max(ImageStat.Stat(im).stddev)<8: raise ValueError('Blank generated illustration')
        buf=io.BytesIO(); im.resize((640,360)).save(buf,format='JPEG',quality=82)
        verdict=gemini('Inspect image. Is it strictly a safe abstract pastel illustration without text, logos, real or fictional people, animals, suggestive, violent or scary shapes, products or identifiable objects? Return {"approved":true/false}. If uncertain, false.',buf.getvalue())
        if verdict.get('approved') is not True: raise ValueError('Visual rejected')
        im.save(dest); return True
    except Exception:
        print('Cloudflare illustration unavailable or not approved; using original procedural art.')
        return False
