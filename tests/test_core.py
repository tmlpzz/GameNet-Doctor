import unittest
from gamenet.core import Sample, summarize, AudioEvents
from gamenet.network import resolve

class MetricsTest(unittest.TestCase):
    def test_empty(self):
        result=summarize([])
        self.assertIsNone(result["loss"])
        self.assertIsNone(result["latest"])
    def test_mixed(self):
        samples=[Sample("", "ok", 12),Sample("", "ok", 18),
                 Sample("", "timeout"), Sample("", "ok", 35),Sample("", "error")]
        result=summarize(samples)
        self.assertEqual(result["count"],4)
        self.assertEqual(result["loss"],25)
        self.assertEqual(result["jitter"],6)
        self.assertEqual(result["max"],35)
        self.assertIsNone(result["latest"])
    def test_zero_ms(self):
        result=summarize([Sample("","ok",0)])
        self.assertEqual(result["latest"],0)
        self.assertEqual(result["loss"],0)
    def test_timeout_only(self):
        result=summarize([Sample("","timeout")])
        self.assertEqual(result["loss"],100)
        self.assertIsNone(result["max"])

class AudioTest(unittest.TestCase):
    def test_bursts(self):
        track=AudioEvents()
        track.update({12:("game.exe", .03)}, "first")
        track.update({12:("game.exe", .4)}, "second")
        self.assertEqual(len(track.events),1)
        self.assertEqual(track.events[0]["peak"],.4)
        for _ in range(3): track.update({}, "quiet")
        track.update({12:("game.exe", .1)}, "again")
        self.assertEqual(len(track.events),2)
        self.assertEqual(track.events[-1]["time"],"again")
    def test_threshold_and_limit(self):
        track=AudioEvents(capacity=2)
        track.update({1:("silent", .01)}, "")
        self.assertEqual(len(track.events),0)
        track.update({1:("a", .1),2:("b", .2),3:("c", .3)}, "")
        self.assertEqual(len(track.events),2)

class TargetTest(unittest.TestCase):
    def test_literal(self):
        self.assertEqual(resolve("127.0.0.1"),"127.0.0.1")
    def test_invalid(self):
        for target in ("","bad host","a"*254):
            with self.assertRaises(ValueError): resolve(target)

if __name__=="__main__":
    unittest.main()
