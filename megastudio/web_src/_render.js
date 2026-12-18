/* =====================================================================
   MegaStudio — رابط کاربری وب (۵ تب + دانلود ZIP). کاملاً آفلاین.
   ===================================================================== */
(function () {
  "use strict";

  var I18N = window.__MS_I18N__ || {};
  var LANGS = ["fa", "en", "ar", "tr", "zh", "hi"];
  var PLATFORM_LABELS = {
    fa: { instagram: "اینستاگرام", tiktok: "تیک‌تاک", youtube: "یوتیوب", twitter: "توییتر / ایکس",
          linkedin: "لینکدین", telegram: "تلگرام", blog: "وبلاگ / سئو", email: "خبرنامهٔ ایمیلی",
          pinterest: "پینترست", google: "تبلیغات گوگل" },
    en: { instagram: "Instagram", tiktok: "TikTok", youtube: "YouTube", twitter: "X / Twitter",
          linkedin: "LinkedIn", telegram: "Telegram", blog: "Blog / SEO", email: "Email newsletter",
          pinterest: "Pinterest", google: "Google Ads" },
    ar: { instagram: "إنستغرام", tiktok: "تيك توك", youtube: "يوتيوب", twitter: "إكس / تويتر",
          linkedin: "لينكدإن", telegram: "تيليغرام", blog: "المدونة / SEO", email: "النشرة البريدية",
          pinterest: "بينترست", google: "إعلانات جوجل" },
    tr: { instagram: "Instagram", tiktok: "TikTok", youtube: "YouTube", twitter: "X / Twitter",
          linkedin: "LinkedIn", telegram: "Telegram", blog: "Blog / SEO", email: "E-posta bülteni",
          pinterest: "Pinterest", google: "Google Ads" },
    zh: { instagram: "Instagram", tiktok: "抖音 / TikTok", youtube: "YouTube", twitter: "X / Twitter",
          linkedin: "领英 LinkedIn", telegram: "Telegram", blog: "博客 / SEO", email: "邮件订阅",
          pinterest: "Pinterest", google: "Google Ads" },
    hi: { instagram: "Instagram", tiktok: "TikTok", youtube: "YouTube", twitter: "X / Twitter",
          linkedin: "LinkedIn", telegram: "Telegram", blog: "ब्लॉग / SEO", email: "ईमेल न्यूज़लेटर",
          pinterest: "Pinterest", google: "Google Ads" }
  };

  var HUES = {
    cta: { fa: "CTA", en: "CTA", ar: "دعوة", tr: "CTA", zh: "CTA", hi: "CTA" },
    hook: { fa: "قلاب", en: "Hook", ar: "الخطاف", tr: "Kanca", zh: "开头", hi: "हुक" },
    body: { fa: "متن", en: "Body", ar: "النص", tr: "Metin", zh: "正文", hi: "मुख्य भाग" },
    goal: { fa: "هدف", en: "Goal", ar: "الهدف", tr: "Hedef", zh: "目标", hi: "लक्ष्य" },
    pain: { fa: "درد", en: "Pain", ar: "الألم", tr: "Sıkıntı", zh: "痛点", hi: "दर्द" },
    channel: { fa: "کانال", en: "Channel", ar: "القناة", tr: "Kanal", zh: "渠道", hi: "चैनल" },
    target: { fa: "هدف", en: "Target", ar: "الهدف", tr: "Hedef", zh: "目标", hi: "लक्ष्य" },
    audio: { fa: "صدا", en: "Audio", ar: "الصوت", tr: "Ses", zh: "音频", hi: "ऑडियो" },
    duration: { fa: "مدت", en: "Duration", ar: "المدة", tr: "Süre", zh: "时长", hi: "अवधि" },
    subject: { fa: "موضوع ایمیل", en: "Subject", ar: "الموضوع", tr: "Konu", zh: "主题", hi: "विषय" },
    send: { fa: "روز ارسال", en: "Send day", ar: "يوم الإرسال", tr: "Gönderim günü", zh: "发送日", hi: "भेजने का दिन" },
    budget: { fa: "سهم بودجه", en: "Budget share", ar: "حصة الميزانية", tr: "Bütçe payı", zh: "预算占比", hi: "बजट हिस्सा" },
    sticker: { fa: "برچسب", en: "Sticker", ar: "ملصق", tr: "Çıkartma", zh: "贴纸", hi: "स्टिकर" },
    origin: { fa: "مبدأ", en: "Origin", ar: "البداية", tr: "Köken", zh: "起源", hi: "उत्पत्ति" },
    mission: { fa: "ماموریت", en: "Mission", ar: "المهمة", tr: "Misyon", zh: "使命", hi: "मिशन" },
    vision: { fa: "چشم‌انداز", en: "Vision", ar: "الرؤية", tr: "Vizyon", zh: "愿景", hi: "दृष्टि" },
    values: { fa: "ارزش‌ها", en: "Values", ar: "القيم", tr: "Değerler", zh: "价值观", hi: "मूल्य" },
    promise: { fa: "قول برند", en: "Brand promise", ar: "وعد العلامة", tr: "Marka sözü", zh: "品牌承诺", hi: "ब्रांड वादा" },
    conflict: { fa: "تضاد اصلی", en: "Main conflict", ar: "الصراع الرئيسي", tr: "Ana çatışma", zh: "主要冲突", hi: "मुख्य संघर्ष" },
    turning: { fa: "نقطهٔ چرخش", en: "Turning point", ar: "نقطة التحول", tr: "Dönüm noktası", zh: "转折点", hi: "मोड़" },
    result: { fa: "نتیجه", en: "Resolution", ar: "النتيجة", tr: "Sonuç", zh: "结局", hi: "परिणाम" },
    moral: { fa: "درس اخلاقی", en: "Moral", ar: "العبرة", tr: "Ders", zh: "寓意", hi: "सीख" },
    logline: { fa: "لوگ‌لاین", en: "Logline", ar: "الملخص", tr: "Logline", zh: "一句话梗概", hi: "लॉगलाइन" },
    tone: { fa: "لحن", en: "Tone", ar: "النبرة", tr: "Ton", zh: "语气", hi: "लहजा" },
    archetype: { fa: "کهن‌الگو", en: "Archetype", ar: "النموذج", tr: "Arketip", zh: "原型", hi: "आर्किटाइप" },
    fonts: { fa: "فونت", en: "Fonts", ar: "الخطوط", tr: "Yazı tipleri", zh: "字体", hi: "फ़ॉन्ट" },
    palette: { fa: "پالت رنگی", en: "Palette", ar: "اللوحة اللونية", tr: "Palet", zh: "配色", hi: "पैलेट" },
    slogan: { fa: "شعار", en: "Tagline", ar: "الشعار", tr: "Slogan", zh: "标语", hi: "टैगलाइन" },
    platform: { fa: "پلتفرم", en: "Platform", ar: "المنصة", tr: "Platform", zh: "平台", hi: "प्लेटफ़ॉर्म" },
    day: { fa: "روز", en: "Day", ar: "اليوم", tr: "Gün", zh: "日", hi: "दिन" },
    type: { fa: "نوع", en: "Type", ar: "النوع", tr: "Tür", zh: "类型", hi: "प्रकार" },
    topic: { fa: "موضوع", en: "Topic", ar: "الموضوع", tr: "Konu", zh: "主题", hi: "विषय" },
    age: { fa: "سن", en: "Age", ar: "العمر", tr: "Yaş", zh: "年龄", hi: "उम्र" },
    name: { fa: "شاخص", en: "Metric", ar: "المؤشر", tr: "Metrik", zh: "指标", hi: "मीट्रिक" },
    cadence: { fa: "دورهٔ سنجش", en: "Cadence", ar: "الدورية", tr: "Periyot", zh: "周期", hi: "आवृत्ति" },
    acts: { fa: "پرده‌ها", en: "Acts", ar: "الفصول", tr: "Perdeler", zh: "幕", hi: "अंक" },
    hookline: { fa: "قلاب", en: "Hook", ar: "الخطاف", tr: "Kanca", zh: "开头", hi: "हुक" },
    beats: { fa: "ضرب‌آهنگ صحنه‌ها", en: "Scene beats", ar: "مشاهد", tr: "Sahne vuruşları", zh: "分镜", hi: "दृश्य" }
  };

  function h(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
  function T(key, lang) {
    var e = HUES[key];
    return e ? (e[lang] || e.en) : key;
  }
  function ui(lang) {
    var p = window.MegaStudio.pack(lang);
    return p.ui;
  }
  function sec(pkg, key) {
    for (var i = 0; i < pkg.sections.length; i++) if (pkg.sections[i].key === key) return pkg.sections[i];
    return null;
  }

  /* ---------------------------------------------------------- ZIP (store) */
  var CRC_TABLE = (function () {
    var t = new Uint32Array(256);
    for (var n = 0; n < 256; n++) {
      var c = n;
      for (var k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
      t[n] = c >>> 0;
    }
    return t;
  })();

  function crc32(bytes) {
    var c = 0xFFFFFFFF;
    for (var i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  }
  function u8(str) { return new TextEncoder().encode(str); }

  function makeZip(files) {
    var parts = [], central = [], offset = 0;
    var enc = new TextEncoder();

    Object.keys(files).forEach(function (name) {
      var nameBytes = enc.encode(name);
      var data = enc.encode(files[name]);
      var crc = crc32(data);

      var lh = new Uint8Array(30 + nameBytes.length);
      var lv = new DataView(lh.buffer);
      lv.setUint32(0, 0x04034b50, true);
      lv.setUint16(4, 20, true);
      lv.setUint16(6, 0x0800, true);   // UTF-8 flag
      lv.setUint16(8, 0, true);        // store
      lv.setUint16(10, 0, true);
      lv.setUint16(12, 0, true);
      lv.setUint32(14, crc, true);
      lv.setUint32(18, data.length, true);
      lv.setUint32(22, data.length, true);
      lv.setUint16(26, nameBytes.length, true);
      lv.setUint16(28, 0, true);
      lh.set(nameBytes, 30);

      parts.push(lh, data);

      var ch = new Uint8Array(46 + nameBytes.length);
      var cv = new DataView(ch.buffer);
      cv.setUint32(0, 0x02014b50, true);
      cv.setUint16(4, 20, true);
      cv.setUint16(6, 20, true);
      cv.setUint16(8, 0x0800, true);
      cv.setUint16(10, 0, true);
      cv.setUint16(12, 0, true);
      cv.setUint16(14, 0, true);
      cv.setUint32(16, crc, true);
      cv.setUint32(20, data.length, true);
      cv.setUint32(24, data.length, true);
      cv.setUint16(28, nameBytes.length, true);
      cv.setUint16(30, 0, true);
      cv.setUint16(32, 0, true);
      cv.setUint16(34, 0, true);
      cv.setUint16(36, 0, true);
      cv.setUint32(38, 0, true);
      cv.setUint32(42, offset, true);
      ch.set(nameBytes, 46);
      central.push(ch);

      offset += lh.length + data.length;
    });

    var cdSize = 0;
    central.forEach(function (c) { cdSize += c.length; });
    var eocd = new Uint8Array(22);
    var ev = new DataView(eocd.buffer);
    ev.setUint32(0, 0x06054b50, true);
    ev.setUint16(4, 0, true);
    ev.setUint16(6, 0, true);
    ev.setUint16(8, central.length, true);
    ev.setUint16(10, central.length, true);
    ev.setUint32(12, cdSize, true);
    ev.setUint32(16, offset, true);
    ev.setUint16(20, 0, true);

    return new Blob(parts.concat(central, [eocd]), { type: "application/zip" });
  }

  /* ---------------------------------------------------------- دانلود */
  function download(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { document.body.removeChild(a); URL.revokeObjectURL(url); }, 1500);
  }
  function downloadText(text, filename, mime) {
    download(new Blob([text], { type: (mime || "text/plain") + ";charset=utf-8" }), filename);
  }

  /* ---------------------------------------------------------- رندر بخش‌ها */

  function renderIdentity(s, lang) {
    var d = s.data, out = [];
    out.push('<div class="hero">');
    out.push('<p class="bn">' + h(d.name) + '</p>');
    out.push('<p class="tg">' + h(d.tagline) + '</p>');
    out.push('<div class="meta">'
      + '<span class="mchip">' + h(T("archetype", lang)) + ': ' + h(d.archetype) + '</span>'
      + '<span class="mchip">' + h(T("tone", lang)) + ': ' + h(d.tone.summary) + '</span>'
      + '<span class="mchip">' + h(T("slogan", lang)) + ': ' + h(d.slogan_style) + '</span>'
      + '</div>');
    var p = d.palette;
    out.push('<div class="swatches">'
      + '<div class="sw"><i style="background:' + h(p.primary) + '"></i><span>' + h(p.primary) + '</span></div>'
      + '<div class="sw"><i style="background:' + h(p.secondary) + '"></i><span>' + h(p.secondary) + '</span></div>'
      + '<div class="sw"><i style="background:' + h(p.accent) + '"></i><span>' + h(p.accent) + '</span></div>'
      + '<div class="sw"><i style="background:' + h(p.bg) + '"></i><span>' + h(p.bg) + '</span></div>'
      + '<div class="sw"><i style="background:' + h(p.text) + '"></i><span>' + h(p.text) + '</span></div>'
      + '</div>');
    out.push('</div>');

    out.push('<div class="sec"><h3>' + h(s.title) + '</h3>');
    out.push('<div class="stat">'
      + '<div class="s"><b>' + h(p.name) + '</b>' + h(T("palette", lang)) + '</div>'
      + '<div class="s"><b>' + h(d.fonts.heading) + ' + ' + h(d.fonts.body) + '</b>' + h(T("fonts", lang)) + '</div>'
      + '</div>');
    out.push('<div class="item"><h4>' + h(T("values", lang)) + '</h4><div class="tags">'
      + d.values.map(function (v) { return '<span class="tag">' + h(v) + '</span>'; }).join('')
      + '</div></div>');
    out.push('<div class="item"><h4>' + h(T("tone", lang)) + ' — ✅ / ⛔</h4><ul class="acts">'
      + d.tone.do.map(function (x) { return '<li>✅ ' + h(x) + '</li>'; }).join('')
      + d.tone.dont.map(function (x) { return '<li>⛔ ' + h(x) + '</li>'; }).join('')
      + '</ul></div>');
    out.push('<div class="item"><h4>' + h(T("slogan", lang)) + ' — alternatives</h4><ul class="acts">'
      + d.alt_taglines.map(function (x) { return '<li>' + h(x) + '</li>'; }).join('')
      + '</ul></div>');
    out.push('</div>');
    return out.join('');
  }

  function renderStory(brandSec, narSec, lang) {
    var out = [];
    var b = brandSec.data;
    out.push('<div class="sec"><h3>' + h(brandSec.title) + '</h3>');
    [["origin", b.origin], ["mission", b.mission], ["vision", b.vision], ["promise", b.promise]]
      .forEach(function (pair) {
        out.push('<div class="item"><h4>' + h(T(pair[0], lang)) + '</h4><p class="pbody">' + h(pair[1]) + '</p></div>');
      });
    out.push('<div class="item"><h4>' + h(T("values", lang)) + '</h4><div class="tags">'
      + b.values.map(function (v) { return '<span class="tag">' + h(v) + '</span>'; }).join('') + '</div></div>');
    out.push('</div>');

    var n = narSec.data;
    out.push('<div class="sec"><h3>' + h(narSec.title) + '</h3>');
    out.push('<div class="item"><h4>' + h(T("logline", lang)) + '</h4><p class="pbody">' + h(n.logline) + '</p>'
      + '<span class="badge b">' + h(n.arc) + '</span></div>');
    n.acts.forEach(function (a) {
      out.push('<div class="item"><h4>' + h(a.title) + '</h4><p class="pbody">' + h(a.body) + '</p></div>');
    });
    out.push('<div class="item"><h4>' + h(T("conflict", lang)) + ' · ' + h(T("turning", lang))
      + ' · ' + h(T("result", lang)) + ' · ' + h(T("moral", lang)) + '</h4>'
      + '<div class="ibrow"><b>' + h(T("conflict", lang)) + '</b><span>' + h(n.conflict) + '</span></div>'
      + '<div class="ibrow"><b>' + h(T("turning", lang)) + '</b><span>' + h(n.turning_point) + '</span></div>'
      + '<div class="ibrow"><b>' + h(T("result", lang)) + '</b><span>' + h(n.resolution) + '</span></div>'
      + '<div class="ibrow"><b>' + h(T("moral", lang)) + '</b><span>' + h(n.moral) + '</span></div>'
      + '<div class="tags">' + n.symbols.map(function (x) { return '<span class="tag">' + h(x) + '</span>'; }).join('') + '</div>'
      + '</div>');
    out.push('</div>');
    return out.join('');
  }

  function renderContent(pkg, lang) {
    var out = [];
    var posts = sec(pkg, "posts"), stories = sec(pkg, "stories"), reels = sec(pkg, "reels");
    var email = sec(pkg, "email"), ads = sec(pkg, "ads");

    // --- پست‌ها
    out.push('<div class="sec"><h3>' + h(posts.title) + '</h3><p class="hint">' + h(posts.data.notes) + '</p>');
    posts.data.items.forEach(function (it) {
      out.push('<div class="item"><h4>' + h(it.n) + '. ' + h(it.format)
        + ' <span class="badge b">' + h(it.platform) + '</span>'
        + ' <span class="badge">' + h(it.day) + ' · ' + h(it.best_time) + '</span></h4>'
        + '<div class="ibrow"><b>' + h(T("hook", lang)) + '</b><span>' + h(it.hook) + '</span></div>'
        + '<p class="pbody">' + h(it.body) + '</p>'
        + '<div class="ibrow"><b>' + h(T("cta", lang)) + '</b><span>' + h(it.cta) + '</span></div>'
        + '<div class="tags">' + it.hashtags.map(function (t) { return '<span class="tag">' + h(t) + '</span>'; }).join('') + '</div>'
        + '</div>');
    });
    out.push('</div>');

    // --- استوری‌ها
    out.push('<div class="sec"><h3>' + h(stories.title) + '</h3>');
    stories.data.items.forEach(function (it) {
      out.push('<div class="item"><h4>' + h(it.n) + '. ' + h(it.title)
        + ' <span class="badge a">' + h(it.type) + '</span>'
        + ' <span class="badge">' + h(T("sticker", lang)) + ': ' + h(it.sticker) + '</span></h4>'
        + '<p class="pbody">' + h(it.body) + '</p></div>');
    });
    out.push('</div>');

    // --- ریلز
    out.push('<div class="sec"><h3>' + h(reels.title) + '</h3>');
    reels.data.items.forEach(function (it) {
      out.push('<div class="item"><h4>' + h(it.n) + '. ' + h(it.title)
        + ' <span class="badge b">' + h(it.platform) + '</span>'
        + ' <span class="badge">' + h(T("duration", lang)) + ': ' + h(it.duration) + '</span></h4>'
        + '<div class="ibrow"><b>' + h(T("hook", lang)) + '</b><span>' + h(it.hook) + '</span></div>'
        + '<div class="ibrow"><b>' + h(T("beats", lang)) + '</b></div>'
        + '<ol class="acts">' + it.beats.map(function (x) { return '<li>' + h(x) + '</li>'; }).join('') + '</ol>'
        + '<div class="ibrow"><b>' + h(T("audio", lang)) + '</b><span>' + h(it.audio) + '</span></div>'
        + '<div class="ibrow"><b>' + h(T("cta", lang)) + '</b><span>' + h(it.cta) + '</span></div>'
        + '</div>');
    });
    out.push('</div>');

    // --- ایمیل
    out.push('<div class="sec"><h3>' + h(email.title) + '</h3>');
    email.data.weeks.forEach(function (w) {
      out.push('<div class="item"><h4>' + h(w.label) + ' <span class="badge a">' + h(w.subject) + '</span></h4>'
        + '<p class="pbody">' + h(w.body) + '</p>'
        + '<div class="ibrow"><b>' + h(T("cta", lang)) + '</b><span>' + h(w.cta) + '</span></div>'
        + '<div class="ibrow"><b>' + h(T("send", lang)) + '</b><span>' + h(w.send_day)
        + ' · ' + h(T("goal", lang)) + ': ' + h(w.goal) + '</span></div></div>');
    });
    out.push('</div>');

    // --- تبلیغات
    out.push('<div class="sec"><h3>' + h(ads.title) + '</h3>');
    ads.data.items.forEach(function (it) {
      out.push('<div class="item"><h4>' + h(it.n) + '. ' + h(it.name)
        + ' <span class="badge b">' + h(it.format) + '</span>'
        + ' <span class="badge">' + h(it.budget_hint) + '</span></h4>'
        + '<div class="ibrow"><b>' + h(T("hook", lang)) + '</b><span>' + h(it.hook) + '</span></div>'
        + '<p class="pbody">' + h(it.body) + '</p>'
        + '<div class="ibrow"><b>' + h(T("cta", lang)) + '</b><span>' + h(it.cta)
        + ' · ' + h(T("goal", lang)) + ': ' + h(it.goal) + '</span></div></div>');
    });
    out.push('</div>');

    return out.join('');
  }

  function renderAudience(pkg, lang) {
    var p = sec(pkg, "personas"), out = [];
    out.push('<div class="sec"><h3>' + h(p.title) + '</h3>');
    out.push('<div class="grid">');
    p.data.items.forEach(function (it) {
      out.push('<div class="persona"><div class="nm">' + h(it.name) + '</div>'
        + '<div class="ag">' + h(T("age", lang)) + ': ' + h(it.age) + '</div>'
        + '<ul class="plist">'
        + '<li><b>' + h(T("pain", lang)) + '</b><span>' + h(it.pain) + '</span></li>'
        + '<li><b>' + h(T("goal", lang)) + '</b><span>' + h(it.goal) + '</span></li>'
        + '<li><b>' + h(T("channel", lang)) + '</b><span>' + h(it.channel) + '</span></li>'
        + '<li><b>' + h(T("hook", lang)) + '</b><span>' + h(it.trigger) + '</span></li>'
        + '</ul></div>');
    });
    out.push('</div></div>');
    return out.join('');
  }

  function renderCalendar(pkg, lang) {
    var cal = sec(pkg, "calendar"), kpi = sec(pkg, "kpis"), out = [];
    out.push('<div class="sec"><h3>' + h(cal.title) + '</h3>');
    cal.data.months.forEach(function (m) {
      out.push('<div class="mhead">' + (lang === "fa" ? "ماه " : (lang === "ar" ? "شهر " : (lang === "zh" ? "第" : (lang === "hi" ? "माह " : "Month "))))
        + h(m.month) + ' — ' + h(m.theme) + '</div>');
      m.weeks.forEach(function (w) {
        out.push('<div class="wk">' + (lang === "fa" ? "هفتهٔ " : (lang === "ar" ? "الأسبوع " : (lang === "zh" ? "第 " : (lang === "hi" ? "सप्ताह " : "Week "))))
          + h(w.week) + ' — ' + h(w.theme) + '</div>');
        out.push('<table class="t"><thead><tr><th>' + h(T("day", lang)) + '</th><th>' + h(T("type", lang))
          + '</th><th>' + h(T("topic", lang)) + '</th><th>' + h(T("platform", lang)) + '</th></tr></thead><tbody>');
        w.rows.forEach(function (r) {
          out.push('<tr><td>' + h(r.day) + '</td><td>' + h(r.type) + '</td><td class="wrap">'
            + h(r.topic) + '</td><td>' + h(r.platform) + '</td></tr>');
        });
        out.push('</tbody></table>');
      });
    });
    out.push('</div>');

    out.push('<div class="sec"><h3>' + h(kpi.title) + '</h3>');
    out.push('<table class="t"><thead><tr><th>#</th><th>' + h(T("name", lang)) + '</th><th>'
      + h(T("target", lang)) + '</th><th>' + h(T("cadence", lang)) + '</th></tr></thead><tbody>');
    kpi.data.items.forEach(function (it) {
      out.push('<tr><td>' + h(it.n) + '</td><td class="wrap">' + h(it.name) + '</td><td>'
        + h(it.target) + '</td><td>' + h(it.cadence) + '</td></tr>');
    });
    out.push('</tbody></table><p class="hint">' + h(kpi.data.review_cadence) + '</p></div>');
    return out.join('');
  }

  /* ---------------------------------------------------------- اسناد متنی */

  function toMarkdown(pkg) {
    var m = pkg.meta, L = [];
    L.push("# " + m.brand_name);
    L.push("> " + m.tagline);
    L.push("");
    L.push("- ایده: " + m.idea);
    L.push("- صنعت: " + (m.industry || "—"));
    L.push("- مخاطب: " + (m.audience || "—"));
    L.push("- زبان: " + m.lang + "  |  پلتفرم: " + m.platform);
    L.push("- بخش‌ها: " + m.sections_count);
    L.push("");
    L.push("---");
    L.push("");
    pkg.sections.forEach(function (s) {
      L.push("## " + s.id + ". " + s.title);
      L.push("");
      L.push("```json");
      L.push(JSON.stringify(s.data, null, 2).slice(0, 12000));
      L.push("```");
      L.push("");
      L.push("---");
      L.push("");
    });
    return L.join("\n");
  }

  function toPlainText(pkg) {
    var m = pkg.meta, L = [];
    L.push("MegaStudio — " + m.brand_name);
    L.push("=".repeat(48));
    L.push(m.tagline);
    L.push("");
    L.push("ایده: " + m.idea);
    L.push("صنعت: " + (m.industry || "—") + " | مخاطب: " + (m.audience || "—"));
    L.push("زبان: " + m.lang + " | پلتفرم: " + m.platform);
    L.push("");
    pkg.sections.forEach(function (s) {
      L.push("");
      L.push("──── " + s.id + ". " + s.title + " ────");
      L.push("");
      L.push(flatten(s));
    });
    L.push("");
    L.push("تولیدشده با MegaStudio v" + m.version + " — کاملاً آفلاین");
    return L.join("\n");
  }

  function flatten(s) {
    var d = s.data, L = [];
    if (s.key === "brand_identity") {
      L.push("نام: " + d.name);
      L.push("شعار: " + d.tagline);
      L.push("کهن‌الگو: " + d.archetype + " | لحن: " + d.tone.summary);
      L.push("رنگ‌ها: " + d.palette.primary + " / " + d.palette.secondary + " / " + d.palette.accent);
      L.push("فونت: " + d.fonts.heading + " + " + d.fonts.body);
      L.push("ارزش‌ها: " + d.values.join(" · "));
      L.push("بایدها: " + d.tone.do.join(" | "));
      L.push("نبایدها: " + d.tone.dont.join(" | "));
    } else if (s.key === "brand_story") {
      L.push("مبدأ: " + d.origin);
      L.push("ماموریت: " + d.mission);
      L.push("چشم‌انداز: " + d.vision);
      L.push("قول: " + d.promise);
    } else if (s.key === "narrative") {
      L.push("لوگ‌لاین: " + d.logline);
      d.acts.forEach(function (a) { L.push(""); L.push("◈ " + a.title); L.push(a.body); });
      L.push("");
      L.push("تضاد: " + d.conflict);
      L.push("چرخش: " + d.turning_point);
      L.push("نتیجه: " + d.resolution);
      L.push("درس: " + d.moral);
    } else if (s.key === "posts") {
      d.items.forEach(function (it) {
        L.push("");
        L.push("[" + it.n + "] " + it.format + " — " + it.platform + " (" + it.day + " · " + it.best_time + ")");
        L.push("قلاب: " + it.hook);
        L.push(it.body.replace(/\n/g, " "));
        L.push("CTA: " + it.cta);
        L.push(it.hashtags.join(" "));
      });
    } else if (s.key === "stories") {
      d.items.forEach(function (it) {
        L.push("[" + it.n + "] " + it.title + " (" + it.type + " / " + it.sticker + "): " + it.body);
      });
    } else if (s.key === "reels") {
      d.items.forEach(function (it) {
        L.push("");
        L.push("[" + it.n + "] " + it.title + " — " + it.duration + " · " + it.platform);
        L.push("قلاب: " + it.hook);
        it.beats.forEach(function (b, i) { L.push("  " + (i + 1) + ". " + b); });
        L.push("صدا: " + it.audio + " | CTA: " + it.cta);
      });
    } else if (s.key === "email") {
      d.weeks.forEach(function (w) {
        L.push("");
        L.push("[" + w.label + "] موضوع: " + w.subject + " — ارسال: " + w.send_day);
        L.push(w.body.replace(/\n/g, " "));
        L.push("CTA: " + w.cta);
      });
    } else if (s.key === "ads") {
      d.items.forEach(function (it) {
        L.push("");
        L.push("[" + it.n + "] " + it.name + " (" + it.format + " · " + it.budget_hint + ")");
        L.push("قلاب: " + it.hook);
        L.push(it.body.replace(/\n/g, " "));
        L.push("CTA: " + it.cta);
      });
    } else if (s.key === "personas") {
      d.items.forEach(function (it) {
        L.push("");
        L.push("[" + it.n + "] " + it.name + " (" + it.age + ")");
        L.push("  درد: " + it.pain);
        L.push("  هدف: " + it.goal);
        L.push("  کانال: " + it.channel);
      });
    } else if (s.key === "calendar") {
      d.months.forEach(function (m) {
        L.push("");
        L.push("ماه " + m.month + " — " + m.theme);
        m.weeks.forEach(function (w) {
          L.push("  هفتهٔ " + w.week + " — " + w.theme);
          w.rows.forEach(function (r) {
            L.push("    " + r.day + " | " + r.type + " | " + r.topic + " | " + r.platform);
          });
        });
      });
    } else if (s.key === "kpis") {
      d.items.forEach(function (it) {
        L.push(it.n + ". " + it.name + " — هدف: " + it.target + " (" + it.cadence + ")");
      });
    }
    return L.join("\n");
  }

  /* ---------------------------------------------------------- وضعیت برنامه */

  var state = { lang: "fa", pkg: null, tab: "identity" };

  function currentUi() { return ui(state.lang); }

  function applyLang(lang) {
    state.lang = window.MegaStudio.normLang(lang);
    var L = state.lang, U = currentUi();
    var rtl = window.MegaStudio.isRTL(L);
    document.documentElement.lang = L;
    document.documentElement.dir = rtl ? "rtl" : "ltr";
    document.body.dir = rtl ? "rtl" : "ltr";

    document.getElementById("uiTitle").textContent = U.title;
    document.getElementById("uiSub").textContent = U.subtitle;
    document.getElementById("uiFormTitle").textContent = U.form_title;
    document.getElementById("lblIdea").textContent = U.idea_label;
    document.getElementById("lblIndustry").textContent = U.industry_label;
    document.getElementById("lblAudience").textContent = U.audience_label;
    document.getElementById("lblPlatform").textContent = U.platform_label;
    document.getElementById("lblLang").textContent = U.language_label;
    document.getElementById("fIdea").placeholder = U.idea_ph;
    document.getElementById("fAudience").placeholder = U.audience_ph;
    document.getElementById("offlineNote").textContent = U.offline_note;
    document.getElementById("btnGen").textContent = U.generate_btn;
    document.getElementById("btnReset").textContent = U.reset_btn;
    document.querySelector("footer").textContent =
      "MegaStudio v1.0.0 — BrandForge + PlotTwist + ContentCraft";

    // گزینه‌های زبان
    var ls = document.getElementById("fLang");
    ls.innerHTML = LANGS.map(function (c) {
      var p = window.MegaStudio.pack(c);
      return '<option value="' + c + '"' + (c === L ? " selected" : "") + '>' + h(p.native_name) + '</option>';
    }).join("");

    // گزینه‌های پلتفرم
    var ps = document.getElementById("fPlatform");
    var labels = PLATFORM_LABELS[L] || PLATFORM_LABELS.en;
    var cur = ps.value || "instagram";
    ps.innerHTML = window.MegaStudio.PLATFORMS.map(function (k) {
      return '<option value="' + k + '">' + h(labels[k] || k) + '</option>';
    }).join("");
    ps.value = cur;

    // دکمه‌های زبان
    document.getElementById("langbar").innerHTML = LANGS.map(function (c) {
      var p = window.MegaStudio.pack(c);
      return '<button class="chip' + (c === L ? " on" : "") + '" data-lang="' + c + '">'
        + h(p.native_name) + '</button>';
    }).join("");
    Array.prototype.forEach.call(document.querySelectorAll("#langbar .chip"), function (btn) {
      btn.addEventListener("click", function () {
        applyLang(btn.getAttribute("data-lang"));
        if (state.pkg) renderOutput();
      });
    });

    try { localStorage.setItem("megastudio-lang", L); } catch (e) {}
  }

  function renderOutput() {
    var U = currentUi(), L = state.lang, out = document.getElementById("output");
    if (!state.pkg) {
      out.innerHTML = '<div class="card"><div class="empty"><div class="big">🎬</div>'
        + h(U.empty_state) + '</div></div>';
      return;
    }
    var pkg = state.pkg, m = pkg.meta;
    var slug = window.MegaStudio.asciiSlug(m.brand_name, "package");
    var tabs = U.tabs;

    var tabKeys = ["identity", "story", "content", "audience", "calendar"];
    var html = [];

    // نوار وضعیت + دانلودها
    html.push('<div class="card"><div class="stat">'
      + '<div class="s"><b>' + h(m.brand_name) + '</b>برند</div>'
      + '<div class="s"><b>' + h(m.sections_count) + '</b>' + h(U.sections_count) + '</div>'
      + '<div class="s"><b>' + h(m.lang.toUpperCase()) + '</b>' + h(U.language_label) + '</div>'
      + '</div>'
      + '<div class="dlbar">'
      + '<button class="btn btn-accent" id="btnZip">' + h(U.zip_btn) + '</button>'
      + '<button class="btn btn-ghost" id="btnMd">⬇️ Markdown</button>'
      + '<button class="btn btn-ghost" id="btnTxt">⬇️ متن ساده</button>'
      + '<button class="btn btn-ghost" id="btnJson">⬇️ JSON</button>'
      + '<button class="btn btn-ghost" id="btnPrint">' + h(U.print_btn) + '</button>'
      + '</div></div>');

    // تب‌ها
    html.push('<div class="tabs">');
    tabKeys.forEach(function (k, i) {
      html.push('<button class="tab' + (state.tab === k ? " on" : "") + '" data-tab="' + k + '">'
        + h(tabs[i]) + '</button>');
    });
    html.push('</div>');

    // پنل‌ها
    tabKeys.forEach(function (k) {
      var on = state.tab === k ? " on" : "";
      html.push('<div class="panel' + on + '" data-panel="' + k + '">');
      if (k === "identity") html.push(renderIdentity(sec(pkg, "brand_identity"), L));
      else if (k === "story") html.push(renderStory(sec(pkg, "brand_story"), sec(pkg, "narrative"), L));
      else if (k === "content") html.push(renderContent(pkg, L));
      else if (k === "audience") html.push(renderAudience(pkg, L));
      else if (k === "calendar") html.push(renderCalendar(pkg, L));
      html.push('</div>');
    });
    html.push('<footer>MegaStudio v1.0.0 — ' + h(U.offline_note) + '</footer>');

    out.innerHTML = html.join('');

    // رویدادها
    Array.prototype.forEach.call(out.querySelectorAll(".tab"), function (b) {
      b.addEventListener("click", function () {
        state.tab = b.getAttribute("data-tab");
        Array.prototype.forEach.call(out.querySelectorAll(".tab"), function (x) { x.classList.remove("on"); });
        b.classList.add("on");
        Array.prototype.forEach.call(out.querySelectorAll(".panel"), function (p) {
          p.classList.toggle("on", p.getAttribute("data-panel") === state.tab);
        });
      });
    });

    document.getElementById("btnZip").addEventListener("click", function () {
      var files = {};
      files["package-" + slug + ".json"] = JSON.stringify(pkg, null, 2);
      files["package-" + slug + ".md"] = toMarkdown(pkg);
      files["package-" + slug + ".txt"] = toPlainText(pkg);
      files["README.txt"] = "MegaStudio — " + m.brand_name + "\n" + m.tagline
        + "\n\nزبان: " + m.lang + "\nایده: " + m.idea + "\nصنعت: " + (m.industry || "—")
        + "\nمخاطب: " + (m.audience || "—") + "\n\nاین پکیج کاملاً آفلاین تولید شده است.\n";
      download(makeZip(files), "megastudio-" + slug + ".zip");
    });
    document.getElementById("btnMd").addEventListener("click", function () {
      downloadText(toMarkdown(pkg), "package-" + slug + ".md", "text/markdown");
    });
    document.getElementById("btnTxt").addEventListener("click", function () {
      downloadText(toPlainText(pkg), "package-" + slug + ".txt", "text/plain");
    });
    document.getElementById("btnJson").addEventListener("click", function () {
      downloadText(JSON.stringify(pkg, null, 2), "package-" + slug + ".json", "application/json");
    });
    document.getElementById("btnPrint").addEventListener("click", function () { window.print(); });
  }

  function generate() {
    var idea = document.getElementById("fIdea").value;
    var industry = document.getElementById("fIndustry").value;
    var audience = document.getElementById("fAudience").value;
    var platform = document.getElementById("fPlatform").value;
    var lang = document.getElementById("fLang").value;

    if (!String(idea || "").trim()) {
      idea = currentUi().idea_ph;
    }
    var btn = document.getElementById("btnGen");
    var U = currentUi();
    var old = btn.textContent;
    btn.disabled = true;
    btn.textContent = U.generating;

    setTimeout(function () {
      try {
        state.lang = window.MegaStudio.normLang(lang);
        applyLang(state.lang);
        state.pkg = window.MegaStudio.buildPackage(idea, industry, audience, state.lang, platform);
        state.tab = "identity";
        renderOutput();
        var out = document.getElementById("output");
        if (out && out.scrollIntoView) out.scrollIntoView({ behavior: "smooth", block: "start" });
      } catch (err) {
        document.getElementById("output").innerHTML =
          '<div class="card"><div class="empty"><div class="big">⚠️</div>'
          + h(String(err && err.message ? err.message : err)) + '</div></div>';
      } finally {
        btn.disabled = false;
        btn.textContent = old;
      }
    }, 30);
  }

  /* ---------------------------------------------------------- راه‌اندازی */

  function init() {
    var saved = "fa";
    try { saved = localStorage.getItem("megastudio-lang") || "fa"; } catch (e) {}
    applyLang(saved);
    // مقدار اولیهٔ زبان از بستهٔ ذخیره‌شده
    document.getElementById("fLang").value = state.lang;

    document.getElementById("btnGen").addEventListener("click", generate);
    document.getElementById("btnReset").addEventListener("click", function () {
      document.getElementById("fIdea").value = "";
      document.getElementById("fIndustry").value = "";
      document.getElementById("fAudience").value = "";
      document.getElementById("fPlatform").value = "instagram";
      state.pkg = null;
      renderOutput();
    });
    document.getElementById("fLang").addEventListener("change", function () {
      applyLang(this.value);
    });

    state.pkg = null;
    renderOutput();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  // در دسترس برای تست خودکار
  window.MegaStudioUI = {
    generate: generate,
    state: state,
    toMarkdown: toMarkdown,
    toPlainText: toPlainText,
    applyLang: applyLang
  };
})();
