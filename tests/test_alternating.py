"""Regression coverage for calendar alternation, source selection and visual labels."""
import unittest,unicodedata
from unittest.mock import patch
from kids.language import language_for_day,check_language_text,choose_weekly
from kids.curriculum import catalog,plan,select
from kids import visuals
class AlternatingLanguages(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(language_for_day('day-2026-12-28'),'ta')
        self.assertEqual(language_for_day('day-2026-12-29'),'en')
        self.assertEqual(language_for_day('day-2026-12-30'),'ta')
    def test_strict_script(self):
        self.assertEqual(check_language_text('இது ஒரு நீல வட்டம்.','ta'),'இது ஒரு நீல வட்டம்.')
        for text,lang in [('இது a வட்டம்','ta'),('This is ஒரு circle','en')]:
            with self.assertRaises(ValueError):check_language_text(text,lang)
    def test_compilations_do_not_mix(self):
        h={'episodes':[],'compilations':[]}
        for i in range(6):
            h['episodes'].append({'key':f'ta-{i}','date':f'2026-12-{20+i}','language':'ta'})
            h['episodes'].append({'key':f'en-{i}','date':f'2026-12-{20+i}','language':'en'})
        h['episodes'].append({'key':'old-bilingual','date':'2026-12-19'})
        lang,rows=choose_weekly(h)
        self.assertEqual(len(rows),5);self.assertTrue(all(x['language']==lang for x in rows))
        self.assertNotIn('old-bilingual',[x['key'] for x in rows])
        h['compilations'].append({'episode_keys':[x['key'] for x in rows]})
        nextlang,rows=choose_weekly(h); self.assertNotEqual(nextlang,lang)
    def test_visual_text_matches_language(self):
        for lang in ('en','ta'):
            for kind in ('rhyme','learning','craft'):
                seen=set()
                for topic in catalog(kind):
                    mode=topic.get('mode',kind)
                    if mode in seen or (lang=='ta' and mode=='phonics'):continue
                    seen.add(mode); topic={**topic,'language':lang}
                    for idx in (0,1,3,9):
                        s={'index':idx,'role':plan(topic)[idx]['role'],'cues':[]}
                        labels=[]
                        def tracking(draw,text,*args,**kw):
                            labels.append(str(text));return real(draw,text,*args,**kw)
                        real=visuals.centered
                        with patch('kids.visuals.centered',side_effect=tracking):
                            self.assertEqual(visuals.scene_frame(topic,s,1.0,visuals.background(topic),[],True).size,(1280,720))
                        for label in labels:
                            if any(ch.isalpha() for ch in label):check_language_text(label,lang)
    def test_tamil_selection_skips_english_phonics(self):
        h={'episodes':[{'topic_id':x['id']} for x in catalog('learning') if x['mode']!='phonics'],'intents':{}}
        with self.assertRaises(ValueError):select(h,'learning','ta')
        self.assertEqual(select(h,'learning','en')['mode'],'phonics')
if __name__=='__main__':unittest.main()
