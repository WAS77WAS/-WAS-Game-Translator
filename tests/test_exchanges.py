import json
import unittest
from translation import Translator
from profiles import PROFILES


class Exchanges(unittest.TestCase):
    def test_slot_changes(self):
        engine=Translator({},False)
        for line,expected in [
            ("We thought the rope would hold.","ظننا أن الحبل سيصمد."),
            ("Did you help them?","هل ساعدتهم؟"),
            ("I tried, but he would not listen.","حاولت، لكنه أبى أن يصغي."),
            ("I can barely see her.","بالكاد أراها."),
            ("I never told her where they were.","لم أخبرها قط بمكانهم."),
            ("Then how did they find us?","إذًا كيف عثروا علينا؟"),
            ("Don't stick your neck out for them!","لا داعي للمخاطرة من أجلهم!")]:
            self.assertEqual(engine.translate(line),expected)

    def test_context_guard(self):
        t=Translator({},False)
        self.assertFalse(t.translate("Just what we needed."))
        t.translate("The generator won't start.")
        self.assertEqual(t.translate("Just what we needed."),"هذا ما كان ينقصنا!")
        t.reset_scene()
        self.assertFalse(t.translate("Just what we needed."))

    def test_cross_speaker_echo_does_not_poison_history(self):
        game=list(PROFILES.values())[1]
        prompts=[]
        replies=iter(["دينا: سأعيد الحقيبة بعد قليل.","سأعيد الحقيبة بعد قليل.","إيلي: سأنتظر هنا."])
        def respond(request):
            prompts.append(json.loads(request["messages"][1]["content"]))
            return next(replies)
        t=Translator(game["dictionary"],chat=respond,hints=game["context"])
        t.dialogue.remember("Dina: I'll bring the bag back soon.","دينا: سأعيد الحقيبة بعد قليل.")
        self.assertFalse(t.translate("Ellie: How long is that going to take?"))
        self.assertFalse(t.translate("Ellie: What if you get lost?"))
        self.assertEqual(len(t.previous),1)
        self.assertEqual(prompts[-1]["prior_arabic"],["سأعيد الحقيبة بعد قليل."])
        self.assertEqual(t.translate("Ellie: I'll wait right here."),"إيلي: سأنتظر هنا.")
