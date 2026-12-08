import json, os, subprocess, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sfref.catalogue import CATALOGUE, UNCONFIRMED
from sfref.validate import scan, label, ENTRY, is_clean
from sfref.cli import main

FIX = os.path.join(ROOT, "fixtures", "synthetic.jsonl")


class T(unittest.TestCase):
    def test_catalogue_size_and_sources(self):
        self.assertGreaterEqual(len(CATALOGUE), 20)
        for c in CATALOGUE:
            self.assertTrue(c["src"], c["id"])
            for s in c["src"]:
                self.assertTrue(s.startswith("https://github.com/"), s)

    def test_unconfirmed_not_in_catalogue(self):
        ids = {c["id"] for c in CATALOGUE}
        self.assertFalse(ids & set(UNCONFIRMED))

    def test_fixtures_clean_and_cover_every_type(self):
        s = scan(open(FIX))
        self.assertTrue(is_clean(s), s)
        self.assertEqual(s["lines"], len(CATALOGUE))
        self.assertEqual(set(s["known"]), set(ENTRY) & set(s["known"]))
        for e in ENTRY:
            self.assertIn(e, s["known"])

    def test_generated_files_fresh(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gen.py"), "--check"])
        self.assertEqual(r.returncode, 0)

    def test_unknown_type_counted_and_sanitised(self):
        lines = [json.dumps({"type": "atis-latch"}), json.dumps({"type": "bad label with spaces!"}),
                 json.dumps({"type": "user", "message": {}})]
        s = scan(lines)
        self.assertEqual(s["unknown_types"], {"atis-latch": 1, "?": 1})
        self.assertNotIn("spaces", json.dumps(s))

    def test_values_never_echoed(self):
        s = scan([json.dumps({"type": "user", "message": "SECRET-TEXT", "uuid": 5})])
        self.assertNotIn("SECRET", json.dumps(s))
        self.assertEqual(s["field_problems"], {"user:type:message": 1, "user:type:uuid": 1})

    def test_missing_required_and_version_optional(self):
        s = scan([json.dumps({"type": "summary", "summary": "x"}),
                  json.dumps({"type": "user", "message": {"role": "user"}})])  # no version: fine
        self.assertEqual(s["field_problems"], {"summary:missing:leafUuid": 1})

    def test_unknown_attachment_and_subtype(self):
        s = scan([json.dumps({"type": "attachment", "attachment": {"type": "brand_new"}}),
                  json.dumps({"type": "system", "subtype": "brand_new_sub"})])
        self.assertEqual(s["unknown_attachment_types"], {"brand_new": 1})
        self.assertEqual(s["unknown_system_subtypes"], {"brand_new_sub": 1})

    def test_bad_json_and_exit_codes(self):
        s = scan(["{not json", "[]", ""])
        self.assertEqual((s["bad_json"], s["invalid"], s["lines"]), (1, 1, 2))
        self.assertEqual(main([FIX, "--strict"]), 0)

    def test_strict_exit_on_unknown(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write(json.dumps({"type": "session-owner"}) + "\n")
        try:
            self.assertEqual(main([f.name]), 0)
            self.assertEqual(main([f.name, "--strict"]), 1)
        finally:
            os.unlink(f.name)

    def test_label(self):
        self.assertEqual(label("ok_type-1"), "ok_type-1")
        self.assertEqual(label("x" * 41), "?")
        self.assertEqual(label(5), "?")


if __name__ == "__main__":
    unittest.main()
