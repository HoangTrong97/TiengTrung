/* Chấm điểm cho 6 dạng bài. */
(function (global) {
  'use strict';
  const U = global.U;
  const G = {};

  G.KEYWORD_THRESHOLD = 0.6;

  /** Dạng trắc nghiệm 4 đáp án. */
  G.gradeChoice = function (q, sel) {
    return { correct: sel != null && sel === q.answerIndex };
  };

  /** Giải thích: so khớp từ khoá (bỏ dấu, hạ chữ thường), >= 60% thì đúng. */
  G.gradeExplain = function (q, text) {
    const nt = U.normText(text);
    const kws = (q.acceptedKeywords || []).map((k) => ({ raw: k, norm: U.normText(k) })).filter((k) => k.norm);
    const matched = [];
    const missed = [];
    for (const k of kws) (U.keywordMatches(nt, k.norm) ? matched : missed).push(k.raw);
    const ratio = kws.length ? matched.length / kws.length : 0;
    return { ratio, matched, missed, correct: nt.length > 0 && ratio >= G.KEYWORD_THRESHOLD };
  };

  /** Tìm lỗi sai: chấm riêng phần chọn và phần điền. */
  G.gradeErrorFind = function (q, sel, text) {
    const selCorrect = sel != null && sel === q.wrongIndex;
    const t = U.normAnswer(text);
    const accepted = (q.acceptedCorrections || [q.correction]).map(U.normAnswer);
    const fillCorrect = t.length > 0 && accepted.includes(t);
    return { selCorrect, fillCorrect, correct: selCorrect && fillCorrect };
  };

  /** Chấm một bản ghi trả lời theo dạng câu hỏi. */
  G.grade = function (q, rec) {
    switch (q.type) {
      case 'error_find':
        return G.gradeErrorFind(q, rec.sel, rec.text || '');
      case 'explain':
        return Array.isArray(q.options) && q.options.length === 4
          ? G.gradeChoice(q, rec.sel)
          : G.gradeExplain(q, rec.text || '');
      default:
        return G.gradeChoice(q, rec.sel);
    }
  };

  global.G = G;
})(window);
