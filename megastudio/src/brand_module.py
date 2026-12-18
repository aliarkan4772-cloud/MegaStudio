# -*- coding: utf-8 -*-
"""ماژول برند (BrandForge) — بخش ۱ و ۲ پکیج MegaStudio.

خروجی:
  * هویت برند: نام، شعار، رنگ‌ها، فونت، لحن، کهن‌الگو، ارزش‌ها
  * داستان برند: مبدأ، ماموریت، چشم‌انداز، ارزش‌ها
"""
from __future__ import annotations

from typing import Dict, List

from .locales import get_pack
from .utils import (ascii_slug, cycle, extract_keywords, fill, make_rng, normalize_lang,
                    pick, pick_one, rotate)

# پالت‌های رنگی آماده (hex) هم‌ترتیب با brand.palette_names
_PALETTES = [
    {"primary": "#1F2A44", "secondary": "#3E5C76", "accent": "#F2A65A",
     "bg": "#F7F9FC", "text": "#111827"},
    {"primary": "#8C6A5D", "secondary": "#C9A227", "accent": "#E0B084",
     "bg": "#FBF7F2", "text": "#2B2118"},
    {"primary": "#4A5D23", "secondary": "#8A9A5B", "accent": "#D4A017",
     "bg": "#F6F8F1", "text": "#1E2416"},
    {"primary": "#0B3D5C", "secondary": "#1B7FA8", "accent": "#FF7A59",
     "bg": "#F2F8FB", "text": "#08222F"},
    {"primary": "#E4572E", "secondary": "#F3A712", "accent": "#29335C",
     "bg": "#FFF9F2", "text": "#231A12"},
    {"primary": "#22262B", "secondary": "#4B5158", "accent": "#C8A45C",
     "bg": "#F5F6F7", "text": "#101214"},
    {"primary": "#E36A7A", "secondary": "#F2A9A0", "accent": "#2F4858",
     "bg": "#FFF6F4", "text": "#2A1B1E"},
    {"primary": "#4B3F72", "secondary": "#7B6BA8", "accent": "#E8C1A0",
     "bg": "#F7F5FB", "text": "#231C38"},
]

_FONTS_FA = ["وزیرمتن", "ایران‌سنس", "دانا", "شبنم", "یکان‌بخش", "صمیم", "استعداد"]
_FONTS_LATIN = ["Inter", "Manrope", "Satoshi", "Poppins", "DM Sans", "Work Sans"]

# نگاشت کهن‌الگوها برای زبان‌های مختلف (فهرست اصلی در بستهٔ فارسی/انگلیسی است)
_ARCHETYPES = {
    "fa": ["قهرمان ساده‌گو", "راهنمای دانا", "دوست حامی", "معلم صبور",
           "کاشف کنجکاو", "صنعتگر وسواسی", "امیدبخش"],
    "en": ["The Plain-Spoken Hero", "The Wise Guide", "The Supporting Friend",
           "The Patient Teacher", "The Curious Explorer", "The Meticulous Maker",
           "The Hopeful One"],
    "ar": ["البطل الصريح", "المرشد الحكيم", "الصديق الداعم", "المعلم الصبور",
           "المستكشف الفضولي", "الصانع الدقيق", "صاحب الأمل"],
    "tr": ["Açık Sözlü Kahraman", "Bilge Rehber", "Destekçi Dost",
           "Sabırlı Öğretmen", "Meraklı Kâşif", "Titiz Usta", "Umut Veren"],
    "zh": ["直言的英雄", "智慧的向导", "支持的朋友", "耐心的老师",
           "好奇的探索者", "讲究的匠人", "怀抱希望的人"],
    "hi": ["स्पष्टवक्ता नायक", "ज्ञानी मार्गदर्शक", "साथ देने वाला मित्र",
           "धैर्यवान शिक्षक", "जिज्ञासु खोजी", "बारीक कारीगर", "आशावादी"],
}


def _kw_forms(idea: str, industry: str, lang: str) -> Dict[str, str]:
    """شکل‌های مختلف کلیدواژهٔ اصلی را می‌سازد (برای درج در قالب‌ها)."""
    kws = extract_keywords(idea, lang, limit=6)
    main = kws[0] if kws else "برند"
    return {
        "kw": main,
        "kw_slug": ascii_slug(main, "brand"),
        "industry": industry or "کسب‌وکار",
        "industry_slug": ascii_slug(industry or "business", "industry"),
        "keywords": kws,
    }


def build_brand_identity(idea: str, industry: str, audience: str, lang: str,
                         platform: str = "instagram") -> Dict:
    """هویت برند را می‌سازد (بخش ۱)."""
    code = normalize_lang(lang)
    pack = get_pack(code)["brand"]
    rng = make_rng("brand", idea, industry, audience, code)
    forms = _kw_forms(idea, industry, code)

    # --- نام برند
    a = pick_one(rng, pack["name_prefix"], "نو")
    b = pick_one(rng, pack["name_suffix"], "گاه")
    pattern = rng.choice(pack["name_patterns"])
    brand_name = fill(pattern, a=a, b=b, kw=forms["kw"]).strip()
    brand_name = brand_name.replace("{a}", a).replace("{b}", b)
    brand_name = " ".join(brand_name.split())

    audience_short = (audience or "").split("،")[0].split(",")[0].strip() or audience or "مخاطب"

    # --- شعار
    tagline = fill(pick_one(rng, pack["tagline_templates"], ""),
                   kw=forms["kw"], brand=brand_name, audience_short=audience_short,
                   industry=forms["industry"])

    # --- ماموریت و چشم‌انداز
    mission = fill(pick_one(rng, pack["mission_templates"], ""),
                   kw=forms["kw"], audience=audience or "مخاطب هدف",
                   industry=forms["industry"], brand=brand_name)
    vision = fill(pick_one(rng, pack["vision_templates"], ""),
                  kw=forms["kw"], audience=audience or "مخاطب هدف",
                  audience_short=audience_short, industry=forms["industry"], brand=brand_name)

    # --- ارزش‌ها
    values = pick(rng, pack["values"], 5)

    # --- لحن
    tone_main = pick_one(rng, pack["tone_words"], "")
    tone = {
        "summary": tone_main,
        "do": pick(rng, pack["voice_do"], min(4, len(pack["voice_do"]))),
        "dont": pick(rng, pack["voice_dont"], min(4, len(pack["voice_dont"]))),
    }

    # --- کهن‌الگو
    arch_pool = _ARCHETYPES.get(code, _ARCHETYPES["en"])
    archetype = pick_one(rng, arch_pool, "")

    # --- رنگ‌ها
    palette_idx = rng.randrange(len(_PALETTES))
    palette = dict(_PALETTES[palette_idx])
    palette_name = pack["palette_names"][palette_idx % len(pack["palette_names"])]
    palette["name"] = palette_name

    # --- فونت
    if code in ("fa", "ar"):
        fonts = {"heading": pick_one(rng, _FONTS_FA, "وزیرمتن"),
                 "body": pick_one(rng, _FONTS_FA, "ایران‌سنس")}
    else:
        fonts = {"heading": pick_one(rng, _FONTS_LATIN, "Inter"),
                 "body": pick_one(rng, _FONTS_LATIN, "Manrope")}
    fonts["pair_note"] = pick_one(rng, pack["font_pairs"], "")

    # --- شعارهای جایگزین
    alt_slogans = [fill(t, kw=forms["kw"], brand=brand_name, audience_short=audience_short)
                   for t in rotate(pack["tagline_templates"], palette_idx, 3)]

    return {
        "id": 1,
        "key": "brand_identity",
        "title": "هویت برند",
        "data": {
            "name": brand_name,
            "name_slug": ascii_slug(brand_name, "brand-name"),
            "tagline": tagline,
            "alt_taglines": alt_slogans,
            "slogan_style": pick_one(rng, pack["slogan_style"], ""),
            "archetype": archetype,
            "industry": industry,
            "audience": audience,
            "platform": platform,
            "palette": palette,
            "fonts": fonts,
            "tone": tone,
            "values": values,
        },
    }


def build_brand_story(idea: str, industry: str, audience: str, lang: str,
                      brand_name: str = "") -> Dict:
    """داستان برند را می‌سازد (بخش ۲)."""
    code = normalize_lang(lang)
    pack = get_pack(code)["brand"]
    rng = make_rng("brandstory", idea, industry, audience, code)
    forms = _kw_forms(idea, industry, code)
    if not brand_name:
        brand_name = build_brand_identity(idea, industry, audience, lang)["data"]["name"]
    audience_short = (audience or "").split("،")[0].split(",")[0].strip() or audience or "مخاطب"

    origin = fill(pick_one(rng, pack["origin_templates"], ""), kw=forms["kw"],
                  brand=brand_name, audience=audience or "مخاطب هدف",
                  industry=forms["industry"])
    mission = fill(pick_one(rng, pack["mission_templates"], ""), kw=forms["kw"],
                   audience=audience or "مخاطب هدف", brand=brand_name,
                   industry=forms["industry"])
    vision = fill(pick_one(rng, pack["vision_templates"], ""), kw=forms["kw"],
                  audience=audience or "مخاطب هدف", audience_short=audience_short,
                  industry=forms["industry"], brand=brand_name)

    return {
        "id": 2,
        "key": "brand_story",
        "title": "داستان برند",
        "data": {
            "origin": origin,
            "mission": mission,
            "vision": vision,
            "values": pick(rng, pack["values"], 5),
            "promise": fill(
                "ما به {audience} قول می‌دهیم که هر بار {kw}، همان تجربهٔ روز اول را داشته باشند.",
                audience=audience or "مخاطب هدف", kw=forms["kw"]),
            "keywords": forms["keywords"],
        },
    }


__all__ = ["build_brand_identity", "build_brand_story"]
