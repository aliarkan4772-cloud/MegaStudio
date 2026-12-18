# -*- coding: utf-8 -*-
"""ماژول داستان (PlotTwist) — بخش ۳ پکیج MegaStudio: روایت عمیق برند.

این نسخه قالب‌محور (template-driven) و کاملاً آفلاین است و هیچ GPU یا
مدل زبانی لازم ندارد. ساختار آن با خروجی PlotTwist اصلی (۷ پرده، تضاد،
نقاط چرخش، نتیجه، درس اخلاقی) هم‌راستا است تا در آینده بتوان موتور
PlotTwistِ آموزش‌دیده را جایگزین همین تابع کرد.
"""
from __future__ import annotations

from typing import Dict, List

from .locales import get_pack
from .utils import fill, make_rng, normalize_lang, pick, pick_one


def build_narrative(idea: str, industry: str, audience: str, lang: str,
                    brand_name: str = "", tagline: str = "") -> Dict:
    """روایت عمیق برند را در قالب یک ساختار نمایشی ۷ پرده‌ای می‌سازد."""
    code = normalize_lang(lang)
    pack = get_pack(code)["story"]
    brand_pack = get_pack(code)["brand"]
    rng = make_rng("narrative", idea, industry, audience, code)

    audience_short = (audience or "").split("،")[0].split(",")[0].strip() or audience or "مخاطب"
    brand_name = brand_name or "برند"
    kw = _main_kw(idea, code)

    ctx = {
        "kw": kw,
        "brand": brand_name,
        "audience": audience or "مخاطب هدف",
        "audience_short": audience_short,
        "industry": industry or "کسب‌وکار",
    }

    acts: List[Dict] = []
    for i, (title, body_tpl) in enumerate(zip(pack["acts"], pack["act_bodies"])):
        acts.append({
            "number": i + 1,
            "title": title,
            "body": fill(body_tpl, **ctx),
        })

    conflict = fill(pick_one(rng, pack["conflicts"], ""), **ctx)
    turning = fill(pick_one(rng, pack["turning_points"], ""), **ctx)
    resolution = fill(pick_one(rng, pack["resolutions"], ""), **ctx)
    moral = pick_one(rng, pack["morals"], "")

    # پیام و شعار روایی
    logline = fill(
        "«{brand}» داستان کسانی است که تصمیم گرفتند {kw} را برای {audience_short} دوباره معنا کنند.",
        **ctx)

    return {
        "id": 3,
        "key": "narrative",
        "title": "روایت عمیق",
        "data": {
            "logline": logline,
            "arc": pick_one(rng, pack["narrative_arcs"], ""),
            "arcs": pack["narrative_arcs"],
            "chosen_arc": pick_one(rng, pack["narrative_arcs"], ""),
            "acts": acts,
            "conflict": conflict,
            "turning_point": turning,
            "resolution": resolution,
            "moral": moral,
            "symbols": pick(rng, pack["symbols"], 3),
            "tagline_anchor": tagline,
            "keywords": _keywords(idea, code),
        },
    }


def _main_kw(idea: str, code: str) -> str:
    from .utils import extract_keywords
    kws = extract_keywords(idea, code, limit=4)
    return kws[0] if kws else "برند"


def _keywords(idea: str, code: str) -> List[str]:
    from .utils import extract_keywords
    return extract_keywords(idea, code, limit=6)


__all__ = ["build_narrative"]
