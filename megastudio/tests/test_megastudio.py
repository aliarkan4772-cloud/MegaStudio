# -*- coding: utf-8 -*-
"""تست‌های خودکار MegaStudio.

اجرا:
    python -m pytest tests/ -v
    # یا بدون pytest:
    python tests/test_megastudio.py
"""
from __future__ import annotations

import io
import json
import os
import sys
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import MegaStudio, PLATFORM_CHOICES  # noqa: E402
from src.locales import PACKS, available_languages, get_pack  # noqa: E402
from src.utils import (is_rtl, localize_digits, normalize_lang,  # noqa: E402
                       normalize_persian)

IDEA = "یه برند پوشاک می‌خوام"
INDUSTRY = "پوشاک"
AUDIENCE = "جوان‌های ۱۸-۳۰ ساله"
LANGS = ["fa", "en", "ar", "tr", "zh", "hi"]


class TestUtils(unittest.TestCase):
    def test_normalize_lang(self):
        self.assertEqual(normalize_lang("fa-IR"), "fa")
        self.assertEqual(normalize_lang("EN"), "en")
        self.assertEqual(normalize_lang("فارسی"), "fa")
        self.assertEqual(normalize_lang("nonsense"), "fa")

    def test_rtl(self):
        self.assertTrue(is_rtl("fa"))
        self.assertTrue(is_rtl("ar"))
        self.assertFalse(is_rtl("en"))

    def test_localize_digits(self):
        self.assertEqual(localize_digits(123, "fa"), "۱۲۳")
        self.assertEqual(localize_digits(123, "ar"), "١٢٣")
        self.assertEqual(localize_digits(123, "en"), "123")
        self.assertEqual(localize_digits(123, "hi"), "१२३")

    def test_normalize_persian(self):
        out = normalize_persian("يك كتاب")
        self.assertIn("ی", out)
        self.assertIn("ک", out)


class TestLocales(unittest.TestCase):
    def test_all_six_langs_present(self):
        for code in LANGS:
            self.assertIn(code, PACKS, f"بستهٔ زبان {code} موجود نیست")

    def test_pack_structure(self):
        required = {"ui", "brand", "story", "content"}
        for code in LANGS:
            pack = PACKS[code]
            self.assertTrue(required.issubset(pack.keys()),
                            f"بستهٔ {code} کلیدهای لازم را ندارد")

    def test_ui_keys(self):
        keys = ["title", "subtitle", "generate_btn", "tabs", "empty_state", "zip_btn"]
        for code in LANGS:
            ui = PACKS[code]["ui"]
            for k in keys:
                self.assertIn(k, ui, f"{code}.ui.{k} موجود نیست")
            self.assertEqual(len(ui["tabs"]), 5, f"{code}: باید ۵ تب باشد")

    def test_lang_direction(self):
        for code in LANGS:
            expected = "rtl" if code in ("fa", "ar") else "ltr"
            self.assertEqual(PACKS[code]["dir"], expected)

    def test_available_languages(self):
        langs = available_languages()
        self.assertEqual(len(langs), 6)

    def test_platforms_all_langs(self):
        base = set(PACKS["fa"]["content"]["platforms"].keys())
        for code in LANGS:
            plats = set(PACKS[code]["content"]["platforms"].keys())
            self.assertEqual(plats, base, f"{code}: پلتفرم‌ها یکسان نیستند")


class TestPackageStructure(unittest.TestCase):
    def setUp(self):
        self.studio = MegaStudio()
        self.pkg = self.studio.build(IDEA, INDUSTRY, AUDIENCE, "fa", "instagram")

    def test_eleven_sections(self):
        self.assertEqual(len(self.pkg["sections"]), 11)

    def test_section_keys_and_order(self):
        expected = ["brand_identity", "brand_story", "narrative", "posts", "stories",
                    "reels", "email", "ads", "personas", "calendar", "kpis"]
        got = [s["key"] for s in self.pkg["sections"]]
        self.assertEqual(got, expected)

    def test_ids_sequential(self):
        self.assertEqual([s["id"] for s in self.pkg["sections"]], list(range(1, 12)))

    def test_counts(self):
        by = {s["key"]: s for s in self.pkg["sections"]}
        self.assertEqual(len(by["posts"]["data"]["items"]), 30)
        self.assertEqual(len(by["stories"]["data"]["items"]), 10)
        self.assertEqual(len(by["reels"]["data"]["items"]), 5)
        self.assertEqual(len(by["email"]["data"]["weeks"]), 4)
        self.assertEqual(len(by["ads"]["data"]["items"]), 5)
        self.assertEqual(len(by["personas"]["data"]["items"]), 3)
        self.assertEqual(len(by["calendar"]["data"]["months"]), 3)
        self.assertEqual(len(by["kpis"]["data"]["items"]), 10)
        self.assertEqual(len(by["narrative"]["data"]["acts"]), 7)

    def test_meta(self):
        m = self.pkg["meta"]
        self.assertEqual(m["sections_count"], 11)
        self.assertTrue(m["brand_name"])
        self.assertTrue(m["tagline"])
        self.assertEqual(m["dir"], "rtl")

    def test_no_unfilled_placeholders(self):
        blob = json.dumps(self.pkg, ensure_ascii=False)
        import re
        leftover = re.findall(r"\{[a-z_]+\}", blob)
        self.assertEqual(leftover, [], f"جای‌نگهدار پرنشده: {leftover[:5]}")

    def test_determinism(self):
        a = MegaStudio().build(IDEA, INDUSTRY, AUDIENCE, "fa", "instagram")
        b = MegaStudio().build(IDEA, INDUSTRY, AUDIENCE, "fa", "instagram")
        self.assertEqual(a["meta"]["brand_name"], b["meta"]["brand_name"])
        self.assertEqual(json.dumps(a["sections"], ensure_ascii=False),
                         json.dumps(b["sections"], ensure_ascii=False))

    def test_different_ideas_differ(self):
        a = self.studio.build("یه کافه می‌خوام", INDUSTRY, AUDIENCE, "fa", "instagram")
        self.assertNotEqual(a["meta"]["brand_name"], self.pkg["meta"]["brand_name"])


class TestAllLanguages(unittest.TestCase):
    def test_build_all_langs(self):
        studio = MegaStudio()
        ideas = {"fa": IDEA, "en": "I want a clothing brand", "ar": "أريد علامة ملابس",
                 "tr": "bir giyim markası", "zh": "我想要一个服装品牌",
                 "hi": "मुझे कपड़ों का ब्रांड चाहिए"}
        for code in LANGS:
            pkg = studio.build(ideas[code], INDUSTRY, AUDIENCE, code, "instagram")
            self.assertEqual(len(pkg["sections"]), 11, f"{code}: تعداد بخش‌ها")
            self.assertEqual(pkg["meta"]["lang"], code)
            self.assertEqual(len(pkg["sections"][3]["data"]["items"]), 30)
            md = studio.to_markdown(pkg)
            self.assertGreater(len(md), 2000, f"{code}: طول Markdown")

    def test_direction_per_lang(self):
        studio = MegaStudio()
        for code in LANGS:
            pkg = studio.build(IDEA, INDUSTRY, AUDIENCE, code, "instagram")
            expected = "rtl" if code in ("fa", "ar") else "ltr"
            self.assertEqual(pkg["meta"]["dir"], expected, code)


class TestPlatforms(unittest.TestCase):
    def test_all_platforms_build(self):
        studio = MegaStudio()
        for p in PLATFORM_CHOICES:
            pkg = studio.build(IDEA, INDUSTRY, AUDIENCE, "fa", p)
            self.assertEqual(len(pkg["sections"]), 11, p)
            self.assertEqual(pkg["meta"]["platform"], p)

    def test_unknown_platform_falls_back(self):
        pkg = MegaStudio().build(IDEA, INDUSTRY, AUDIENCE, "fa", "myspace")
        self.assertEqual(pkg["meta"]["platform"], "instagram")


class TestRendering(unittest.TestCase):
    def setUp(self):
        self.studio = MegaStudio()
        self.pkg = self.studio.build(IDEA, INDUSTRY, AUDIENCE, "fa", "instagram")

    def test_json_roundtrip(self):
        text = self.studio.to_json(self.pkg)
        back = json.loads(text)
        self.assertEqual(len(back["sections"]), 11)

    def test_markdown(self):
        md = self.studio.to_markdown(self.pkg)
        self.assertIn("# ", md)
        self.assertIn("## 1.", md)
        self.assertGreater(len(md), 5000)

    def test_text(self):
        txt = self.studio.to_text(self.pkg)
        self.assertGreater(len(txt), 2000)
        self.assertNotIn("**", txt)

    def test_html_report(self):
        html = self.studio.to_html_report(self.pkg)
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("</html>", html)
        self.assertGreater(len(html), 5000)
        # تعادل ساده تگ‌ها
        self.assertEqual(html.count("<section"), html.count("</section>"))

    def test_export_files(self):
        files = self.studio.export_files(self.pkg)
        self.assertEqual(len(files), 3)
        for name in files:
            self.assertTrue(name.startswith("package-"))

    def test_zip(self):
        data = self.studio.export_zip(self.pkg)
        self.assertGreater(len(data), 3000)
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            names = zf.namelist()
            self.assertIn("report.html", names)
            self.assertIn("README.txt", names)
            self.assertEqual(len(zf.testzip() or ""), 0, "ZIP خراب است")
            for n in names:
                self.assertGreater(len(zf.read(n)), 0, n)


class TestEdgeCases(unittest.TestCase):
    def test_empty_idea(self):
        pkg = MegaStudio().build("", "", "", "fa", "instagram")
        self.assertEqual(len(pkg["sections"]), 11)
        self.assertTrue(pkg["meta"]["idea"])

    def test_english_only_data(self):
        pkg = MegaStudio().build("I want a coffee shop", "cafe", "students", "en", "tiktok")
        self.assertEqual(pkg["meta"]["dir"], "ltr")
        self.assertEqual(pkg["meta"]["platform"], "tiktok")


if __name__ == "__main__":
    unittest.main(verbosity=2)
