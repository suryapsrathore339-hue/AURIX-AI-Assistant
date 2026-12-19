import unittest
from dataclasses import replace
from aurix.memory import MemoryValidationError
from aurix.personalization import UserProfile, Situation, PersonalityEngine, select_policy


def master(**changes):
    return replace(UserProfile(address="contextual",language="hinglish",tone="friendly",humor="adaptive",
                               detail="adaptive",proactive="contextual",relationship="executive",
                               correction="constructive"),**changes)


class TestPolicy(unittest.TestCase):
    def test_master_preferences(self):
        p=select_policy(master(),Situation())
        self.assertEqual((p.mode,p.language,p.title,p.detail),("friendly","hinglish","Sir","balanced"))
        self.assertTrue(p.humor)
        self.assertEqual(p.suggestion_style,"contextual")
        self.assertEqual(p.correction_style,"constructive")

    def test_formal_title(self):
        p=select_policy(master(),Situation(formal=True))
        self.assertEqual(p.title,"Mr. Rathore")
        self.assertEqual(p.mode,"professional")
        self.assertFalse(p.humor)

    def test_critical_overrides_preference(self):
        for situation in (Situation(kind="critical"),Situation(kind="success",severity="critical")):
            with self.subTest(situation=situation):
                p=select_policy(master(tone="witty",humor="medium",detail="detailed"),situation)
                self.assertEqual((p.mode,p.detail,p.suggestion_style),("emergency","brief","off"))
                self.assertTrue(p.direct)
                self.assertFalse(p.humor)

    def test_warning(self):
        p=select_policy(master(),Situation(kind="casual",severity="warning"))
        self.assertEqual(p.mode,"professional")
        self.assertTrue(p.direct)
        self.assertFalse(p.humor)

    def test_permission(self):
        p=select_policy(master(),Situation(kind="permission"))
        self.assertTrue(p.direct)
        self.assertFalse(p.humor)
        self.assertEqual(p.suggestion_style,"off")

    def test_private(self):
        p=select_policy(master(),Situation(kind="success",private=True))
        self.assertTrue(p.direct)
        self.assertFalse(p.humor)
        self.assertEqual(p.suggestion_style,"off")

    def test_technical(self):
        p=select_policy(master(),Situation(kind="technical"))
        self.assertEqual(p.mode,"analytical")
        self.assertFalse(p.humor)

    def test_failure(self):
        p=select_policy(master(),Situation(kind="failure"))
        self.assertEqual(p.mode,"supportive")
        self.assertFalse(p.humor)
        self.assertEqual(p.suggestion_style,"off")

    def test_correction(self):
        p=select_policy(master(),Situation(kind="correction"))
        self.assertEqual(p.mode,"supportive")
        self.assertEqual(p.correction_style,"constructive")
        self.assertFalse(p.humor)

    def test_detail_adaptive(self):
        for complexity,expected in (("simple","brief"),("normal","balanced"),("complex","detailed")):
            with self.subTest(complexity=complexity):
                self.assertEqual(select_policy(master(),Situation(complexity=complexity)).detail,expected)

    def test_explicit_detail(self):
        self.assertEqual(select_policy(master(detail="brief"),Situation(complexity="complex")).detail,"brief")

    def test_language_adaptive(self):
        p=master(language="adaptive")
        for language,expected in ((None,"english"),("hindi","hindi"),("hinglish","hinglish")):
            with self.subTest(language=language):
                self.assertEqual(select_policy(p,Situation(language=language)).language,expected)

    def test_explicit_language(self):
        self.assertEqual(select_policy(master(),Situation(language="hindi")).language,"hinglish")

    def test_humor_off(self):
        self.assertFalse(select_policy(master(humor="off"),Situation()).humor)

    def test_formal_relationship_suppresses_banter(self):
        self.assertFalse(select_policy(master(relationship="formal"),Situation()).humor)

    def test_tone_precedence(self):
        for mode in ("professional","analytical","supportive"):
            with self.subTest(mode=mode):
                p=select_policy(master(tone=mode),Situation())
                self.assertEqual(p.mode,mode)
                self.assertFalse(p.humor)

    def test_invalid_situation(self):
        for kw in ({"kind":"unknown"},{"severity":"urgent"},{"complexity":"huge"},
                   {"formal":1},{"private":"false"},{"language":"auto"},{"kind":[]},{"severity":None}):
            with self.subTest(kw=kw),self.assertRaises(MemoryValidationError):
                Situation(**kw)

    def test_metadata_types(self):
        for profile,situation in ((None,Situation()),(master(),{})):
            with self.subTest(profile=profile,situation=situation),self.assertRaises(MemoryValidationError):
                select_policy(profile,situation)


class TestComposition(unittest.TestCase):
    def setUp(self):
        self.now=100.0
        self.engine=PersonalityEngine(clock=lambda:self.now)
        self.profile=master()

    def test_base_content_preserved(self):
        text="All 25 tests passed. 3 skipped.\nNo broken requirements."
        result=self.engine.compose(text,self.profile,Situation(kind="success"))
        self.assertIn(text,result.text)
        self.assertTrue(result.humor_used)
        self.assertIn("Sir",result.text)

    def test_no_translation_claim(self):
        text="CPU 42%."
        result=self.engine.compose(text,self.profile,Situation(kind="technical"))
        self.assertEqual(result.text,text)
        self.assertEqual(result.policy.language,"hinglish")

    def test_critical_and_private_byte_exact(self):
        text="Private text [red]\nType YES to proceed."
        for situation in (Situation(kind="critical"),Situation(kind="permission"),Situation(kind="warning"),
                          Situation(kind="success",private=True),Situation(severity="warning")):
            with self.subTest(situation=situation):
                r=self.engine.compose(text,self.profile,situation)
                self.assertEqual(r.text,text)
                self.assertFalse(r.humor_used)
                self.assertNotIn("Private text",repr(r))

    def test_correction_constructive(self):
        text="Validation is required."
        r=self.engine.compose(text,self.profile,Situation(kind="correction"))
        self.assertIn("assumption",r.text)
        self.assertIn(text,r.text)
        self.assertFalse(r.humor_used)

    def test_polite_not_always_agree(self):
        r=self.engine.compose("That premise is incorrect.",master(correction="polite"),Situation(kind="correction"))
        self.assertIn("That premise is incorrect.",r.text)

    def test_all_three_languages(self):
        for language,expected in (("english","Hello"),("hinglish","Namaste"),("hindi","नमस्ते")):
            with self.subTest(language=language):
                r=self.engine.compose("Base",master(language=language),Situation(kind="greeting"))
                self.assertTrue(r.text.startswith(expected))

    def test_no_title(self):
        r=self.engine.compose("Base",master(address="none"),Situation(kind="greeting"))
        self.assertNotIn("Sir",r.text)
        self.assertNotIn("Mr. Rathore",r.text)

    def test_rotation_and_cooldown(self):
        texts=[]
        for i in range(3):
            r=self.engine.compose("Base",self.profile,Situation(kind="casual"))
            self.assertTrue(r.humor_used)
            texts.append(r.text)
            self.now += 30
        self.assertEqual(len(set(texts)),3)
        immediate=self.engine.compose("Base",self.profile,Situation(kind="casual"))
        self.assertTrue(immediate.humor_used)
        self.assertEqual(immediate.text,texts[0])
        self.assertFalse(self.engine.compose("Base",self.profile,Situation(kind="greeting")).humor_used)

    def test_cooldown_across_kinds(self):
        self.assertTrue(self.engine.compose("Base",self.profile,Situation(kind="greeting")).humor_used)
        self.now += 29
        self.assertFalse(self.engine.compose("Base",self.profile,Situation(kind="success")).humor_used)
        self.now += 1
        self.assertTrue(self.engine.compose("Base",self.profile,Situation(kind="success")).humor_used)

    def test_severity_does_not_consume_humor(self):
        self.engine.compose("Warning",self.profile,Situation(kind="critical"))
        self.assertTrue(self.engine.compose("Base",self.profile,Situation()).humor_used)

    def test_clock_failure_suppresses(self):
        for clock in (lambda: float("nan"),lambda: float("inf"),lambda: None):
            with self.subTest(clock=clock):
                self.assertFalse(PersonalityEngine(clock=clock).compose("Base",self.profile,Situation()).humor_used)

    def test_backward_clock_suppresses(self):
        self.engine.compose("Base",self.profile,Situation())
        self.now -= 1
        self.assertFalse(self.engine.compose("Base",self.profile,Situation()).humor_used)

    def test_invalid_base(self):
        for text in ("",None,1,"x"*12001):
            with self.subTest(text=text),self.assertRaises(MemoryValidationError):
                self.engine.compose(text,self.profile,Situation())

    def test_neutral_default_no_banter(self):
        r=self.engine.compose("Base",UserProfile(),Situation())
        self.assertFalse(r.humor_used)


if __name__=="__main__":
    unittest.main()
