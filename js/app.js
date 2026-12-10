/* Giao diện và luồng làm bài. Không phụ thuộc mạng. */
(function (global) {
  'use strict';
  const { h } = global.U;
  const U = global.U;
  const G = global.G;
  const Store = global.Store;

  const TYPES = [
    { id: 'vocab', name: 'Từ vựng', short: 'Từ vựng', desc: 'Chọn nghĩa tiếng Việt' },
    { id: 'synonym_antonym', name: 'Đồng nghĩa / trái nghĩa', short: 'Đồng/trái nghĩa', desc: 'Chọn từ đồng nghĩa hoặc trái nghĩa' },
    { id: 'explain', name: 'Cụm từ 4 chữ & Giải thích', short: 'Cụm từ 4 chữ', desc: 'Chọn nghĩa & cách giải thích đúng (4 đáp án)' },
    { id: 'fill_blank', name: 'Điền vào chỗ trống', short: 'Điền chỗ trống', desc: 'Chọn từ/thành ngữ điền vào câu' },
    { id: 'error_find', name: 'Tìm lỗi sai', short: 'Tìm lỗi sai', desc: 'Chọn phần sai và điền lại cho đúng' },
    { id: 'sentence_order', name: 'Sắp xếp câu', short: 'Sắp xếp câu', desc: 'Chọn thứ tự đúng của các mảnh câu' },
    { id: 'phrase_function', name: 'Chức năng cụm từ', short: 'Chức năng', desc: 'Xác định thành phần câu' },
  ];
  const TYPE_BY_ID = Object.fromEntries(TYPES.map((t) => [t.id, t]));
  const CHOICE_TYPES = new Set(['vocab', 'synonym_antonym', 'explain', 'fill_blank', 'sentence_order', 'phrase_function']);
  const LETTERS = ['A', 'B', 'C', 'D', 'E'];

  const QUESTIONS = Array.isArray(global.QUESTIONS) ? global.QUESTIONS : [];
  const LESSON_META = Array.isArray(global.LESSON_META) ? global.LESSON_META : [];
  const BY_ID = new Map(QUESTIONS.map((q) => [q.id, q]));
  const root = document.getElementById('app');

  let session = null;
  let cfg = null;

  /* ------------------------------------------------------------------ */
  /* Tiện ích                                                            */
  /* ------------------------------------------------------------------ */
  function lessonTitle(n) {
    const m = LESSON_META.find((x) => x.lesson === n);
    return m ? m.title : '';
  }

  function allLessons() {
    return [...new Set(QUESTIONS.map((q) => q.lesson))].sort((a, b) => a - b);
  }

  function defaultConfig() {
    return {
      lessons: allLessons(),
      types: TYPES.map((t) => t.id),
      count: 20,
      mode: 'practice',
      onlyNotebook: false,
      skipReview: false,
    };
  }

  function loadConfig() {
    const saved = Store.settings().config;
    const d = defaultConfig();
    if (!saved) return d;
    const lessons = (saved.lessons || []).filter((l) => d.lessons.includes(l));
    const types = (saved.types || []).filter((t) => d.types.includes(t));
    return {
      lessons: lessons.length ? lessons : d.lessons,
      types: types.length ? types : d.types,
      count: Number.isFinite(saved.count) && saved.count > 0 ? saved.count : d.count,
      mode: saved.mode === 'test' ? 'test' : 'practice',
      onlyNotebook: !!saved.onlyNotebook,
      skipReview: !!saved.skipReview,
    };
  }

  function pool(c) {
    return QUESTIONS.filter(
      (q) =>
        c.lessons.includes(q.lesson) &&
        c.types.includes(q.type) &&
        (!c.skipReview || !q.needs_review) &&
        (!c.onlyNotebook || Store.inNotebook(q.id))
    );
  }

  /** Lấy ngẫu nhiên, cân bằng giữa các dạng bài đã chọn. */
  function pickQuestions(list, count) {
    const groups = {};
    for (const q of list) (groups[q.type] = groups[q.type] || []).push(q);
    const keys = Object.keys(groups);
    for (const k of keys) groups[k] = U.shuffle(groups[k]);
    const out = [];
    while (out.length < count && keys.some((k) => groups[k].length)) {
      for (const k of keys) {
        if (groups[k].length && out.length < count) out.push(groups[k].pop());
      }
    }
    return U.shuffle(out);
  }

  /** Xáo lại vị trí đáp án mỗi lần làm (answerIndex được ánh xạ lại). */
  function prepare(q) {
    const c = Object.assign({}, q);
    if (Array.isArray(q.options) && q.answerIndex != null) {
      const idx = U.shuffle(q.options.map((_, i) => i));
      c.options = idx.map((i) => q.options[i]);
      c.answerIndex = idx.indexOf(q.answerIndex);
    }
    return c;
  }

  function qSummary(q) {
    switch (q.type) {
      case 'vocab':
        return q.hanzi + (q.pinyin ? '  (' + q.pinyin + ')' : '');
      case 'synonym_antonym':
        return (q.relation === 'antonym' ? 'Trái nghĩa' : 'Đồng nghĩa') + ' với ' + q.target;
      case 'explain':
        return q.isFourChar ? q.phrase + (q.pinyin ? ' (' + q.pinyin + ')' : '') : q.prompt;
      case 'fill_blank':
        return q.sentence;
      case 'error_find':
        return q.sentenceWithMarks;
      case 'sentence_order':
        return q.fullSentence;
      case 'phrase_function':
        return q.sentence;
      default:
        return q.id;
    }
  }

  function applyTheme(t) {
    document.documentElement.dataset.theme = t;
    const btn = document.getElementById('btn-theme');
    if (btn) btn.textContent = t === 'dark' ? '☀️ Sáng' : '🌙 Tối';
  }

  function initTheme() {
    let t = Store.settings().theme;
    if (t !== 'dark' && t !== 'light') {
      t = global.matchMedia && global.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    applyTheme(t);
    if (Store.settings().pinyin) document.body.classList.add('show-pinyin');
  }

  function updateNotebookBadge() {
    const b = document.getElementById('nb-count');
    if (b) b.textContent = String(Store.notebookIds().filter((id) => BY_ID.has(id)).length);
  }

  function setScreen(node) {
    root.replaceChildren(node);
    global.scrollTo(0, 0);
    updateNotebookBadge();
  }

  /* ------------------------------------------------------------------ */
  /* Màn hình chính                                                      */
  /* ------------------------------------------------------------------ */
  function renderHome() {
    session = null;
    cfg = cfg || loadConfig();
    const lessons = allLessons();

    const countLabel = h('div', { class: 'avail', id: 'avail' });
    const countInput = h('input', {
      type: 'number', id: 'count', min: 1, max: 999, value: cfg.count, class: 'num', 'aria-label': 'Số câu',
      oninput: (e) => {
        const v = parseInt(e.target.value, 10);
        cfg.count = Number.isFinite(v) && v > 0 ? v : 1;
        persist();
      },
    });

    function persist() {
      Store.setSetting('config', cfg);
      refreshAvail();
    }

    function refreshAvail() {
      const n = pool(cfg).length;
      const take = Math.min(cfg.count, n);
      countLabel.textContent = n
        ? 'Có ' + n + ' câu phù hợp — sẽ làm ' + take + ' câu.'
        : 'Không có câu nào phù hợp với lựa chọn hiện tại.';
      const start = document.getElementById('btn-start');
      if (start) start.disabled = n === 0;
    }

    function toggleIn(arr, v, on) {
      const i = arr.indexOf(v);
      if (on && i < 0) arr.push(v);
      if (!on && i >= 0) arr.splice(i, 1);
    }

    const lessonBoxes = lessons.map((l) => {
      const n = QUESTIONS.filter((q) => q.lesson === l).length;
      const cb = h('input', {
        type: 'checkbox', checked: cfg.lessons.includes(l), 'data-lesson': l,
        onchange: (e) => { toggleIn(cfg.lessons, l, e.target.checked); persist(); },
      });
      const t = lessonTitle(l);
      return h('label', { class: 'chip-check' }, cb,
        h('span', null, h('strong', null, 'Bài ' + l), t ? ' · ' + t : '', h('small', null, ' (' + n + ' câu)')));
    });

    const typeBoxes = TYPES.map((t) => {
      const n = QUESTIONS.filter((q) => q.type === t.id).length;
      const cb = h('input', {
        type: 'checkbox', checked: cfg.types.includes(t.id), 'data-type': t.id,
        onchange: (e) => { toggleIn(cfg.types, t.id, e.target.checked); persist(); },
      });
      return h('label', { class: 'chip-check' }, cb,
        h('span', null, h('strong', null, t.name), h('small', null, ' (' + n + ')'), h('em', null, t.desc)));
    });

    function setAll(boxes, arr, vals, on) {
      arr.length = 0;
      if (on) arr.push(...vals);
      boxes.forEach((lb) => { lb.querySelector('input').checked = on; });
      persist();
    }

    const modeBox = h('div', { class: 'mode-box' },
      ['practice', 'test'].map((m) =>
        h('label', { class: 'mode' },
          h('input', {
            type: 'radio', name: 'mode', value: m, checked: cfg.mode === m,
            onchange: () => { cfg.mode = m; persist(); },
          }),
          h('span', null,
            h('strong', null, m === 'practice' ? 'Luyện tập' : 'Kiểm tra'),
            h('em', null, m === 'practice'
              ? 'Biết đúng/sai và giải thích ngay sau mỗi câu'
              : 'Chỉ xem kết quả ở cuối bài')))));

    const t = Store.totals();
    const nbCount = Store.notebookIds().filter((id) => BY_ID.has(id)).length;

    const fileInput = h('input', {
      type: 'file', accept: '.json,application/json', class: 'hidden', id: 'file-import',
      onchange: (e) => {
        const f = e.target.files && e.target.files[0];
        if (!f) return;
        const r = new FileReader();
        r.onload = () => {
          try {
            if (!global.confirm('Nhập tiến độ sẽ GHI ĐÈ tiến độ hiện tại trên trình duyệt này. Tiếp tục?')) return;
            Store.importJSON(String(r.result));
            cfg = loadConfig();
            global.alert('Đã nhập tiến độ thành công.');
            renderHome();
          } catch (err) {
            global.alert('Không nhập được: ' + err.message);
          }
        };
        r.readAsText(f, 'utf-8');
        e.target.value = '';
      },
    });

    const node = h('div', { class: 'screen home' },
      h('section', { class: 'panel intro' },
        h('h1', null, 'Luyện tập tiếng Trung — Hán ngữ Boya'),
        h('p', null, 'Chọn bài, dạng bài, số câu và chế độ rồi bấm "Bắt đầu". Mọi dữ liệu chạy trên máy của bạn, không cần mạng.'),
        h('p', { class: 'muted' }, QUESTIONS.length + ' câu hỏi · ' + lessons.length + ' bài · đã làm ' + (t.right + t.wrong) + ' lượt (' + U.pct(t.right, t.right + t.wrong) + '% đúng)')),
      h('section', { class: 'panel' },
        h('div', { class: 'panel-head' }, h('h2', null, '1. Chọn bài'),
          h('div', { class: 'mini-actions' },
            h('button', { class: 'link', onclick: () => setAll(lessonBoxes, cfg.lessons, lessons, true) }, 'Chọn tất cả'),
            h('button', { class: 'link', onclick: () => setAll(lessonBoxes, cfg.lessons, lessons, false) }, 'Bỏ chọn'))),
        h('div', { class: 'chips' }, lessonBoxes)),
      h('section', { class: 'panel' },
        h('div', { class: 'panel-head' }, h('h2', null, '2. Chọn dạng bài'),
          h('div', { class: 'mini-actions' },
            h('button', { class: 'link', onclick: () => setAll(typeBoxes, cfg.types, TYPES.map((x) => x.id), true) }, 'Chọn tất cả'),
            h('button', { class: 'link', onclick: () => setAll(typeBoxes, cfg.types, TYPES.map((x) => x.id), false) }, 'Bỏ chọn'))),
        h('div', { class: 'chips' }, typeBoxes)),
      h('section', { class: 'panel' },
        h('h2', null, '3. Số câu & chế độ'),
        h('div', { class: 'row' },
          h('label', { class: 'field' }, 'Số câu: ', countInput),
          h('div', { class: 'presets' },
            [10, 20, 30, 50].map((n) => h('button', { class: 'btn small ghost', onclick: () => { cfg.count = n; countInput.value = n; persist(); } }, String(n))),
            h('button', { class: 'btn small ghost', onclick: () => { cfg.count = 999; countInput.value = 999; persist(); } }, 'Tất cả'))),
        modeBox,
        h('label', { class: 'check' },
          h('input', { type: 'checkbox', checked: cfg.onlyNotebook, onchange: (e) => { cfg.onlyNotebook = e.target.checked; persist(); } }),
          ' Chỉ lấy các câu trong sổ tay "câu hay sai"'),
        h('label', { class: 'check' },
          h('input', { type: 'checkbox', checked: cfg.skipReview, onchange: (e) => { cfg.skipReview = e.target.checked; persist(); } }),
          ' Bỏ qua câu đang đánh dấu "cần kiểm tra"'),
        countLabel,
        h('div', { class: 'row' },
          h('button', { class: 'btn primary big', id: 'btn-start', onclick: startFromConfig }, '▶ Bắt đầu'),
          h('button', { class: 'btn', onclick: renderNotebook }, '📒 Sổ tay câu hay sai (' + nbCount + ')'))),
      h('section', { class: 'panel' },
        h('h2', null, 'Tiến độ'),
        h('p', { class: 'muted' }, 'Tiến độ được lưu trong trình duyệt (localStorage). Hãy xuất ra file JSON để sao lưu hoặc chuyển sang máy khác.'),
        h('div', { class: 'row' },
          h('button', { class: 'btn', onclick: exportProgress }, '⬇ Xuất tiến độ (JSON)'),
          h('button', { class: 'btn', onclick: () => fileInput.click() }, '⬆ Nhập tiến độ (JSON)'),
          h('button', { class: 'btn danger', onclick: () => {
            if (global.confirm('Xoá toàn bộ tiến độ và sổ tay câu hay sai?')) { Store.reset(); renderHome(); }
          } }, '🗑 Xoá tiến độ'),
          fileInput)));
    setScreen(node);
    refreshAvail();
  }

  function exportProgress() {
    const blob = new Blob([Store.exportJSON()], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = h('a', { href: url, download: 'boya-cc1-tien-do-' + new Date().toISOString().slice(0, 10) + '.json' });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }

  function startFromConfig() {
    const list = pool(cfg);
    if (!list.length) return;
    startSession(pickQuestions(list, cfg.count), cfg.mode);
  }

  /* ------------------------------------------------------------------ */
  /* Sổ tay câu hay sai                                                  */
  /* ------------------------------------------------------------------ */
  function renderNotebook() {
    session = null;
    const items = Store.notebookIds().map((id) => BY_ID.get(id)).filter(Boolean);
    const node = h('div', { class: 'screen' },
      h('section', { class: 'panel' },
        h('h1', null, '📒 Sổ tay câu hay sai'),
        h('p', { class: 'muted' }, 'Gồm các câu bạn từng làm sai. Làm đúng liên tiếp 2 lần, câu đó sẽ tự rời khỏi sổ tay.'),
        h('div', { class: 'row' },
          h('button', { class: 'btn primary', disabled: !items.length, onclick: () => startSession(U.shuffle(items), 'practice') }, '▶ Ôn tất cả (' + items.length + ' câu)'),
          h('button', { class: 'btn', onclick: renderHome }, '← Về trang chủ'))),
      items.length
        ? h('div', { class: 'nb-list' },
            items.map((q) => {
              const s = Store.stat(q.id);
              return h('div', { class: 'nb-item' },
                h('div', { class: 'nb-main' },
                  h('div', { class: 'nb-meta' }, h('span', { class: 'badge' }, TYPE_BY_ID[q.type].short), h('span', { class: 'badge soft' }, 'Bài ' + q.lesson),
                    h('span', { class: 'good' }, '✔ ' + s.right), h('span', { class: 'bad-t' }, '✘ ' + s.wrong)),
                  h('div', { class: 'nb-text zh-text' }, qSummary(q))),
                h('div', { class: 'nb-actions' },
                  h('button', { class: 'btn small', onclick: () => startSession([q], 'practice') }, 'Ôn'),
                  h('button', { class: 'btn small ghost', onclick: () => { Store.dismiss(q.id); renderNotebook(); } }, 'Bỏ khỏi sổ')));
            }))
        : h('div', { class: 'panel empty' }, 'Sổ tay đang trống. Hãy làm vài bài luyện tập — các câu sai sẽ xuất hiện ở đây.'));
    setScreen(node);
  }

  /* ------------------------------------------------------------------ */
  /* Phiên làm bài                                                       */
  /* ------------------------------------------------------------------ */
  function startSession(list, mode) {
    if (!list.length) return;
    session = {
      mode,
      list: list.map(prepare),
      idx: 0,
      recs: {},
      score: 0,
      startedAt: Date.now(),
      screen: 'quiz',
      open: new Set(),
    };
    renderQuiz();
  }

  const cur = () => session.list[session.idx];
  function recFor(q) {
    if (!session.recs[q.id]) {
      session.recs[q.id] = { sel: null, text: '', final: false, correct: null, detail: null, override: null };
    }
    return session.recs[q.id];
  }

  function finalize(q, rec) {
    if (rec.final) return;
    const g = G.grade(q, rec);
    rec.detail = g;
    rec.correct = g.correct;
    rec.final = true;
    if (g.correct) session.score++;
    Store.record(q.id, g.correct);
  }

  function setOverride(q, rec, val) {
    if (!rec.final) return;
    const old = rec.correct;
    rec.override = val;
    rec.correct = val;
    if (old !== val) {
      session.score += val ? 1 : -1;
      Store.revise(q.id, old, val);
    }
  }

  function isInteractive(q, rec) {
    return session.mode === 'test' ? true : !rec.final;
  }

  function renderQuiz() {
    session.screen = 'quiz';
    const q = cur();
    const rec = recFor(q);
    const n = session.list.length;
    const answered = Object.values(session.recs).filter((r) => r.final).length;
    const reveal = session.mode === 'practice' && rec.final;

    const progress = h('div', { class: 'progress', role: 'progressbar', 'aria-valuemin': 0, 'aria-valuemax': n, 'aria-valuenow': answered },
      h('div', { class: 'bar', style: 'width:' + Math.round(((session.idx + (rec.final ? 1 : 0)) / n) * 100) + '%' }));

    const isLast = session.idx === n - 1;
    const needsCheck = q.type === 'error_find' && session.mode === 'practice' && !rec.final;

    const actions = h('div', { class: 'actions' });
    if (needsCheck) {
      actions.append(h('button', { class: 'btn primary big', id: 'btn-check', onclick: doCheck }, 'Kiểm tra'));
    }
    if (session.mode === 'test') {
      actions.append(h('button', { class: 'btn primary big', id: 'btn-next', onclick: next }, isLast ? 'Nộp bài' : 'Câu tiếp theo →'));
    } else if (rec.final) {
      actions.append(h('button', { class: 'btn primary big', id: 'btn-next', onclick: next }, isLast ? 'Xem kết quả' : 'Câu tiếp theo →'));
    }

    const node = h('div', { class: 'screen quiz' },
      h('div', { class: 'quiz-top' },
        h('div', { class: 'quiz-info' },
          h('strong', null, 'Câu ' + (session.idx + 1) + '/' + n),
          h('span', { class: 'badge ' + (session.mode === 'test' ? 'warn' : 'ok') }, session.mode === 'test' ? 'Kiểm tra' : 'Luyện tập'),
          session.mode === 'practice'
            ? h('span', { class: 'score', id: 'score' }, 'Điểm: ' + session.score + '/' + answered)
            : h('span', { class: 'score', id: 'score' }, 'Đã trả lời: ' + answered + '/' + n)),
        h('button', { class: 'btn small ghost', onclick: quit }, '✕ Thoát')),
      progress,
      renderQuestion(q, rec, {
        interactive: isInteractive(q, rec),
        reveal,
        onSelect: (i) => select(i),
        onChange: () => renderQuiz(),
      }),
      actions,
      h('p', { class: 'hint' }, shortcutHint(q)));
    setScreen(node);
  }

  function shortcutHint(q) {
    if (q.type === 'error_find') return 'Phím tắt: 1–4 hoặc A–D để chọn phần sai · Enter để kiểm tra / sang câu kế tiếp.';
    return 'Phím tắt: 1–4 hoặc A–D để chọn đáp án · Enter để sang câu kế tiếp.';
  }

  function select(i) {
    if (!session || session.screen !== 'quiz') return;
    const q = cur();
    const rec = recFor(q);
    if (session.mode === 'practice' && rec.final) return;
    const max = q.type === 'error_find' ? 4 : (q.options || []).length;
    if (i < 0 || i >= max) return;
    rec.sel = i;
    if (CHOICE_TYPES.has(q.type) && session.mode === 'practice') finalize(q, rec);
    renderQuiz();
  }

  function doCheck() {
    const q = cur();
    const rec = recFor(q);
    if (rec.final) return;
    finalize(q, rec);
    renderQuiz();
  }

  function next() {
    const q = cur();
    const rec = recFor(q);
    if (!rec.final) finalize(q, rec);
    if (session.idx < session.list.length - 1) {
      session.idx++;
      renderQuiz();
    } else {
      renderResults();
    }
  }

  function quit() {
    if (global.confirm('Thoát khỏi bài làm? Kết quả các câu đã hoàn thành vẫn được lưu vào tiến độ.')) renderHome();
  }

  document.addEventListener('keydown', (e) => {
    if (!session || session.screen !== 'quiz') return;
    if (e.ctrlKey && e.key !== 'Enter') return;
    if (e.altKey || e.metaKey) return;
    const q = cur();
    const rec = recFor(q);
    const tag = e.target && e.target.tagName;
    const inField = tag === 'INPUT' && e.target.type !== 'radio' && e.target.type !== 'checkbox' ? true : tag === 'TEXTAREA';

    if (e.key === 'Enter') {
      if (tag === 'TEXTAREA' && !(e.ctrlKey || e.metaKey)) return; // xuống dòng
      e.preventDefault();
      if (session.mode === 'test') {
        if (!inField) next();
        return;
      }
      if (rec.final) next();
      else if (q.type === 'error_find') doCheck();
      return;
    }
    if (inField) return;
    const k = e.key.toLowerCase();
    let idx = -1;
    if (/^[1-4]$/.test(k)) idx = parseInt(k, 10) - 1;
    else if (/^[a-d]$/.test(k)) idx = k.charCodeAt(0) - 97;
    if (idx >= 0) {
      e.preventDefault();
      select(idx);
    }
  });

  /* ------------------------------------------------------------------ */
  /* Hiển thị câu hỏi                                                    */
  /* ------------------------------------------------------------------ */
  function speakBtn(text) {
    if (!U.speechSupported) return null;
    return h('button', { class: 'btn icon', type: 'button', title: 'Phát âm', 'aria-label': 'Phát âm', onclick: () => U.speak(text) }, '🔊');
  }

  function pinyinToggle() {
    return h('button', {
      class: 'btn small ghost', type: 'button', id: 'btn-pinyin',
      onclick: () => {
        const on = !document.body.classList.contains('show-pinyin');
        document.body.classList.toggle('show-pinyin', on);
        Store.setSetting('pinyin', on);
      },
    }, 'Bật/tắt pinyin');
  }

  function highlight(sentence, phrase) {
    const i = sentence.indexOf(phrase);
    if (i < 0 || !phrase) return [sentence];
    return [sentence.slice(0, i), h('mark', { class: 'target' }, phrase), sentence.slice(i + phrase.length)];
  }

  function optionList(q, rec, o, opts = {}) {
    const lock = !o.interactive;
    const labelOf = (i) => (opts.numeric ? String(i + 1) : LETTERS[i]);
    const listCls = 'options' + (opts.zh ? ' zh' : '') + (opts.singleCol ? ' single-col' : '');
    return h('div', { class: listCls, role: 'radiogroup' },
      q.options.map((text, i) => {
        let cls = 'opt';
        if (rec.sel === i) cls += ' selected';
        if (o.reveal) {
          if (i === q.answerIndex) cls += ' correct';
          else if (rec.sel === i) cls += ' wrong';
        }
        return h('button', {
          class: cls, type: 'button', disabled: lock && !o.reveal ? true : lock, role: 'radio',
          'aria-checked': rec.sel === i ? 'true' : 'false', 'data-index': i,
          onclick: () => o.onSelect(i),
        },
          h('span', { class: 'key' }, labelOf(i)),
          h('span', { class: 'txt' + (opts.zh ? ' zh-text' : '') }, text));
      }));
  }

  function renderQuestion(q, rec, o) {
    const T = TYPE_BY_ID[q.type];
    const card = h('article', { class: 'qcard ' + q.type + (o.reveal ? ' revealed' : ''), 'data-qid': q.id },
      h('div', { class: 'qhead' },
        h('span', { class: 'badge' }, T ? T.name : q.type),
        h('span', { class: 'badge soft' }, 'Bài ' + q.lesson + (q.page ? ' · tr.' + q.page : '')),
        q.source === 'pdf' ? h('span', { class: 'badge soft', title: 'Lấy từ nội dung có sẵn trong PDF' }, 'PDF') : h('span', { class: 'badge soft', title: 'Tự sinh từ nội dung PDF' }, 'Tự sinh'),
        q.needs_review ? h('span', { class: 'badge warn', title: 'Câu này chưa chắc chắn, cần kiểm tra thủ công' }, '⚠ Cần kiểm tra') : null));

    switch (q.type) {
      case 'vocab':
        card.append(
          h('p', { class: 'prompt' }, 'Chọn nghĩa tiếng Việt đúng của từ sau:'),
          h('div', { class: 'vocab-head' },
            h('div', { class: 'hanzi zh-text' }, q.hanzi),
            h('div', { class: 'pinyin' }, q.pinyin),
            h('div', { class: 'vocab-tools' }, speakBtn(q.hanzi), pinyinToggle())),
          optionList(q, rec, o));
        break;
      case 'synonym_antonym': {
        const syn = q.relation !== 'antonym';
        card.append(
          h('p', { class: 'prompt' }, 'Chọn từ ', h('strong', { class: syn ? 'rel-syn' : 'rel-ant' }, syn ? 'ĐỒNG NGHĨA' : 'TRÁI NGHĨA'), ' với:'),
          h('div', { class: 'vocab-head' },
            h('div', { class: 'hanzi zh-text' }, q.target),
            h('div', { class: 'vocab-tools' }, speakBtn(q.target))),
          optionList(q, rec, o, { zh: true }));
        break;
      }
      case 'explain':
        if (q.isFourChar) {
          card.append(
            h('p', { class: 'prompt' }, 'Chọn cách diễn đạt tương đương của cụm từ 4 chữ sau:'),
            h('div', { class: 'vocab-head' },
              h('div', { class: 'hanzi zh-text' }, q.phrase),
              h('div', { class: 'pinyin' }, q.pinyin || ''),
              h('div', { class: 'vocab-tools' }, speakBtn(q.phrase), pinyinToggle())),
            optionList(q, rec, o, { zh: true, singleCol: true }));
        } else {
          card.append(
            h('p', { class: 'prompt' }, 'Chọn cách giải thích đúng nhất:'),
            h('div', { class: 'explain-prompt zh-text' }, q.prompt),
            optionList(q, rec, o, { singleCol: true }));
        }
        break;
      case 'fill_blank': {
        const parts = q.sentence.split('（ ）');
        let slotText = '______';
        let slotCls = 'blank-slot';
        if (o.reveal) {
          slotText = q.options[q.answerIndex];
          slotCls += rec.correct ? ' ok' : ' bad';
        } else if (rec.sel != null && q.options[rec.sel]) {
          slotText = q.options[rec.sel];
          slotCls += ' filled';
        }
        const sentNodes = [parts[0], h('span', { class: slotCls }, slotText), parts.slice(1).join('（ ）')];
        card.append(
          h('p', { class: 'prompt' }, 'Chọn từ/cụm từ thích hợp điền vào chỗ trống:'),
          h('div', { class: 'sentence zh-text' }, sentNodes),
          optionList(q, rec, o, { zh: true }));
        break;
      }
      case 'error_find':
        card.append(errorFindBody(q, rec, o));
        break;
      case 'sentence_order': {
        const slashParts = [];
        q.fragments.forEach((f, i) => {
          if (i > 0) slashParts.push(h('span', { class: 'slash' }, ' / '));
          slashParts.push(h('span', { class: 'frag-word' }, f));
        });
        card.append(
          h('p', { class: 'prompt' }, 'Sắp xếp các từ/cụm sau thành câu hoàn chỉnh đúng:'),
          h('div', { class: 'fragments-slash zh-text' }, slashParts),
          optionList(q, rec, o, { zh: true, singleCol: true }));
        break;
      }
      case 'phrase_function':
        card.append(
          h('p', { class: 'prompt' }, 'Cụm từ được tô sáng giữ chức năng ngữ pháp gì trong câu?'),
          h('div', { class: 'sentence zh-text' }, highlight(q.sentence, q.targetPhrase), ' ', speakBtn(q.sentence)),
          optionList(q, rec, o, { zh: true }));
        break;
      default:
        card.append(h('p', null, 'Dạng câu hỏi không được hỗ trợ: ' + q.type));
    }

    if (o.reveal || (rec.final && session && session.screen === 'result')) card.append(feedbackNode(q, rec, o));
    return card;
  }

  function errorFindBody(q, rec, o) {
    const parts = q.template.split(/\{([A-D])\}/);
    const sentence = h('div', { class: 'ef-sentence zh-text' });
    // parts: [pre, 'A', mid1, 'B', mid2, 'C', mid3, 'D', post]
    sentence.append(parts[0]);
    for (let i = 0; i < 4; i++) {
      const cls = 'seg' + (rec.sel === i ? ' picked' : '') + (o.reveal && i === q.wrongIndex ? ' is-wrong' : '');
      sentence.append(h('span', { class: cls }, h('sup', null, '(' + LETTERS[i] + ')'), q.segments[i]));
      sentence.append(parts[2 + i * 2] || '');
    }
    const selOk = o.reveal && rec.detail ? rec.detail.selCorrect : null;
    const fillOk = o.reveal && rec.detail ? rec.detail.fillCorrect : null;
    const radios = h('fieldset', { class: 'ef-radios', disabled: !o.interactive },
      h('legend', null, 'Bước 1 — Chọn phần bị sai:'),
      q.segments.map((s, i) => {
        let cls = 'opt radio';
        if (rec.sel === i) cls += ' selected';
        if (o.reveal) {
          if (i === q.wrongIndex) cls += ' correct';
          else if (rec.sel === i) cls += ' wrong';
        }
        return h('label', { class: cls },
          h('input', { type: 'radio', name: 'ef-sel', value: i, checked: rec.sel === i, 'data-index': i, onchange: () => o.onSelect(i) }),
          h('span', { class: 'key' }, LETTERS[i]),
          h('span', { class: 'txt zh-text' }, s));
      }));
    const inputCls = 'answer' + (fillOk === true ? ' ok' : fillOk === false ? ' bad' : '');
    const fill = h('div', { class: 'ef-fill' },
      h('label', { for: 'ef-text' }, 'Bước 2 — Gõ từ/cụm từ đúng để thay thế:'),
      h('input', {
        type: 'text', id: 'ef-text', class: inputCls + ' zh-text', lang: 'zh-CN', autocomplete: 'off', value: rec.text || '',
        placeholder: 'Nhập chữ Hán…', disabled: !o.interactive,
        oninput: (e) => { rec.text = e.target.value; },
      }));
    const out = h('div', null,
      h('p', { class: 'prompt' }, 'Câu sau có ', h('strong', null, '1 phần sai'), '. Hãy tìm phần sai và sửa lại:'),
      sentence, radios, fill);
    if (o.reveal) {
      out.append(h('div', { class: 'ef-results' },
        h('div', { class: 'ef-res ' + (selOk ? 'ok' : 'bad') }, (selOk ? '✔ ' : '✘ ') + 'Phần chọn: ' + (selOk ? 'đúng' : 'sai')),
        h('div', { class: 'ef-res ' + (fillOk ? 'ok' : 'bad') }, (fillOk ? '✔ ' : '✘ ') + 'Phần điền: ' + (fillOk ? 'đúng' : 'sai'))));
    }
    return out;
  }

  /* ------------------------------------------------------------------ */
  /* Phản hồi sau khi trả lời                                            */
  /* ------------------------------------------------------------------ */
  function correctedSentence(q) {
    if (q.correctedSentence) return q.correctedSentence;
    const parts = q.template.split(/\{([A-D])\}/);
    let s = parts[0];
    for (let i = 0; i < 4; i++) s += (i === q.wrongIndex ? q.correction : q.segments[i]) + (parts[2 + i * 2] || '');
    return s;
  }

  function renderOptionGlossary(q) {
    if (!q.optionMeta) return null;
    return h('div', { class: 'fib-opts-explain' },
      h('div', { class: 'fib-opts-title' }, 'Giải nghĩa 4 đáp án:'),
      h('ul', { class: 'fib-opt-list' },
        q.options.map((opt, i) => {
          const m = q.optionMeta[opt] || {};
          const isAns = i === q.answerIndex;
          return h('li', { class: isAns ? 'is-correct' : null },
            h('span', { class: 'fib-opt-key' }, LETTERS[i] + '.'),
            ' ',
            h('strong', { class: 'zh-text' }, opt),
            m.pinyin ? h('span', { class: 'py' }, ' (' + m.pinyin + ')') : null,
            m.meaningVi ? ' — ' + m.meaningVi : '',
            isAns ? h('span', { class: 'fib-opt-ok' }, ' ✔') : null);
        })));
  }

  function feedbackNode(q, rec, o) {
    const g = rec.detail || G.grade(q, rec);
    let status = rec.correct ? 'ok' : 'bad';
    let title = rec.correct ? '✔ Chính xác!' : '✘ Chưa đúng';
    if (q.type === 'error_find' && !rec.correct && (g.selCorrect || g.fillCorrect)) {
      status = 'part';
      title = '◐ Đúng một phần';
    }
    if (q.type === 'explain' && rec.override != null) title += ' (bạn tự chấm)';
    const box = h('div', { class: 'feedback ' + status, role: 'status' }, h('div', { class: 'fb-title' }, title));

    switch (q.type) {
      case 'vocab':
        box.append(
          h('p', null, h('strong', { class: 'zh-text' }, q.hanzi), ' ', h('span', { class: 'py' }, q.pinyin), q.pos ? ' (' + q.pos + ')' : '', ' = ',
            h('strong', null, q.options[q.answerIndex])),
          q.definition_zh ? h('p', { class: 'muted zh-text' }, 'Giải thích trong sách: ' + q.definition_zh) : null,
          q.explanation && q.explanation !== q.definition_zh ? h('p', { class: 'muted' }, q.explanation) : null);
        break;
      case 'synonym_antonym': {
        const ansWord = q.options[q.answerIndex];
        const relSym = q.relation === 'antonym' ? ' ≠ ' : ' ≈ ';
        box.append(
          h('p', null, 'Đáp án đúng: ', h('strong', { class: 'zh-text' }, ansWord)),
          h('p', null, q.explanation),
          (q.targetPinyin || q.answerPinyin)
            ? h('p', { class: 'syn-pinyin' },
                h('strong', { class: 'zh-text' }, q.target), ' ',
                h('span', { class: 'py' }, '(' + (q.targetPinyin || '') + ')'),
                h('span', { class: 'rel-sym' }, relSym),
                h('strong', { class: 'zh-text' }, ansWord), ' ',
                h('span', { class: 'py' }, '(' + (q.answerPinyin || '') + ')'))
            : null);
        break;
      }
      case 'explain': {
        if (q.isFourChar) {
          const ansOpt = q.options[q.answerIndex];
          const ansMeta = q.optionMeta && q.optionMeta[ansOpt];
          box.append(
            h('p', null, h('strong', { class: 'zh-text' }, q.phrase), ' ', h('span', { class: 'py' }, '(' + (q.pinyin || '') + ')'), ' ', speakBtn(q.phrase)),
            h('p', null, 'Đáp án đúng: ',
              h('strong', { class: 'zh-text' }, ansOpt),
              ansMeta && ansMeta.pinyin ? h('span', { class: 'py' }, ' (' + ansMeta.pinyin + ')') : null),
            q.meaningVi ? h('p', null, 'Nghĩa tiếng Việt: ', h('strong', null, q.meaningVi)) : null,
            renderOptionGlossary(q));
        } else {
          box.append(
            h('p', { class: 'ref' }, h('strong', null, 'Đáp án đúng: '), q.options[q.answerIndex]));
          if (q.explanation && q.explanation !== q.options[q.answerIndex]) {
            box.append(h('p', { class: 'muted' }, q.explanation));
          }
        }
        break;
      }
      case 'fill_blank': {
        const ansOpt = q.options[q.answerIndex];
        const ansMeta = q.optionMeta && q.optionMeta[ansOpt];
        box.append(
          h('p', null, 'Đáp án đúng: ',
            h('strong', { class: 'zh-text' }, ansOpt),
            ansMeta && ansMeta.pinyin ? h('span', { class: 'py' }, ' (' + ansMeta.pinyin + ')') : null),
          h('p', null, 'Câu hoàn chỉnh: ', h('strong', { class: 'zh-text' }, q.fullSentence), ' ', speakBtn(q.fullSentence)),
          q.pinyin ? h('p', { class: 'py' }, q.pinyin) : null,
          q.translationVi ? h('p', null, h('strong', null, 'Nghĩa cả câu: '), q.translationVi) : null,
          h('p', null, q.explanation),
          renderOptionGlossary(q));
        break;
      }
      case 'error_find':
        box.append(
          h('p', null, 'Phần sai: ',
            h('strong', { class: 'zh-text' }, '(' + LETTERS[q.wrongIndex] + ') ' + q.segments[q.wrongIndex]),
            q.wrongPinyin ? h('span', { class: 'py' }, ' (' + q.wrongPinyin + ')') : null),
          h('p', null, 'Sửa thành: ',
            h('strong', { class: 'zh-text' }, q.correction),
            q.correctionPinyin ? h('span', { class: 'py' }, ' (' + q.correctionPinyin + ')') : null,
            q.acceptedCorrections && q.acceptedCorrections.length > 1 ? h('span', { class: 'muted zh-text' }, '  (chấp nhận: ' + q.acceptedCorrections.join(' / ') + ')') : null),
          h('p', null, 'Câu đã sửa: ', h('strong', { class: 'zh-text' }, correctedSentence(q)), ' ', speakBtn(correctedSentence(q))),
          q.correctedPinyin ? h('p', { class: 'py' }, q.correctedPinyin) : null,
          q.translationVi ? h('p', null, h('strong', null, 'Nghĩa cả câu: '), q.translationVi) : null,
          h('div', { class: 'ef-grammar' },
            h('div', { class: 'ef-grammar-title' }, 'Giải thích ngữ pháp & phân biệt:'),
            h('p', null, q.explanation)));
        break;
      case 'sentence_order':
        box.append(
          h('p', null, 'Câu hoàn chỉnh: ', h('strong', { class: 'zh-text' }, q.fullSentence), ' ', speakBtn(q.fullSentence)),
          h('p', { class: 'py' }, q.pinyin),
          h('p', null, 'Nghĩa: ' + q.translationVi),
          q.explanation ? h('p', { class: 'muted' }, q.explanation) : null);
        break;
      case 'phrase_function':
        box.append(
          h('p', null, 'Đáp án đúng: ', h('strong', null, q.answerVi || q.options[q.answerIndex])),
          h('p', null, q.explanation));
        break;
      default:
        break;
    }
    return box;
  }

  function refreshAfterOverride() {
    if (session.screen === 'result') renderResults();
    else renderQuiz();
  }

  /* ------------------------------------------------------------------ */
  /* Kết quả                                                             */
  /* ------------------------------------------------------------------ */
  function renderResults() {
    session.screen = 'result';
    const list = session.list;
    const total = list.length;
    const correctN = list.filter((q) => recFor(q).correct).length;
    session.score = correctN;
    const wrong = list.filter((q) => !recFor(q).correct);
    const pctN = U.pct(correctN, total);
    const elapsed = Date.now() - session.startedAt;

    const byType = {};
    for (const q of list) {
      const b = (byType[q.type] = byType[q.type] || { n: 0, ok: 0 });
      b.n++;
      if (recFor(q).correct) b.ok++;
    }

    const grade = pctN >= 90 ? 'Xuất sắc!' : pctN >= 70 ? 'Khá tốt!' : pctN >= 50 ? 'Cố gắng thêm nhé!' : 'Cần ôn lại nhiều hơn.';

    const table = h('table', { class: 'stats' },
      h('thead', null, h('tr', null, h('th', null, 'Dạng bài'), h('th', null, 'Đúng'), h('th', null, 'Tổng'), h('th', null, 'Tỉ lệ'))),
      h('tbody', null,
        Object.keys(byType).map((t) => h('tr', null,
          h('td', null, TYPE_BY_ID[t] ? TYPE_BY_ID[t].name : t),
          h('td', null, String(byType[t].ok)),
          h('td', null, String(byType[t].n)),
          h('td', null, h('div', { class: 'mini-bar' }, h('div', { style: 'width:' + U.pct(byType[t].ok, byType[t].n) + '%' })), ' ' + U.pct(byType[t].ok, byType[t].n) + '%')))));

    const wrongBlock = wrong.length
      ? h('div', { class: 'wrong-list' },
          h('h2', null, 'Các câu sai (' + wrong.length + ')'),
          wrong.map((q) => {
            const d = h('details', { class: 'wrong-item', open: session.open.has(q.id) || undefined, ontoggle: (e) => {
              if (e.target.open) session.open.add(q.id); else session.open.delete(q.id);
            } },
              h('summary', null, h('span', { class: 'badge' }, TYPE_BY_ID[q.type].short), ' ', h('span', { class: 'zh-text' }, qSummary(q))),
              renderQuestion(q, recFor(q), { interactive: false, reveal: true, onSelect: () => {} }));
            return d;
          }))
      : h('div', { class: 'panel perfect' }, '🎉 Bạn đã trả lời đúng tất cả các câu!');

    const node = h('div', { class: 'screen result' },
      h('section', { class: 'panel score-panel' },
        h('h1', null, 'Kết quả ' + (session.mode === 'test' ? 'bài kiểm tra' : 'luyện tập')),
        h('div', { class: 'big-score', id: 'final-score' }, correctN + '/' + total),
        h('div', { class: 'big-pct' }, pctN + '% — ' + grade),
        h('p', { class: 'muted' }, 'Thời gian: ' + U.fmtTime(elapsed)),
        h('div', { class: 'row' },
          h('button', { class: 'btn primary', id: 'btn-retry', disabled: !wrong.length, onclick: () => startSession(U.shuffle(wrong.map((q) => BY_ID.get(q.id))), 'practice') }, '↻ Làm lại các câu sai (' + wrong.length + ')'),
          h('button', { class: 'btn', onclick: () => startSession(U.shuffle(list.map((q) => BY_ID.get(q.id))), session.mode) }, 'Làm lại bài này'),
          h('button', { class: 'btn', id: 'btn-home', onclick: renderHome }, '← Trang chủ'))),
      h('section', { class: 'panel' }, h('h2', null, 'Thống kê theo dạng bài'), table),
      wrongBlock);
    setScreen(node);
  }

  /* ------------------------------------------------------------------ */
  /* Khởi động                                                           */
  /* ------------------------------------------------------------------ */
  function init() {
    initTheme();
    document.getElementById('btn-theme').addEventListener('click', () => {
      const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      applyTheme(t);
      Store.setSetting('theme', t);
    });
    document.getElementById('btn-home').addEventListener('click', () => {
      if (session && session.screen === 'quiz' && !global.confirm('Thoát khỏi bài làm và về trang chủ?')) return;
      renderHome();
    });
    document.getElementById('btn-notebook').addEventListener('click', () => {
      if (session && session.screen === 'quiz' && !global.confirm('Thoát khỏi bài làm và mở sổ tay?')) return;
      renderNotebook();
    });
    if (!QUESTIONS.length) {
      setScreen(h('div', { class: 'panel empty' }, 'Không tìm thấy dữ liệu câu hỏi (data/questions.js). Hãy chạy extract/build_questions.py trước.'));
      return;
    }
    renderHome();
  }

  global.addEventListener('DOMContentLoaded', init);
  global.__BoyaApp = { TYPES };
})(window);
