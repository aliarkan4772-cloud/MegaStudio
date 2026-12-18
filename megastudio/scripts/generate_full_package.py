#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اسکریپت خط فرمان MegaStudio — ساخت پکیج کامل از ترمینال.

نمونه‌ها:
    python scripts/generate_full_package.py \\
        --idea "یه برند پوشاک می‌خوام" --industry پوشاک \\
        --audience "جوان‌های ۱۸-۳۰ ساله" --lang fa --platform instagram

    python scripts/generate_full_package.py --idea "a coffee brand" --lang en --out ./out

خروجی‌ها: JSON، Markdown، TXT، HTML و ZIP در پوشهٔ --out
"""
from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import MegaStudio, PLATFORM_CHOICES, available_languages  # noqa: E402
from src.utils import ascii_slug  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="megastudio",
        description="MegaStudio — از یک ایده، پکیج کامل برند + محتوا + داستان")
    p.add_argument("--idea", "-i", required=True, help="ایدهٔ کوتاه")
    p.add_argument("--industry", default="", help="صنعت")
    p.add_argument("--audience", default="", help="مخاطب هدف")
    p.add_argument("--lang", "-l", default="fa",
                   help="زبان خروجی: fa, en, ar, tr, zh, hi")
    p.add_argument("--platform", "-p", default="instagram",
                   choices=PLATFORM_CHOICES, help="پلتفرم اصلی")
    p.add_argument("--out", "-o", default="./out", help="پوشهٔ خروجی")
    p.add_argument("--quiet", "-q", action="store_true", help="خروجی کمتر")
    p.add_argument("--list-langs", action="store_true", help="نمایش زبان‌های موجود")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    if args.list_langs:
        for l in available_languages():
            print(f"  {l['code']:>3}  {l['native_name']:<12} ({l['name']})  dir={l['dir']}")
        return 0

    studio = MegaStudio()
    package = studio.build(args.idea, args.industry, args.audience,
                           args.lang, args.platform)
    meta = package["meta"]

    os.makedirs(args.out, exist_ok=True)
    slug = ascii_slug(meta["brand_name"], "package")

    files = studio.export_files(package)
    files["report.html"] = studio.to_html_report(package)
    for name, content in files.items():
        path = os.path.join(args.out, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        if not args.quiet:
            print(f"  ✓ {path}  ({len(content):,} بایت)")

    zip_name = f"megastudio-{slug}.zip"
    zip_path = os.path.join(args.out, zip_name)
    with open(zip_path, "wb") as f:
        f.write(studio.export_zip(package))

    if not args.quiet:
        print()
        print(f"🎬 برند: {meta['brand_name']} — {meta['tagline']}")
        print(f"📦 {meta['sections_count']} بخش · زبان {meta['lang']} · پلتفرم {meta['platform']}")
        print(f"🗜️  {zip_path}")

    # خروجی JSON خلاصه روی stdout (برای خط لوله)
    import json
    print(json.dumps({"brand": meta["brand_name"], "slug": slug,
                      "sections": meta["sections_count"],
                      "zip": zip_path, "out": args.out},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
