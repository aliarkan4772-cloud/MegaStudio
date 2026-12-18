# -*- coding: utf-8 -*-
"""رابط کاربری واحد MegaStudio با Streamlit.

اجرا:
    streamlit run app/streamlit_app.py

پنج تب: هویت · داستان · محتوا · مخاطب · تقویم — به‌همراه دانلود ZIP کامل.
کاملاً آفلاین و رایگان؛ هیچ API خارجی لازم نیست.
"""
from __future__ import annotations

import io
import os
import sys
import zipfile

import streamlit as st

# اجازهٔ import از پوشهٔ ریشهٔ پروژه
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src import MegaStudio, available_languages, PLATFORM_CHOICES  # noqa: E402
from src.locales import get_pack  # noqa: E402
from src.utils import is_rtl, localize_number  # noqa: E402

st.set_page_config(page_title="MegaStudio", page_icon="🎬", layout="wide")

PLATFORM_LABELS = {
    "instagram": "اینستاگرام / Instagram",
    "tiktok": "تیک‌تاک / TikTok",
    "youtube": "یوتیوب / YouTube",
    "twitter": "توییتر / X",
    "linkedin": "لینکدین / LinkedIn",
    "telegram": "تلگرام / Telegram",
    "blog": "وبلاگ / Blog",
    "email": "خبرنامه / Email",
    "pinterest": "پینترست / Pinterest",
    "google": "تبلیغات گوگل / Google Ads",
}


def _dir(lang: str) -> str:
    return "rtl" if is_rtl(lang) else "ltr"


def _zip_bytes(package: dict) -> bytes:
    studio = MegaStudio()
    return studio.export_zip(package)


def _render_identity(sec: dict) -> None:
    d = sec["data"]
    st.markdown(f"### {d['name']}")
    st.caption(d["tagline"])
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**پالت رنگی**")
        for label, key in (("اصلی", "primary"), ("مکمل", "secondary"),
                           ("تأکیدی", "accent"), ("پس‌زمینه", "bg")):
            st.markdown(
                f"<span style='display:inline-block;width:16px;height:16px;"
                f"background:{d['palette'][key]};border:1px solid #ccc;border-radius:4px;"
                f"vertical-align:middle'></span> {label}: `{d['palette'][key]}`",
                unsafe_allow_html=True)
    with c2:
        st.markdown("**فونت**")
        st.write(f"عنوان: {d['fonts']['heading']}")
        st.write(f"متن: {d['fonts']['body']}")
        st.write(f"کهن‌الگو: {d['archetype']}")
    with c3:
        st.markdown("**لحن و ارزش‌ها**")
        st.write(f"لحن: {d['tone']['summary']}")
        st.write(" · ".join(d["values"]))

    st.markdown("**بایدها / نبایدها**")
    for x in d["tone"]["do"]:
        st.markdown(f"- ✅ {x}")
    for x in d["tone"]["dont"]:
        st.markdown(f"- ⛔ {x}")

    with st.expander("شعارهای جایگزین"):
        for x in d["alt_taglines"]:
            st.markdown(f"- {x}")


def _render_story(brand_sec: dict, nar_sec: dict) -> None:
    b = brand_sec["data"]
    st.markdown("### داستان برند")
    for label, val in (("مبدأ", b["origin"]), ("ماموریت", b["mission"]),
                       ("چشم‌انداز", b["vision"]), ("قول برند", b["promise"])):
        st.markdown(f"**{label}:** {val}")

    n = nar_sec["data"]
    st.markdown("### روایت عمیق")
    st.info(n["logline"])
    for act in n["acts"]:
        with st.expander(act["title"], expanded=False):
            st.write(act["body"])
    st.markdown(f"**تضاد اصلی:** {n['conflict']}")
    st.markdown(f"**نقطهٔ چرخش:** {n['turning_point']}")
    st.markdown(f"**نتیجه:** {n['resolution']}")
    st.markdown(f"**درس اخلاقی:** {n['moral']}")


def _render_content(package: dict) -> None:
    by_key = {s["key"]: s for s in package["sections"]}

    st.markdown("### ۳۰ پست")
    for it in by_key["posts"]["data"]["items"]:
        with st.expander(f"{it['n']}. {it['format']} — {it['platform']} ({it['day']})"):
            st.markdown(f"**قلاب:** {it['hook']}")
            st.write(it["body"])
            st.markdown(f"**CTA:** {it['cta']}")
            st.caption(" ".join(it["hashtags"]))

    st.markdown("### ۱۰ استوری")
    for it in by_key["stories"]["data"]["items"]:
        st.markdown(f"- **{it['n']}. {it['title']}** ({it['type']} · {it['sticker']}): {it['body']}")

    st.markdown("### ۵ ریلز")
    for it in by_key["reels"]["data"]["items"]:
        with st.expander(f"{it['n']}. {it['title']} — {it['duration']}"):
            st.markdown(f"**قلاب:** {it['hook']}")
            for i, b in enumerate(it["beats"], 1):
                st.markdown(f"{i}. {b}")
            st.markdown(f"**صدا:** {it['audio']} · **CTA:** {it['cta']}")

    st.markdown("### کمپین ایمیل ۴ هفته‌ای")
    for w in by_key["email"]["data"]["weeks"]:
        with st.expander(f"{w['label']} — {w['subject']}"):
            st.write(w["body"])
            st.caption(f"CTA: {w['cta']} · روز ارسال: {w['send_day']}")

    st.markdown("### ۵ سناریوی تبلیغ")
    for it in by_key["ads"]["data"]["items"]:
        with st.expander(f"{it['n']}. {it['name']} ({it['format']})"):
            st.markdown(f"**قلاب:** {it['hook']}")
            st.write(it["body"])
            st.caption(f"CTA: {it['cta']} · {it['budget_hint']}")


def _render_audience(package: dict) -> None:
    by_key = {s["key"]: s for s in package["sections"]}
    cols = st.columns(3)
    for i, p in enumerate(by_key["personas"]["data"]["items"]):
        with cols[i % 3]:
            st.markdown(f"#### {p['name']}")
            st.caption(f"سن: {p['age']}")
            st.markdown(f"**درد:** {p['pain']}")
            st.markdown(f"**هدف:** {p['goal']}")
            st.markdown(f"**کانال:** {p['channel']}")
            st.markdown(f"**قلاب مؤثر:** {p['trigger']}")


def _render_calendar(package: dict) -> None:
    by_key = {s["key"]: s for s in package["sections"]}
    cal = by_key["calendar"]["data"]
    for m in cal["months"]:
        st.markdown(f"#### ماه {m['month']} — {m['theme']}")
        for w in m["weeks"]:
            st.markdown(f"**هفتهٔ {w['week']} — {w['theme']}**")
            rows = [{"روز": r["day"], "نوع": r["type"], "موضوع": r["topic"],
                     "پلتفرم": r["platform"]} for r in w["rows"]]
            st.table(rows)

    st.markdown("### KPI و اهداف")
    kpi = by_key["kpis"]["data"]
    st.table([{"#": it["n"], "شاخص": it["name"], "هدف": it["target"],
               "دوره": it["cadence"]} for it in kpi["items"]])
    st.caption(kpi["review_cadence"])


def main() -> None:
    langs = available_languages()
    lang_map = {l["code"]: l["native_name"] for l in langs}
    L = get_pack("fa")["ui"]

    st.title("🎬 MegaStudio — مگااستودیو")
    st.caption(L["subtitle"])

    with st.form("idea_form"):
        c1, c2 = st.columns(2)
        with c1:
            idea = st.text_area(L["idea_label"], placeholder=L["idea_ph"], height=90)
            industry = st.text_input(L["industry_label"], placeholder="پوشاک، کافه، آموزش…")
            audience = st.text_input(L["audience_label"], placeholder=L["audience_ph"])
        with c2:
            lang_code = st.selectbox(L["language_label"], options=list(lang_map.keys()),
                                     format_func=lambda c: lang_map[c], index=0)
            platform = st.selectbox(L["platform_label"], options=list(PLATFORM_CHOICES),
                                    format_func=lambda p: PLATFORM_LABELS.get(p, p), index=0)
            st.markdown(f"<small>{L['offline_note']}</small>", unsafe_allow_html=True)
        submitted = st.form_submit_button(L["generate_btn"], use_container_width=True)

    if submitted:
        if not (idea or "").strip():
            idea = L["idea_ph"]
        with st.spinner(L["generating"]):
            package = MegaStudio().build(idea, industry, audience, lang_code, platform)
        st.session_state["package"] = package

    package = st.session_state.get("package")
    if not package:
        st.info(L["empty_state"])
        return

    meta = package["meta"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("برند", meta["brand_name"])
    c2.metric("بخش‌ها", localize_number(meta["sections_count"], meta["lang"]))
    c3.metric("زبان", lang_map.get(meta["lang"], meta["lang"]))
    c4.metric("پلتفرم", PLATFORM_LABELS.get(meta["platform"], meta["platform"]))
    st.success(L["ready"])

    tabs = st.tabs(["🎨 هویت برند", "📖 داستان", "✍️ محتوا", "👥 مخاطب", "📅 تقویم"])
    by_key = {s["key"]: s for s in package["sections"]}
    with tabs[0]:
        _render_identity(by_key["brand_identity"])
    with tabs[1]:
        _render_story(by_key["brand_story"], by_key["narrative"])
    with tabs[2]:
        _render_content(package)
    with tabs[3]:
        _render_audience(package)
    with tabs[4]:
        _render_calendar(package)

    st.divider()
    st.markdown(f"#### {L['downloads']}")
    studio = MegaStudio()
    files = studio.export_files(package)
    cols = st.columns(min(4, len(files)))
    for i, (name, content) in enumerate(files.items()):
        with cols[i % len(cols)]:
            st.download_button(name, content, file_name=name, use_container_width=True)
    st.download_button(L["zip_btn"], _zip_bytes(package),
                       file_name=f"megastudio-{meta['brand_name'].replace(' ', '-')}.zip",
                       mime="application/zip", use_container_width=True)


if __name__ == "__main__":
    main()
