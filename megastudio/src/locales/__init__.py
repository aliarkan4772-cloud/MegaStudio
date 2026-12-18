# -*- coding: utf-8 -*-
"""بسته‌های زبانی MegaStudio — ۶ زبان: فارسی، انگلیسی، عربی، ترکی، چینی، هندی."""
from __future__ import annotations

from typing import Dict, List

from . import ar, en, fa, hi, tr, zh

_MODULES = (fa, en, ar, tr, zh, hi)

PACKS: Dict[str, dict] = {m.PACK["code"]: m.PACK for m in _MODULES}

DEFAULT_LANG = "fa"


def get_pack(code: str) -> dict:
    """بستهٔ زبانی را برمی‌گرداند؛ در صورت نبود، فارسی."""
    key = str(code or "").strip().lower().split("-")[0]
    return PACKS.get(key, PACKS[DEFAULT_LANG])


def available_languages() -> List[dict]:
    """فهرست زبان‌های موجود برای نمایش در رابط کاربری."""
    return [
        {"code": p["code"], "name": p["name"], "native_name": p.get("native_name", p["name"]),
         "dir": p["dir"]}
        for p in PACKS.values()
    ]


__all__ = ["PACKS", "DEFAULT_LANG", "get_pack", "available_languages"]
