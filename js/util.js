/* Tiện ích chung: DOM helper, chuẩn hoá chuỗi, xáo trộn, phát âm. */
(function (global) {
  'use strict';
  const U = {};

  /** Tạo phần tử DOM an toàn (không dùng innerHTML cho dữ liệu). */
  U.h = function h(tag, attrs, ...kids) {
    const el = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v == null || v === false) continue;
        if (k === 'class') el.className = v;
        else if (k === 'dataset') Object.assign(el.dataset, v);
        else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
        else if (v === true) el.setAttribute(k, '');
        else el.setAttribute(k, v);
      }
    }
    for (const kid of kids.flat(Infinity)) {
      if (kid == null || kid === false) continue;
      el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    }
    return el;
  };

  /** Bỏ dấu tiếng Việt, đ -> d. */
  U.stripVi = function (s) {
    return String(s == null ? '' : s)
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/đ/g, 'd')
      .replace(/Đ/g, 'D');
  };

  /** Chuẩn hoá văn bản tự do (giải thích): bỏ dấu, hạ chữ thường, bỏ dấu câu, gộp khoảng trắng. */
  U.normText = function (s) {
    return U.stripVi(s)
      .toLowerCase()
      .replace(/[^\p{L}\p{N}\s]/gu, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  };

  /**
   * Chuẩn hoá ô điền chữ Hán: trim, bỏ khoảng trắng, toàn góc -> bán góc (NFKC),
   * bỏ dấu câu / ký hiệu, hạ chữ thường.
   */
  U.normAnswer = function (s) {
    return String(s == null ? '' : s)
      .normalize('NFKC')
      .replace(/[\s\p{P}\p{S}]/gu, '')
      .toLowerCase();
  };

  const CJK = /[\u3400-\u9fff]/;
  U.hasCJK = (s) => CJK.test(s);

  /** Từ khoá có khớp trong văn bản đã chuẩn hoá không (khớp theo ranh giới từ với từ khoá latin). */
  U.keywordMatches = function (normText, normKeyword) {
    if (!normKeyword) return false;
    if (U.hasCJK(normKeyword)) return normText.includes(normKeyword);
    return (' ' + normText + ' ').includes(' ' + normKeyword + ' ');
  };

  U.shuffle = function (arr, rnd) {
    const a = arr.slice();
    const r = rnd || Math.random;
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(r() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  };

  U.pct = (a, b) => (b ? Math.round((a * 100) / b) : 0);

  U.fmtTime = function (ms) {
    const s = Math.max(0, Math.round(ms / 1000));
    const m = Math.floor(s / 60);
    return m + ' phút ' + String(s % 60).padStart(2, '0') + ' giây';
  };

  /* ---- Web Speech API ---- */
  U.speechSupported = 'speechSynthesis' in global && 'SpeechSynthesisUtterance' in global;
  let zhVoice = null;
  function pickVoice() {
    if (!U.speechSupported) return;
    const voices = speechSynthesis.getVoices();
    zhVoice =
      voices.find((v) => /^zh[-_]CN/i.test(v.lang)) ||
      voices.find((v) => /^zh/i.test(v.lang)) ||
      null;
  }
  if (U.speechSupported) {
    pickVoice();
    if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', pickVoice);
  }
  U.speak = function (text) {
    if (!U.speechSupported || !text) return;
    try {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(String(text));
      u.lang = 'zh-CN';
      if (zhVoice) u.voice = zhVoice;
      u.rate = 0.85;
      speechSynthesis.speak(u);
    } catch (e) {
      /* bỏ qua */
    }
  };

  global.U = U;
})(window);
