import json
import unittest
from translation import Translator


class Offline(unittest.TestCase):
    def test_exact(self):
        t = Translator({}, False)
        self.assertEqual(t.translate(" Continue "), "متابعة")
        self.assertEqual(t.translate("Unrecognized"), "")

    def test_context(self):
        calls = []
        def fake(request):
            calls.append(json.loads(request["messages"][1]["content"]))
            return "نص تجريبي"
        t = Translator({}, chat=fake)
        t.translate("First line")
        t.translate("Second line")
        t.translate("Second   line")
        t.translate("Menu item", False)
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[1]["previous"], ["First line"])
        self.assertEqual(calls[2]["previous"], [])

    def test_reject(self):
        self.assertEqual(Translator({}, chat=lambda _: "Noise").translate("Test"), "")

    def test_scene_and_speaker(self):
        calls = []
        def fake(request):
            calls.append(request)
            return "بالتأكيد"
        t = Translator({"Ellie":"إيلي"}, chat=fake)
        self.assertEqual(t.translate("ELLIE: I’m fine."), "إيلي: أنا بخير.")
        t.translate("Sure.")
        t.translate("Sure.")
        self.assertEqual(len(calls), 1)
        t.translate("Continue")
        t.translate("Sure.")
        self.assertEqual(len(calls), 2)
        t.reset_scene()
        self.assertFalse(t.previous)
        self.assertEqual(t.translate("ellie"), "إيلي")

    def test_cpu_prompt(self):
        requests = []
        def check(request):
            requests.append(request)
            return "إيلي"
        Translator({"Ellie":"إيلي","Joel":"جويل"}, cpu=True, chat=check).translate("Hi Ellie")
        request = requests[0]
        self.assertEqual(request["model"],"qwen3:1.7b")
        self.assertEqual(request["options"]["num_gpu"],0)
        self.assertEqual(json.loads(request["messages"][1]["content"])["glossary"],{"Ellie":"إيلي"})

    def test_lock_distinction(self):
        t = Translator({}, False)
        self.assertEqual(t.translate("The door is locked."), "الباب مقفل.")
        self.assertEqual(t.translate("The door is closed."), "الباب مغلق.")

    def test_reviewed_translation_precedes_inference(self):
        def wrong(request):
            raise AssertionError("Reviewed caption should skip inference")
        t = Translator({}, chat=wrong)
        self.assertEqual(t.translate("The window is broken."), "النافذة مكسورة.")
        self.assertEqual(t.translate("The window is locked."), "النافذة مقفلة.")

    def test_gender_and_scene_boundary(self):
        t = Translator({}, False)
        question = "Can you open it?"
        t.translate("The window is broken.")
        self.assertEqual(t.translate(question), "هل يمكنك فتحها؟")
        t.translate("The door is locked.")
        self.assertEqual(t.translate(question), "هل يمكنك فتحه؟")
        t.reset_scene()
        self.assertFalse(t.translate(question))

    def test_context_pairs_and_numbers(self):
        requests = []
        def chat(request):
            requests.append(json.loads(request["messages"][1]["content"]))
            return "الغرفة ٣"
        t = Translator({},chat=chat)
        t.translate("The window is broken.")
        self.assertEqual(t.translate("Room 3"),"الغرفة ٣")
        self.assertEqual(requests[0]["prior_arabic"],["النافذة مكسورة."])
        self.assertEqual(t.translate("Room 4"),"")
        t.reset_scene()
        self.assertFalse(t.arabic)

    def test_no_commentary(self):
        from translation import clean_output
        self.assertFalse(clean_output("Relax","الترجمة: اهدأ"))
        self.assertEqual(clean_output("Relax","اهدأ\nاهدأ"),"اهدأ")

    def test_navigation(self):
        local = Translator({},False)
        self.assertEqual(local.translate("Where is the station?"),"أين المحطة؟")
        self.assertEqual(local.translate("Find the train station"),"اعثر على محطة القطار")
        self.assertEqual(local.translate("Return to the hospital"),"عُد إلى المستشفى")
        self.assertEqual(local.translate("North of the bridge"),"شمال الجسر")
        self.assertFalse(local.translate("Do not enter the tunnel"))
        self.assertFalse(local.translate("Find the station near the museum"))

    def test_glossary_boundaries(self):
        calls = []
        def check(payload):
            calls.append(json.loads(payload["messages"][1]["content"]))
            return "إلى مركز الشرطة"
        t = Translator({}, chat=check)
        t.translate("The airport is near the police station.")
        self.assertEqual(calls[0]["glossary"],{"police station":"مركز الشرطة"})

    def test_gender_and_tone(self):
        from profiles import PROFILES
        for game in PROFILES.values():
            t = Translator(game["dictionary"],False,hints=game["context"])
            self.assertEqual(t.translate("[Ellie] I'm ready."),"إيلي: أنا مستعدة.")
            self.assertEqual(t.translate("Joel: I’m sorry."),"جويل: أنا آسف.")
            self.assertEqual(t.translate("Ellie: I'm scared."),"إيلي: أنا خائفة.")
            self.assertEqual(t.translate("Yeah, right."),"أجل، طبعًا!")
            self.assertEqual(t.translate("I miss you."),"أشتاق إليك.")
            self.assertEqual(t.translate("Joel: Leave me alone!"),"جويل: اتركني وشأني!")

    def test_speaker_and_listener_hints(self):
        from profiles import PROFILES
        game = next(iter(PROFILES.values()))
        def chat(payload):
            info = json.loads(payload["messages"][1]["content"])
            self.assertEqual(info["speaker_gender"],"female")
            self.assertEqual(info["addressee_gender"],"male")
            self.assertEqual(info["current"],"Joel, can we talk?")
            return "جويل، هل يمكننا أن نتحدث؟"
        t = Translator(game["dictionary"],True,chat,hints=game["context"])
        self.assertEqual(t.translate("Ellie: Joel, can we talk?"),"إيلي: جويل، هل يمكننا أن نتحدث؟")

    def test_instruct_routing(self):
        calls = []
        t = Translator({},chat=lambda payload: calls.append(payload) or "مرحبًا")
        t.translate("Test the route")
        self.assertEqual(calls[0]["model"],"qwen3:4b-instruct")
        self.assertNotIn("think",calls[0])
