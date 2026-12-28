from PIL import Image,ImageDraw,ImageFont,ImageOps,features
from functools import lru_cache
import math,random,hashlib,subprocess
import numpy as np
from pathlib import Path
from kids.common import run
W,H,FPS=1280,720,24
INK='#263B5B'; PAPER='#FFF8E6'; GREEN='#3C9B73'
@lru_cache(maxsize=32)
def font(size,ta=False,bold=True):
    if not features.check_feature('raqm'): raise ValueError('Pillow RAQM required for Tamil shaping')
    family='Noto Sans Tamil' if ta else 'DejaVu Sans'
    p=subprocess.check_output(['fc-match','-f','%{file}',family+(':style=Bold' if bold else ':style=Regular')],text=True)
    if not p or not Path(p).exists() or (ta and 'Tamil' not in Path(p).name): raise ValueError('Tamil Noto font missing')
    return ImageFont.truetype(p,size,layout_engine=ImageFont.Layout.RAQM)
def tamil(s): return any('\u0b80'<=c<='\u0bff' for c in s)
def centered(draw,s,xy,maxw,size=42,color=INK):
    for n in range(size,17,-1):
        f=font(n,tamil(s))
        if draw.textlength(s,font=f)<=maxw:
            draw.text(xy,s,font=f,fill=color,anchor='mm'); return
    raise ValueError('Text does not fit safe area')
def rect(d,xy,fill,r=24): d.rounded_rectangle(tuple(map(int,xy)),r,fill=fill)
def shape(d,k,x,y,w,h,col,outline=None):
    a,b,c,e=x-w/2,y-h/2,x+w/2,y+h/2
    box=(int(a),int(b),int(c),int(e)); o=outline or INK
    if k in ('circle','ellipse'): d.ellipse(box,fill=col,outline=o,width=3)
    elif k in ('square','rect'): d.rounded_rectangle(box,radius=8,fill=col,outline=o,width=3)
    elif k in ('triangle','triangle_down','diamond'):
        p=[(x,b),(c,e),(a,e)] if k=='triangle' else [(a,b),(c,b),(x,e)] if k=='triangle_down' else [(x,b),(c,y),(x,e),(a,y)]
        d.polygon(p,fill=col,outline=o,width=3)
    elif k=='star':
        pts=[(x+math.sin(i*math.pi/5)*w/2*(1 if i%2==0 else .45),y-math.cos(i*math.pi/5)*h/2*(1 if i%2==0 else .45)) for i in range(10)]
        d.polygon(pts,fill=col,outline=o,width=3)
    elif k=='heart':
        d.ellipse((a,b,x,y+h*.12),fill=col); d.ellipse((x-w*.03,b,c,y+h*.12),fill=col); d.polygon([(a,y-h*.03),(c,y-h*.03),(x,e)],fill=col)
    elif k=='leaf': d.ellipse(box,fill=col,outline=o,width=2); d.line((a,e,c,b),fill=o,width=3)
    elif k=='petals':
        for i in range(6):
            theta=i*math.pi/3; px=x+math.cos(theta)*w*.37; py=y+math.sin(theta)*h*.37
            shape(d,'ellipse',px,py,w*.32,h*.32,col)
    elif k=='lowerwings':
        shape(d,'ellipse',x-w*.25,y,w*.45,h,col); shape(d,'ellipse',x+w*.25,y,w*.45,h,col)
    elif k=='eyes':
        for z in (-1,1): shape(d,'circle',x+z*w*.3,y,h,h,col)
def creature(d,k,x,y,s,t=0):
    # Original stylized vector creatures; recognizable silhouettes, not licensed characters.
    if k in ('star','circle','triangle','square','heart'):
        shape(d,k,x,y,s,s,'#FFCC59');return
    col={'rabbit':'#EEE3FB','cat':'#F6AD70','bird':'#85CDED','fish':'#F6A956','butterfly':'#E599D6','turtle':'#7CCB92','bee':'#FFD968','duck':'#FFDA6B'}.get(k,'#95C7E8')
    if k=='rabbit':
        for off in (-.22,.22): shape(d,'ellipse',x+off*s,y-.48*s,s*.24,s*.58,col);shape(d,'ellipse',x+off*s,y-.48*s,s*.12,s*.4,'#ECAAB9')
        shape(d,'circle',x,y,s*.85,s*.8,col)
    elif k=='cat':
        for off in (-.31,.31):shape(d,'triangle',x+s*off,y-s*.43,s*.38,s*.5,col)
        shape(d,'circle',x,y,s*.92,s*.83,col)
    elif k in ('bird','duck'):
        shape(d,'ellipse',x-s*.14,y+s*.13,s*.98,s*.62,col);shape(d,'circle',x+s*.25,y-s*.18,s*.54,s*.53,col)
        d.polygon([(x+.46*s,y-.19*s),(x+.69*s,y-.07*s),(x+.46*s,y+.02*s)],fill='#F29259',outline=INK)
        shape(d,'ellipse',x-s*.18,y+.05*s,s*.45,s*.25,'#FFF1BB')
        shape(d,'circle',x+s*.31,y-s*.22,s*.05,s*.05,INK);return
    elif k=='fish':
        shape(d,'ellipse',x,y,s*.9,s*.59,col);d.polygon([(x+s*.35,y),(x+s*.72,y-s*.31),(x+s*.72,y+s*.31)],fill='#F07580',outline=INK)
        shape(d,'circle',x-s*.26,y-s*.09,s*.055,s*.055,INK);return
    elif k=='butterfly':
        flap=.85+.15*math.sin(t*4)
        for side in (-1,1):
            shape(d,'ellipse',x+side*s*.28,y-s*.15,s*.55*flap,s*.61,col)
            shape(d,'ellipse',x+side*s*.23,y+s*.22,s*.43*flap,s*.42,'#A8D8F0')
        shape(d,'ellipse',x,y,s*.13,s*.83,'#785EAA');return
    elif k=='turtle':
        shape(d,'ellipse',x-s*.1,y,s*.87,s*.55,'#62AD70')
        shape(d,'circle',x+s*.43,y-s*.05,s*.25,s*.23,col)
        for off in (-.3,.21):shape(d,'ellipse',x+off*s,y+s*.29,s*.23,s*.15,col)
        shape(d,'circle',x+s*.46,y-s*.08,s*.04,s*.04,INK);return
    elif k=='bee':
        for off in (-.19,.19):shape(d,'ellipse',x+off*s,y-s*.3,s*.35,s*.42,'#EAF7FB')
        shape(d,'ellipse',x,y,s*.82,s*.51,col)
        for off in (-.12,.1):d.line((x+off*s,y-s*.19,x+off*s,y+s*.19),fill=INK,width=max(4,int(s*.075)))
        shape(d,'circle',x+s*.29,y-s*.05,s*.04,s*.04,INK);return
    for off in (-.16,.16):shape(d,'circle',x+off*s,y-s*.05,s*.065,s*.065,INK)
    d.arc((x-s*.12,y+s*.02,x+s*.12,y+s*.21),0,180,fill=INK,width=max(2,int(s*.025)))
def background(topic,illustration=None):
    im=Image.new('RGB',(W,H),'#FAF3D7');d=ImageDraw.Draw(im)
    d.ellipse((-210,300,550,940),fill='#BDE7D2');d.ellipse((680,250,1500,960),fill='#CDE8F5')
    rng=random.Random(int(hashlib.md5(topic['id'].encode()).hexdigest()[:8],16))
    for _ in range(35):
        x,y=rng.randint(10,1270),rng.randint(5,710);r=rng.randint(4,14)
        d.ellipse((x-r,y-r,x+r,y+r),fill=rng.choice(['#FFE2A2','#E4D8F4','#FFD8DD','#BFE6E2']))
    if illustration and Path(illustration).exists():
        art=ImageOps.fit(Image.open(illustration).convert('RGB'),(W,H)); im=Image.blend(im,art,.22)
    return im
def split_lines(text,maxw=1030,size=31):
    ft=font(size,tamil(text)); out=[]; cur=''
    for word in text.split():
        candidate=(cur+' '+word).strip()
        if ft.getlength(candidate)>maxw and cur:out.append(cur);cur=word
        else:cur=candidate
    if cur:out.append(cur)
    if len(out)>2 or any(ft.getlength(x)>maxw for x in out):raise ValueError('Caption too wide')
    return out
def caption_tile(cue):
    # Measured utterance timestamps select the active line; no fabricated word timing.
    # draw Tamil as full shaped words, not per-codepoint glyphs.
    text,word=cue['line'],cue['word']; im=Image.new('RGBA',(1160,116),(0,0,0,0)); d=ImageDraw.Draw(im)
    rect(d,(0,0,1159,115),'#263B5B',25)
    # Preserve two-line safe margins, with a bounded readable font fit.
    for size in range(31,23,-1):
        try:
            lines=split_lines(text,size=size)
            break
        except ValueError:
            continue
    else:
        raise ValueError('Caption too wide even at minimum safe font')
    ft=font(size,tamil(text)); y=58 if len(lines)==1 else 31
    for line in lines:
        words=line.split(); width=ft.getlength(line); x=(1160-width)/2
        for token in words:
            clean=lambda z: ''.join(ch for ch in z.lower() if ch.isalnum() or '\u0b80'<=ch<='\u0bff')
            d.text((x,y),token,font=ft,fill='#FFD76D' if clean(token)==clean(word) else 'white',anchor='lm')
            x+=ft.getlength(token+' ')
        y+=49
    return im
def role_title(s,topic):
    if topic['kind']=='craft' and s['role'].startswith('step'):
        n=int(s['role'][-1]);group=topic.get('step_groups')
        if group:
            return f'Drawing practice • Part {n}',f'வரைதல் பயிற்சி - பகுதி {n}'
        part=topic['parts'][n-1]
        return part[6],part[7]
    if topic['kind']=='learning' and topic['mode']=='count':
        return topic['en'],topic['ta']
    return topic['en'],topic['ta']
def scene_frame(topic,s,t,bg,tiles,thumb=False):
    im=bg.copy(); d=ImageDraw.Draw(im)
    rect(d,(35,24,1245,146),'#FFFFFF',28)
    lang=topic.get('language')
    label,ta=role_title(s,topic)
    if lang in ('en','ta'):centered(d,ta if lang=='ta' else label,(640,86),1160,46)
    else:centered(d,label,(640,59),1160,42);centered(d,ta,(640,108),1160,34,GREEN)
    phase=int(t/3.6); bounce=math.sin(t*2.9)*12; pulse=1+.025*math.sin(t*2.4)
    rect(d,(73,166,1207,579),'#FFFEF8',33)
    # Animated visual progress cues (not strobing).
    for j in range(10):
        d.ellipse((88+j*28,178,104+j*28,194),fill='#57B78A' if j<=s['index'] else '#E0E9E9')
    kind=topic['kind']
    if kind=='craft':
        objects=len(topic['objects']);r=s['role'];total=len(topic['parts'])
        group=topic.get('step_groups')
        step=int(r[-1]) if r.startswith('step') else None
        if group and step:
            g=group[step-1];count=g[0] if len(g)==1 or t<3.6 else g[-1]
        else:count=0 if r=='materials' else step if step else total
        if objects==1:
            panels=[(375,201,905,560,640,465)]
        elif objects==2:
            panels=[(220,201,625,560,422,355),(655,201,1060,560,857,355)]
        else:
            panels=[(102,201,446,560,274,292),(468,201,812,560,640,292),(834,201,1178,560,1006,292)]
        for left,top,right,bottom,cx,ww in panels:
            d.rounded_rectangle((left,top,right,bottom),radius=18,fill='#FFFFFF',outline='#D4E4ED',width=3)
        for j,p in enumerate(topic['parts'][:count]):
            k,x,y,w,h,col,*_=p
            reveal_t=t-3.6 if group and step and count>group[step-1][0] else t
            factor=min(1,.30+max(0,reveal_t)/1.8) if step and j==count-1 else 1
            cx=panels[j//4][4];ww=panels[j//4][5]
            shape(d,k,cx+(x-.5)*ww,220+y*320,w*ww*factor,h*320*factor,col)
        if r.startswith('step'):
            active=topic['parts'][count-1]
            panel=panels[(count-1)//4];cx=panel[4];ww=panel[5]
            # An animated crayon-coloured indicator traces the new part.
            xx=cx+(active[1]-.5)*ww+math.cos(t*2)*min(active[3]*ww*.5,65)
            yy=220+active[2]*320+math.sin(t*2)*min(active[4]*160,50)
            d.ellipse((xx-11,yy-11,xx+11,yy+11),outline='#E6855F',width=4)
        # Crayon pointer follows active step. Materials scene depicts two crayons and paper.
        if count==0:
            if lang in ('en','ta'):centered(d,('பேப்பர் + கிரேயான்ஸ்' if topic.get('story') else 'காகிதம் + மெழுகு வண்ணங்கள்') if lang=='ta' else 'Paper + crayons',(640,385),480,30)
            else:centered(d,'Paper + crayons',(640,365),475,32);centered(d,'காகிதம் + மெழுகு வண்ணங்கள்',(640,412),480,24)
        for j,col in enumerate(['#F06D69','#5CABE5','#64BF83']):
            xx=210+j*44; yy=450+8*math.sin(t*2+j);rect(d,(xx,yy-75,xx+24,yy+70),col,7)
            d.polygon([(xx,yy-75),(xx+12,yy-92),(xx+24,yy-75)],fill=col)
    elif kind=='rhyme':
        place=topic['place'][2]
        d.ellipse((130,420,1140,650),fill='#DAEEDC')
        if place in ('pond','rain'): d.ellipse((170,465,1110,566),fill='#BCE7F0')
        elif place=='hill':d.ellipse((720,255,1130,560),fill='#B5DCC2')
        elif place=='rainbow':
            for j,c in enumerate(['#F7A8B6','#FBCB7A','#9AD4B3','#91C9E9']):d.arc((730+j*15,220+j*15,1150-j*15,620-j*15),180,360,fill=c,width=16)
        else:
            d.ellipse((930,230,1020,320),fill='#FFE6A2')
        x=640+math.sin(t*.7+phase)*115;y=365+bounce
        if s['index']<2:
            creature(d,topic['animal'][2],x,y,250*pulse,t)
        else:
            offset=math.sin(t*.85)*45
            creature(d,topic['animal'][2],450+offset,y,205*pulse,t)
            creature(d,topic['animal'][2],830-offset,365-bounce,205*pulse,t)
            if s['index']==4:
                shape(d,'star',540+((t%4)/4)*190,290,55,55,'#F5CB72')
            elif s['index']>=8:
                shape(d,'heart',640,292+bounce,90,82,'#F6A1AE')
        centered(d,topic['animal'][1 if lang=='ta' else 0],(640,535),500,39)
        # Visual movement: floating notes and leaves, shifting with each phrase.
        for j in range(5):
            a=t*.8+j; xx=180+j*195+math.sin(a)*30; yy=245+math.cos(a)*27
            shape(d,'star' if phase%2==0 else 'circle',xx,yy,22,22,'#F5CB72','#F5CB72')
    else:
        mode=topic['mode']
        if mode=='count':
            n=topic['n']; columns=min(n,5); rows=math.ceil(n/columns)
            for j in range(n):
                row=j//columns; col=j%columns; rown=min(columns,n-row*columns)
                x=640+(col-(rown-1)/2)*162; y=330+(row-(rows-1)/2)*126
                hh=math.sin(t*3+j*.6)*9
                shape(d,topic['shape'][2],x,y+hh,83*pulse,83*pulse,'#F5BD63' if (j+phase)%2==0 else '#87CDE9')
                centered(d,str(j+1),(x,y+60),90,26)
            centered(d,str(n),(1050,490),150,75,GREEN)
        elif mode in ('color','shape','animals'):
            for i,x in enumerate((405,875)):
                if mode=='color':
                    c=topic['colors'][i];shape(d,topic['shape'][2],x,345+bounce*(1 if i==0 else -1),200*pulse,200*pulse,c[2]);en,ta=c[:2]
                elif mode=='shape':
                    c=topic['shapes'][i];shape(d,c[2],x,345+bounce*(1 if i==0 else -1),200*pulse,200*pulse,['#86C8EC','#F5B86E'][i]);en,ta=c[:2]
                else:
                    c=topic['animals'][i];creature(d,c[2],x,345+bounce*(1 if i==0 else -1),210*pulse,t);en,ta=c[:2]
                if topic.get('story') and lang in ('en','ta'):
                    from kids.story import spoken_label
                    centered(d,spoken_label(en,ta,lang),(x,510),400,40)
                elif lang in ('en','ta'):centered(d,ta if lang=='ta' else en,(x,510),400,40)
                else:centered(d,en,(x,489),400,36);centered(d,ta,(x,537),400,30,GREEN)
        else:
            if lang=='ta':raise ValueError('English phonics cannot appear in Tamil-only episode')
            centered(d,topic['letter'],(390,355+bounce),380,205,'#556FB0')
            creature(d,topic['icon'],860,350-bounce,210*pulse,t)
            if lang=='en':centered(d,topic['word'],(860,520),400,43)
            else:centered(d,topic['word'],(860,500),400,38);centered(d,topic['wordta'],(860,543),400,30,GREEN)
    if not thumb:
        panel=im.crop((90,200,1190,570))
        factor=1.0+.018*(1+math.sin(t*1.35))/2
        scaled=panel.resize((int(panel.width*factor),int(panel.height*factor)),Image.Resampling.BILINEAR)
        dx=(scaled.width-panel.width)//2;dy=(scaled.height-panel.height)//2
        im.paste(scaled.crop((dx,dy,dx+panel.width,dy+panel.height)),(90,200))
        d=ImageDraw.Draw(im)
    if topic.get('story') and lang in ('en','ta'):
        from kids.story import story_scene
        im=story_scene(im,topic,s,t,thumb);d=ImageDraw.Draw(im)
    # Caption region is within 5% safe margin; keep active-language line only.
    if not thumb:
        active=next((i for i,c in enumerate(s['cues']) if c['start']<=t<c['end']+.035),None)
        if active is None:
            prior=[i for i,c in enumerate(s['cues']) if c['start']<=t and t-c['end']<.28]
            active=prior[-1] if prior else None
        if active is not None: im.paste(tiles[active],(60,594),tiles[active])
        else: centered(ImageDraw.Draw(im),'குட்டி ஸ்பிரவுட் கிட்ஸ்' if lang=='ta' else 'KuttySprout Kids',(640,647),900,36,GREEN)
    else: centered(d,('ஸ்ப்ரூட்டியோட குட்டி கதை' if lang=='ta' else 'A Sprouty Adventure') if topic.get('story') else ('தமிழில் கற்றல்' if lang=='ta' else 'Learn in English') if lang in ('en','ta') else 'Tamil + English  •  தமிழ் + ஆங்கிலம்',(640,647),1130,39,GREEN)
    return im
def thumbnail(topic,s,bg,path):
    im=scene_frame(topic,s,1,bg,[],True)
    im.save(path,'JPEG',quality=90,optimize=True)
def render(topic,scenes,folder,art=None):
    from moviepy import VideoClip
    bg=background(topic,art); folder=Path(folder)
    clips=[]
    for s in scenes:
        tiles=[caption_tile(c) for c in s['cues']]
        p=folder/f"scene_{s['index']:02d}.mp4"; silent=folder/f"silent_{s['index']:02d}.mp4"
        def frame(t): return np.asarray(scene_frame(topic,s,t,bg,tiles))
        # MoviePy drives original procedural 24fps animation; FFmpeg encodes and muxes.
        clip=VideoClip(frame_function=frame,duration=s['duration'])
        try:clip.write_videofile(str(silent),fps=FPS,codec='libx264',preset='ultrafast',audio=False,logger=None,threads=2,ffmpeg_params=['-pix_fmt','yuv420p','-crf','24','-g','48'])
        finally:clip.close()
        run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',silent,'-i',s['audio'],'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','96k','-ar','48000','-ac','2','-shortest',p])
        silent.unlink();clips.append(p)
    from kids.common import duration
    offset=0.0
    for s,p in zip(scenes,clips):
        s['start']=offset;offset+=duration(p)
    file=folder/'concat.txt'
    file.write_text(''.join(f"file '{p.resolve()}'\n" for p in clips))
    video=folder/'episode.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',file,'-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:a','aac','-ar','48000','-ac','2','-b:a','128k','-movflags','+faststart',video])
    thumbnail(topic,scenes[0],bg,folder/'thumbnail.jpg')
    return video
