# -*- coding: utf-8 -*-
"""اسکریپت ساخت نسخهٔ وب MegaStudio.

بسته‌های زبانی پایتون (src/locales/*.py) را می‌خواند، به JSON تبدیل می‌کند،
ثابت‌های مشترک را می‌سازد و همه را در قالب HTML (web_src/template.html)
به‌همراه موتور و رابط کاربری (web_src/_engine.js و web_src/_render.js)
تزریق می‌کند تا یک فایل HTML کاملاً آفلاین ساخته شود.

خروجی: webpages/megastudio/index.html
"""
from __future__ import annotations

import json
import os
import re
import sys
from typing import Any, Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from src.locales import PACKS, available_languages  # noqa: E402

WEB_SRC = os.path.join(ROOT, "web_src")
OUTPUT = os.path.join(os.path.dirname(ROOT), "index.html")

# ---------------------------------------------------------------- ثابت‌ها

PALETTES = [
    {"primary": "#1F2A44", "secondary": "#3E5C76", "accent": "#F2A65A", "bg": "#F7F9FC", "text": "#111827"},
    {"primary": "#8C6A5D", "secondary": "#C9A227", "accent": "#E0B084", "bg": "#FBF7F2", "text": "#2B2118"},
    {"primary": "#4A5D23", "secondary": "#8A9A5B", "accent": "#D4A017", "bg": "#F6F8F1", "text": "#1E2416"},
    {"primary": "#0B3D5C", "secondary": "#1B7FA8", "accent": "#FF7A59", "bg": "#F2F8FB", "text": "#08222F"},
    {"primary": "#E4572E", "secondary": "#F3A712", "accent": "#29335C", "bg": "#FFF9F2", "text": "#231A12"},
    {"primary": "#22262B", "secondary": "#4B5158", "accent": "#C8A45C", "bg": "#F5F6F7", "text": "#101214"},
    {"primary": "#E36A7A", "secondary": "#F2A9A0", "accent": "#2F4858", "bg": "#FFF6F4", "text": "#2A1B1E"},
    {"primary": "#4B3F72", "secondary": "#7B6BA8", "accent": "#E8C1A0", "bg": "#F7F5FB", "text": "#231C38"},
]

FONTS_FA = ["وزیرمتن", "ایران‌سنس", "دانا", "شبنم", "یکان‌بخش", "صمیم", "استعداد"]
FONTS_LATIN = ["Inter", "Manrope", "Satoshi", "Poppins", "DM Sans", "Work Sans"]

ARCHETYPES = {
    "fa": ["قهرمان ساده‌گو", "راهنمای دانا", "دوست حامی", "معلم صبور",
           "کاشف کنجکاو", "صنعتگر وسواسی", "امیدبخش"],
    "en": ["The Plain-Spoken Hero", "The Wise Guide", "The Supporting Friend",
           "The Patient Teacher", "The Curious Explorer", "The Meticulous Maker", "The Hopeful One"],
    "ar": ["البطل الصريح", "المرشد الحكيم", "الصديق الداعم", "المعلم الصبور",
           "المستكشف الفضولي", "الصانع الدقيق", "صاحب الأمل"],
    "tr": ["Açık Sözlü Kahraman", "Bilge Rehber", "Destekçi Dost",
           "Sabırlı Öğretmen", "Meraklı Kâşif", "Titiz Usta", "Umut Veren"],
    "zh": ["直言的英雄", "智慧的向导", "支持的朋友", "耐心的老师",
           "好奇的探索者", "讲究的匠人", "怀抱希望的人"],
    "hi": ["स्पष्टवक्ता नायक", "ज्ञानी मार्गदर्शक", "साथ देने वाला मित्र",
           "धैर्यवान शिक्षक", "जिज्ञासु खोजी", "बारीक कारीगर", "आशावादी"],
}

STICKERS = {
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

REEL_TITLES = {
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

REEL_AUDIO = {
    "fa": ["موسیقی بی‌کلام آرام", "ترند صوتی روز", "صدای محیط + روایت", "موسیقی انگیزشی", "صدای اصلی"],
    "en": ["Calm instrumental", "Trending audio", "Ambient + voiceover", "Uplifting track", "Original sound"],
    "ar": ["موسيقى هادئة", "صوت رائج", "صوت المحيط + تعليق", "موسيقى محفزة", "صوت أصلي"],
    "tr": ["Sakin enstrümantal", "Trend ses", "Ortam + dış ses", "İlham veren parça", "Orijinal ses"],
    "zh": ["平静纯音乐", "热门音频", "环境音 + 旁白", "励志音乐", "原声"],
    "hi": ["शांत इंस्ट्रुमेंटल", "ट्रेंडिंग ऑडियो", "परिवेश + वॉइसओवर", "प्रेरक ट्रैक", "ओरिजिनल साउंड"],
}

AD_NAMES = {
    "fa": ["آگاهی از برند", "معرفی محصول", "ریمارکتینگ", "اثبات اجتماعی", "فروش فوری"],
    "en": ["Brand awareness", "Product launch", "Remarketing", "Social proof", "Flash sale"],
    "ar": ["الوعي بالعلامة", "إطلاق منتج", "إعادة استهداف", "دليل اجتماعي", "بيع فوري"],
    "tr": ["Marka bilinirliği", "Ürün lansmanı", "Yeniden hedefleme", "Sosyal kanıt", "Flaş indirim"],
    "zh": ["品牌认知", "产品发布", "再营销", "社会证明", "限时抢购"],
    "hi": ["ब्रांड जागरूकता", "उत्पाद लॉन्च", "रीमार्केटिंग", "सामाजिक प्रमाण", "फ़्लैश सेल"],
}

BUDGET_HINTS = {
    "fa": ["۱۰–۲۰٪ بودجه", "۲۵–۳۵٪ بودجه", "۱۵–۲۰٪ بودجه", "۱۵–۲۰٪ بودجه", "۲۰–۲۵٪ بودجه"],
    "en": ["10-20% of budget", "25-35% of budget", "15-20% of budget", "15-20% of budget", "20-25% of budget"],
    "ar": ["١٠–٢٠٪ من الميزانية", "٢٥–٣٥٪", "١٥–٢٠٪", "١٥–٢٠٪", "٢٠–٢٥٪"],
    "tr": ["Bütçenin %10-20'si", "%25-35", "%15-20", "%15-20", "%20-25"],
    "zh": ["预算的 10-20%", "25-35%", "15-20%", "15-20%", "20-25%"],
    "hi": ["बजट का १०-२०%", "२५-३५%", "१५-२०%", "१५-२०%", "२०-२५%"],
}

SECTION_TITLES = {
    "fa": {"brand_identity": "هویت برند", "brand_story": "داستان برند", "narrative": "روایت عمیق",
           "posts": "۳۰ پست شبکه‌های اجتماعی", "stories": "۱۰ استوری", "reels": "۵ ریلز",
           "email": "کمپین ایمیل ۴ هفته‌ای", "ads": "۵ سناریوی تبلیغ",
           "personas": "۳ پرسونای مخاطب", "calendar": "تقویم محتوای ۳ ماهه", "kpis": "KPI و اهداف"},
    "en": {"brand_identity": "Brand Identity", "brand_story": "Brand Story", "narrative": "Deep Narrative",
           "posts": "30 Social Posts", "stories": "10 Stories", "reels": "5 Reels",
           "email": "4-Week Email Campaign", "ads": "5 Ad Scenarios",
           "personas": "3 Audience Personas", "calendar": "3-Month Content Calendar", "kpis": "KPIs & Goals"},
    "ar": {"brand_identity": "هوية العلامة", "brand_story": "قصة العلامة", "narrative": "السرد العميق",
           "posts": "٣٠ منشورًا", "stories": "١٠ ستوريات", "reels": "٥ ريلز",
           "email": "حملة بريد ٤ أسابيع", "ads": "٥ سيناريوهات إعلانية",
           "personas": "٣ شخصيات للجمهور", "calendar": "تقويم محتوى ٣ أشهر", "kpis": "المؤشرات والأهداف"},
    "tr": {"brand_identity": "Marka Kimliği", "brand_story": "Marka Hikâyesi", "narrative": "Derin Anlatı",
           "posts": "30 Sosyal Medya Gönderisi", "stories": "10 Story", "reels": "5 Reels",
           "email": "4 Haftalık E-posta Kampanyası", "ads": "5 Reklam Senaryosu",
           "personas": "3 Hedef Kitle Personası", "calendar": "3 Aylık İçerik Takvimi", "kpis": "KPI ve Hedefler"},
    "zh": {"brand_identity": "品牌形象", "brand_story": "品牌故事", "narrative": "深度叙事",
           "posts": "30 条社交媒体帖子", "stories": "10 条限时动态", "reels": "5 条短视频",
           "email": "4 周邮件营销", "ads": "5 个广告脚本",
           "personas": "3 个受众画像", "calendar": "3 个月内容日历", "kpis": "KPI 与目标"},
    "hi": {"brand_identity": "ब्रांड पहचान", "brand_story": "ब्रांड कहानी", "narrative": "गहरी कथा",
           "posts": "३० सोशल पोस्ट", "stories": "१० स्टोरी", "reels": "५ रील",
           "email": "४-सप्ताह ईमेल अभियान", "ads": "५ विज्ञापन परिदृश्य",
           "personas": "३ दर्शक पर्सोना", "calendar": "३-महीने कंटेंट कैलेंडर", "kpis": "KPI और लक्ष्य"},
}


def _inject_packs() -> Dict[str, Any]:
    """بسته‌های زبانی را برای تزریق در JS آماده می‌کند."""
    packs: Dict[str, Any] = {}
    for code, pack in PACKS.items():
        p = dict(pack)
        p["section_titles"] = SECTION_TITLES.get(code, SECTION_TITLES["en"])
        packs[code] = p
    return packs


def _i18n() -> Dict[str, Any]:
    out = {}
    for code, pack in PACKS.items():
        out[code] = {
            "code": code,
            "native_name": pack.get("native_name", pack["name"]),
            "dir": pack["dir"],
            "ui": pack["ui"],
        }
    return out


def _js(obj: Any) -> str:
    """JSON امن برای درج در <script> (جلوگیری از بسته‌شدن تگ)."""
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def build() -> str:
    with open(os.path.join(WEB_SRC, "template.html"), encoding="utf-8") as f:
        tpl = f.read()
    with open(os.path.join(WEB_SRC, "_engine.js"), encoding="utf-8") as f:
        engine = f.read()
    with open(os.path.join(WEB_SRC, "_render.js"), encoding="utf-8") as f:
        render = f.read()

    const = {
        "palettes": PALETTES,
        "fonts_fa": FONTS_FA,
        "fonts_latin": FONTS_LATIN,
        "archetypes": ARCHETYPES,
        "stickers": STICKERS,
        "reel_titles": REEL_TITLES,
        "reel_audio": REEL_AUDIO,
        "ad_names": AD_NAMES,
        "budget_hints": BUDGET_HINTS,
    }

    html = tpl
    html = html.replace("__PACKS_JSON__", _js(_inject_packs()))
    html = html.replace("__CONST_JSON__", _js(const))
    html = html.replace("__I18N_JSON__", _js(_i18n()))
    html = html.replace("__ENGINE_JS__", engine)
    html = html.replace("__RENDER_JS__", render)
    office_path = os.path.join(WEB_SRC, "_export_office.js")
    if os.path.exists(office_path):
        with open(office_path, encoding="utf-8") as of:
            html = html.replace("</body>", f"<script>\n{of.read()}\n</script>\n</body>")
    autosave_path = os.path.join(WEB_SRC, "_autosave.js")
    if os.path.exists(autosave_path):
        with open(autosave_path, encoding="utf-8") as af:
            html = html.replace("</body>", f"<script>\n{af.read()}\n</script>\n</body>")
    return html


def main() -> int:
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    html = build()
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✓ نوشته شد: {os.path.relpath(OUTPUT)}  ({len(html):,} بایت)")
    print(f"  زبان‌ها: {', '.join(PACKS.keys())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
