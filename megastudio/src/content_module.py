# -*- coding: utf-8 -*-
"""ماژول محتوا (ContentCraft) — بخش‌های ۴ تا ۱۱ پکیج MegaStudio.

تولید می‌کند:
  ۴. ۳۰ پست شبکه‌های اجتماعی
  ۵. ۱۰ استوری
  ۶. ۵ ریلز
  ۷. کمپین ایمیل ۴ هفته‌ای
  ۸. ۵ سناریوی تبلیغ
  ۹. ۳ پرسونای مخاطب
  ۱۰. تقویم محتوای ۳ ماهه
  ۱۱. KPI و اهداف
"""
from __future__ import annotations

from typing import Dict, List

from .locales import get_pack
from .utils import (ascii_slug, cycle, fill, localize_number, make_rng, normalize_lang,
                    pick, pick_one, rotate)

POSTS_COUNT = 30
STORIES_COUNT = 10
REELS_COUNT = 5
WEEKS_COUNT = 4
ADS_COUNT = 5
PERSONAS_COUNT = 3
MONTHS_COUNT = 3


def _ctx(idea: str, industry: str, audience: str, platform: str, lang: str,
         brand: str) -> Dict[str, str]:
    from .utils import extract_keywords
    kws = extract_keywords(idea, lang, limit=6)
    kw = kws[0] if kws else "برند"
    aud_short = (audience or "").split("،")[0].split(",")[0].strip() or audience or "مخاطب"
    return {
        "kw": kw,
        "kw_slug": ascii_slug(kw, "brand"),
        "brand": brand,
        "brand_slug": ascii_slug(brand, "brand"),
        "industry": industry or "کسب‌وکار",
        "industry_slug": ascii_slug(industry or "business", "industry"),
        "audience": audience or "مخاطب هدف",
        "audience_short": aud_short,
        "audience_slug": ascii_slug(aud_short, "audience"),
        "platform": platform,
    }


# ------------------------------------------------------------------ ۴. پست‌ها


def build_posts(idea: str, industry: str, audience: str, platform: str, lang: str,
                brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("posts", idea, industry, audience, platform, code)
    ctx = _ctx(idea, industry, audience, platform, code, brand)

    plat = pack["platforms"].get(platform) or pack["platforms"]["instagram"]
    items: List[Dict] = []
    for i in range(POSTS_COUNT):
        fmt = cycle(pack["formats"], i)
        hook = fill(pack["hooks"][(i * 3) % len(pack["hooks"])], **ctx)
        body = fill(pack["post_bodies"][(i * 5) % len(pack["post_bodies"])], **ctx)
        cta = fill(pack["ctas"][(i * 2) % len(pack["ctas"])], **ctx)
        tags = [fill(t, **ctx) for t in rotate(pack["hashtags"], i, 8)]
        # پلتفرم پیشنهادی برای هر پست (چرخش بین پلتفرم اصلی و دو پلتفرم مکمل)
        plat_keys = list(pack["platforms"].keys())
        suggested = plat_keys[i % min(4, len(plat_keys))]
        sug = pack["platforms"].get(suggested, plat)
        best_time = cycle(sug.get("best_times", ["—"]), i)
        items.append({
            "n": i + 1,
            "format": fmt,
            "hook": hook,
            "body": body,
            "cta": cta,
            "hashtags": tags,
            "platform": sug["name"],
            "platform_key": suggested,
            "best_time": best_time,
            "day": cycle(pack["weekdays"], i),
        })

    return {
        "id": 4,
        "key": "posts",
        "title": "۳۰ پست شبکه‌های اجتماعی",
        "data": {"count": POSTS_COUNT, "items": items,
                 "main_platform": plat["name"],
                 "notes": fill("همهٔ پست‌ها برای «{platform}» و پلتفرم‌های مکمل بهینه شده‌اند.",
                               platform=plat["name"])},
    }


# ------------------------------------------------------------------ ۵. استوری‌ها


def build_stories(idea: str, industry: str, audience: str, platform: str, lang: str,
                  brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("stories", idea, industry, audience, platform, code)
    ctx = _ctx(idea, industry, audience, platform, code, brand)

    items: List[Dict] = []
    for i in range(STORIES_COUNT):
        frame = pack["story_frames"][i % len(pack["story_frames"])]
        body = fill(frame["body"], **ctx)
        if "{n}" in fill(frame["body"], n="X"):
            body = body.replace("{n}", localize_number(1200 + i * 37, code))
        sticker = _story_sticker(code, i)
        items.append({
            "n": i + 1,
            "title": frame["title"],
            "type": frame["type"],
            "body": body,
            "sticker": sticker,
            "theme": cycle(pack["weekly_themes"], i),
        })

    return {"id": 5, "key": "stories", "title": "۱۰ استوری",
            "data": {"count": STORIES_COUNT, "items": items}}


def _story_sticker(code: str, i: int) -> str:
    tables = {
        "fa": ["نظرسنجی دوگزینه‌ای", "پرسش و پاسخ", "امتیازدهی", "شمارش معکوس", "لینک",
               "کوییز", "اسلایدر ایموجی", "پرسش باز"],
        "en": ["Two-option poll", "Question box", "Rating slider", "Countdown", "Link",
               "Quiz", "Emoji slider", "Open question"],
        "ar": ["استطلاع ثنائي", "صندوق سؤال", "شريط تقييم", "عدّ تنازلي", "رابط",
               "اختبار", "منزلق إيموجي", "سؤال مفتوح"],
        "tr": ["İki seçenekli anket", "Soru kutusu", "Puan kaydırıcı", "Geri sayım", "Bağlantı",
               "Test", "Emoji kaydırıcı", "Açık soru"],
        "zh": ["双选项投票", "提问框", "评分滑块", "倒计时", "链接", "小测验", "表情滑块", "开放问题"],
        "hi": ["दो-विकल्प पोल", "प्रश्न बॉक्स", "रेटिंग स्लाइडर", "उलटी गिनती", "लिंक",
               "क्विज़", "इमोजी स्लाइडर", "खुला सवाल"],
    }
    t = tables.get(code, tables["en"])
    return t[i % len(t)]


# ------------------------------------------------------------------ ۶. ریلز


def build_reels(idea: str, industry: str, audience: str, platform: str, lang: str,
                brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("reels", idea, industry, audience, platform, code)
    ctx = _ctx(idea, industry, audience, platform, code, brand)

    titles = _reel_titles(code)
    items: List[Dict] = []
    for i in range(REELS_COUNT):
        beats = [fill(b, **ctx) for b in rotate(pack["reel_beats"], i, 5)]
        hook = fill(pack["hooks"][(i * 4) % len(pack["hooks"])], **ctx)
        cta = fill(pack["ctas"][(i * 3) % len(pack["ctas"])], **ctx)
        items.append({
            "n": i + 1,
            "title": titles[i % len(titles)],
            "hook": hook,
            "beats": beats,
            "duration": localize_number(cycle([22, 30, 35, 45, 28], i), code) + (" ثانیه" if code == "fa" else "s"),
            "audio": _reel_audio(code, i),
            "cta": cta,
            "platform": pack["platforms"]["tiktok"]["name"] if i % 2 == 0
                        else pack["platforms"]["instagram"]["name"],
        })

    return {"id": 6, "key": "reels", "title": "۵ ریلز",
            "data": {"count": REELS_COUNT, "items": items}}


def _reel_titles(code: str) -> List[str]:
    tables = {
        "fa": ["۳ اشتباه رایج", "پشت صحنه در ۳۰ ثانیه", "قبل و بعد", "سؤال پرتکرار", "یک روز با ما"],
        "en": ["3 common mistakes", "Behind the scenes in 30s", "Before & after",
               "Most asked question", "A day with us"],
        "ar": ["٣ أخطاء شائعة", "الكواليس في ٣٠ ثانية", "قبل وبعد", "السؤال الأكثر تكرارًا", "يوم معنا"],
        "tr": ["3 yaygın hata", "30 saniyede perde arkası", "Önce ve sonra",
               "En çok sorulan soru", "Bizimle bir gün"],
        "zh": ["3 个常见错误", "30 秒幕后", "之前和之后", "最常被问的问题", "和我们的一天"],
        "hi": ["३ आम गलतियाँ", "३० सेकंड में पर्दे के पीछे", "पहले और बाद",
               "सबसे ज़्यादा पूछा गया सवाल", "हमारे साथ एक दिन"],
    }
    return tables.get(code, tables["en"])


def _reel_audio(code: str, i: int) -> str:
    fa = ["موسیقی بی‌کلام آرام", "ترند صوتی روز", "صدای محیط + روایت", "موسیقی انگیزشی", "صدای اصلی"]
    en = ["Calm instrumental", "Trending audio", "Ambient + voiceover", "Uplifting track", "Original sound"]
    tables = {"fa": fa, "en": en, "ar": ["موسيقى هادئة", "صوت رائج", "صوت المحيط + تعليق",
                                          "موسيقى محفزة", "صوت أصلي"],
              "tr": ["Sakin enstrümantal", "Trend ses", "Ortam + dış ses", "İlham veren parça", "Orijinal ses"],
              "zh": ["平静纯音乐", "热门音频", "环境音 + 旁白", "励志音乐", "原声"],
              "hi": ["शांत इंस्ट्रुमेंटल", "ट्रेंडिंग ऑडियो", "परिवेश + वॉइसओवर", "प्रेरक ट्रैक", "ओरिजिनल साउंड"]}
    t = tables.get(code, en)
    return t[i % len(t)]


# ------------------------------------------------------------------ ۷. ایمیل


def build_email_campaign(idea: str, industry: str, audience: str, platform: str,
                         lang: str, brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("email", idea, industry, audience, platform, code)
    ctx = _ctx(idea, industry, audience, platform, code, brand)

    weeks: List[Dict] = []
    for i in range(WEEKS_COUNT):
        subject = pack["email_subjects"][i % len(pack["email_subjects"])]
        body = fill(pack["email_bodies"][i % len(pack["email_bodies"])], **ctx)
        cta_body = fill(pick_one(rng, pack["email_ctas"], ""), **ctx)
        body = fill(body, cta=cta_body)
        weeks.append({
            "week": i + 1,
            "label": pack["campaign_weeks"][i % len(pack["campaign_weeks"])],
            "subject": subject,
            "body": body,
            "cta": cta_body,
            "send_day": cycle(pack["weekdays"], i * 2),
            "goal": cycle(pack["weekly_themes"], i),
        })

    return {"id": 7, "key": "email", "title": "کمپین ایمیل ۴ هفته‌ای",
            "data": {"weeks": weeks, "list_growth_hint": "روی هر ایمیل یک CTA واحد بگذار."}}


# ------------------------------------------------------------------ ۸. تبلیغات


def build_ads(idea: str, industry: str, audience: str, platform: str, lang: str,
              brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("ads", idea, industry, audience, platform, code)
    ctx = _ctx(idea, industry, audience, platform, code, brand)

    names = _ad_names(code)
    items: List[Dict] = []
    for i in range(ADS_COUNT):
        hook = fill(pack["ad_hooks"][i % len(pack["ad_hooks"])], **ctx)
        body = fill(pack["ad_bodies"][i % len(pack["ad_bodies"])], **ctx)
        cta = pack["ad_ctas"][i % len(pack["ad_ctas"])]
        items.append({
            "n": i + 1,
            "name": names[i % len(names)],
            "goal": cycle(pack["weekly_themes"], i),
            "hook": hook,
            "body": body,
            "cta": cta,
            "format": cycle(pack["platforms"]["instagram"]["formats"], i),
            "budget_hint": _budget_hint(code, i),
        })

    return {"id": 8, "key": "ads", "title": "۵ سناریوی تبلیغ",
            "data": {"count": ADS_COUNT, "items": items}}


def _ad_names(code: str) -> List[str]:
    tables = {
        "fa": ["آگاهی از برند", "معرفی محصول", "ریمارکتینگ", "اثبات اجتماعی", "فروش فوری"],
        "en": ["Brand awareness", "Product launch", "Remarketing", "Social proof", "Flash sale"],
        "ar": ["الوعي بالعلامة", "إطلاق منتج", "إعادة استهداف", "دليل اجتماعي", "بيع فوري"],
        "tr": ["Marka bilinirliği", "Ürün lansmanı", "Yeniden hedefleme", "Sosyal kanıt", "Flaş indirim"],
        "zh": ["品牌认知", "产品发布", "再营销", "社会证明", "限时抢购"],
        "hi": ["ब्रांड जागरूकता", "उत्पाद लॉन्च", "रीमार्केटिंग", "सामाजिक प्रमाण", "फ़्लैश सेल"],
    }
    return tables.get(code, tables["en"])


def _budget_hint(code: str, i: int) -> str:
    fa = ["۱۰–۲۰٪ بودجه", "۲۵–۳۵٪ بودجه", "۱۵–۲۰٪ بودجه", "۱۵–۲۰٪ بودجه", "۲۰–۲۵٪ بودجه"]
    en = ["10-20% of budget", "25-35% of budget", "15-20% of budget", "15-20% of budget", "20-25% of budget"]
    tables = {"fa": fa, "en": en,
              "ar": ["١٠–٢٠٪ من الميزانية", "٢٥–٣٥٪", "١٥–٢٠٪", "١٥–٢٠٪", "٢٠–٢٥٪"],
              "tr": ["Bütçenin %10-20'si", "%25-35", "%15-20", "%15-20", "%20-25"],
              "zh": ["预算的 10-20%", "25-35%", "15-20%", "15-20%", "20-25%"],
              "hi": ["बजट का १०-२०%", "२५-३५%", "१५-२०%", "१५-२०%", "२०-२५%"]}
    t = tables.get(code, en)
    return t[i % len(t)]


# ------------------------------------------------------------------ ۹. پرسونا


def build_personas(idea: str, industry: str, audience: str, platform: str, lang: str,
                   brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("personas", idea, industry, audience, platform, code)
    ctx = _ctx(idea, industry, audience, platform, code, brand)

    items: List[Dict] = []
    for i in range(PERSONAS_COUNT):
        items.append({
            "n": i + 1,
            "name": pack["persona_names"][i % len(pack["persona_names"])],
            "age": pack["persona_ages"][i % len(pack["persona_ages"])],
            "pain": fill(cycle(pack["persona_pains"], i), **ctx),
            "goal": fill(cycle(pack["persona_goals"], i), **ctx),
            "channel": pack["persona_channels"][i % len(pack["persona_channels"])],
            "trigger": fill(cycle(pack["hooks"], i * 3), **ctx),
        })

    return {"id": 9, "key": "personas", "title": "۳ پرسونای مخاطب",
            "data": {"count": PERSONAS_COUNT, "items": items}}


# ------------------------------------------------------------------ ۱۰. تقویم


def build_calendar(idea: str, industry: str, audience: str, platform: str, lang: str,
                   brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("calendar", idea, industry, audience, platform, code)
    ctx = _ctx(idea, industry, audience, platform, code, brand)

    months: List[Dict] = []
    for m in range(MONTHS_COUNT):
        theme = pack["monthly_themes"][m % len(pack["monthly_themes"])]
        weeks: List[Dict] = []
        for w in range(WEEKS_COUNT):
            rows = []
            for d in range(7):
                ctype = cycle(pack["content_types"], (m * 4 + w) * 3 + d)
                topic = fill(cycle(pack["hooks"], (m * 7 + w * 3 + d) * 2), **ctx)
                rows.append({
                    "day": cycle(pack["weekdays"], d),
                    "day_short": cycle(pack["weekday_short"], d),
                    "type": ctype,
                    "topic": topic[:90],
                    "platform": cycle([p["name"] for p in pack["platforms"].values()],
                                      (m + w + d) * 2),
                })
            weeks.append({
                "week": w + 1,
                "theme": pack["weekly_themes"][(m * 2 + w) % len(pack["weekly_themes"])],
                "rows": rows,
            })
        months.append({"month": m + 1, "theme": theme, "weeks": weeks})

    return {"id": 10, "key": "calendar", "title": "تقویم محتوای ۳ ماهه",
            "data": {"months": months, "posts_per_week": 7,
                     "note": "هفته‌ای ۷ اسلات محتوا؛ در صورت کمبود وقت، اسلات‌های «ریلز» و «کاروسل» را اولویت بده."}}


# ------------------------------------------------------------------ ۱۱. KPI


def build_kpis(idea: str, industry: str, audience: str, platform: str, lang: str,
               brand: str) -> Dict:
    code = normalize_lang(lang)
    pack = get_pack(code)["content"]
    rng = make_rng("kpis", idea, industry, audience, platform, code)

    targets = ["۳٪+", "۵٪+", "۲.۵x+", "۱.۵٪+", "+۱۰٪ ماهانه", "۶۰٪+",
               "۳ برابر CPA", "۱.۲٪+", "زیر ۵٪", "۲۵٪+"]
    fa_targets = ["۳٪+", "۵٪+", "۲٫۵x+", "۱٫۵٪+", "+۱۰٪ ماهانه", "۶۰٪+",
                  "۳ برابر CPA", "۱٫۲٪+", "زیر ۵٪", "۲۵٪+"]
    if code != "fa":
        fa_targets = targets

    items: List[Dict] = []
    for i, name in enumerate(pack["kpi_names"]):
        items.append({
            "n": i + 1,
            "name": name,
            "target": fa_targets[i % len(fa_targets)],
            "cadence": cycle(["هفتگی", "هفتگی", "ماهانه", "هفتگی", "ماهانه"], i),
        })

    return {"id": 11, "key": "kpis", "title": "KPI و اهداف",
            "data": {"items": items, "review_cadence": "بازبینی هفتگی + گزارش ماهانه"}}


__all__ = [
    "build_posts", "build_stories", "build_reels", "build_email_campaign",
    "build_ads", "build_personas", "build_calendar", "build_kpis",
]
