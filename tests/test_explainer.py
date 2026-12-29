import unittest
import numpy as np
from kids.explainer import pick,script_for,FORMAT
from kids.explainer_visuals import frame
from kids.explainer_catalog import TOPICS
from kids.language import language_for_day
class CuriosityExplainer(unittest.TestCase):
    def test_all_topics_and_phrases(self):
        h={'episodes':[]}
        for i in range(len(TOPICS)*2):
            lang=('en','ta')[i%2];t=pick(h,lang)
            self.assertEqual(len(script_for(t)),6)
            self.assertEqual(t['language'],lang)
            h['episodes'].append({'topic_id':t['id']})
        self.assertEqual(len({x['topic_id'] for x in h['episodes']}),len(TOPICS)*2)
        with self.assertRaises(ValueError):pick(h,'en')
    def test_original_motion_and_portrait(self):
        for slug,en,ta,eng,tam in TOPICS:
            t={'slug':slug,'en':en,'ta':ta,'language':'en'}
            scene={'index':3,'duration':8,'cues':[{'start':0,'end':8,'line':eng[3].split('|')[0]}]}
            a=frame(t,scene,1);b=frame(t,scene,4)
            self.assertEqual(a.size,(720,1280))
            self.assertGreater(np.mean(np.abs(np.asarray(a)[300:920].astype(float)-np.asarray(b)[300:920].astype(float))),.15,slug)
    def test_language_alternates(self):
        self.assertEqual(language_for_day('day-2026-12-29'),'en')
        self.assertEqual(language_for_day('day-2026-12-30'),'ta')
