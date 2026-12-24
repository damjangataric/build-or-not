import contextlib
import io
import re
import copy
import json
import os
import sys
import tempfile
import unittest
import unittest.mock

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "build-or-not", "scripts"))
import decision as D  # noqa: E402
import render as R  # noqa: E402
import theme as T  # noqa: E402

SAMPLE = os.path.join(REPO, "examples", "track-reroute", "decision.json")


def sample():
    return D.load(SAMPLE)


class CheckTests(unittest.TestCase):
    def test_sample_is_valid(self):
        self.assertEqual(D.check(sample()), [])

    def test_unknown_evidence_reference(self):
        d = sample()
        d["risks"][0]["evidence"].append("E99")
        self.assertTrue(any("E99" in p for p in D.check(d)))

    def test_all_four_risks_required(self):
        d = sample()
        d["risks"] = d["risks"][:3]
        self.assertTrue(any("viability" in p for p in D.check(d)))

    def test_not_yet_needs_flip_facts(self):
        d = sample()
        d["verdict"]["call"] = "not-yet"
        d["flip_facts"] = []
        self.assertTrue(any("flip_facts" in p for p in D.check(d)))

    def test_build_needs_metrics_and_kill_criteria(self):
        d = sample()
        d["next"] = {}
        probs = D.check(d)
        self.assertTrue(any("metrics" in p for p in probs))
        self.assertTrue(any("kill_criteria" in p for p in probs))

    def test_bad_enums(self):
        d = sample()
        d["level"] = "initiative"
        d["verdict"]["call"] = "maybe"
        probs = D.check(d)
        self.assertTrue(any("decision.level" in p for p in probs))
        self.assertTrue(any("verdict.call" in p for p in probs))


class GapTests(unittest.TestCase):
    def test_missing_info_as_evidence_is_rejected(self):
        d = sample()
        d["evidence"].append({"id": "E9", "claim": "No engineering estimate exists", "source": "user", "strength": 0})
        self.assertTrue(any("gaps" in p for p in D.check(d)))

    def test_gaps_render(self):
        page = R.render(sample(), T.default())
        self.assertIn("What we don&#x27;t know yet", page)


class WarningTests(unittest.TestCase):
    def test_product_build_without_tested_risk_warns(self):
        d = sample()
        d["level"], d["verdict"]["call"] = "product", "build"
        w = D.auto_warnings(d)
        self.assertTrue(any("value" in x and "not been tested" in x for x in w))

    def test_product_build_with_tested_risks_is_quiet(self):
        d = sample()
        d["level"], d["verdict"]["call"] = "product", "build"
        d["evidence"].append({"id": "T1", "claim": "beta", "source": "beta", "strength": 4})
        for r in d["risks"]:
            r["evidence"].append("T1")
        self.assertEqual(D.auto_warnings(d), [])

    def test_dont_build_never_warns(self):
        d = sample()
        d["verdict"]["call"] = "dont-build"
        self.assertEqual(D.auto_warnings(d), [])


class ThemeTests(unittest.TestCase):
    def test_default(self):
        self.assertEqual(T.resolve()["name"], "Default")

    def test_unreadable_style_is_fixed(self):
        th = T.resolve(style={"text": "#EEEEEE", "primary": "#FAFAFA", "accent": "nope"})
        self.assertGreaterEqual(T.contrast(th["vars"]["text"], th["vars"]["bg"]), 4.5)
        self.assertGreaterEqual(T.contrast(th["vars"]["primary"], th["vars"]["bg"]), 3)
        self.assertTrue(th["notes"])

    def test_dark_background_becomes_default_for_print(self):
        th = T.resolve(style={"bg": "#111111", "text": "#FFFFFF"})
        self.assertEqual(th["vars"]["bg"], T.DEFAULT["vars"]["bg"])

    def test_brand_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "css"))
            os.makedirs(os.path.join(tmp, "assets", "logo"))
            with open(os.path.join(tmp, "brand.json"), "w") as fh:
                json.dump({"brand": {"name": "Test Co"}}, fh)
            with open(os.path.join(tmp, "css", "brand.css"), "w") as fh:
                fh.write(":root { --color-primary: #3B2A20; --color-accent: #B5462F; --color-surface: #FBF8F4; --font-heading: Georgia, serif; }")
            with open(os.path.join(tmp, "assets", "logo", "horizontal-full.svg"), "w") as fh:
                fh.write("<svg xmlns='http://www.w3.org/2000/svg'/>")
            self.assertEqual(T.find_brand_packs([os.path.dirname(tmp)])[:0], [])
            th = T.resolve(brand=tmp)
            self.assertEqual(th["name"], "Test Co")
            self.assertEqual(th["vars"]["primary"], "#3B2A20")
            self.assertTrue(th["logo"].startswith("data:image/svg+xml;base64,"))

    def test_lists_several_brand_packs(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            for slug, name in (("hive-brand", "Hive"), ("acme-brand", "ACME Coffee Co.")):
                os.makedirs(os.path.join(tmp, slug, "css"))
                with open(os.path.join(tmp, slug, "brand.json"), "w") as fh:
                    json.dump({"brand": {"name": name, "version": "1.2.0"}}, fh)
                open(os.path.join(tmp, slug, "css", "brand.css"), "w").close()
            os.makedirs(os.path.join(tmp, "not-a-brand"))
            os.makedirs(os.path.join(tmp, "broken-brand", "css"))
            for f in ("brand.json", os.path.join("css", "brand.css")):
                open(os.path.join(tmp, "broken-brand", f), "w").close()
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                T.main([tmp])
            rows = [line.split("\t") for line in out.getvalue().splitlines()]
            self.assertEqual([r[:2] for r in rows], [["ACME Coffee Co.", "v1.2.0"], ["Hive", "v1.2.0"]])
            self.assertTrue(all(os.path.isdir(r[2]) for r in rows))
            self.assertIn("broken-brand", err.getvalue())

    def test_bundled_fonts_only_when_used(self):
        faces = T.font_faces(T.default())
        self.assertIn('font-family:"Piazzolla"', faces)
        self.assertIn('font-family:"IBM Plex Sans"', faces)
        self.assertIn("data:font/woff2;base64,", faces)
        own = T.resolve(style={"font": "Georgia", "heading_font": "Georgia"})
        self.assertEqual(T.font_faces(own), "")

    def _tokens_pack(self, tmp, accent="#FCAB01"):
        os.makedirs(os.path.join(tmp, "assets", "logo"))
        png = os.path.join(tmp, "assets", "logo", "primary.png")
        with open(png, "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n")
        with open(os.path.join(tmp, "brand.json"), "w") as fh:
            json.dump({"brand": {"name": "Hive"},
                       "logo": {"variants": [
                           {"file": "assets/logo/negative.png", "background": "dark"},
                           {"file": "assets/logo/primary.png", "background": "light", "primary": True}]},
                       "typography": {"fonts": [{"family": "Lexend", "role": "body", "source": "google-fonts"}]}}, fh)
        hexv = {"$type": "color", "$value": {"colorSpace": "srgb", "components": [0, 0, 0], "hex": accent}}
        with open(os.path.join(tmp, "tokens.json"), "w") as fh:
            json.dump({"color": {"brand": {"honey": hexv, "ink": {"$value": "#111111"}, "paper": {"$value": "#FFFFFF"}},
                                 "role": {"accent": {"$value": "{color.brand.honey}"}, "text": {"$value": "{color.brand.ink}"},
                                          "primary": {"$value": "{color.brand.ink}"}, "surface": {"$value": "{color.brand.paper}"}}},
                       "font": {"family": {"body": {"$value": ["Lexend", "sans-serif"]}}}}, fh)

    def test_tokens_only_pack_with_png_logo(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._tokens_pack(tmp)
            self.assertTrue(T.is_brand_pack(tmp))
            th = T.resolve(brand=tmp)
            self.assertEqual(th["name"], "Hive")
            self.assertEqual(th["vars"]["accent"], "#FCAB01")
            self.assertTrue(th["logo"].startswith("data:image/png;base64,"))
            self.assertEqual(th["font_links"], ["https://fonts.googleapis.com/css2?family=Lexend:wght@400;700&display=swap"])

    def test_light_accent_stays_as_fill(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._tokens_pack(tmp)
            v = T.resolve(brand=tmp)["vars"]
            self.assertEqual(v["accent"], "#FCAB01")
            self.assertGreaterEqual(T.contrast(v["accent-ink"], v["bg"]), 4.5)
            self.assertGreaterEqual(T.contrast(v["on-accent"], v["accent"]), 4.5)

    def _css_pack(self, tmp, dark_accent, extra=""):
        os.makedirs(os.path.join(tmp, "css"))
        with open(os.path.join(tmp, "brand.json"), "w") as fh:
            json.dump({"brand": {"name": "Peak"}}, fh)
        with open(os.path.join(tmp, "css", "brand.css"), "w") as fh:
            fh.write(":root { " + extra + "--color-brand-night: #14213D; --color-brand-snow: #F7FAFC; --color-brand-glacier: #CFE3EF; "
                     "--color-primary: #14213D; --color-accent: #B84300; --color-surface: #FDFEFF; --color-background: #F7FAFC; "
                     "--color-text: #14213D; --color-text-muted: #435C7A; }\n"
                     '[data-theme="dark"] { --color-accent: %s; }' % dark_accent)
        return T.resolve(brand=tmp)["vars"]

    def test_panels_use_the_brands_own_pale_shade(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._css_pack(tmp, "#FF6B1A")["tint"], "#CFE3EF")

    def test_bright_accent_fills_and_darker_accent_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            v = self._css_pack(tmp, "#FF6B1A")
        self.assertEqual((v["accent"], v["accent-ink"]), ("#FF6B1A", "#B84300"))
        self.assertGreaterEqual(T.contrast(v["on-accent"], v["accent"]), 4.5)

    def test_unrelated_dark_accent_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._css_pack(tmp, "#22CC88")["accent"], "#B84300")

    def test_call_is_in_the_accent_on_the_primary(self):
        with tempfile.TemporaryDirectory() as tmp:
            v = self._css_pack(tmp, "#FF6B1A")
        self.assertEqual((v["badge-ink"], v["on-primary"]), ("#FF6B1A", "#FDFEFF"))

    def test_call_stays_readable_for_any_brand(self):
        for primary, accent in (("#5B2A86", "#C2185B"), ("#1B7F79", "#FCAB01"), ("#111111", "#2563EB"), ("#C2185B", "#C2185B")):
            v = T.resolve(style={"primary": primary, "accent": accent})["vars"]
            for ink in ("badge-ink", "on-primary"):
                self.assertGreaterEqual(T.contrast(v[ink], v["primary"]), 4.5, (primary, accent, ink))

    def test_labels_use_the_brands_own_middle_shade(self):
        with tempfile.TemporaryDirectory() as tmp:
            v = self._css_pack(tmp, "#FF6B1A")
            self.assertTrue(T.contrast(v["tint"], v["bg"]) < T.contrast(v["shade"], v["bg"]) < T.contrast(v["primary"], v["bg"]))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._css_pack(tmp, "#FF6B1A", "--color-brand-ridge: #2F6096;")["shade"], "#2F6096")

    def test_middle_shade_is_never_a_shade_of_the_accent(self):
        theme = T.resolve(style={"primary": "#3B2A20", "accent": "#C96F4A"})
        v = T.add_balance(theme, ["#3B2A20", "#B5462F"])["vars"]
        self.assertNotEqual(v["shade"], "#B5462F")

    def test_labels_stay_readable_for_any_brand(self):
        for primary, accent in (("#111111", "#FCAB01"), ("#1B7F79", "#E4572E"), ("#F2C230", "#1D3D8F"), ("#C2185B", "#C2185B"), ("#666666", "#666666")):
            v = T.resolve(style={"primary": primary, "accent": accent})["vars"]
            for ink, fill in (("on-shade", "shade"), ("on-accent", "accent"), ("text", "tint")):
                self.assertGreaterEqual(T.contrast(v[ink], v[fill]), 4.5, (primary, ink))

    def test_text_stays_readable_on_the_tint(self):
        for primary in ("#111111", "#F2C230", "#1B7F79", "#D9D9D9", "#C2185B"):
            v = T.resolve(style={"primary": primary, "accent": "#FCAB01"})["vars"]
            self.assertGreaterEqual(T.contrast(v["text"], v["tint"]), 7, primary)
            self.assertGreaterEqual(T.contrast(v["muted"], v["tint"]), 4.5, primary)
            self.assertGreaterEqual(T.contrast(v["muted-on-tint"], v["tint"]), 7, primary)
            self.assertGreaterEqual(T.contrast(v["line-on-tint"], v["tint"]), 1.5, primary)

    def test_zipped_pack(self):
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            pack = os.path.join(tmp, "hive-brand")
            os.makedirs(pack)
            self._tokens_pack(pack)
            z = os.path.join(tmp, "hive.zip")
            with zipfile.ZipFile(z, "w") as zf:
                for root, _, files in os.walk(pack):
                    for f in files:
                        full = os.path.join(root, f)
                        zf.write(full, os.path.relpath(full, tmp))
            self.assertEqual(T.resolve(brand=z)["name"], "Hive")


class RenderTests(unittest.TestCase):
    def test_renders_every_verdict(self):
        for call in D.CALLS:
            d = sample()
            d["verdict"]["call"] = call
            page = R.render(d, T.default())
            self.assertIn(R.VERDICTS[call][0].replace("'", "&#x27;"), page)
            self.assertIn("<!DOCTYPE html>", page)

    def test_escapes_text(self):
        d = sample()
        d["question"] = "<script>alert(1)</script>"
        page = R.render(d, T.default())
        self.assertNotIn("<script>alert", page)

    def test_self_contained(self):
        page = R.render(sample(), T.default())
        self.assertNotIn("<link", page)
        self.assertNotIn("src=\"http", page)

    def test_brand_page_links_only_google_fonts(self):
        th = T.resolve(style={"accent": "#FCAB01", "font": "Lexend", "google_fonts": ["Lexend"]})
        page = R.render(sample(), th)
        hrefs = [h for h in __import__("re").findall(r'<link [^>]*href="([^"]+)"', page)]
        self.assertTrue(hrefs)
        self.assertTrue(all(h.startswith("https://fonts.g") for h in hrefs))
        self.assertIn('<body class="brand own-marks">', page)
        self.assertIn('<body class="brand">', R.render(sample(), th, "semantic"))
        self.assertIn("verdict v-build-smaller in-brand", page)
        self.assertNotIn("v-build-smaller in-brand", R.render(sample(), th, "semantic"))
        self.assertNotIn("v-build-smaller in-brand", R.render(sample(), T.default()))

    def test_footer_note_takes_two_rows(self):
        self.assertEqual(R.two_rows("One here. Two <b> here."), "One here. <br>Two &lt;b&gt; here.")
        self.assertEqual(R.two_rows("Only one sentence, short"), "Only one sentence, short")
        self.assertIn("(Torres), <br>evidence strength", R.render({**sample(), "method": ""}, T.default()))

    def test_header_is_a_document_line(self):
        d = sample()
        page = R.render(d, T.default())
        self.assertIn('<dl class="docline">', page)
        self.assertNotIn("eyebrow", page)
        self.assertNotIn(" · ", page)
        self.assertIn('<meta name="description"', page)
        self.assertIn("font-display:swap", page)

    def test_document_line_keeps_short_values_whole(self):
        page = R.render(sample(), T.default(), version=2)
        for k in ("Level", "Status", "Date", "Version"):
            self.assertIn(f'<div class="short"><dt>{k}</dt>', page)
        self.assertIn("<div><dt>Decision</dt>", page)

    def test_print_keeps_footer_and_headings_with_their_text(self):
        css = R.render(sample(), T.default()).split("@media print {\n  @page")[1]
        self.assertIn("footer { break-before: avoid; break-inside: avoid;", css)
        self.assertIn("h2, h3, .kicker, thead { break-after: avoid; }", css)

    def test_options_are_lettered_and_linkable(self):
        d = sample()
        d["reasons"][0] = {"text": "Option B costs a quarter; option Z does not exist.", "evidence": []}
        page = R.render(d, T.default())
        self.assertIn('id="opt-a"', page)
        self.assertIn('<span class="opt-key" aria-label="Option D">D</span>', page)
        self.assertIn('<a class="optref" href="#opt-b">Option B</a>', page)
        self.assertNotIn('href="#opt-z"', page)
        self.assertIn('<dt>Recommended</dt><dd><a class="optref" href="#opt-a">Option A</a>', page)
        self.assertEqual([R.opt_key(i) for i in (0, 25, 26)], ["A", "Z", "AA"])

    def test_skipped_field_must_stay_empty(self):
        d = sample()
        d["skipped"] = ["decider"]
        self.assertTrue(any("decider was skipped" in x for x in D.check(d)))
        del d["decider"]
        self.assertEqual(D.check(d), [])

    def test_dual_purpose_and_differentiator_render(self):
        d = sample()
        d["audience"] = "both"
        d["risks"][0]["by_audience"] = [
            {"audience": "Internal (our team)", "rating": "low", "summary": "The team needs it and will use it daily.", "evidence": ["E3"]},
            {"audience": "External market", "rating": "high", "summary": "No company has been asked to pay yet."}]
        d["differentiator"] = {"text": "Board-game style progress view", "risk": "value", "by": "Product leader"}
        self.assertEqual(D.check(d), [])
        page = R.render(d, T.default())
        self.assertIn("Internal (our team)", page)
        self.assertIn("Our edge, as Product leader sees it", page)
        d["risks"][0]["by_audience"][0]["rating"] = "huge"
        self.assertTrue(D.check(d))

    def test_sharing_flags(self):
        self.assertEqual(D.sharing_flags(sample()), [])
        d = sample()
        d["reasons"][1] = {"text": "Between us, the sales lead is against it; mail ana@example.com", "evidence": []}
        flags = D.sharing_flags(d)
        self.assertTrue(any("email address" in f for f in flags))
        self.assertTrue(any("in confidence" in f for f in flags))

    def test_save_as_pdf_button(self):
        page = R.render(sample(), T.default())
        self.assertIn('class="pdf-btn" onclick="window.print()"', page)
        self.assertIn(".pdf-btn, .open-word, .partnav { display: none; }", page)

        self.assertIn('classList.add("framed")', page)
        self.assertIn(".framed .pdf-btn { display: none; }", page)

    def test_every_version_comes_with_a_pdf(self):
        saved = []
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "decision.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(sample(), fh)
            with unittest.mock.patch.object(R, "save_pdf", lambda page, pdf: saved.append(os.path.basename(pdf))), \
                    contextlib.redirect_stdout(io.StringIO()):
                R.main([path])
                self.assertEqual([f.endswith("-decision-v1.pdf") for f in saved], [True])
                R.main([path, "--no-pdf"])
                R.main([path, "-o", os.path.join(tmp, "d.html")])
                self.assertEqual(len(saved), 1)
                R.main([path, "-o", os.path.join(tmp, "d.html"), "--pdf"])
                self.assertEqual(saved[1:], ["d.pdf"])

    def test_cli_refuses_broken_file(self):
        d = sample()
        del d["verdict"]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "d.json")
            with open(path, "w") as fh:
                json.dump(d, fh)
            self.assertEqual(R.main([path, "-o", os.path.join(tmp, "d.html")]), 1)
            self.assertFalse(os.path.exists(os.path.join(tmp, "d.html")))


class AlpineLook(unittest.TestCase):
    def test_initials(self):
        for name, letters in (("Blue Lantern", "BL"), ("The Blue Lantern Ltd.", "BL"), ("Paperkite", "P"), ("ECS", "ECS"), ("3M", "3M"),
                              ("Fern & Copper GmbH", "FC"), ("\u017duta Dunja d.o.o.", "\u017dD"), ("Bank of Nowhere", "BN"),
                              ("Northern Lakes Cooperative Housing Association", "NL"), ("7-Eleven", "7E"), ("Company", "C"), ("Blue Lantern (UK)", "BL"),
                              ("\u041c\u043b\u0435\u043a\u0430\u0440\u0430 \u0428\u0430\u0431\u0430\u0446", "\u041c\u0428"), ("\u5c71\u7530\u5546\u5e97", "\u5c71"),
                              ("Super Sonic", "S"), ("\U0001F680", ""), ("", ""), (None, "")):
            self.assertEqual(T.initials(name), letters, name)

    def page(self, **kw):
        return R.render(sample(), T.resolve(look="alpine", **kw))

    def test_initials_and_name_stand_in_for_the_logo(self):
        page = self.page(company="Fern & Copper")
        self.assertIn('<span class="co-mark n2" aria-hidden="true">FC</span><span class="co-name">Fern &amp; Copper</span>', page)
        self.assertNotIn('class="logo"', page)
        self.assertIn('font-family:"Archivo"', page)
        self.assertNotIn("fonts.googleapis.com", page)

    def test_no_company_name_means_no_mark(self):
        self.assertNotIn('class="co"', self.page())

    def test_the_user_can_choose_the_letters(self):
        self.assertIn(">XY</span>", self.page(company="Blue Lantern", letters="XY"))
        page = self.page(company="Blue Lantern", letters="")
        self.assertNotIn('class="co-mark', page)
        self.assertIn("Blue Lantern", page)

    def test_the_example_company_stays_out_of_the_look(self):
        self.assertNotIn("vertigoat", json.dumps(T.alpine("Blue Lantern")).lower())

    def test_one_look_at_a_time(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            R.main(["x.json", "--look", "alpine", "--style", "s.json"])


class PdfLayout(unittest.TestCase):
    """Page 1 carries the whole summary, and no box is cut across two pages."""

    def setUp(self):
        with open(os.path.join(REPO, "build-or-not", "assets", "page.css"), encoding="utf-8") as fh:
            self.css = fh.read().split("@media print {\n  @page")[1]

    def test_summary_cards_print_side_by_side_and_whole(self):
        self.assertRegex(self.css, r"\.page > \.grid2 { display: grid; [^}]*break-inside: avoid; }")

    def test_very_long_cards_print_one_under_the_other(self):
        self.assertEqual(R.grid_class("<li>short</li>", "<li>short</li>"), "grid2")
        self.assertEqual(R.grid_class("<li>short</li>", "<li>" + "long text " * 200 + "</li>"), "grid2 stack")
        self.assertEqual(R.grid_class('<li title="' + "x" * 2000 + '">short</li>'), "grid2")
        self.assertRegex(self.css, r"\.grid2\.stack > \.card { break-inside: avoid;")

    def test_tables_can_break_and_titles_stay_with_what_follows(self):
        self.assertIn(".tablewrap { overflow: visible; }", self.css)
        self.assertRegex(self.css, r"\.part-h, summary, h2, h3[^{]*{ break-after: avoid; }")
        self.assertIn("#gaps { break-before: avoid; break-inside: avoid; }", self.css)





REVISIT = os.path.join(REPO, "examples", "track-reroute", "revisit-2027-03.json")
AI = os.path.join(REPO, "examples", "ask-billy-arrival-times", "decision.json")
import revisit as RV  # noqa: E402


class RevisitTests(unittest.TestCase):
    def test_samples_are_valid(self):
        self.assertEqual(D.check(D.load(REVISIT)), [])
        self.assertEqual(D.check(D.load(AI)), [])

    def test_start_turns_old_promises_into_checks(self):
        d = RV.start(sample(), "decision.json", "2027-03-04")
        rv = d["revisit"]
        self.assertEqual(rv["previous"]["call"], "build-smaller")
        self.assertEqual(rv["previous"]["date"], "2026-12-16")
        kinds = [c["kind"] for c in rv["checks"]]
        self.assertEqual(kinds.count("flip-fact"), 2)
        self.assertEqual(kinds.count("kill-criterion"), 2)
        self.assertEqual(kinds.count("metric"), 3)
        self.assertTrue(all(c["status"] == "open" for c in rv["checks"]))
        self.assertEqual(d["date"], "2027-03-04")
        self.assertEqual(D.check(d), [])

    def test_second_revisit_keeps_a_trail(self):
        d2 = RV.start(D.load(REVISIT), "revisit-2027-03.json", "2027-06-01")
        self.assertEqual(d2["revisit"]["previous"]["call"], "build")
        self.assertEqual(d2["revisit"]["history"][0]["call"], "build-smaller")
        self.assertIn("Earlier calls", R.render(d2, T.default()))

    def test_cli_refuses_to_overwrite_the_earlier_file(self):
        self.assertEqual(RV.main([SAMPLE, "-o", SAMPLE]), 2)

    def test_closed_check_needs_result_or_evidence(self):
        d = RV.start(sample(), "decision.json", "2027-03-04")
        d["revisit"]["checks"][0]["status"] = "holds"
        self.assertTrue(any("neither what was found" in p for p in D.check(d)))

    def test_bad_status_and_unknown_evidence(self):
        d = RV.start(sample(), "decision.json", "2027-03-04")
        d["revisit"]["checks"][0].update(status="done", evidence=["E99"])
        probs = D.check(d)
        self.assertTrue(any("status" in p for p in probs))
        self.assertTrue(any("E99" in p for p in probs))

    def test_hit_kill_criterion_with_same_call_warns(self):
        d = RV.start(sample(), "decision.json", "2027-03-04")
        kc = [c for c in d["revisit"]["checks"] if c["kind"] == "kill-criterion"][0]
        kc.update(status="triggered", result="7% used it")
        self.assertTrue(any("Kill criterion hit" in w for w in D.auto_warnings(d)))
        d["verdict"]["call"] = "dont-build"
        self.assertFalse(any("Kill criterion hit" in w for w in D.auto_warnings(d)))

    def test_page_shows_what_changed(self):
        page = R.render(D.load(REVISIT), T.default())
        self.assertIn('id="since"', page)
        self.assertIn("The call changed", page)
        self.assertIn("Was Build smaller", page)
        self.assertIn("was medium", page)
        self.assertIn("Revisit of", page)
        self.assertIn("Not hit", page)

    def test_unchanged_call_says_it_holds(self):
        d = RV.start(sample(), "decision.json", "2027-03-04")
        page = R.render(d, T.default())
        self.assertIn("The call holds", page)
        self.assertNotIn("v-was", page.split("<main")[1])


class PresentationTests(unittest.TestCase):
    def test_summary_strip_links_each_risk(self):
        page = R.render(sample(), T.default())
        self.assertIn('class="scorecard"', page)
        for r in D.RISKS:
            self.assertIn(f'href="#risk-{r}"', page)
            self.assertIn(f'id="risk-{r}"', page)

    def test_evidence_appendix_folded_on_screen_open_for_print(self):
        screen = R.render(sample(), T.default())
        printed = R.render(sample(), T.default(), for_print=True)
        self.assertIn('class="appendix"><details><summary>', screen)
        self.assertIn('class="appendix"><details open><summary>', printed)
        self.assertIn('id="gaps"', screen)

    def test_phone_cards_have_labels(self):
        page = R.render(sample(), T.default())
        self.assertIn("data-label='Target'", page)
        self.assertIn(".metrics td[data-label]::before", page)


class AiBarTests(unittest.TestCase):
    def test_ai_bar_renders_with_handoff(self):
        page = R.render(D.load(AI), T.default())
        self.assertIn('id="ai-bar"', page)
        self.assertIn("ship-ai-or-not", page)
        self.assertIn("99%", page)
        self.assertIn("Must pass", page)

    def test_ai_bar_hidden_for_dont_build(self):
        d = D.load(AI)
        d["verdict"]["call"] = "dont-build"
        d["next"]["instead"] = "Better search"
        self.assertNotIn('id="ai-bar"', R.render(d, T.default()))

    def test_ai_bar_checks(self):
        d = D.load(AI)
        d["ai_bar"]["failure_modes"][0]["target"] = 150
        del d["ai_bar"]["proposed_by"]
        probs = D.check(d)
        self.assertTrue(any("target" in p for p in probs))
        self.assertTrue(any("proposed_by" in p for p in probs))


class ScoreTests(unittest.TestCase):
    def test_no_score_by_default(self):
        self.assertIsNone(D.score_value(sample()))
        self.assertNotIn('id="score"', R.render(sample(), T.default()))

    def test_ice_confidence_comes_from_evidence(self):
        d = D.load(AI)
        self.assertEqual(D.score_value(d)[1], 6 * 7 * 7)  # impact cites data (3) -> confidence 7
        d["evidence"][0]["strength"] = 1
        d["evidence"][1]["strength"] = 1
        self.assertEqual(D.score_value(d)[1], 6 * 2 * 7)
        page = R.render(d, T.default())
        self.assertIn('id="score"', page)
        self.assertIn("from the evidence: opinion", page)

    def test_rice(self):
        d = sample()
        d["score"] = {"method": "rice",
                      "reach": {"value": 140, "basis": "deliveries per quarter", "evidence": ["E1"]},
                      "impact": {"value": 2, "by": "PM"},
                      "effort": {"value": 4, "basis": "person-months", "evidence": ["E5"]}}
        self.assertEqual(D.check(d), [])
        method, total, _ = D.score_value(d)
        conf = D.RICE_CONFIDENCE[D.score_confidence_strength(d)]
        self.assertEqual((method, total), ("rice", round(140 * 2 * conf / 100 / 4, 1)))
        self.assertIn("RICE score", R.render(d, T.default()))

    def test_score_checks(self):
        d = sample()
        d["score"] = {"method": "ice", "confidence": 8, "impact": {"value": 12}, "ease": {"value": 5, "by": "tech lead"}}
        probs = D.check(d)
        self.assertTrue(any("score.confidence" in p for p in probs))
        self.assertTrue(any("1-10" in p for p in probs))
        self.assertTrue(any("score.impact needs evidence" in p for p in probs))
        d["score"] = {"method": "rice", "reach": {"value": 10, "by": "PM"}, "impact": {"value": 1.5, "by": "PM"}, "effort": {"value": 2, "by": "PM"}}
        probs = D.check(d)
        self.assertTrue(any("0.25, 0.5, 1, 2, 3" in p for p in probs))
        self.assertTrue(any("score.reach.basis" in p for p in probs))


class PrintTests(unittest.TestCase):
    def test_print_is_white_whatever_the_theme(self):
        page = R.render(sample(), T.default())
        css_print = page.split("@media print {\n")[-1]
        self.assertIn("--bg: #FFFFFF", css_print)
        self.assertIn("html, body, .page { background: #FFFFFF; }", css_print)


def resort_sample():
    with open(os.path.join(REPO, "examples", "resort-delivery-api", "decision.json"), encoding="utf-8") as fh:
        return json.load(fh)


class RiskRowTests(unittest.TestCase):
    def test_rows_start_closed_with_numbers_in_fixed_order(self):
        page = R.render(resort_sample(), T.default())
        rows = re.findall(r'<details class="rk" id="risk-(\w+)"( open)?>', page)
        self.assertEqual([r[0] for r in rows], ["value", "usability", "feasibility", "viability"])
        self.assertTrue(all(not r[1] for r in rows))
        self.assertEqual(re.findall(r'<span class="rk-num" aria-hidden="true">(\d)</span>', page), ["1", "2", "3", "4"])

    def test_row_carries_rating_takeaway_and_evidence(self):
        page = R.render(resort_sample(), T.default())
        row = page.split('id="risk-value"')[1].split("</summary>")[0]
        self.assertIn('class="pill r-high"', row)
        self.assertIn("Support would use it every day", row)
        self.assertIn('class="rk-ev"', row)

    def test_panel_holds_audiences_edge_and_sources_once(self):
        page = R.render(resort_sample(), T.default())
        panel = page.split('id="risk-value"')[1].split("</details>")[0].split("</summary>")[1]
        self.assertIn("Support team", panel)
        self.assertIn("Resorts", panel)
        self.assertIn("Our edge, as Principal PM sees it", panel)
        self.assertEqual(panel.count('href="#ev-E1"'), 1)

    def test_rows_print_open(self):
        page = R.render(resort_sample(), T.default(), for_print=True)
        self.assertEqual(page.count('<details class="rk" id="risk-'), page.count('" open>\n  <summary class="rk-row">'))

    def test_appendix_is_set_apart(self):
        page = R.render(resort_sample(), T.default())
        self.assertIn('<div class="part part-appendix" id="part-appendix"><p class="part-h">Appendix</p>', page)
        self.assertNotIn('class="partnav"', page)

    def test_an_example_says_so_on_page_one(self):
        with open(os.path.join(REPO, "examples", "track-reroute", "decision.json"), encoding="utf-8") as fh:
            d = json.load(fh)
        label = "Example page: all numbers are made up"
        html = R.render(d, T.default())
        self.assertLess(html.index(label), html.index("<h1>"))
        del d["made_up"]
        self.assertNotIn(label, R.render(d, T.default()))


if __name__ == "__main__":
    unittest.main()
