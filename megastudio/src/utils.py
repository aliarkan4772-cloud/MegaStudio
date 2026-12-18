# -*- coding: utf-8 -*-
"""ابزارهای مشترک پروژهٔ MegaStudio.

شامل: تولید اعداد تصادفی پایدار (deterministic)، بومی‌سازی اعداد برای هر زبان،
تشخیص راست‌به‌چپ، قالب‌بندی امن متن، و کمک‌کارهای متنی.
"""
from __future__ import annotations

import hashlib
import random
import re
from typing import Any, Iterable, List, Sequence

# ---------------------------------------------------------------- زبان‌ها

SUPPORTED_LANGS = ("fa", "en", "ar", "tr", "zh", "hi")
RTL_LANGS = frozenset({"fa", "ar"})

LANG_ALIASES = {
    "persian": "fa", "farsi": "fa", "فارسی": "fa",
    "english": "en", "انگلیسی": "en",
    "arabic": "ar", "عربی": "ar",
    "turkish": "tr", "turkce": "tr", "ترکی": "tr",
    "chinese": "zh", "mandarin": "zh", "چینی": "zh",
    "hindi": "hi", "هندی": "hi",
}

_DIGIT_MAPS = {
    "fa": str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"),
    "ar": str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"),
    "hi": str.maketrans("0123456789", "०१२३४५६७८९"),
}


def normalize_lang(code: str) -> str:
    """کد زبان را به یکی از کدهای پشتیبانی‌شده تبدیل می‌کند."""
    if not code:
        return "fa"
    low = str(code).strip().lower()
    if low in SUPPORTED_LANGS:
        return low
    if low in LANG_ALIASES:
        return LANG_ALIASES[low]
    # تطبیق نسبی مانند "fa-IR" یا "en-US"
    base = low.split("-")[0].split("_")[0]
    if base in SUPPORTED_LANGS:
        return base
    return "fa"


def is_rtl(lang: str) -> bool:
    """آیا زبان راست‌به‌چپ است؟"""
    return normalize_lang(lang) in RTL_LANGS


def text_direction(lang: str) -> str:
    return "rtl" if is_rtl(lang) else "ltr"


# ---------------------------------------------------------------- اعداد


def localize_digits(value: Any, lang: str) -> str:
    """ارقام لاتین را به ارقام بومی زبان مقصد تبدیل می‌کند."""
    text = str(value)
    table = _DIGIT_MAPS.get(normalize_lang(lang))
    return text.translate(table) if table else text


def localize_number(value: Any, lang: str) -> str:
    """نام مستعار برای localize_digits (خوانایی بهتر در کد)."""
    return localize_digits(value, lang)


# ---------------------------------------------------------------- تصادف پایدار


def stable_seed(*parts: Any) -> int:
    """از چند مقدار، یک عدد صحیح پایدار می‌سازد (SHA-256).

    یعنی با ورودی یکسان، همیشه خروجی یکسان تولید می‌شود.
    """
    payload = "::".join(str(p) for p in parts)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return int(digest[:12], 16)


def make_rng(*parts: Any) -> random.Random:
    """یک مولد تصادفی قابل بازتولید می‌سازد."""
    return random.Random(stable_seed(*parts))


# ---------------------------------------------------------------- انتخاب از فهرست


def pick(rng: random.Random, seq: Sequence[Any], k: int) -> List[Any]:
    """k عضو متمایز و تصادفی از fهرست برمی‌گرداند."""
    items = list(seq or [])
    if not items or k <= 0:
        return []
    if k >= len(items):
        out = items[:]
        rng.shuffle(out)
        return out
    return rng.sample(items, k)


def pick_one(rng: random.Random, seq: Sequence[Any], default: Any = "") -> Any:
    items = list(seq or [])
    return rng.choice(items) if items else default


def cycle(seq: Sequence[Any], index: int, default: Any = "") -> Any:
    """عضو فهرست را با چرخش انتخاب می‌کند (برای تولید انبوه بدون تکرار زودهنگام)."""
    items = list(seq or [])
    return items[index % len(items)] if items else default


def rotate(seq: Sequence[Any], start: int, count: int) -> List[Any]:
    """count عضو از فهرست، با شروع از index مشخص و چرخش نرم."""
    items = list(seq or [])
    if not items:
        return []
    return [items[(start + i) % len(items)] for i in range(count)]


# ---------------------------------------------------------------- متن


class _SafeDict(dict):
    def __missing__(self, key):  # noqa: D105
        return ""


def fill(template: str, **kwargs: Any) -> str:
    """قالب‌بندی امن: کلیدهای ناموجود باعث خطا نمی‌شوند."""
    try:
        return str(template).format_map(_SafeDict(**kwargs))
    except Exception:
        return str(template)


def normalize_space(text: str) -> str:
    """فاصله‌های اضافی و خطوط خالی را جمع می‌کند."""
    if text is None:
        return ""
    return re.sub(r"\s+", " ", str(text)).strip()


_PERSIAN_ZWNJ = "\u200c"


def normalize_persian(text: str) -> str:
    """اصلاح فاصله‌گذاری فارسی: نیم‌فاصله و حروف عربی رایج."""
    if not text:
        return ""
    out = str(text)
    out = out.replace("ي", "ی").replace("ك", "ک")
    # «می» جدا افتاده را به نیم‌فاصله تبدیل می‌کند
    out = re.sub(r"\bمی\s+(?=[\u0600-\u06FF])", "می" + _PERSIAN_ZWNJ, out)
    out = re.sub(r"\bنمی\s+(?=[\u0600-\u06FF])", "نمی" + _PERSIAN_ZWNJ, out)
    out = re.sub(r"\bها\b", _PERSIAN_ZWNJ + "ها", out)
    return re.sub(r"ه‌ها\s*$", _PERSIAN_ZWNJ + "ها", out)


_STOPWORDS = {
    "fa": {"می‌خوام", "میخوام", "یه", "یک", "برند", "برای", "می", "خواهم", "داشتن",
           "می‌کنم", "کنم", "بسازم", "بزنم", "دارم", "بود", "است", "و", "با", "از", "که"},
    "en": {"i", "want", "a", "an", "the", "for", "to", "my", "make", "build", "brand", "of", "and"},
    "ar": {"أريد", "اريد", "علامة", "تجارية", "من", "على", "في", "و", "أن", "ان"},
    "tr": {"istiyorum", "bir", "marka", "için", "ve", "ile", "bu"},
    "zh": {"我", "想要", "一个", "品牌", "的", "和", "为"},
    "hi": {"मुझे", "चाहिए", "एक", "ब्रांड", "के", "लिए", "और"},
}


# عبارت‌های پرکنندهٔ چینی — چون متن چینی فاصله ندارد، باید حذف شوند
_CJK_FILLER = ("我想要", "我要", "想要", "我想", "想做", "要做", "一个", "一家", "做个",
               "我的", "帮我", "給我", "给我", "关于", "的", "我", "想", "要", "做", "开",
               "搞", "品牌", "公司", "店铺")


def extract_keywords(text: str, lang: str = "fa", limit: int = 6) -> List[str]:
    """کلمات کلیدی متن ایده را استخراج می‌کند (بدون کلمات ایست)."""
    code = normalize_lang(lang)
    words = re.findall(r"[^\s،,.!?؛;:«»\"'()\[\]{}]+", str(text or ""))
    stop = _STOPWORDS.get(code, set())
    out: List[str] = []
    for w in words:
        clean = w.strip()
        if len(clean) < 2:
            continue
        if clean in stop:
            continue
        if code == "zh":
            stripped = clean
            for filler in _CJK_FILLER:
                stripped = stripped.replace(filler, "")
            if len(stripped) >= 2:
                clean = stripped
        if clean not in out:
            out.append(clean)
        if len(out) >= limit:
            break
    return out or ["برند"]


def clip(text: str, length: int = 120, suffix: str = "…") -> str:
    """متن را تا طول مشخص کوتاه می‌کند."""
    text = normalize_space(text)
    if len(text) <= length:
        return text
    return text[: max(0, length - len(suffix))].rstrip() + suffix


def ascii_slug(text: str, fallback: str = "item") -> str:
    """نام فایل امن و انگلیسی می‌سازد."""
    base = re.sub(r"[^a-zA-Z0-9]+", "-", str(text or "").strip().lower())
    base = re.sub(r"-{2,}", "-", base).strip("-")
    return base or fallback


def bullet_list(items: Iterable[Any], bullet: str = "•") -> str:
    """فهرست را به متن گلوله‌ای تبدیل می‌کند."""
    return "\n".join(f"{bullet} {item}" for item in items)


def chunk(items: Sequence[Any], size: int) -> List[List[Any]]:
    """فهرست را به تکه‌های با اندازهٔ مشخص می‌شکند."""
    items = list(items or [])
    return [items[i:i + size] for i in range(0, len(items), size)] or [[]]


def percent(part: int, whole: int, lang: str = "fa") -> str:
    """درصد را با ارقام بومی برمی‌گرداند."""
    if not whole:
        return localize_number(0, lang) + "٪"
    value = round(part * 100 / whole)
    return localize_number(value, lang) + "٪"


__all__ = [
    "SUPPORTED_LANGS", "RTL_LANGS", "normalize_lang", "is_rtl", "text_direction",
    "localize_digits", "localize_number", "stable_seed", "make_rng", "pick",
    "pick_one", "cycle", "rotate", "fill", "normalize_space", "normalize_persian",
    "extract_keywords", "clip", "ascii_slug", "bullet_list", "chunk", "percent",
]
