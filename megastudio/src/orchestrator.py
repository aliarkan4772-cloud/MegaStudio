# -*- coding: utf-8 -*-
"""هماهنگ‌کنندهٔ MegaStudio — سه ماژول را به یک پکیج کامل تبدیل می‌کند.

گردش کار:
    ایدهٔ کاربر → [BrandForge] هویت و داستان برند
                → [PlotTwist]  روایت عمیق برند
                → [ContentCraft] پست/استوری/ریلز/ایمیل/تبلیغ/پرسونا/تقویم/KPI
                → خروجی: پکیج کامل (dict) + رندرها (JSON / Markdown / HTML / ZIP)
"""
from __future__ import annotations

import io
import json
import zipfile
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from . import brand_module, content_module, story_module
from .locales import available_languages, get_pack
from .utils import ascii_slug, is_rtl, localize_number, normalize_lang

PKG_VERSION = "1.0.0"
DEFAULT_PLATFORM = "instagram"

PLATFORM_CHOICES = [
    "instagram", "tiktok", "youtube", "twitter", "linkedin",
    "telegram", "blog", "email", "pinterest", "google",
]


class MegaStudio:
    """سازندهٔ پکیج کامل برند + محتوا + داستان."""

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        self.config = dict(config or {})

    # ------------------------------------------------------------ اصلی

    def build(self, idea: str, industry: str = "", audience: str = "",
              lang: str = "fa", platform: str = DEFAULT_PLATFORM) -> Dict[str, Any]:
        """پکیج کامل ۱۱ بخشی را می‌سازد."""
        code = normalize_lang(lang)
        platform = (platform or DEFAULT_PLATFORM).strip().lower()
        if platform not in PLATFORM_CHOICES:
            platform = DEFAULT_PLATFORM

        idea = (idea or "").strip() or "یک کسب‌وکار تازه"
        industry = (industry or "").strip()
        audience = (audience or "").strip()

        # ۱ و ۲ — BrandForge
        identity = brand_module.build_brand_identity(idea, industry, audience, code, platform)
        brand_name = identity["data"]["name"]
        tagline = identity["data"]["tagline"]
        story = brand_module.build_brand_story(idea, industry, audience, code, brand_name)

        # ۳ — PlotTwist
        narrative = story_module.build_narrative(
            idea, industry, audience, code, brand_name, tagline)

        # ۴ تا ۱۱ — ContentCraft
        posts = content_module.build_posts(idea, industry, audience, platform, code, brand_name)
        stories = content_module.build_stories(idea, industry, audience, platform, code, brand_name)
        reels = content_module.build_reels(idea, industry, audience, platform, code, brand_name)
        email = content_module.build_email_campaign(idea, industry, audience, platform, code, brand_name)
        ads = content_module.build_ads(idea, industry, audience, platform, code, brand_name)
        personas = content_module.build_personas(idea, industry, audience, platform, code, brand_name)
        calendar = content_module.build_calendar(idea, industry, audience, platform, code, brand_name)
        kpis = content_module.build_kpis(idea, industry, audience, platform, code, brand_name)

        sections = [identity, story, narrative, posts, stories, reels,
                    email, ads, personas, calendar, kpis]

        return {
            "meta": {
                "app": "MegaStudio",
                "version": PKG_VERSION,
                "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "lang": code,
                "dir": "rtl" if is_rtl(code) else "ltr",
                "idea": idea,
                "industry": industry,
                "audience": audience,
                "platform": platform,
                "sections_count": len(sections),
                "brand_name": brand_name,
                "tagline": tagline,
                "module_chain": {
                    "brand": "BrandForge",
                    "story": "PlotTwist",
                    "content": "ContentCraft",
                },
            },
            "sections": sections,
        }

    # ------------------------------------------------------------ رندرها

    def to_json(self, package: Dict[str, Any]) -> str:
        return json.dumps(package, ensure_ascii=False, indent=2)

    def to_markdown(self, package: Dict[str, Any]) -> str:
        meta = package["meta"]
        code = meta["lang"]
        pack = get_pack(code)
        L = pack["content"]
        out: List[str] = []
        out.append(f"# {pack['ui']['title']} — {meta['brand_name']}")
        out.append(f"> {meta['tagline']}")
        out.append("")
        out.append(f"- **{pack['ui']['idea_label']}:** {meta['idea']}")
        out.append(f"- **{pack['ui']['industry_label']}:** {meta['industry'] or '—'}")
        out.append(f"- **{pack['ui']['audience_label']}:** {meta['audience'] or '—'}")
        out.append(f"- **{pack['ui']['language_label']}:** {pack['native_name']}")
        out.append(f"- **{pack['ui']['platform_label']}:** {meta['platform']}")
        out.append(f"- **{pack['ui']['sections_count']}:** {localize_number(len(package['sections']), code)}")
        out.append("")
        out.append("---")
        out.append("")

        for sec in package["sections"]:
            out.append(f"## {sec['id']}. {sec['title']}")
            out.append("")
            out.extend(self._render_section_md(sec, code, L))
            out.append("")
            out.append("---")
            out.append("")

        out.append(f"*{pack['ui']['offline_note']}*")
        return "\n".join(out)

    def _render_section_md(self, sec: Dict[str, Any], code: str, L: Dict) -> List[str]:
        key, d = sec["key"], sec["data"]
        out: List[str] = []

        if key == "brand_identity":
            out.append(f"**{d['name']}** — {d['tagline']}")
            out.append("")
            pal = d["palette"]
            out.append(f"- شعار: {d['tagline']}")
            out.append(f"- سبک شعار: {d['slogan_style']}")
            out.append(f"- کهن‌الگو: {d['archetype']}")
            out.append(f"- لحن: {d['tone']['summary']}")
            out.append(f"- رنگ اصلی: `{pal['primary']}` · مکمل: `{pal['secondary']}` · تأکیدی: `{pal['accent']}`")
            out.append(f"- پالت: {pal['name']}")
            out.append(f"- فونت عنوان: {d['fonts']['heading']} · فونت متن: {d['fonts']['body']}")
            out.append("")
            out.append("**ارزش‌ها:** " + " · ".join(d["values"]))
            out.append("")
            out.append("**بایدها:**")
            out.extend([f"- {x}" for x in d["tone"]["do"]])
            out.append("")
            out.append("**نبایدها:**")
            out.extend([f"- {x}" for x in d["tone"]["dont"]])
            out.append("")
            out.append("**شعارهای جایگزین:**")
            out.extend([f"- {x}" for x in d["alt_taglines"]])

        elif key == "brand_story":
            out.append(f"**مبدأ:** {d['origin']}")
            out.append("")
            out.append(f"**ماموریت:** {d['mission']}")
            out.append("")
            out.append(f"**چشم‌انداز:** {d['vision']}")
            out.append("")
            out.append(f"**قول برند:** {d['promise']}")
            out.append("")
            out.append("**ارزش‌ها:** " + " · ".join(d["values"]))

        elif key == "narrative":
            out.append(f"**لوگ‌لاین:** {d['logline']}")
            out.append("")
            out.append(f"**قوس روایی:** {d['arc']}")
            out.append("")
            for act in d["acts"]:
                out.append(f"### {act['title']}")
                out.append("")
                out.append(act["body"])
                out.append("")
            out.append(f"**تضاد اصلی:** {d['conflict']}")
            out.append("")
            out.append(f"**نقطهٔ چرخش:** {d['turning_point']}")
            out.append("")
            out.append(f"**نتیجه:** {d['resolution']}")
            out.append("")
            out.append(f"**درس اخلاقی:** {d['moral']}")
            out.append("")
            out.append("**نمادها:** " + " · ".join(d["symbols"]))

        elif key == "posts":
            out.append(d["notes"])
            out.append("")
            for it in d["items"]:
                out.append(f"### {it['n']}. {it['format']} — {it['platform']} ({it['day']} · {it['best_time']})")
                out.append("")
                out.append(f"**قلاب:** {it['hook']}")
                out.append("")
                out.append(it["body"])
                out.append("")
                out.append(f"**CTA:** {it['cta']}")
                out.append("")
                out.append(" ".join(it["hashtags"]))
                out.append("")

        elif key == "stories":
            for it in d["items"]:
                out.append(f"- **{it['n']}. {it['title']}** ({it['type']} · برچسب: {it['sticker']}) — {it['body']}")

        elif key == "reels":
            for it in d["items"]:
                out.append(f"### {it['n']}. {it['title']} ({it['duration']} · {it['platform']})")
                out.append("")
                out.append(f"**قلاب:** {it['hook']}")
                out.append("")
                out.append("**ضرب‌آهنگ صحنه‌ها:**")
                out.extend([f"{i+1}. {b}" for i, b in enumerate(it["beats"])])
                out.append("")
                out.append(f"**صدا:** {it['audio']}")
                out.append("")
                out.append(f"**CTA:** {it['cta']}")
                out.append("")

        elif key == "email":
            for w in d["weeks"]:
                out.append(f"### {w['label']} — {w['subject']}")
                out.append("")
                out.append(w["body"])
                out.append("")
                out.append(f"**CTA:** {w['cta']} · **روز ارسال:** {w['send_day']} · **هدف:** {w['goal']}")
                out.append("")

        elif key == "ads":
            for it in d["items"]:
                out.append(f"### {it['n']}. {it['name']} ({it['format']})")
                out.append("")
                out.append(f"**قلاب:** {it['hook']}")
                out.append("")
                out.append(it["body"])
                out.append("")
                out.append(f"**CTA:** {it['cta']} · **سهم بودجه:** {it['budget_hint']}")
                out.append("")

        elif key == "personas":
            for it in d["items"]:
                out.append(f"### {it['n']}. {it['name']} ({it['age']} سال)")
                out.append("")
                out.append(f"- **درد:** {it['pain']}")
                out.append(f"- **هدف:** {it['goal']}")
                out.append(f"- **کانال:** {it['channel']}")
                out.append(f"- **قلاب مؤثر:** {it['trigger']}")
                out.append("")

        elif key == "calendar":
            for m in d["months"]:
                out.append(f"### ماه {localize_number(m['month'], code)} — {m['theme']}")
                out.append("")
                out.append("| روز | نوع | موضوع | پلتفرم |")
                out.append("|---|---|---|---|")
                for w in m["weeks"]:
                    for r in w["rows"]:
                        out.append(f"| {r['day']} | {r['type']} | {r['topic']} | {r['platform']} |")
                out.append("")

        elif key == "kpis":
            out.append("| # | شاخص | هدف | دورهٔ سنجش |")
            out.append("|---|---|---|---|")
            for it in d["items"]:
                out.append(f"| {localize_number(it['n'], code)} | {it['name']} | {it['target']} | {it['cadence']} |")
            out.append("")
            out.append(f"**دورهٔ بازبینی:** {d['review_cadence']}")

        return out

    def to_text(self, package: Dict[str, Any]) -> str:
        """نسخهٔ متنی ساده (بدون Markdown)."""
        md = self.to_markdown(package)
        lines = []
        for line in md.splitlines():
            line = line.lstrip("#").replace("**", "").replace("`", "")
            if set(line.strip()) <= {"-", "|", " "} and line.strip():
                continue
            lines.append(line)
        return "\n".join(lines)

    # ------------------------------------------------------------ فایل‌ها

    def export_files(self, package: Dict[str, Any]) -> Dict[str, str]:
        """همهٔ رندرهای متنی پکیج را به‌صورت دیکشنری {نام‌فایل: محتوا}."""
        meta = package["meta"]
        slug = ascii_slug(meta["brand_name"], "package")
        return {
            f"package-{slug}.json": self.to_json(package),
            f"package-{slug}.md": self.to_markdown(package),
            f"package-{slug}.txt": self.to_text(package),
        }

    def export_zip(self, package: Dict[str, Any]) -> bytes:
        """یک فایل ZIP شامل JSON، Markdown، TXT و یک گزارش HTML."""
        files = self.export_files(package)
        files["report.html"] = self.to_html_report(package)
        files["README.txt"] = self._zip_readme(package)

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for name, content in files.items():
                zf.writestr(name, content)
        return buf.getvalue()

    def _zip_readme(self, package: Dict[str, Any]) -> str:
        meta = package["meta"]
        pack = get_pack(meta["lang"])
        return (
            f"{pack['ui']['title']} — {meta['brand_name']}\n"
            f"{'=' * 48}\n\n"
            f"{pack['ui']['subtitle']}\n\n"
            f"زبان: {pack['native_name']}\n"
            f"ایده: {meta['idea']}\n"
            f"صنعت: {meta['industry'] or '—'}\n"
            f"مخاطب: {meta['audience'] or '—'}\n"
            f"ساخت: {meta['generated_at']}\n\n"
            "محتوای این بسته:\n"
            "  - package-*.json   نسخهٔ ساخت‌یافتهٔ کامل\n"
            "  - package-*.md     نسخهٔ Markdown\n"
            "  - package-*.txt    نسخهٔ متنی ساده\n"
            "  - report.html      گزارش قابل چاپ\n\n"
            "این پکیج کاملاً آفلاین تولید شده و هیچ داده‌ای به بیرون ارسال نشده است.\n"
        )

    # ------------------------------------------------------------ HTML

    def to_html_report(self, package: Dict[str, Any]) -> str:
        """گزارش HTML خودبسنده و آفلاین از پکیج."""
        from .html_report import render_report
        return render_report(package)


__all__ = ["MegaStudio", "PLATFORM_CHOICES", "PKG_VERSION", "available_languages"]
