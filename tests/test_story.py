import unittest
from kids.curriculum import catalog,plan
from kids.story import story_title,story_beats,validate_story,NAME
from kids.visuals import background,scene_frame
from kids.qa import check_text
from kids.language import check_language_text
from PIL import ImageChops
class StoryFormat(unittest.TestCase):
    def test_story_plan_and_art_for_all_kinds(self):
        for kind in ('rhyme','learning','craft'):
            topics=list(catalog(kind))
            for topic in (topics[0],topics[min(len(topics)-1,65)]):
                for lang in ('ta','en'):
                    if lang=='ta' and topic.get('mode')=='phonics':continue
                    t={**topic,'language':lang,'story':True}
                    self.assertEqual([s['role'] for s in story_beats(t)],[s['role'] for s in plan(t)])
                    check_language_text(story_title(t),lang)
                    check_text(story_title(t))
                    bg=background(t)
                    s={'index':0,'role':plan(t)[0]['role'],'cues':[]}
                    a=scene_frame(t,s,1,bg,[],True)
                    b=scene_frame(t,s,2.6,bg,[],True)
                    self.assertEqual(a.size,(1280,720))
                    self.assertIsNotNone(ImageChops.difference(a.crop((95,210,315,570)),b.crop((95,210,315,570))).getbbox())
    def test_conversational_story_gate(self):
        t={'language':'ta'}
        lines=[["ஸ்ப்ரூட்டி இன்னைக்கு ஒரு கேம் விளையாடப் போறான், நம்ம ரெடியா?", "இப்போ நம்ம ஒரு சூப்பர் ஐடியா பண்ணிப் பாக்கலாம்!"]]*10
        sample={'scenes':[{'lines':x} for x in lines]}
        self.assertIs(validate_story(sample,t),sample)
        bad={'scenes':[{'lines':['இது ஒரு வட்டம்.','இது ஒரு சதுரம்.']}]*10}
        with self.assertRaises(ValueError):validate_story(bad,t)
