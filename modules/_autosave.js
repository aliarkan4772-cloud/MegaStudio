(function () {
  var DRAFT_KEY = "megastudio_draft_v1";
  var HISTORY_KEY = "megastudio_history_v1";
  var MAX_HISTORY = 15;
  var wasGenerated = false;
  var saveTimer = null;

  var LABELS = {
    fa: { saved: "✓ ذخیره خودکار", history: "🕒 تاریخچه پکیج‌ها", clear: "پاک کردن تاریخچه", emptyIdea: "پکیج بدون عنوان", deleteItem: "حذف" },
    en: { saved: "✓ Auto-saved", history: "🕒 Package History", clear: "Clear history", emptyIdea: "Untitled package", deleteItem: "Delete" },
    ar: { saved: "✓ تم الحفظ تلقائياً", history: "🕒 سجل الحزم", clear: "مسح السجل", emptyIdea: "حزمة بدون عنوان", deleteItem: "حذف" },
    tr: { saved: "✓ Otomatik kaydedildi", history: "🕒 Paket Geçmişi", clear: "Geçmişi temizle", emptyIdea: "Başlıksız paket", deleteItem: "Sil" },
    zh: { saved: "✓ 已自动保存", history: "🕒 历史记录", clear: "清空历史", emptyIdea: "未命名方案", deleteItem: "删除" },
    hi: { saved: "✓ स्वतः सहेजा गया", history: "🕒 पैकेज इतिहास", clear: "इतिहास साफ़ करें", emptyIdea: "बिना शीर्षक पैकेज", deleteItem: "हटाएं" }
  };

  function getLang() {
    var fLang = document.getElementById("fLang");
    var code = (fLang && fLang.value) || document.documentElement.lang || "fa";
    return LABELS[code] ? code : "fa";
  }

  function t(key) {
    var l = getLang();
    return (LABELS[l] && LABELS[l][key]) || LABELS.en[key];
  }

  function readStorage(key, fallback) {
    try {
      var raw = window.localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (e) {
      return fallback;
    }
  }

  function writeStorage(key, val) {
    try {
      window.localStorage.setItem(key, JSON.stringify(val));
      return true;
    } catch (e) {
      return false;
    }
  }

  function getFormState() {
    var fIdea = document.getElementById("fIdea");
    var fIndustry = document.getElementById("fIndustry");
    var fAudience = document.getElementById("fAudience");
    var fPlatform = document.getElementById("fPlatform");
    var fLang = document.getElementById("fLang");
    return {
      idea: fIdea ? fIdea.value : "",
      industry: fIndustry ? fIndustry.value : "",
      audience: fAudience ? fAudience.value : "",
      platform: fPlatform ? fPlatform.value : "",
      lang: fLang ? fLang.value : "fa",
      wasGenerated: wasGenerated,
      updatedAt: Date.now()
    };
  }

  function setSelectSafe(el, val) {
    if (!el || !val) return false;
    for (var i = 0; i < el.options.length; i++) {
      if (el.options[i].value === val) {
        if (el.value !== val) {
          el.value = val;
          return true;
        }
        return false;
      }
    }
    return false;
  }

  function applyFormState(state) {
    if (!state) return;
    var fIdea = document.getElementById("fIdea");
    var fIndustry = document.getElementById("fIndustry");
    var fAudience = document.getElementById("fAudience");
    var fPlatform = document.getElementById("fPlatform");
    var fLang = document.getElementById("fLang");

    if (fIdea && typeof state.idea === "string") fIdea.value = state.idea;
    if (fIndustry && typeof state.industry === "string") fIndustry.value = state.industry;
    if (fAudience && typeof state.audience === "string") fAudience.value = state.audience;
    setSelectSafe(fPlatform, state.platform);
    if (setSelectSafe(fLang, state.lang) && fLang) {
      fLang.dispatchEvent(new Event("change", { bubbles: true }));
    }
  }

  function flashSavedBadge() {
    var note = document.getElementById("offlineNote");
    if (!note) return;
    var badge = document.getElementById("msSaveBadge");
    if (!badge) {
      badge = document.createElement("span");
      badge.id = "msSaveBadge";
      badge.style.cssText = "display:inline-block;margin-inline-start:10px;padding:2px 8px;border-radius:999px;font-size:12px;font-weight:600;background:rgba(16,185,129,0.14);color:#059669;transition:opacity 0.3s;";
      note.parentNode.insertBefore(badge, note.nextSibling);
    }
    badge.textContent = t("saved");
    badge.style.opacity = "1";
    clearTimeout(badge._hideTimer);
    badge._hideTimer = setTimeout(function () {
      badge.style.opacity = "0.55";
    }, 1800);
  }

  function saveDraftNow() {
    var state = getFormState();
    if (writeStorage(DRAFT_KEY, state)) {
      flashSavedBadge();
    }
  }

  function scheduleDraftSave() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(saveDraftNow, 250);
  }

  function addToHistory(state) {
    var ideaTrim = (state.idea || "").trim();
    if (!ideaTrim) return;
    var list = readStorage(HISTORY_KEY, []);
    if (!Array.isArray(list)) list = [];

    var sig = [ideaTrim, (state.industry || "").trim(), (state.audience || "").trim(), state.platform, state.lang].join("|");
    list = list.filter(function (item) {
      var itemSig = [(item.idea || "").trim(), (item.industry || "").trim(), (item.audience || "").trim(), item.platform, item.lang].join("|");
      return itemSig !== sig;
    });

    list.unshift({
      id: "pkg_" + Date.now(),
      idea: state.idea,
      industry: state.industry,
      audience: state.audience,
      platform: state.platform,
      lang: state.lang,
      createdAt: Date.now()
    });

    if (list.length > MAX_HISTORY) list = list.slice(0, MAX_HISTORY);
    writeStorage(HISTORY_KEY, list);
    renderHistoryBar();
  }

  function formatTime(ts) {
    try {
      var d = new Date(ts);
      return d.toLocaleTimeString(getLang() === "fa" ? "fa-IR" : undefined, { hour: "2-digit", minute: "2-digit" });
    } catch (e) {
      return "";
    }
  }

  function renderHistoryBar() {
    var output = document.getElementById("output");
    if (!output || !output.parentNode) return;

    var list = readStorage(HISTORY_KEY, []);
    var box = document.getElementById("msHistoryBox");

    if (!Array.isArray(list) || list.length === 0) {
      if (box) box.style.display = "none";
      return;
    }

    if (!box) {
      box = document.createElement("div");
      box.id = "msHistoryBox";
      box.style.cssText = "margin:16px 0;padding:12px 14px;border-radius:14px;border:1px solid rgba(128,128,128,0.22);background:rgba(128,128,128,0.05);";
      output.parentNode.insertBefore(box, output);
    }

    box.style.display = "block";
    box.innerHTML = "";

    var header = document.createElement("div");
    header.style.cssText = "display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;flex-wrap:wrap;";

    var title = document.createElement("strong");
    title.style.cssText = "font-size:13px;";
    title.textContent = t("history") + " (" + list.length + ")";

    var clearBtn = document.createElement("button");
    clearBtn.type = "button";
    clearBtn.textContent = t("clear");
    clearBtn.style.cssText = "background:transparent;border:1px solid rgba(220,38,38,0.35);color:#dc2626;border-radius:8px;padding:3px 9px;font-size:11px;cursor:pointer;";
    clearBtn.addEventListener("click", function () {
      writeStorage(HISTORY_KEY, []);
      renderHistoryBar();
    });

    header.appendChild(title);
    header.appendChild(clearBtn);
    box.appendChild(header);

    var row = document.createElement("div");
    row.style.cssText = "display:flex;gap:8px;overflow-x:auto;padding-bottom:4px;";

    list.forEach(function (item) {
      var chip = document.createElement("div");
      chip.style.cssText = "flex:0 0 auto;max-width:240px;display:flex;align-items:center;gap:6px;padding:7px 10px;border-radius:10px;border:1px solid rgba(128,128,128,0.25);background:rgba(255,255,255,0.75);color:#111827;cursor:pointer;font-size:12px;";

      var textWrap = document.createElement("div");
      textWrap.style.cssText = "overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;";
      var label = (item.idea || "").trim() || t("emptyIdea");
      var sub = [item.industry, item.platform, formatTime(item.createdAt)].filter(Boolean).join(" · ");
      textWrap.innerHTML = "<div style='font-weight:600;overflow:hidden;text-overflow:ellipsis;'>" + label.replace(/</g, "&lt;") + "</div>"
        + (sub ? "<div style='font-size:10px;opacity:0.7;overflow:hidden;text-overflow:ellipsis;'>" + sub.replace(/</g, "&lt;") + "</div>" : "");

      textWrap.addEventListener("click", function () {
        applyFormState(item);
        wasGenerated = true;
        saveDraftNow();
        var btnGen = document.getElementById("btnGen");
        if (btnGen) btnGen.click();
        output.scrollIntoView({ behavior: "smooth", block: "start" });
      });

      var del = document.createElement("button");
      del.type = "button";
      del.title = t("deleteItem");
      del.textContent = "×";
      del.style.cssText = "border:none;background:transparent;color:#6b7280;font-size:15px;line-height:1;cursor:pointer;padding:0 2px;";
      del.addEventListener("click", function (ev) {
        ev.stopPropagation();
        var next = readStorage(HISTORY_KEY, []).filter(function (x) { return x.id !== item.id; });
        writeStorage(HISTORY_KEY, next);
        renderHistoryBar();
      });

      chip.appendChild(textWrap);
      chip.appendChild(del);
      row.appendChild(chip);
    });

    box.appendChild(row);
  }

  function initAutosave() {
    var ids = ["fIdea", "fIndustry", "fAudience", "fPlatform", "fLang"];
    ids.forEach(function (id) {
      var el = document.getElementById(id);
      if (!el) return;
      el.addEventListener("input", scheduleDraftSave);
      el.addEventListener("change", function () {
        scheduleDraftSave();
        if (id === "fLang") renderHistoryBar();
      });
    });

    var btnGen = document.getElementById("btnGen");
    if (btnGen) {
      btnGen.addEventListener("click", function () {
        wasGenerated = true;
        var state = getFormState();
        saveDraftNow();
        addToHistory(state);
      });
    }

    var btnReset = document.getElementById("btnReset");
    if (btnReset) {
      btnReset.addEventListener("click", function () {
        wasGenerated = false;
        try { window.localStorage.removeItem(DRAFT_KEY); } catch (e) {}
        flashSavedBadge();
      });
    }

    renderHistoryBar();

    var savedDraft = readStorage(DRAFT_KEY, null);
    if (savedDraft) {
      applyFormState(savedDraft);
      if (savedDraft.wasGenerated && (savedDraft.idea || "").trim().length > 0 && btnGen) {
        wasGenerated = true;
        btnGen.click();
      }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAutosave);
  } else {
    initAutosave();
  }
})();
