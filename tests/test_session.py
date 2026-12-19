import threading
import unittest
from unittest.mock import Mock,patch
from session import Pause,supervise
from translation import local_chat


class Session(unittest.TestCase):
    @patch("session.foreground_matches",return_value=True)
    @patch("session.detect",return_value=("game",0,(0,0,1,1)))
    @patch("session.monitors",return_value=[(0,0,2560,1440)])
    def test_resume_drain(self,*mocks):
        config=dict(guard=([],("game",0,(0,0,1,1))),band=(0,.6,1,1),full=False)
        done=threading.Event()
        release=threading.Event()
        def work():
            if release.wait(1):
                done.set()
        def cycle(cfg,stop,send,pool):
            if "screen" not in cfg:
                pool.submit(work)
                raise Pause()
            self.assertEqual(cfg["screen"][2],2560)
            release.set()
        supervise(config,threading.Event(),Mock(),cycle)
        self.assertTrue(done.is_set())

    @patch("translation.runtime")
    @patch("translation.request_chat",side_effect=[ConnectionResetError(),"نجاح"])
    def test_retry_live_server(self,request,runtime):
        self.assertEqual(local_chat({}),"نجاح")
        self.assertEqual(request.call_count,2)
        runtime.stop.assert_not_called()

    def test_menu_before_dialogue(self):
        from pipeline import menu_rows,scan_requested
        self.assertTrue(menu_rows([dict(text=t,x=.1) for t in ("OPTIONS","EXTRAS")]))
        self.assertFalse(menu_rows([dict(text="Continue",x=.2)]))
        event=threading.Event()
        event.set()
        self.assertTrue(scan_requested(dict(scan=event)))
        self.assertFalse(event.is_set())

    def test_menu_without_model(self):
        from profiles import GAMES
        from translation import Translator
        for _,terms in GAMES.values():
            translator=Translator(terms,False)
            for text in ("OPTIONS","EXTRAS","QUIT TO DESKTOP"):
                self.assertTrue(translator.translate(text,False))

    def test_empty_export_and_attach(self):
        from live_log import JournalPort,Journal
        from health import deliver
        import tempfile,json,zipfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            port=JournalPort()
            self.assertFalse(port)
            for i in range(6):
                log=port.target=Journal(root,"Part I","Detailed",True)
                port.event("session","waiting")
                port.target=None
                log.finish()
            self.assertEqual(len(list(root.glob("session-*"))),6)
            with zipfile.ZipFile(deliver(log.path,root/"WAS Logs")) as z:
                report=json.loads(z.read("session-summary.json"))
                self.assertEqual(report["diagnosis"]["evidence"][0]["code"],"waiting")
                self.assertFalse(report["quality"]["attempts"])

    def test_focus_reset_is_not_proof_of_overlay_failure(self):
        from health import diagnosis
        records=[dict(event="game_window_changed_or_unfocused"),dict(event="model_request",exception="ConnectionResetError"),dict(event="missing")]
        self.assertEqual([v["code"] for v in diagnosis(records)["evidence"]],["unfocused","connection"])
