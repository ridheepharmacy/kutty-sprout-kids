"""Unit tests for real catalogue and rendered visual primitives. No fake providers."""
import unittest
from kids.curriculum import catalog,select,plan
from kids.visuals import background,scene_frame,caption_tile
from kids.qa import check_text
class Core(unittest.TestCase):
    def test_unique_catalog(self):
        ids=[]
        for k in ('rhyme','learning','craft'):
            for t in catalog(k):
                ids.append(t['id'])
                self.assertEqual(len(plan(t)),10)
        self.assertEqual(len(ids),len(set(ids)))
    def test_reserved_topic_skipped(self):
        h={'episodes':[],'intents':{}}
        first=select(h,'learning')
        h['intents']['day-x']={'topic_id':first['id']}
        self.assertNotEqual(select(h,'learning')['id'],first['id'])
    def test_visual_templates(self):
        for k in ('rhyme','learning','craft'):
            seen=set()
            for t in catalog(k):
                key=t.get('recipe',t.get('mode',k))
                if key in seen:continue
                seen.add(key)
                for idx in (0,3,5,9):
                    s={'index':idx,'role':plan(t)[idx]['role'],'cues':[]}
                    self.assertEqual(scene_frame(t,s,3,background(t),[],True).size,(1280,720))
    def test_tamil_shaping(self):
        text='இது ஒரு அழகான நீல வட்டம்.'
        check_text(text)
        self.assertEqual(caption_tile({'line':text,'word':'நீல'}).size,(1160,116))
if __name__=='__main__':unittest.main()
