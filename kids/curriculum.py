"""Deterministic, reviewed visual vocabulary. All episode IDs are unique.
The catalogue is finite: when exhausted, fail closed rather than recycle topics."""
from itertools import product, combinations
COLORS=[('Red','சிவப்பு','#F05D69'),('Blue','நீலம்','#4C9EEB'),('Yellow','மஞ்சள்','#FFC94D'),('Green','பச்சை','#59C486'),('Orange','ஆரஞ்சு','#FF9A55'),('Purple','ஊதா','#A47BE8'),('Pink','இளஞ்சிவப்பு','#F78EBD'),('Brown','பழுப்பு','#A87852')]
SHAPES=[('Circle','வட்டம்','circle'),('Square','சதுரம்','square'),('Triangle','முக்கோணம்','triangle'),('Rectangle','செவ்வகம்','rect'),('Star','நட்சத்திரம்','star'),('Heart','இதயம்','heart')]
ANIMALS=[('Rabbit','முயல்','rabbit'),('Cat','பூனை','cat'),('Bird','பறவை','bird'),('Fish','மீன்','fish'),('Butterfly','பட்டாம்பூச்சி','butterfly'),('Turtle','ஆமை','turtle'),('Bee','தேனீ','bee'),('Duck','வாத்து','duck')]
PLACES=[('Garden','தோட்டம்','garden'),('Pond','குளம்','pond'),('Meadow','புல்வெளி','meadow'),('Rain','மழை','rain'),('Morning','காலை','morning'),('Evening','மாலை','evening'),('Rainbow','வானவில்','rainbow'),('Little Hill','சிறிய மலை','hill')]
ACTIONS=[('Kindness','அன்பு'),('Sharing','பகிர்தல்'),('Taking turns','முறைப்படி விளையாடுதல்'),('Listening','கவனித்தல்'),('Helping','உதவுதல்'),('Patience','பொறுமை'),('Curiosity','ஆர்வம்'),('Gratitude','நன்றி')]
NUMTA=['','ஒன்று','இரண்டு','மூன்று','நான்கு','ஐந்து','ஆறு','ஏழு','எட்டு','ஒன்பது','பத்து']
PHONICS=[('B','Bee','தேனீ','bee','/b/'),('C','Cat','பூனை','cat','/k/'),('D','Duck','வாத்து','duck','/d/'),('F','Fish','மீன்','fish','/f/'),('R','Rabbit','முயல்','rabbit','/r/'),('S','Star','நட்சத்திரம்','star','/s/'),('T','Turtle','ஆமை','turtle','/t/')]
# Each drawing project has four distinct visible additions; no tools other than paper/crayons.
RECIPES={
 'house':('House','வீடு',[('rect',.50,.57,.54,.47,'#F6B85C','Draw a large rectangle','பெரிய செவ்வகம் வரையுங்கள்'),('triangle',.50,.26,.65,.40,'#E86D6D','Add a triangle roof','முக்கோணக் கூரை வரையுங்கள்'),('rect',.50,.67,.14,.27,'#7963BF','Draw the door','கதவு வரையுங்கள்'),('square',.35,.51,.13,.15,'#64B6ED','Add a square window','சதுரச் சாளரம் வரையுங்கள்')]),
 'flower':('Flower','பூ',[('rect',.50,.70,.036,.43,'#56AC72','Draw the stem','தண்டு வரையுங்கள்'),('circle',.50,.34,.20,.22,'#FFC763','Draw a circle centre','நடுவில் வட்டம் வரையுங்கள்'),('petals',.50,.34,.50,.52,'#F78EBD','Add round petals','வட்ட இதழ்கள் சேருங்கள்'),('leaf',.62,.65,.25,.16,'#56AC72','Draw a leaf','இலை வரையுங்கள்')]),
 'rocket':('Rocket','விண்கலம்',[('rect',.50,.49,.25,.55,'#E8EDF9','Draw the long body','நீண்ட உடல் வரையுங்கள்'),('triangle',.50,.20,.26,.25,'#F06D69','Add a triangle nose','முக்கோண முனை சேருங்கள்'),('circle',.50,.43,.13,.15,'#64B6ED','Draw the round window','வட்டச் சாளரம் வரையுங்கள்'),('triangle',.50,.83,.30,.23,'#FFAA55','Add a flame shape','சுடர் வடிவம் சேருங்கள்')]),
 'boat':('Sailboat','பாய்மரப் படகு',[('rect',.50,.74,.65,.14,'#E8AB68','Draw the boat hull','படகின் அடிப்பகுதி வரையுங்கள்'),('rect',.50,.44,.035,.55,'#82634F','Add a mast','கம்பம் சேருங்கள்'),('triangle',.35,.40,.29,.40,'#F78EBD','Draw a triangle sail','முக்கோணப் பாய் வரையுங்கள்'),('triangle',.65,.40,.29,.40,'#62AEEA','Draw a second sail','இரண்டாவது பாய் வரையுங்கள்')]),
 'fish':('Fish','மீன்',[('ellipse',.48,.50,.58,.38,'#FFAC59','Draw an oval body','நீள்வட்ட உடல் வரையுங்கள்'),('triangle',.80,.50,.24,.39,'#F06D69','Add the tail','வால் சேருங்கள்'),('circle',.33,.44,.075,.08,'#353A55','Draw the eye','கண் வரையுங்கள்'),('triangle',.51,.39,.15,.20,'#FFDE68','Add a fin','துடுப்பு சேருங்கள்')]),
 'snowman':('Snowman','பனி மனிதன்',[('circle',.50,.68,.50,.48,'#DAEAF8','Draw a big circle','பெரிய வட்டம் வரையுங்கள்'),('circle',.50,.36,.36,.34,'#F3F9FF','Draw a smaller circle','சிறிய வட்டம் வரையுங்கள்'),('rect',.50,.14,.35,.10,'#6E7EBA','Draw a hat','தொப்பி வரையுங்கள்'),('triangle',.58,.36,.14,.08,'#F49C56','Draw a carrot nose','கேரட் மூக்கு வரையுங்கள்')]),
 'tree':('Tree','மரம்',[('rect',.50,.70,.12,.40,'#A97B55','Draw the trunk','மரத்தண்டு வரையுங்கள்'),('circle',.50,.37,.58,.50,'#64BF83','Draw the leafy crown','இலைகள் வரையுங்கள்'),('circle',.35,.35,.07,.09,'#F06D69','Add a fruit','பழம் சேருங்கள்'),('circle',.62,.43,.07,.09,'#F06D69','Add another fruit','மற்றொரு பழம் சேருங்கள்')]),
 'butterfly':('Butterfly','பட்டாம்பூச்சி',[('ellipse',.50,.50,.10,.65,'#8967C9','Draw the body','உடல் வரையுங்கள்'),('ellipse',.32,.40,.32,.36,'#F78EBD','Draw the left wing','இடது இறக்கை வரையுங்கள்'),('ellipse',.68,.40,.32,.36,'#F78EBD','Draw the right wing','வலது இறக்கை வரையுங்கள்'),('lowerwings',.50,.65,.60,.35,'#FFC763','Add the lower wings','கீழ் இறக்கைகள் சேருங்கள்')]),
 'kite':('Kite','பட்டம்',[('diamond',.50,.35,.45,.52,'#63BAE8','Draw a diamond kite','வைர வடிவப் பட்டம் வரையுங்கள்'),('rect',.50,.35,.025,.52,'#785EBA','Draw the centre line','நடுக் கோடு வரையுங்கள்'),('rect',.50,.70,.025,.20,'#785EBA','Add a tail string','வால் கயிறு வரையுங்கள்'),('triangle',.50,.83,.18,.12,'#F78EBD','Add a ribbon','நாடா சேருங்கள்')]),
 'robot':('Robot','இயந்திர மனிதன்',[('rect',.50,.59,.36,.42,'#70BDEE','Draw the body','உடல் வரையுங்கள்'),('square',.50,.26,.31,.30,'#FFC763','Draw a square head','சதுரத் தலை வரையுங்கள்'),('eyes',.50,.26,.18,.07,'#383F61','Add two eyes','இரண்டு கண்கள் சேருங்கள்'),('rect',.50,.59,.17,.10,'#F78EBD','Draw a button panel','பொத்தான்கள் வரையுங்கள்')]),
 'icecream':('Ice Cream','ஐஸ்கிரீம்',[('triangle_down',.50,.70,.36,.49,'#D49A64','Draw a cone','கூம்பு வரையுங்கள்'),('circle',.50,.37,.35,.34,'#F78EBD','Draw a scoop','ஒரு உருண்டை வரையுங்கள்'),('circle',.50,.19,.29,.27,'#8BC6EC','Draw another scoop','மற்றொரு உருண்டை வரையுங்கள்'),('circle',.50,.055,.075,.075,'#E65C63','Add a cherry','செர்ரி பழம் சேருங்கள்')]),
 'bus':('Bus','பேருந்து',[('rect',.50,.50,.73,.40,'#FFC763','Draw a long bus body','நீண்ட பேருந்து வரையுங்கள்'),('rect',.50,.42,.55,.15,'#64B6ED','Draw the windows','சாளரங்கள் வரையுங்கள்'),('circle',.28,.72,.16,.16,'#383F61','Draw the first wheel','முதல் சக்கரம் வரையுங்கள்'),('circle',.72,.72,.16,.16,'#383F61','Draw the second wheel','இரண்டாவது சக்கரம் வரையுங்கள்')]),
}
def catalog(kind):
    if kind=='rhyme':
        for animal, place, action in product(ANIMALS,PLACES,ACTIONS):
            yield dict(id=f'rhyme:{animal[0]}:{place[0]}:{action[0]}',kind=kind,en=f'{animal[0]} in the {place[0]}: {action[0]}',ta=f'{animal[1]} - {place[1]} - {action[1]}',animal=animal,place=place,action=action,goal=f'Original pretend rhyme about {animal[0]}, {place[0]}, and {action[0]}. Do not state animal habitat facts.')
    elif kind=='learning':
        for n,shape in product(range(1,11),SHAPES):
            yield dict(id=f'count:{n}:{shape[2]}',kind=kind,en=f'Count {n} {shape[0]} shapes',ta=f'{NUMTA[n]} {shape[1]} வடிவங்கள்',mode='count',n=n,shape=shape,goal=f'Count exactly {n} {shape[0]} shapes; no arithmetic beyond counting.')
        for (c1,c2),shape in product(combinations(COLORS,2),SHAPES):
            yield dict(id=f'color:{c1[0]}:{c2[0]}:{shape[2]}',kind=kind,en=f'{c1[0]} or {c2[0]}? {shape[0]} game',ta=f'{c1[1]} அல்லது {c2[1]}? {shape[1]}',mode='color',colors=[c1,c2],shape=shape,goal=f'Identify and contrast {c1[0]} and {c2[0]}; name the {shape[0]}.')
        for s1,s2 in combinations(SHAPES,2):
            yield dict(id=f'shape:{s1[2]}:{s2[2]}',kind=kind,en=f'{s1[0]} and {s2[0]} shapes',ta=f'{s1[1]} மற்றும் {s2[1]}',mode='shape',shapes=[s1,s2],goal=f'Identify the distinct {s1[0]} and {s2[0]} shapes, no unrelated geometry claims.')
        for a,b in combinations(ANIMALS,2):
            yield dict(id=f'animals:{a[2]}:{b[2]}',kind=kind,en=f'Meet {a[0]} and {b[0]}',ta=f'{a[1]} மற்றும் {b[1]}',mode='animals',animals=[a,b],goal=f'Name and recognise {a[0]}, {b[0]}. No habitat, diet or safety claims.')
        for letter, word, ta, icon, sound in PHONICS:
            yield dict(id=f'phonics:{letter}',kind=kind,en=f'{letter} is for {word}',ta=f'{ta} - ஆங்கில எழுத்து {letter}',mode='phonics',letter=letter,word=word,wordta=ta,icon=icon,sound=sound,goal=f'English initial letter {letter} in {word}. Say letter and word, do not claim all sounds of the letter.')
    else:
        # Distinct subject and composition objectives, not mere recolourings.
        for k,(en,ta,parts) in RECIPES.items():
            yield dict(id=f'craft:{k}',kind=kind,en=f'Draw a {en}',ta=f'{ta} வரைவோம்',recipe=k,parts=parts,objects=[k],goal=f'Draw {en} in four visible steps using paper and crayons. No cutting, glue or tools.')
        for count in (2,3):
            for objects in combinations(RECIPES,count):
                names=[RECIPES[k][0] for k in objects]; tanames=[RECIPES[k][1] for k in objects]
                parts=[]
                for k in objects:
                    name,ta_name,ps=RECIPES[k]
                    for part in ps:
                        parts.append((*part[:6],name+': '+part[6],ta_name+': '+part[7]))
                en=' and '.join(names) if count==2 else ', '.join(names[:-1])+' and '+names[-1]
                ta=' மற்றும் '.join(tanames)
                topic=dict(id='craft:composition:'+':'.join(objects),kind=kind,en=f'Draw {en}',ta=f'{ta} வரைவோம்',recipe='+'.join(objects),parts=parts,objects=list(objects),goal=f'Create a {count}-picture drawing of {en}, one object at a time, using paper and crayons only.')
                if count==3:topic['step_groups']=[[1,2],[3],[4],[5,6],[7],[8],[9,10],[11,12]]
                yield topic
def select(history,kind,language=None):
    used={x['topic_id'] for x in history['episodes']}
    used|={r.get('topic_id') for r in history['intents'].values()}
    # Mix learning types and avoid successive same craft/animal by hash-based ordering.
    import hashlib
    items=sorted(catalog(kind),key=lambda x:hashlib.sha256(x['id'].encode()).hexdigest())
    if kind=='craft':
        # Teach basic shapes in individual drawings before building compositions.
        items.sort(key=lambda x:len(x['objects']))
    if kind=='learning':
        modes=['color','count','animals','shape','phonics']
        n=sum(x.get('kind')=='learning' for x in history['episodes'])
        rank={m:(i-n)%len(modes) for i,m in enumerate(modes)}
        items.sort(key=lambda x:rank[x['mode']])
    for x in items:
        if language=='ta' and x.get('mode')=='phonics':continue
        if x['id'] not in used:return x
    raise ValueError('Curriculum exhausted; extend reviewed curriculum, never recycle a topic.')
def plan(topic):
    if topic['kind']=='craft':
        roles=['goal','materials','step1','step2','step3','step4','finish','practice','review','goodbye'] if len(topic['parts'])==4 else ['goal']+[f'step{i}' for i in range(1,9)]+['review']
        result=[]
        for r in roles:
            if r.startswith('step'):
                i=int(r[-1])-1;group=topic.get('step_groups',[[j+1] for j in range(len(topic['parts']))])[i]
                instruction='; THEN '.join(topic['parts'][j-1][6]+' / '+topic['parts'][j-1][7] for j in group)
            else:instruction=r
            result.append({'role':r,'instruction':instruction})
        return result
    if topic['kind']=='rhyme':
        roles=['intro','verse1','verse2','refrain','verse3','verse4','refrain2','repeat','lesson','goodbye']
        actions=['One animal introduces the pretend setting','One animal gently bounces in the setting','A second animal of the same type arrives','The two animals bounce together','A small star moves from one animal toward the other','The two take turns moving forward','Both animals sway together','Both animals repeat the gentle movement','A heart appears between the friends, showing the named value','The friends wave goodbye through gentle movement']
        return [{'role':r,'instruction':a} for r,a in zip(roles,actions)]
    else:
        roles=['goal','show','identify','compare','practice1','practice2','challenge','answer','review','goodbye']
    return [{'role':r,'instruction':r} for r in roles]
