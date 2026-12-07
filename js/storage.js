/* Lưu tiến độ vào localStorage + xuất/nhập JSON. */
(function (global) {
  'use strict';
  const KEY = 'boya-cc1-progress-v1';
  const MASTER_STREAK = 2; // đúng liên tiếp bấy nhiêu lần thì ra khỏi sổ tay

  let memory = null; // dự phòng nếu localStorage bị chặn (file:// ở một số trình duyệt)

  function blank() {
    return { version: 1, stats: {}, settings: { theme: null, pinyin: false, config: null }, updatedAt: null };
  }

  function load() {
    if (memory) return memory;
    let data = null;
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) data = JSON.parse(raw);
    } catch (e) {
      data = null;
    }
    if (!data || typeof data !== 'object' || typeof data.stats !== 'object') data = blank();
    data.settings = Object.assign({ theme: null, pinyin: false, config: null }, data.settings || {});
    memory = data;
    return data;
  }

  function save() {
    const d = load();
    d.updatedAt = new Date().toISOString();
    try {
      localStorage.setItem(KEY, JSON.stringify(d));
    } catch (e) {
      /* giữ trong bộ nhớ */
    }
  }

  const Store = {
    load,
    save,
    settings() {
      return load().settings;
    },
    setSetting(k, v) {
      load().settings[k] = v;
      save();
    },
    stat(qid) {
      return load().stats[qid] || { right: 0, wrong: 0, streak: 0, last: null };
    },
    /** Ghi kết quả 1 lần làm. */
    record(qid, correct) {
      const d = load();
      const s = d.stats[qid] || { right: 0, wrong: 0, streak: 0, last: null };
      if (correct) {
        s.right++;
        s.streak = (s.streak || 0) + 1;
      } else {
        s.wrong++;
        s.streak = 0;
      }
      s.last = Date.now();
      d.stats[qid] = s;
      save();
    },
    /** Đổi kết quả (khi tự chấm ghi đè): huỷ kết quả cũ, ghi kết quả mới. */
    revise(qid, oldCorrect, newCorrect) {
      if (oldCorrect === newCorrect) return;
      const d = load();
      const s = d.stats[qid] || { right: 0, wrong: 0, streak: 0, last: null };
      if (oldCorrect) s.right = Math.max(0, s.right - 1);
      else s.wrong = Math.max(0, s.wrong - 1);
      if (newCorrect) {
        s.right++;
        s.streak = (s.streak || 0) + 1;
      } else {
        s.wrong++;
        s.streak = 0;
      }
      s.last = Date.now();
      d.stats[qid] = s;
      save();
    },
    inNotebook(qid) {
      const s = load().stats[qid];
      return !!s && s.wrong > 0 && (s.streak || 0) < MASTER_STREAK;
    },
    dismiss(qid) {
      const d = load();
      const s = d.stats[qid];
      if (s) {
        s.streak = MASTER_STREAK;
        save();
      }
    },
    notebookIds() {
      const st = load().stats;
      return Object.keys(st).filter((id) => st[id].wrong > 0 && (st[id].streak || 0) < MASTER_STREAK);
    },
    totals() {
      const st = load().stats;
      let right = 0, wrong = 0, seen = 0;
      for (const id of Object.keys(st)) {
        right += st[id].right;
        wrong += st[id].wrong;
        seen++;
      }
      return { right, wrong, seen };
    },
    exportJSON() {
      return JSON.stringify(load(), null, 2);
    },
    importJSON(text) {
      let obj;
      try {
        obj = JSON.parse(text);
      } catch (e) {
        throw new Error('File không phải JSON hợp lệ.');
      }
      if (!obj || typeof obj !== 'object' || typeof obj.stats !== 'object' || Array.isArray(obj.stats)) {
        throw new Error('File không đúng định dạng tiến độ của ứng dụng này.');
      }
      for (const [id, s] of Object.entries(obj.stats)) {
        if (!s || typeof s.right !== 'number' || typeof s.wrong !== 'number') {
          throw new Error('Dữ liệu câu "' + id + '" không hợp lệ.');
        }
        s.streak = typeof s.streak === 'number' ? s.streak : 0;
      }
      const cur = load();
      const next = blank();
      next.stats = obj.stats;
      next.settings = Object.assign({}, cur.settings, obj.settings || {});
      memory = next;
      save();
    },
    reset() {
      const cur = load();
      const next = blank();
      next.settings = cur.settings;
      memory = next;
      save();
    },
  };

  global.Store = Store;
})(window);
