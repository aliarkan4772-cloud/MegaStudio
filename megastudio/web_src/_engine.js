/* =====================================================================
   MegaStudio — موتور تولید پکیج (نسخهٔ وب، کاملاً آفلاین)
   این فایل توسط scripts/build_web.py داخل index.html تزریق می‌شود.
   ===================================================================== */
(function () {
  "use strict";

  var PACKS = window.__MS_PACKS__ || {};
  var CONST = window.__MS_CONST__ || {};
  var LANGS = ["fa", "en", "ar", "tr", "zh", "hi"];
  var RTL = ["fa", "ar"];
  var DEFAULT_LANG = "fa";
  var PLATFORMS = ["instagram", "tiktok", "youtube", "twitter", "linkedin",
                   "telegram", "blog", "email", "pinterest", "google"];

  var DIGITS = {
    fa: ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"],
    ar: ["٠", "١", "٢", "٣", "٤", "٥", "٦", "٧", "٨", "٩"],
    hi: ["०", "१", "२", "३", "४", "५", "६", "७", "८", "९"]
  };

  var STOP = {
    fa: ["می‌خوام", "میخوام", "یه", "یک", "برند", "برای", "می", "خواهم", "داشتن", "می‌کنم",
         "کنم", "بسازم", "بزنم", "دارم", "بود", "است", "و", "با", "از", "که"],
    en: ["i", "want", "a", "an", "the", "for", "to", "my", "make", "build", "brand", "of", "and"],
    ar: ["أريد", "اريد", "علامة", "تجارية", "من", "على", "في", "و", "أن", "ان"],
    tr: ["istiyorum", "bir", "marka", "için", "ve", "ile", "bu"],
    zh: ["我", "想要", "一个", "品牌", "的", "和", "为"],
    hi: ["मुझे", "चाहिए", "एक", "ब्रांड", "के", "लिए", "और"]
  };

  /* ------------------------------------------------------------ ابزارها */

  function normLang(c) {
    c = String(c || "").trim().toLowerCase().split("-")[0].split("_")[0];
    return LANGS.indexOf(c) >= 0 ? c : DEFAULT_LANG;
  }
  function isRTL(c) { return RTL.indexOf(normLang(c)) >= 0; }
  function pack(lang) { return PACKS[normLang(lang)] || PACKS[DEFAULT_LANG]; }

  function stableSeed() {
    var s = Array.prototype.slice.call(arguments).join("::");
    var h = 2166136261 >>> 0;
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h >>> 0;
  }

  function makeRng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function rint(rng, n) { return Math.floor(rng() * n); }
  function pickOne(rng, arr, dflt) {
    arr = arr || [];
    return arr.length ? arr[rint(rng, arr.length)] : (dflt === undefined ? "" : dflt);
  }
  function pick(rng, arr, k) {
    arr = (arr || []).slice();
    if (!arr.length || k <= 0) return [];
    for (var i = arr.length - 1; i > 0; i--) {
      var j = rint(rng, i + 1);
      var t = arr[i]; arr[i] = arr[j]; arr[j] = t;
    }
    return arr.slice(0, Math.min(k, arr.length));
  }
  function cycle(arr, idx, dflt) {
    arr = arr || [];
    return arr.length ? arr[((idx % arr.length) + arr.length) % arr.length] : (dflt || "");
  }
  function rotate(arr, start, count) {
    arr = arr || [];
    var out = [];
    if (!arr.length) return out;
    for (var i = 0; i < count; i++) out.push(arr[(start + i + arr.length * 100) % arr.length]);
    return out;
  }

  function fill(tpl, ctx) {
    if (tpl == null) return "";
    return String(tpl).replace(/\{(\w+)\}/g, function (m, k) {
      return (ctx && ctx[k] !== undefined && ctx[k] !== null) ? String(ctx[k]) : m;
    });
  }

  function localizeDigits(v, lang) {
    var s = String(v);
    var d = DIGITS[normLang(lang)];
    if (!d) return s;
    return s.replace(/[0-9]/g, function (x) { return d[+x]; });
  }

  function normSpace(s) { return String(s || "").replace(/\s+/g, " ").trim(); }

  function asciiSlug(s, fallback) {
    var b = String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-{2,}/g, "-").replace(/^-|-$/g, "");
    return b || (fallback || "item");
  }

  // عبارت‌های پرکنندهٔ چینی (چون چینی فاصله ندارد) — از بلند به کوتاه
  var CJK_FILLER = ["我想要", "我要", "想要", "我想", "想做", "要做", "一个", "一家", "做个",
                    "一个的", "我的", "帮我", "給我", "给我", "关于", "的", "我", "想", "要",
                    "做", "开", "搞", "品牌", "公司", "店铺"];

  function stripCJK(tok) {
    var t = tok;
    for (var i = 0; i < CJK_FILLER.length; i++) {
      t = t.split(CJK_FILLER[i]).join("");
    }
    return t;
  }

  function extractKeywords(text, lang, limit) {
    limit = limit || 6;
    var code = normLang(lang);
    var words = String(text || "").split(/[\s،,.!?؛;:«»"'()\[\]{}]+/).filter(Boolean);
    var stop = STOP[code] || [];
    var out = [];
    for (var i = 0; i < words.length; i++) {
      var w = words[i].trim();
      if (w.length < 2) continue;
      if (stop.indexOf(w) >= 0) continue;
      if (code === "zh") {
        var stripped = stripCJK(w);
        if (stripped.length >= 2) w = stripped;
      }
      if (out.indexOf(w) < 0) out.push(w);
      if (out.length >= limit) break;
    }
    return out.length ? out : ["برند"];
  }

  function ctxFor(idea, industry, audience, platform, lang, brand) {
    var kws = extractKeywords(idea, lang, 6);
    var kw = kws[0] || "برند";
    var aud = String(audience || "").split(/[،,]/)[0].trim() || audience || "مخاطب";
    return {
      kw: kw, kw_slug: asciiSlug(kw, "brand"),
      brand: brand, brand_slug: asciiSlug(brand, "brand"),
      industry: industry || "کسب‌وکار", industry_slug: asciiSlug(industry || "business", "industry"),
      audience: audience || "مخاطب هدف", audience_short: aud, audience_slug: asciiSlug(aud, "audience"),
      platform: platform
    };
  }

  /* ------------------------------------------------------------ ۱. هویت برند */

  function buildBrandIdentity(idea, industry, audience, lang, platform) {
    var code = normLang(lang), bp = pack(code).brand;
    var rng = makeRng(stableSeed("brand", idea, industry, audience, code));
    var c = ctxFor(idea, industry, audience, platform, code, "");
    var a = pickOne(rng, bp.name_prefix, "نو");
    var b = pickOne(rng, bp.name_suffix, "گاه");
    var pat = pickOne(rng, bp.name_patterns, "{a}{b}");
    var name = normSpace(fill(pat, { a: a, b: b, kw: c.kw }));
    var audShort = c.audience_short;

    var tagline = fill(pickOne(rng, bp.tagline_templates), {
      kw: c.kw, brand: name, audience_short: audShort, industry: c.industry
    });
    var mission = fill(pickOne(rng, bp.mission_templates), {
      kw: c.kw, audience: audience || "مخاطب هدف", industry: c.industry, brand: name
    });
    var vision = fill(pickOne(rng, bp.vision_templates), {
      kw: c.kw, audience: audience || "مخاطب هدف", audience_short: audShort,
      industry: c.industry, brand: name
    });

    var palIdx = rint(rng, CONST.palettes.length);
    var pal = CONST.palettes[palIdx];
    var palette = {
      primary: pal.primary, secondary: pal.secondary, accent: pal.accent,
      bg: pal.bg, text: pal.text,
      name: cycle(bp.palette_names, palIdx)
    };

    var fonts;
    if (code === "fa" || code === "ar") {
      fonts = { heading: pickOne(rng, CONST.fonts_fa, "وزیرمتن"), body: pickOne(rng, CONST.fonts_fa, "ایران‌سنس") };
    } else {
      fonts = { heading: pickOne(rng, CONST.fonts_latin, "Inter"), body: pickOne(rng, CONST.fonts_latin, "Manrope") };
    }
    fonts.pair_note = pickOne(rng, bp.font_pairs, "");

    var arch = CONST.archetypes[code] || CONST.archetypes.en;

    return {
      id: 1, key: "brand_identity", title: "هویت برند",
      data: {
        name: name, name_slug: asciiSlug(name, "brand-name"),
        tagline: tagline,
        alt_taglines: rotate(bp.tagline_templates, palIdx, 3).map(function (t) {
          return fill(t, { kw: c.kw, brand: name, audience_short: audShort });
        }),
        slogan_style: pickOne(rng, bp.slogan_style, ""),
        archetype: pickOne(rng, arch, ""),
        industry: industry, audience: audience, platform: platform,
        palette: palette, fonts: fonts,
        tone: {
          summary: pickOne(rng, bp.tone_words, ""),
          do: pick(rng, bp.voice_do, Math.min(4, bp.voice_do.length)),
          dont: pick(rng, bp.voice_dont, Math.min(4, bp.voice_dont.length))
        },
        values: pick(rng, bp.values, 5)
      }
    };
  }

  /* ------------------------------------------------------------ ۲. داستان برند */

  function buildBrandStory(idea, industry, audience, lang, brandName) {
    var code = normLang(lang), bp = pack(code).brand;
    var rng = makeRng(stableSeed("brandstory", idea, industry, audience, code));
    var c = ctxFor(idea, industry, audience, "", code, brandName || "");
    var aud = String(audience || "").split(/[،,]/)[0].trim() || audience || "مخاطب";
    return {
      id: 2, key: "brand_story", title: "داستان برند",
      data: {
        origin: fill(pickOne(rng, bp.origin_templates), {
          kw: c.kw, brand: brandName, audience: audience || "مخاطب هدف", industry: c.industry
        }),
        mission: fill(pickOne(rng, bp.mission_templates), {
          kw: c.kw, audience: audience || "مخاطب هدف", brand: brandName, industry: c.industry
        }),
        vision: fill(pickOne(rng, bp.vision_templates), {
          kw: c.kw, audience: audience || "مخاطب هدف", audience_short: aud,
          industry: c.industry, brand: brandName
        }),
        values: pick(rng, bp.values, 5),
        promise: fill("ما به {audience} قول می‌دهیم که هر بار {kw}، همان تجربهٔ روز اول را داشته باشند.",
                      { audience: audience || "مخاطب هدف", kw: c.kw }),
        keywords: c.kw ? extractKeywords(idea, code, 6) : []
      }
    };
  }

  /* ------------------------------------------------------------ ۳. روایت عمیق */

  function buildNarrative(idea, industry, audience, lang, brandName, tagline) {
    var code = normLang(lang), sp = pack(code).story;
    var rng = makeRng(stableSeed("narrative", idea, industry, audience, code));
    var c = ctxFor(idea, industry, audience, "", code, brandName || "برند");
    c.brand = brandName || "برند";
    var audience_short = c.audience_short;

    var acts = [];
    for (var i = 0; i < sp.acts.length; i++) {
      acts.push({ number: i + 1, title: sp.acts[i], body: fill(sp.act_bodies[i], c) });
    }
    return {
      id: 3, key: "narrative", title: "روایت عمیق",
      data: {
        logline: fill("«{brand}» داستان کسانی است که تصمیم گرفتند {kw} را برای {audience_short} دوباره معنا کنند.", c),
        arc: pickOne(rng, sp.narrative_arcs, ""),
        acts: acts,
        conflict: fill(pickOne(rng, sp.conflicts), c),
        turning_point: fill(pickOne(rng, sp.turning_points), c),
        resolution: fill(pickOne(rng, sp.resolutions), c),
        moral: pickOne(rng, sp.morals, ""),
        symbols: pick(rng, sp.symbols, 3),
        tagline_anchor: tagline || "",
        keywords: extractKeywords(idea, code, 6)
      }
    };
  }

  /* ------------------------------------------------------------ ۴. پست‌ها */

  function buildPosts(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var c = ctxFor(idea, industry, audience, platform, code, brand);
    var plat = cp.platforms[platform] || cp.platforms.instagram;
    var platKeys = Object.keys(cp.platforms);
    var items = [];
    for (var i = 0; i < 30; i++) {
      var sk = platKeys[i % Math.min(4, platKeys.length)];
      var sug = cp.platforms[sk] || plat;
      items.push({
        n: i + 1,
        format: cycle(cp.formats, i),
        hook: fill(cp.hooks[(i * 3) % cp.hooks.length], c),
        body: fill(cp.post_bodies[(i * 5) % cp.post_bodies.length], c),
        cta: fill(cp.ctas[(i * 2) % cp.ctas.length], c),
        hashtags: rotate(cp.hashtags, i, 8).map(function (t) { return fill(t, c); }),
        platform: sug.name, platform_key: sk,
        best_time: cycle(sug.best_times || ["—"], i),
        day: cycle(cp.weekdays, i)
      });
    }
    return { id: 4, key: "posts", title: "۳۰ پست شبکه‌های اجتماعی",
             data: { count: 30, items: items, main_platform: plat.name,
                     notes: fill("همهٔ پست‌ها برای «{platform}» و پلتفرم‌های مکمل بهینه شده‌اند.", { platform: plat.name }) } };
  }

  /* ------------------------------------------------------------ ۵. استوری‌ها */

  function buildStories(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var c = ctxFor(idea, industry, audience, platform, code, brand);
    var items = [];
    for (var i = 0; i < 10; i++) {
      var f = cp.story_frames[i % cp.story_frames.length];
      var body = fill(f.body, c);
      body = body.replace(/\{n\}/g, localizeDigits(1200 + i * 37, code));
      items.push({
        n: i + 1, title: f.title, type: f.type, body: body,
        sticker: CONST.stickers[code][i % CONST.stickers[code].length],
        theme: cycle(cp.weekly_themes, i)
      });
    }
    return { id: 5, key: "stories", title: "۱۰ استوری", data: { count: 10, items: items } };
  }

  /* ------------------------------------------------------------ ۶. ریلز */

  function buildReels(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var c = ctxFor(idea, industry, audience, platform, code, brand);
    var items = [];
    for (var i = 0; i < 5; i++) {
      items.push({
        n: i + 1,
        title: CONST.reel_titles[code][i % CONST.reel_titles[code].length],
        hook: fill(cp.hooks[(i * 4) % cp.hooks.length], c),
        beats: rotate(cp.reel_beats, i, 5).map(function (b) { return fill(b, c); }),
        duration: localizeDigits(cycle([22, 30, 35, 45, 28], i), code) + (code === "fa" ? " ثانیه" : "s"),
        audio: CONST.reel_audio[code][i % CONST.reel_audio[code].length],
        cta: fill(cp.ctas[(i * 3) % cp.ctas.length], c),
        platform: i % 2 === 0 ? cp.platforms.tiktok.name : cp.platforms.instagram.name
      });
    }
    return { id: 6, key: "reels", title: "۵ ریلز", data: { count: 5, items: items } };
  }

  /* ------------------------------------------------------------ ۷. ایمیل */

  function buildEmail(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var rng = makeRng(stableSeed("email", idea, industry, audience, platform, code));
    var c = ctxFor(idea, industry, audience, platform, code, brand);
    var weeks = [];
    for (var i = 0; i < 4; i++) {
      var ctaBody = fill(pickOne(rng, cp.email_ctas), c);
      weeks.push({
        week: i + 1,
        label: cycle(cp.campaign_weeks, i),
        subject: cycle(cp.email_subjects, i),
        body: fill(fill(cycle(cp.email_bodies, i), c), { cta: ctaBody }),
        cta: ctaBody,
        send_day: cycle(cp.weekdays, i * 2),
        goal: cycle(cp.weekly_themes, i)
      });
    }
    return { id: 7, key: "email", title: "کمپین ایمیل ۴ هفته‌ای",
             data: { weeks: weeks, list_growth_hint: "روی هر ایمیل یک CTA واحد بگذار." } };
  }

  /* ------------------------------------------------------------ ۸. تبلیغات */

  function buildAds(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var c = ctxFor(idea, industry, audience, platform, code, brand);
    var items = [];
    for (var i = 0; i < 5; i++) {
      items.push({
        n: i + 1,
        name: CONST.ad_names[code][i % CONST.ad_names[code].length],
        goal: cycle(cp.weekly_themes, i),
        hook: fill(cycle(cp.ad_hooks, i), c),
        body: fill(cycle(cp.ad_bodies, i), c),
        cta: cycle(cp.ad_ctas, i),
        format: cycle(cp.platforms.instagram.formats, i),
        budget_hint: CONST.budget_hints[code][i % CONST.budget_hints[code].length]
      });
    }
    return { id: 8, key: "ads", title: "۵ سناریوی تبلیغ", data: { count: 5, items: items } };
  }

  /* ------------------------------------------------------------ ۹. پرسونا */

  function buildPersonas(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var c = ctxFor(idea, industry, audience, platform, code, brand);
    var items = [];
    for (var i = 0; i < 3; i++) {
      items.push({
        n: i + 1,
        name: cycle(cp.persona_names, i),
        age: cycle(cp.persona_ages, i),
        pain: fill(cycle(cp.persona_pains, i), c),
        goal: fill(cycle(cp.persona_goals, i), c),
        channel: cycle(cp.persona_channels, i),
        trigger: fill(cycle(cp.hooks, i * 3), c)
      });
    }
    return { id: 9, key: "personas", title: "۳ پرسونای مخاطب", data: { count: 3, items: items } };
  }

  /* ------------------------------------------------------------ ۱۰. تقویم */

  function buildCalendar(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var c = ctxFor(idea, industry, audience, platform, code, brand);
    var platNames = Object.keys(cp.platforms).map(function (k) { return cp.platforms[k].name; });
    var months = [];
    for (var m = 0; m < 3; m++) {
      var weeks = [];
      for (var w = 0; w < 4; w++) {
        var rows = [];
        for (var d = 0; d < 7; d++) {
          rows.push({
            day: cycle(cp.weekdays, d),
            day_short: cycle(cp.weekday_short, d),
            type: cycle(cp.content_types, (m * 4 + w) * 3 + d),
            topic: fill(cycle(cp.hooks, (m * 7 + w * 3 + d) * 2), c).slice(0, 110),
            platform: cycle(platNames, (m + w + d) * 2)
          });
        }
        weeks.push({
          week: w + 1,
          theme: cycle(cp.weekly_themes, (m * 2 + w) % cp.weekly_themes.length),
          rows: rows
        });
      }
      months.push({ month: m + 1, theme: cycle(cp.monthly_themes, m), weeks: weeks });
    }
    return { id: 10, key: "calendar", title: "تقویم محتوای ۳ ماهه",
             data: { months: months, posts_per_week: 7,
                     note: "هفته‌ای ۷ اسلات محتوا؛ در صورت کمبود وقت، اسلات‌های «ریلز» و «کاروسل» را اولویت بده." } };
  }

  /* ------------------------------------------------------------ ۱۱. KPI */

  function buildKpis(idea, industry, audience, platform, lang, brand) {
    var code = normLang(lang), cp = pack(code).content;
    var targets = ["۳٪+", "۵٪+", "۲٫۵x+", "۱٫۵٪+", "+۱۰٪ ماهانه", "۶۰٪+", "۳ برابر CPA", "۱٫۲٪+", "زیر ۵٪", "۲۵٪+"];
    var items = cp.kpi_names.map(function (name, i) {
      return {
        n: i + 1, name: name,
        target: code === "fa" ? targets[i % targets.length] : targets[i % targets.length].replace(/[۰-۹]/g, function (d) { return "۰۱۲۳۴۵۶۷۸۹".indexOf(d); }),
        cadence: cycle(["هفتگی", "هفتگی", "ماهانه", "هفتگی", "ماهانه"], i)
      };
    });
    return { id: 11, key: "kpis", title: "KPI و اهداف",
             data: { items: items, review_cadence: "بازبینی هفتگی + گزارش ماهانه" } };
  }

  /* ------------------------------------------------------------ هماهنگ‌کننده */

  function buildPackage(idea, industry, audience, lang, platform) {
    var code = normLang(lang);
    platform = String(platform || "instagram").toLowerCase();
    if (PLATFORMS.indexOf(platform) < 0) platform = "instagram";
    idea = normSpace(idea) || "یک کسب‌وکار تازه";
    industry = normSpace(industry);
    audience = normSpace(audience);

    var identity = buildBrandIdentity(idea, industry, audience, code, platform);
    var brandName = identity.data.name;
    var tagline = identity.data.tagline;
    var story = buildBrandStory(idea, industry, audience, code, brandName);
    var narrative = buildNarrative(idea, industry, audience, code, brandName, tagline);
    var posts = buildPosts(idea, industry, audience, platform, code, brandName);
    var stories = buildStories(idea, industry, audience, platform, code, brandName);
    var reels = buildReels(idea, industry, audience, platform, code, brandName);
    var email = buildEmail(idea, industry, audience, platform, code, brandName);
    var ads = buildAds(idea, industry, audience, platform, code, brandName);
    var personas = buildPersonas(idea, industry, audience, platform, code, brandName);
    var calendar = buildCalendar(idea, industry, audience, platform, code, brandName);
    var kpis = buildKpis(idea, industry, audience, platform, code, brandName);

    var sections = [identity, story, narrative, posts, stories, reels, email, ads, personas, calendar, kpis];
    var titles = pack(code).section_titles || {};

    sections.forEach(function (s) { if (titles[s.key]) s.title = titles[s.key]; });

    return {
      meta: {
        app: "MegaStudio", version: "1.0.0",
        generated_at: new Date().toISOString().replace(/\.\d+Z$/, "Z"),
        lang: code, dir: isRTL(code) ? "rtl" : "ltr",
        idea: idea, industry: industry, audience: audience, platform: platform,
        sections_count: sections.length, brand_name: brandName, tagline: tagline,
        module_chain: { brand: "BrandForge", story: "PlotTwist", content: "ContentCraft" }
      },
      sections: sections
    };
  }

  window.MegaStudio = {
    buildPackage: buildPackage,
    pack: pack, normLang: normLang, isRTL: isRTL,
    localizeDigits: localizeDigits, asciiSlug: asciiSlug,
    LANGS: LANGS, PLATFORMS: PLATFORMS
  };
})();
