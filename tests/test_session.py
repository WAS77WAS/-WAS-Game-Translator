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
