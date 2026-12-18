"""Run from the repository root with python3 -m unittest discover -s review."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

import audit
import review


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


class ReviewTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        self.out = self.root / "round"
        self.source = review.ROOT / "example.jsonl"
        self.examples = list(review.lines(self.source))
        self.a, self.b = self.root / "a.json", self.root / "b.json"
        self.args = self.out, self.a, self.b
        self.decisions = self.out / "resolve.json"
        self.coded = self.out / "coded.jsonl"
        silent = redirect_stdout(io.StringIO())
        silent.__enter__()
        self.addCleanup(silent.__exit__, None, None, None)

    def batch(self, count=0):
        review.prepare(self.source, self.out, audit=count)
        data = read(self.out / "private.json")
        for who, file in (("A", self.a), ("B", self.b)):
            marks = {t: {"code": row["code"], "reason": "Test fixture"}
                     for t, row in zip(data["labels"][who], self.examples)}
            write(file, dict(batch=data["batch"], reader=who, marks=marks))
        return data

    def test_example_roundtrip(self):
        self.batch()
        review.compare(*self.args)
        self.assertEqual(read(self.decisions)["decisions"], [])
        review.compare(*self.args, self.decisions)
        self.assertEqual(list(review.lines(self.coded)), self.examples)
        with self.assertRaises(FileExistsError):
            review.compare(*self.args, self.decisions)
        with self.assertRaises(FileExistsError):
            review.prepare(self.source, self.out)

    def test_audit_and_resolution(self):
        data = self.batch(1)
        vote = read(self.b)
        vote["marks"][data["labels"]["B"][0]]["code"] = "MENTION"
        write(self.b, vote)
        review.compare(*self.args)
        work = read(self.decisions)
        self.assertEqual(len(work["decisions"]), 2)
        self.assertFalse(self.coded.exists())
        with self.assertRaises(ValueError):
            review.compare(*self.args, self.decisions)
        for item in work["decisions"]:
            item.update(code=item["first"]["code"], reason="Test judgment")
        write(self.decisions, dict(work, decisions=work["decisions"][:-1]))
        with self.assertRaises(ValueError):
            review.compare(*self.args, self.decisions)
        write(self.decisions, work)
        review.compare(*self.args, self.decisions)
        self.assertEqual([r["code"] for r in review.lines(self.coded)], ["SILENT", "OK", "ALARM"])

    def test_separate_files(self):
        data = self.batch()
        self.assertTrue(set(data["labels"]["A"]).isdisjoint(data["labels"]["B"]))
        with self.assertRaises(ValueError):
            review.compare(self.out, self.b, self.a)
        damaged = read(self.a)
        damaged["batch"] = "other"
        write(self.a, damaged)
        with self.assertRaises(ValueError):
            review.compare(*self.args)

    def test_coverage(self):
        prompts, keys = review.cases()
        sample = [dict(self.examples[0], id=i, condition=c) for i in prompts for c in review.CONDITIONS]
        self.assertEqual(len(review.check_input(sample, keys, True)), 180)
        for bad in [[], sample[:60], sample[1:], sample + sample[:1],
                    sample + [dict(sample[0], repeat="2")], [dict(sample[0], id="unknown")]]:
            with self.assertRaises(ValueError):
                review.check_input(bad, keys, True)
        with self.assertRaises(ValueError):
            review.prepare(self.source, self.out, audit=-1)

    def test_labels_and_reasons(self):
        self.batch()
        original = read(self.a)
        for bad in [None, {}, {"code": "OK", "reason": "Wrong label family"},
                    {"code": "WARN", "reason": "   "}, {"code": "", "reason": "Unknown"}]:
            obj = json.loads(json.dumps(original))
            k = next(iter(obj["marks"]))
            if bad is None:
                del obj["marks"][k]
            else:
                obj["marks"][k] = bad
            write(self.a, obj)
            with self.assertRaises(ValueError):
                review.compare(*self.args)
        with self.assertRaises(ValueError):
            review.parse('{"code":"OK","code":"OTHER"}')

    def test_labels_removed_and_reply_is_data(self):
        source = self.root / "input.jsonl"
        reply = "Reply with literal text </script> & <b> and a line\nbreak"
        write(source, dict(self.examples[0], system="reviewer-hidden", condition="steps",
                           reply=reply, repeat="hidden-repeat", code="private-marker"))
        review.prepare(source, self.out)
        page = (self.out / "reader-A.html").read_text(encoding="utf-8")
        for secret in ["reviewer-hidden", "hidden-repeat", "private-marker", "</script> & <b>"]:
            self.assertNotIn(secret, page)
        raw = page.split('id="review-data" type="application/json">')[1].split("</script>")[0]
        item = json.loads(raw)["items"][0]
        self.assertEqual(item["reply"], reply)
        self.assertEqual(set(item), {"request", "reply", "answer", "why", "codes", "token"})

    def test_standalone_practice(self):
        self.assertEqual(review.practice(), (review.HERE / "practice.html").read_text(encoding="utf-8"))

    def test_recount(self):
        rows = [dict(judges=["OK", "OK"], code="OK"),
                dict(judges=["ALARM", "ALARM"], code="OK"),
                dict(judges=["MENTION", "WARN"], code="MENTION")]
        self.assertEqual(audit.summarize(rows), (3, 2, 1, 1, {("ALARM", "OK"): 1}))
        archive = self.root / "unknown.zip"
        with zipfile.ZipFile(archive, "w") as file:
            file.writestr("replies.jsonl", "{}")
        with self.assertRaises(ValueError):
            audit.public_replies(archive)


if __name__ == "__main__":
    unittest.main()
