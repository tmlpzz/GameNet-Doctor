import unittest
import csv
import io
from gamenet.core import Sample, summarize, AudioEvents, write_csv_report, CSV_FIELDS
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

class CsvReportTest(unittest.TestCase):
    def test_retained_samples_and_audio(self):
        stream=io.StringIO(newline="")
        write_csv_report(stream, {"router":[Sample("first","ok",0),Sample("second","timeout",detail="no reply")]},
                         {"router":"192.0.2.1"}, [{"time":"third","pid":12,"process":"test, browser.exe","peak":.125}],
                         "meter unavailable")
        stream.seek(0)
        rows=list(csv.DictReader(stream))
        self.assertEqual([row["type"] for row in rows],["network","network","audio","audio_error"])
        self.assertEqual(rows[0]["latency_ms"],"0")
        self.assertEqual(rows[1]["latency_ms"],"")
        self.assertEqual(rows[0]["ip"],"192.0.2.1")
        self.assertEqual(rows[2]["process"],"test, browser.exe")
        self.assertEqual(rows[2]["peak_percent"],"12.5")
        self.assertEqual(rows[3]["detail"],"meter unavailable")

    def test_formula_like_text_is_escaped(self):
        stream=io.StringIO(newline="")
        write_csv_report(stream, {"=SUM(1,2)":[Sample("now","error",detail="  @value")]}, {},
                         [{"time":"now","pid":0,"process":"+bad","peak":0}])
        stream.seek(0)
        rows=list(csv.DictReader(stream))
        self.assertEqual(rows[0]["target"],"'=SUM(1,2)")
        self.assertEqual(rows[0]["detail"],"'  @value")
        self.assertEqual(rows[1]["process"],"'+bad")

    def test_empty_report_has_header(self):
        stream=io.StringIO(newline="")
        write_csv_report(stream, {}, {}, [])
        stream.seek(0)
        self.assertEqual(list(csv.reader(stream)),[list(CSV_FIELDS)])

if __name__=="__main__":
    unittest.main()
