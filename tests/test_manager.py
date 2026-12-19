import threading
import unittest
from unittest.mock import Mock,patch
import bootstrap
from model_manager import DIRECT
from translation import Translator


class Manager(unittest.TestCase):
    @patch("bootstrap.pull")
    @patch("bootstrap.tags",return_value={DIRECT})
    @patch("translation.Translator.translate",return_value="يسعدني وجودك هنا.")
    def test_existing_and_repair(self,translate,tags,pull):
        stop = threading.Event()
        report = Mock()
        bootstrap.prepare(None,DIRECT,report,stop)
        pull.assert_not_called()
        bootstrap.prepare(None,DIRECT,report,stop,"repair")
        pull.assert_called_once()
        report.assert_called_with("tested",100)
        translate.return_value = ""
        with self.assertRaises(RuntimeError):
            bootstrap.prepare(None,DIRECT,report,stop,"activate")

    def test_direct_route(self):
        chat = Mock(return_value="يسعدني وجودك هنا.")
        t = Translator({},chat=chat)
        t.model_name = DIRECT
        t.translate("I am glad you are here.")
        request = chat.call_args.args[0]
        self.assertEqual(len(request["messages"]),1)
        self.assertEqual(request["model"],DIRECT)
        self.assertTrue(request["messages"][0]["content"].endswith("I am glad you are here."))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            bootstrap.remove_model("other")
