(function () {
  var LABELS = {
    fa: { pptx: "📊 پاورپوینت (PPTX)", pdf: "📄 دانلود PDF", building: "⏳ در حال ساخت..." },
    en: { pptx: "📊 PowerPoint (PPTX)", pdf: "📄 Save PDF", building: "⏳ Building..." },
    ar: { pptx: "📊 باوربوينت (PPTX)", pdf: "📄 حفظ PDF", building: "⏳ جارٍ الإنشاء..." },
    tr: { pptx: "📊 PowerPoint (PPTX)", pdf: "📄 PDF İndir", building: "⏳ Hazırlanıyor..." },
    zh: { pptx: "📊 幻灯片 (PPTX)", pdf: "📄 导出 PDF", building: "⏳ 生成中..." },
    hi: { pptx: "📊 पावरपॉइंट (PPTX)", pdf: "📄 PDF सहेजें", building: "⏳ बन रहा है..." }
  };

  function getLang() {
    var st = window.MegaStudioUI && window.MegaStudioUI.state;
    var code = (st && st.lang) || document.documentElement.lang || "fa";
    return LABELS[code] ? code : "fa";
  }

  function t(k) {
    var l = getLang();
    return (LABELS[l] && LABELS[l][k]) || LABELS.en[k];
  }

  function escXml(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&apos;");
  }

  function hexClean(c, fallback) {
    var m = String(c || "").trim().match(/^#?([0-9a-fA-F]{6})$/);
    return m ? m[1].toUpperCase() : fallback;
  }

  // --- ساخت ZIP استاندارد آفلاین ---
  var CRC_TBL = (function () {
    var tbl = new Uint32Array(256);
    for (var i = 0; i < 256; i++) {
      var c = i;
      for (var k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
      tbl[i] = c >>> 0;
    }
    return tbl;
  })();

  function crc32(bytes) {
    var c = 0xFFFFFFFF;
    for (var i = 0; i < bytes.length; i++) c = CRC_TBL[(c ^ bytes[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  }

  function u8(str) {
    return new TextEncoder().encode(str);
  }

  function buildZipBlob(entries, mime) {
    var localParts = [];
    var centralParts = [];
    var offset = 0;

    Object.keys(entries).forEach(function (name) {
      var nameBytes = u8(name);
      var dataBytes = entries[name] instanceof Uint8Array ? entries[name] : u8(entries[name]);
      var crc = crc32(dataBytes);

      var lh = new Uint8Array(30 + nameBytes.length);
      var lv = new DataView(lh.buffer);
      lv.setUint32(0, 0x04034b50, true);
      lv.setUint16(4, 20, true);
      lv.setUint16(6, 0x0800, true);
      lv.setUint16(8, 0, true);
      lv.setUint16(10, 0, true);
      lv.setUint16(12, 0, true);
      lv.setUint32(14, crc, true);
      lv.setUint32(18, dataBytes.length, true);
      lv.setUint32(22, dataBytes.length, true);
      lv.setUint16(26, nameBytes.length, true);
      lv.setUint16(28, 0, true);
      lh.set(nameBytes, 30);

      localParts.push(lh, dataBytes);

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
      cv.setUint32(20, dataBytes.length, true);
      cv.setUint32(24, dataBytes.length, true);
      cv.setUint16(28, nameBytes.length, true);
      cv.setUint16(30, 0, true);
      cv.setUint16(32, 0, true);
      cv.setUint16(34, 0, true);
      cv.setUint16(36, 0, true);
      cv.setUint32(38, 0, true);
      cv.setUint32(42, offset, true);
      ch.set(nameBytes, 46);

      centralParts.push(ch);
      offset += lh.length + dataBytes.length;
    });

    var cdSize = 0;
    centralParts.forEach(function (c) { cdSize += c.length; });
    var count = Object.keys(entries).length;

    var eocd = new Uint8Array(22);
    var ev = new DataView(eocd.buffer);
    ev.setUint32(0, 0x06054b50, true);
    ev.setUint16(4, 0, true);
    ev.setUint16(6, 0, true);
    ev.setUint16(8, count, true);
    ev.setUint16(10, count, true);
    ev.setUint32(12, cdSize, true);
    ev.setUint32(16, offset, true);
    ev.setUint16(20, 0, true);

    return new Blob(localParts.concat(centralParts, [eocd]), { type: mime });
  }

  // --- استخراج خط‌های خوانا از هر بخش پکیج ---
  function summarizeSection(sec) {
    var d = (sec && sec.data) || {};
    var lines = [];

    if (sec.key === "brand_identity") {
      if (d.brand_name) lines.push("برند / Brand: " + d.brand_name);
      if (d.tagline) lines.push("شعار / Tagline: " + d.tagline);
      if (d.archetype) lines.push("کهن‌الگو / Archetype: " + d.archetype);
      if (Array.isArray(d.values) && d.values.length) lines.push("ارزش‌ها: " + d.values.join(" • "));
      if (d.palette) lines.push("پالت رنگ: " + [d.palette.primary, d.palette.secondary, d.palette.accent].filter(Boolean).join(" / "));
      if (d.font) lines.push("فونت پیشنهادی: " + d.font);
    } else if (Array.isArray(d.acts)) {
      d.acts.forEach(function (a) {
        lines.push((a.title || "") + ": " + (a.body || ""));
      });
    } else if (Array.isArray(d.items)) {
      d.items.slice(0, 7).forEach(function (it, idx) {
        var head = it.title || it.name || ("#" + (idx + 1));
        var desc = it.body || it.hook || it.target || it.goals || it.cta || "";
        lines.push("• " + head + (desc ? " — " + String(desc).slice(0, 120) : ""));
      });
      if (d.items.length > 7) lines.push("... (+ " + (d.items.length - 7) + " مورد دیگر در فایل کامل)");
    } else if (Array.isArray(d.weeks)) {
      d.weeks.forEach(function (w, idx) {
        lines.push("هفته " + (w.week || idx + 1) + ": " + (w.subject || w.title || "") + (w.cta ? " (" + w.cta + ")" : ""));
      });
    } else if (Array.isArray(d.months)) {
      d.months.forEach(function (m, idx) {
        lines.push("ماه " + (m.month || idx + 1) + ": " + (m.theme || m.title || ""));
      });
    }

    if (lines.length === 0) {
      Object.keys(d).forEach(function (k) {
        var v = d[k];
        if (typeof v === "string" && v.trim()) lines.push(v.trim().slice(0, 150));
        else if (Array.isArray(v) && v.length && typeof v[0] === "string") lines.push(v.slice(0, 5).join(" • "));
      });
    }
    return lines.slice(0, 9);
  }

  // --- تولید فایل پاورپوینت OpenXML ---
  function xmlHead() {
    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>';
  }

  function makeTextShape(id, name, x, y, cx, cy, paragraphs, opts) {
    opts = opts || {};
    var rtlAttr = opts.rtl ? ' rtl="1"' : "";
    var algnAttr = opts.align ? ' algn="' + opts.align + '"' : "";
    var fillXml = opts.bg ? "<a:solidFill><a:srgbClr val=\"" + opts.bg + "\"/></a:solidFill>" : "<a:noFill/>";

    var pXml = paragraphs.map(function (p) {
      var sz = p.size || 1800;
      var bold = p.bold ? ' b="1"' : "";
      var color = p.color || "111827";
      return "<a:p><a:pPr" + algnAttr + rtlAttr + "><a:spcBef><a:spcPts val=\"600\"/></a:spcBef></a:pPr>"
        + "<a:r><a:rPr lang=\"fa-IR\" sz=\"" + sz + "\"" + bold + " dirty=\"0\">"
        + "<a:solidFill><a:srgbClr val=\"" + color + "\"/></a:solidFill>"
        + "<a:latin typeface=\"Calibri\"/><a:cs typeface=\"Tahoma\"/>"
        + "</a:rPr><a:t>" + escXml(p.text) + "</a:t></a:r></a:p>";
    }).join("");

    return "<p:sp><p:nvSpPr><p:cNvPr id=\"" + id + "\" name=\"" + escXml(name) + "\"/>"
      + "<p:cNvSpPr txBox=\"1\"/><p:nvPr/></p:nvSpPr>"
      + "<p:spPr><a:xfrm><a:off x=\"" + x + "\" y=\"" + y + "\"/><a:ext cx=\"" + cx + "\" cy=\"" + cy + "\"/></a:xfrm>"
      + "<a:prstGeom prst=\"rect\"><a:avLst/></a:prstGeom>" + fillXml + "</p:spPr>"
      + "<p:txBody><a:bodyPr wrap=\"square\" lIns=\"120000\" rIns=\"120000\" tIns=\"80000\" bIns=\"80000\"/>"
      + "<a:lstStyle/>" + pXml + "</p:txBody></p:sp>";
  }

  function makeSlideXml(shapes, bgHex) {
    var bg = bgHex
      ? "<p:bg><p:bgPr><a:solidFill><a:srgbClr val=\"" + bgHex + "\"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>"
      : "";
    return xmlHead()
      + '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      + 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      + 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
      + "<p:cSld>" + bg + "<p:spTree>"
      + "<p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>"
      + "<p:grpSpPr><a:xfrm><a:off x=\"0\" y=\"0\"/><a:ext cx=\"0\" cy=\"0\"/>"
      + "<a:chOff x=\"0\" y=\"0\"/><a:chExt cx=\"0\" cy=\"0\"/></a:xfrm></p:grpSpPr>"
      + shapes.join("")
      + "</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>";
  }

  function buildPptxBlob(pkg) {
    var meta = pkg.meta || {};
    var isRtl = meta.dir === "rtl";
    var align = isRtl ? "r" : "l";

    var idSec = (pkg.sections || []).find(function (s) { return s.key === "brand_identity"; });
    var pal = (idSec && idSec.data && idSec.data.palette) || {};
    var primary = hexClean(pal.primary, "1F2A44");
    var accent = hexClean(pal.accent, "F2A65A");
    var bgLight = hexClean(pal.bg, "F7F9FC");
    var textDark = hexClean(pal.text, "111827");

    var slides = [];

    // اسلاید ۱: کاور اصلی برند
    var coverShapes = [
      makeTextShape(2, "AccentBar", 0, 0, 12192000, 180000, [{ text: " ", size: 1000 }], { bg: accent }),
      makeTextShape(3, "BrandTitle", 900000, 1700000, 10392000, 1400000, [
        { text: meta.brand_name || "MegaStudio Brand Deck", size: 4200, bold: true, color: "FFFFFF" }
      ], { rtl: isRtl, align: "ctr" }),
      makeTextShape(4, "Tagline", 1100000, 3200000, 9992000, 1000000, [
        { text: meta.tagline || meta.idea || "", size: 2200, color: accent }
      ], { rtl: isRtl, align: "ctr" }),
      makeTextShape(5, "MetaInfo", 1100000, 4600000, 9992000, 900000, [
        { text: [meta.industry, meta.audience, meta.platform].filter(Boolean).join("  |  "), size: 1600, color: "E5E7EB" },
        { text: "Generated by MegaStudio", size: 1200, color: "9CA3AF" }
      ], { rtl: isRtl, align: "ctr" })
    ];
    slides.push(makeSlideXml(coverShapes, primary));

    // اسلایدهای بعدی: هر بخش یک اسلاید اختصاصی
    (pkg.sections || []).forEach(function (sec, idx) {
      var lines = summarizeSection(sec);
      var bodyParas = lines.map(function (ln) {
        return { text: ln, size: 1650, color: textDark };
      });
      var sShapes = [
        makeTextShape(2, "HeaderBar", 0, 0, 12192000, 1150000, [
          { text: (idx + 1) + ". " + (sec.title || sec.key), size: 2600, bold: true, color: "FFFFFF" }
        ], { rtl: isRtl, align: align, bg: primary }),
        makeTextShape(3, "AccentLine", 0, 1150000, 12192000, 90000, [{ text: " ", size: 600 }], { bg: accent }),
        makeTextShape(4, "BodyBox", 650000, 1450000, 10892000, 4900000, bodyParas, { rtl: isRtl, align: align })
      ];
      slides.push(makeSlideXml(sShapes, bgLight));
    });

    var NS_REL = "http://schemas.openxmlformats.org/package/2006/relationships";
    var NS_OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";

    var slideOverrides = slides.map(function (_, i) {
      return '<Override ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml" PartName="/ppt/slides/slide' + (i + 1) + '.xml"/>';
    }).join("");

    var contentTypes = xmlHead()
      + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      + '<Default ContentType="application/vnd.openxmlformats-package.relationships+xml" Extension="rels"/>'
      + '<Default ContentType="application/xml" Extension="xml"/>'
      + '<Override ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml" PartName="/ppt/presentation.xml"/>'
      + '<Override ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml" PartName="/ppt/slideMasters/slideMaster1.xml"/>'
      + '<Override ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml" PartName="/ppt/slideLayouts/slideLayout1.xml"/>'
      + '<Override ContentType="application/vnd.openxmlformats-officedocument.theme+xml" PartName="/ppt/theme/theme1.xml"/>'
      + slideOverrides + "</Types>";

    var rootRels = xmlHead()
      + '<Relationships xmlns="' + NS_REL + '">'
      + '<Relationship Id="rId1" Target="ppt/presentation.xml" Type="' + NS_OFFICE + '/officeDocument"/>'
      + "</Relationships>";

    var sldIds = slides.map(function (_, i) {
      return '<p:sldId id="' + (256 + i) + '" r:id="rId' + (i + 2) + '"/>';
    }).join("");

    var presentationXml = xmlHead()
      + '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      + 'xmlns:r="' + NS_OFFICE + '" '
      + 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
      + '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
      + "<p:sldIdLst>" + sldIds + "</p:sldIdLst>"
      + '<p:sldSz cx="12192000" cy="6858000"/>'
      + '<p:notesSz cx="6858000" cy="9144000"/>'
      + "</p:presentation>";

    var presRelsItems = '<Relationship Id="rId1" Target="slideMasters/slideMaster1.xml" Type="' + NS_OFFICE + '/slideMaster"/>'
      + slides.map(function (_, i) {
        return '<Relationship Id="rId' + (i + 2) + '" Target="slides/slide' + (i + 1) + '.xml" Type="' + NS_OFFICE + '/slide"/>';
      }).join("");

    var presRels = xmlHead() + '<Relationships xmlns="' + NS_REL + '">' + presRelsItems + "</Relationships>";

    var slideMasterXml = xmlHead()
      + '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      + 'xmlns:r="' + NS_OFFICE + '" '
      + 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
      + "<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>"
      + "<p:grpSpPr/></p:spTree></p:cSld>"
      + '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
      + '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
      + "</p:sldMaster>";

    var masterRels = xmlHead() + '<Relationships xmlns="' + NS_REL + '">'
      + '<Relationship Id="rId1" Target="../slideLayouts/slideLayout1.xml" Type="' + NS_OFFICE + '/slideLayout"/>'
      + '<Relationship Id="rId2" Target="../theme/theme1.xml" Type="' + NS_OFFICE + '/theme"/>'
      + "</Relationships>";

    var slideLayoutXml = xmlHead()
      + '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      + 'xmlns:r="' + NS_OFFICE + '" '
      + 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank">'
      + "<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>"
      + "<p:grpSpPr/></p:spTree></p:cSld></p:sldLayout>";

    var layoutRels = xmlHead() + '<Relationships xmlns="' + NS_REL + '">'
      + '<Relationship Id="rId1" Target="../slideMasters/slideMaster1.xml" Type="' + NS_OFFICE + '/slideMaster"/>'
      + "</Relationships>";

    var slideRels = xmlHead() + '<Relationships xmlns="' + NS_REL + '">'
      + '<Relationship Id="rId1" Target="../slideLayouts/slideLayout1.xml" Type="' + NS_OFFICE + '/slideLayout"/>'
      + "</Relationships>";

    var themeXml = xmlHead()
      + '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="MegaStudio">'
      + "<a:themeElements><a:clrScheme name=\"MegaStudio\">"
      + "<a:dk1><a:srgbClr val=\"111827\"/></a:dk1><a:lt1><a:srgbClr val=\"FFFFFF\"/></a:lt1>"
      + "<a:dk2><a:srgbClr val=\"1F2A44\"/></a:dk2><a:lt2><a:srgbClr val=\"F7F9FC\"/></a:lt2>"
      + "<a:accent1><a:srgbClr val=\"" + primary + "\"/></a:accent1>"
      + "<a:accent2><a:srgbClr val=\"" + accent + "\"/></a:accent2>"
      + "<a:accent3><a:srgbClr val=\"3E5C76\"/></a:accent3>"
      + "<a:accent4><a:srgbClr val=\"10B981\"/></a:accent4>"
      + "<a:accent5><a:srgbClr val=\"F59E0B\"/></a:accent5>"
      + "<a:accent6><a:srgbClr val=\"6366F1\"/></a:accent6>"
      + "<a:hlink><a:srgbClr val=\"2563EB\"/></a:hlink><a:folHlink><a:srgbClr val=\"7C3AED\"/></a:folHlink>"
      + "</a:clrScheme><a:fontScheme name=\"MegaStudio\">"
      + "<a:majorFont><a:latin typeface=\"Calibri\"/><a:ea typeface=\"\"/><a:cs typeface=\"Tahoma\"/></a:majorFont>"
      + "<a:minorFont><a:latin typeface=\"Calibri\"/><a:ea typeface=\"\"/><a:cs typeface=\"Tahoma\"/></a:minorFont>"
      + "</a:fontScheme><a:fmtScheme name=\"MegaStudio\"><a:fillStyleLst><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:fillStyleLst>"
      + "<a:lnStyleLst><a:ln w=\"9525\"><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:ln><a:ln w=\"9525\"><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:ln><a:ln w=\"9525\"><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:ln></a:lnStyleLst>"
      + "<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>"
      + "<a:bgFillStyleLst><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:bgFillStyleLst>"
      + "</a:fmtScheme></a:themeElements></a:theme>";

    var files = {
      "[Content_Types].xml": contentTypes,
      "_rels/.rels": rootRels,
      "ppt/presentation.xml": presentationXml,
      "ppt/_rels/presentation.xml.rels": presRels,
      "ppt/slideMasters/slideMaster1.xml": slideMasterXml,
      "ppt/slideMasters/_rels/slideMaster1.xml.rels": masterRels,
      "ppt/slideLayouts/slideLayout1.xml": slideLayoutXml,
      "ppt/slideLayouts/_rels/slideLayout1.xml.rels": layoutRels,
      "ppt/theme/theme1.xml": themeXml
    };

    slides.forEach(function (sXml, i) {
      var n = i + 1;
      files["ppt/slides/slide" + n + ".xml"] = sXml;
      files["ppt/slides/_rels/slide" + n + ".xml.rels"] = slideRels;
    });

    return buildZipBlob(files, "application/vnd.openxmlformats-officedocument.presentationml.presentation");
  }

  function triggerDownload(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }, 1500);
  }

  // --- خروجی PDF تمیز اجرایی ---
  function exportCleanPdf(pkg) {
    var meta = pkg.meta || {};
    var idSec = (pkg.sections || []).find(function (s) { return s.key === "brand_identity"; });
    var pal = (idSec && idSec.data && idSec.data.palette) || {};
    var primary = pal.primary || "#1F2A44";
    var accent = pal.accent || "#F2A65A";

    var styleId = "msPrintCleanStyle";
    if (!document.getElementById(styleId)) {
      var st = document.createElement("style");
      st.id = styleId;
      st.textContent = "@media print {"
        + "body > * { display: none !important; }"
        + "#msPdfReport { display: block !important; direction: " + (meta.dir || "rtl") + "; font-family: Tahoma, Vazirmatn, sans-serif; color: #111827; padding: 16px; }"
        + "#msPdfReport .ms-pdf-sec { page-break-inside: avoid; border: 1px solid #e5e7eb; border-radius: 10px; padding: 14px 16px; margin-bottom: 14px; }"
        + "}";
      document.head.appendChild(st);
    }

    var report = document.getElementById("msPdfReport");
    if (!report) {
      report = document.createElement("div");
      report.id = "msPdfReport";
      report.style.display = "none";
      document.body.appendChild(report);
    }

    var secHtml = (pkg.sections || []).map(function (sec, idx) {
      var lines = summarizeSection(sec);
      return '<div class="ms-pdf-sec">'
        + '<h3 style="margin:0 0 8px 0;color:' + primary + ';border-bottom:2px solid ' + accent + ';padding-bottom:4px;">'
        + (idx + 1) + ". " + (sec.title || sec.key) + "</h3>"
        + '<ul style="margin:0;padding-inline-start:20px;line-height:1.7;font-size:13px;">'
        + lines.map(function (l) { return "<li>" + l.replace(/</g, "&lt;") + "</li>"; }).join("")
        + "</ul></div>";
    }).join("");

    report.innerHTML = '<div style="background:' + primary + ';color:#fff;padding:20px;border-radius:12px;margin-bottom:16px;">'
      + '<h1 style="margin:0 0 6px 0;font-size:22px;">' + (meta.brand_name || "MegaStudio").replace(/</g, "&lt;") + "</h1>"
      + '<div style="color:' + accent + ';font-size:14px;">' + (meta.tagline || meta.idea || "").replace(/</g, "&lt;") + "</div>"
      + '<div style="font-size:12px;opacity:0.85;margin-top:6px;">' + [meta.industry, meta.audience, meta.platform].filter(Boolean).join(" • ") + "</div>"
      + "</div>" + secHtml;

    window.print();
  }

  function injectButtons() {
    var btnPrint = document.getElementById("btnPrint");
    if (!btnPrint || document.getElementById("btnPptx")) return;

    var btnPptx = document.createElement("button");
    btnPptx.id = "btnPptx";
    btnPptx.className = "btn btn-primary";
    btnPptx.type = "button";
    btnPptx.textContent = t("pptx");
    btnPptx.addEventListener("click", function () {
      var pkg = (window.MegaStudioUI && window.MegaStudioUI.state && window.MegaStudioUI.state.pkg)
        || (window.MegaStudio && window.MegaStudio.buildPackage && window.MegaStudio.buildPackage(
          (document.getElementById("fIdea") || {}).value || "MegaStudio",
          (document.getElementById("fIndustry") || {}).value || "",
          (document.getElementById("fAudience") || {}).value || "",
          (document.getElementById("fLang") || {}).value || "fa",
          (document.getElementById("fPlatform") || {}).value || "instagram"
        ));
      if (!pkg) return;
      var old = btnPptx.textContent;
      btnPptx.disabled = true;
      btnPptx.textContent = t("building");
      try {
        var slug = (window.MegaStudio && window.MegaStudio.asciiSlug)
          ? window.MegaStudio.asciiSlug(pkg.meta.brand_name || pkg.meta.idea, "deck")
          : "deck";
        var blob = buildPptxBlob(pkg);
        triggerDownload(blob, "megastudio-" + slug + ".pptx");
      } finally {
        btnPptx.disabled = false;
        btnPptx.textContent = old;
      }
    });

    var btnPdf = document.createElement("button");
    btnPdf.id = "btnPdf";
    btnPdf.className = "btn btn-ghost";
    btnPdf.type = "button";
    btnPdf.textContent = t("pdf");
    btnPdf.addEventListener("click", function () {
      var pkg = (window.MegaStudioUI && window.MegaStudioUI.state && window.MegaStudioUI.state.pkg)
        || (window.MegaStudio && window.MegaStudio.buildPackage && window.MegaStudio.buildPackage(
          (document.getElementById("fIdea") || {}).value || "MegaStudio",
          (document.getElementById("fIndustry") || {}).value || "",
          (document.getElementById("fAudience") || {}).value || "",
          (document.getElementById("fLang") || {}).value || "fa",
          (document.getElementById("fPlatform") || {}).value || "instagram"
        ));
      if (pkg) exportCleanPdf(pkg);
    });

    btnPrint.parentNode.insertBefore(btnPptx, btnPrint);
    btnPrint.parentNode.insertBefore(btnPdf, btnPrint);
  }

  function init() {
    var out = document.getElementById("output");
    if (!out) return;
    injectButtons();
    var obs = new MutationObserver(injectButtons);
    obs.observe(out, { childList: true, subtree: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
