"""The files a user downloads carry a version, and one number never stands for two different contents."""
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

import sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "build-or-not", "scripts"))
import render as R  # noqa: E402
import revisit as RV  # noqa: E402
import versioning as V  # noqa: E402

SAMPLE = os.path.join(REPO, "examples", "track-reroute", "decision.json")
STEM = "reroute-your-own-parcel-in-track-sample-decision"


class VersionedFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.path = os.path.join(self.tmp, "decision.json")
        shutil.copyfile(SAMPLE, self.path)

    def render(self, *args, path=None):
        out = StringIO()
        with redirect_stdout(out):
            self.assertEqual(R.main([path or self.path, "--no-pdf", *args]), 0)
        return out.getvalue()

    def edit(self, path=None, **fields):
        path = path or self.path
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        d.update(fields)
        V.write_json(path, d)

    def files(self, ext=".html"):
        return sorted(f for f in os.listdir(self.tmp) if f.endswith(ext) and f != "decision.json")

    def test_number_goes_up_only_when_something_changed(self):
        self.render()
        self.assertIn("nothing changed since v1", self.render())
        self.assertEqual(self.files(), [f"{STEM}-v1.html"])
        self.edit(prepared_by="Someone else")
        self.render()
        self.assertEqual(self.files(), [f"{STEM}-v1.html", f"{STEM}-v2.html"])
        self.assertEqual(self.files(".json"), [f"{STEM}-v1.json", f"{STEM}-v2.json"])
        with open(os.path.join(self.tmp, f"{STEM}-v2.html"), encoding="utf-8") as fh:
            self.assertIn("<dt>Version</dt><dd>2</dd>", fh.read())

    def test_offers_the_open_questions_until_answered(self):
        text = self.render()
        with open(self.path, encoding="utf-8") as fh:
            d = json.load(fh)
        self.assertIn(f"{len(d['gaps'])} open question", text)
        self.assertIn(f"{len(d['flip_facts'])} facts that could change the call", text)
        self.assertIn("Yes, one at a time / Ask me later / No", text)
        for answer in ("no", "done"):
            self.edit(open_questions=answer)
            self.assertNotIn("open questions note", self.render())
        self.edit(open_questions="later")
        self.assertIn("Offer once more before the page is final", self.render())
        self.assertEqual(self.files(), [f"{STEM}-v1.html"])   # the answer alone is not a new version
        with open(self.path, encoding="utf-8") as fh:
            self.assertNotIn("open_questions", RV.start(json.load(fh), "decision.json", "2027-03-04"))
        self.edit(status="final")
        self.assertNotIn("open questions note", self.render())

    def test_a_single_open_question_is_asked_straight_away(self):
        self.assertIn("Ask it straight away", R.open_note({"gaps": ["Who pays"]}))
        self.assertIsNone(R.open_note({}))

    def test_an_unknown_answer_is_a_problem(self):
        with open(self.path, encoding="utf-8") as fh:
            d = json.load(fh)
        d["open_questions"] = "maybe"
        self.assertTrue(any("open_questions" in p for p in R.D.check(d)))

    def test_new_look_is_a_new_version(self):
        self.render()
        style = os.path.join(self.tmp, "style")
        with open(style, "w", encoding="utf-8") as fh:
            json.dump({"primary": "#5B2A86"}, fh)
        self.render("--style", style)
        self.assertEqual(len(self.files()), 2)

    def test_saved_state_of_an_earlier_version_is_never_changed(self):
        self.render()
        v1 = os.path.join(self.tmp, f"{STEM}-v1.json")
        self.edit(v1, prepared_by="Someone else")
        with open(v1, encoding="utf-8") as fh:
            before = fh.read()
        self.assertIn("continue in", self.render(path=v1))
        with open(v1, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        self.assertIn(f"{STEM}-v2.json", self.files(".json"))

    def test_files_already_in_the_folder_are_not_overwritten(self):
        open(os.path.join(self.tmp, f"{STEM}-v4.html"), "w").close()
        self.render()
        self.assertIn(f"{STEM}-v5.html", self.files())

    def test_exact_name_has_no_version(self):
        self.render("-o", os.path.join(self.tmp, "page.html"))
        self.assertEqual(self.files(), ["page.html"])
        with open(self.path, encoding="utf-8") as fh:
            self.assertNotIn("file_version", json.load(fh))

    def test_folder_output(self):
        self.render("-o", os.path.join(self.tmp, "out") + os.sep)
        self.assertIn(f"{STEM}-v1.html", os.listdir(os.path.join(self.tmp, "out")))

    def test_slug(self):
        self.assertEqual(V.slug("Self-serve onboarding: Q3/Q4?"), "self-serve-onboarding-q3-q4")
        self.assertEqual(V.slug("Šport & Čaj"), "sport-caj")
        self.assertEqual(V.slug("Помощник"), "помощник")
        self.assertEqual(V.slug("../.."), "untitled")
        self.assertLessEqual(len(V.slug("long words " * 20)), 60)

    def test_a_revisit_carries_the_number_on(self):
        self.render()
        new = os.path.join(self.tmp, "decision-new.json")
        with redirect_stdout(StringIO()):
            self.assertEqual(RV.main([os.path.join(self.tmp, f"{STEM}-v1.json"), "-o", new, "--date", "2099-01-01"]), 0)
        self.render(path=new)
        self.assertIn(f"{STEM}-v2.html", self.files())


if __name__ == "__main__":
    unittest.main()
