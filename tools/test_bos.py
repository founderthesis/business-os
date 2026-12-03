"""Offline tests for tools/bos.py: python3 -I tools/test_bos.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bos  # noqa: E402


class Ids(unittest.TestCase):
    def test_forms(self):
        want = "42a19a30-1a7f-8140-bff6-de34311c357f"
        for s in ["42a19a301a7f8140bff6de34311c357f", want,
                  "https://app.notion.com/p/Some-title-42a19a301a7f8140bff6de34311c357f",
                  "https://www.notion.so/x/Title-42a19a301a7f8140bff6de34311c357f?v=1"]:
            self.assertEqual(bos.nid(s), want)
        self.assertEqual(bos.nid("collection://cfcc0ef3-3e83-4655-98ed-56ed950b02ec"),
                         "cfcc0ef3-3e83-4655-98ed-56ed950b02ec")

    def test_bad(self):
        with self.assertRaises(bos.Fail):
            bos.nid("5522ee21")


class Props(unittest.TestCase):
    def test_round_trip(self):
        cases = [("title", "Hi"), ("rich_text", "x" * 4000), ("select", "A"), ("status", None),
                 ("multi_select", ["a", "b"]), ("number", 3), ("checkbox", True),
                 ("url", "https://x"), ("date", "2026-12-03"),
                 ("date", {"start": "2026-12-03", "end": "2026-12-04"}),
                 ("relation", ["42a19a30-1a7f-8140-bff6-de34311c357f"])]
        for typ, val in cases:
            w = bos.unflat("p", typ, val)
            if typ in ("title", "rich_text"):
                w[typ] = [dict(r, plain_text=r["text"]["content"]) for r in w[typ]]
                self.assertTrue(all(len(r["text"]["content"]) <= 1900 for r in w[typ]))
            if typ == "relation":
                w = {"relation": [{"id": r["id"]} for r in w["relation"]]}
            if typ == "date" and w["date"] and "end" not in w["date"]:
                w["date"]["end"] = None
            got = bos.flat(dict(w, type=typ))
            self.assertEqual(got, val, typ)

    def test_clear(self):
        self.assertEqual(bos.unflat("p", "select", ""), {"select": None})
        self.assertEqual(bos.unflat("p", "date", None), {"date": None})
        self.assertEqual(bos.unflat("p", "relation", []), {"relation": []})

    def test_read_only(self):
        with self.assertRaises(bos.Fail):
            bos.unflat("p", "formula", 1)

    def test_formula_rollup(self):
        self.assertEqual(bos.flat({"type": "formula", "formula": {"type": "string", "string": "s"}}), "s")
        self.assertEqual(bos.flat({"type": "rollup", "rollup": {"type": "number", "number": 2}}), 2)


class Mail(unittest.TestCase):
    def test_blocked(self):
        for t in ("email_delete", "email_organize", "automation", "folder"):
            with self.assertRaises(bos.Fail):
                bos.mail_call(t, {})


if __name__ == "__main__":
    unittest.main()
