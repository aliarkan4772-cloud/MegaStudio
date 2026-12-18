# -*- coding: utf-8 -*-
"""رندر گزارش HTML خودبسنده و آفلاین از پکیج MegaStudio.

این ماژول Markdown تولیدشده توسط orchestrator را به HTML تمیز تبدیل می‌کند
(فقط زیرمجموعهٔ محدودی که خودمان تولید می‌کنیم: سرتیتر، پررنگ، فهرست، جدول،
نقل‌قول، خط افقی). هیچ کتابخانهٔ بیرونی لازم نیست و خروجی کاملاً آفلاین است.
"""
from __future__ import annotations

import html
import re
from typing import Dict, List

_CSS = """
:root{
  --bg:#f7f8fa; --card:#ffffff; --ink:#12161c; --muted:#5b6472;
  --line:#e3e7ee; --accent:#0f766e; --accent-2:#c2410c;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--ink);
  font-family:"Vazirmatn","Segoe UI",Tahoma,system-ui,-apple-system,sans-serif;
  line-height:1.9;font-size:16px}
body[dir="ltr"]{font-family:"Inter","Segoe UI",system-ui,-apple-system,sans-serif}
.wrap{max-width:1000px;margin:0 auto;padding:28px 18px 64px}
.hero{background:linear-gradient(135deg,var(--accent) 0%,#134e4a 100%);
  color:#fff;border-radius:18px;padding:30px 26px;margin-bottom:22px}
.hero h1{margin:0 0 6px;font-size:26px;line-height:1.5}
.hero p{margin:0;opacity:.92;font-size:15px}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.chip{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.28);
  border-radius:999px;padding:4px 12px;font-size:13px}
section{background:var(--card);border:1px solid var(--line);border-radius:16px;
  padding:22px 24px;margin:0 0 18px}
section>h2{margin:0 0 14px;font-size:20px;color:var(--accent);
  border-bottom:2px solid var(--line);padding-bottom:10px}
h3{font-size:16.5px;margin:22px 0 8px;color:var(--ink)}
h4{font-size:15px;margin:16px 0 6px;color:var(--muted)}
p{margin:0 0 12px}
strong{color:var(--ink)}
ul,ol{margin:0 0 14px;padding-inline-start:22px}
li{margin:2px 0}
blockquote{margin:0 0 14px;padding:10px 16px;border-inline-start:4px solid var(--accent);
  background:#f0fdfa;border-radius:0 10px 10px 0;color:var(--muted)}
code{background:#f1f5f9;border:1px solid var(--line);border-radius:6px;
  padding:1px 6px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13.5px}
table{width:100%;border-collapse:collapse;margin:0 0 16px;font-size:14px;
  display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:7px 10px;text-align:start}
th{background:#f1f5f9;font-weight:600}
hr{border:none;border-top:1px solid var(--line);margin:18px 0}
.tagline{font-size:16px;color:var(--muted);margin-top:4px}
footer{color:var(--muted);font-size:13px;text-align:center;padding:18px 0 0}
@media print{
  body{background:#fff}
  .wrap{max-width:none;padding:0}
  section{break-inside:avoid;border-color:#ccc}
  .hero{background:#0f766e !important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
"""


def _inline(text: str) -> str:
    """پررنگ، کد و ایتالیک را در یک خط تبدیل می‌کند."""
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", out)
    return out


def _md_to_html(md: str) -> str:
    """زیرمجموعهٔ Markdown خروجی خودمان را به HTML تبدیل می‌کند."""
    lines = md.split("\n")
    out: List[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # --- جدول
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
            header = [c.strip() for c in stripped.strip("|").split("|")]
            out.append("<table><thead><tr>" +
                       "".join(f"<th>{_inline(c)}</th>" for c in header) +
                       "</tr></thead><tbody>")
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in cells) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        # --- سرتیترها
        m = re.match(r"^(#{2,4})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            out.append(f"<h{level}>{_inline(m.group(2))}</h{level}>")
            i += 1
            continue

        # --- خط افقی
        if re.match(r"^-{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # --- نقل‌قول
        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{_inline(' '.join(buf))}</blockquote>")
            continue

        # --- فهرست نشانه‌دار
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ul>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + "</ul>")
            continue

        # --- فهرست شماره‌دار
        if re.match(r"^\d+[.)]\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+[.)]\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+[.)]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + "</ol>")
            continue

        if not stripped:
            i += 1
            continue

        # --- پاراگراف
        out.append(f"<p>{_inline(stripped)}</p>")
        i += 1

    return "\n".join(out)


def render_report(package: Dict) -> str:
    """گزارش HTML کامل و آفلاین را می‌سازد."""
    from .locales import get_pack
    from .orchestrator import MegaStudio

    meta = package["meta"]
    pack = get_pack(meta["lang"])
    ui = pack["ui"]
    direction = meta.get("dir", "ltr")

    studio = MegaStudio()
    md = studio.to_markdown(package)

    # بدنه را بخش‌بخش می‌کنیم تا هر بخش یک کارت جدا شود
    parts = re.split(r"\n##\s+", "\n" + md)
    header_md = parts[0]
    body_html: List[str] = []
    for part in parts[1:]:
        lines = part.split("\n")
        title = lines[0].strip()
        rest = "\n".join(lines[1:])
        inner = _md_to_html(rest)
        inner = inner.replace("<hr>", "")
        body_html.append(
            f'<section><h2>{_inline(title)}</h2>{inner}</section>'
        )

    chips = [
        f'{ui["language_label"]}: {pack["native_name"]}',
        f'{ui["idea_label"]}: {html.escape(meta["idea"])}',
    ]
    if meta.get("industry"):
        chips.append(f'{ui["industry_label"]}: {html.escape(meta["industry"])}')
    if meta.get("audience"):
        chips.append(f'{ui["audience_label"]}: {html.escape(meta["audience"])}')
    chips.append(f'{ui["platform_label"]}: {html.escape(meta["platform"])}')

    return f"""<!DOCTYPE html>
<html lang="{meta['lang']}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(ui['title'])} — {html.escape(meta['brand_name'])}</title>
<style>{_CSS}</style>
</head>
<body dir="{direction}">
<div class="wrap">
  <header class="hero">
    <h1>{html.escape(meta['brand_name'])}</h1>
    <p class="tagline">{html.escape(meta['tagline'])}</p>
    <div class="meta">{''.join(f'<span class="chip">{html.escape(c)}</span>' for c in chips)}</div>
  </header>
  {''.join(body_html)}
  <footer>MegaStudio v{html.escape(str(meta['version']))} — {html.escape(ui['offline_note'])}</footer>
</div>
</body>
</html>
"""


__all__ = ["render_report"]
