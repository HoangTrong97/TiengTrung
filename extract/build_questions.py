"""Gộp dữ liệu trích xuất (data/raw/lesson_*.json) và seed (extract/content/lesson_*_seeds.json)
để sinh bộ câu hỏi hoàn chỉnh:
  - data/questions.json
  - data/questions.js  (window.LESSON_META, window.QUESTIONS)
Chạy: py extract/build_questions.py
"""
import glob
import itertools
import json
import os
import random
import re
import sys
import unicodedata

import jieba
from pypinyin import Style, pinyin as get_pinyin

jieba.setLogLevel(60)  # tắt log khởi tạo jieba

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
SEED_DIR = os.path.join(ROOT, "extract", "content")
OUT_JSON = os.path.join(ROOT, "data", "questions.json")
OUT_JS = os.path.join(ROOT, "data", "questions.js")

LETTERS = ["A", "B", "C", "D", "E"]


def nfc(obj):
    if isinstance(obj, str):
        return unicodedata.normalize("NFC", obj).strip()
    if isinstance(obj, list):
        return [nfc(x) for x in obj]
    if isinstance(obj, dict):
        return {k: nfc(v) for k, v in obj.items()}
    return obj


def strip_vi(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D")


def norm_kw(s: str) -> str:
    s = strip_vi(s).lower()
    s = re.sub(r"[^\w\s\u3400-\u9fff]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def meaning_tokens(s: str) -> set:
    t = norm_kw(s)
    stop = {"su", "viec", "cai", "nguoi", "mot", "cac", "cua", "co", "la", "va", "hay", "hoac", "bi", "duoc", "rat", "lam", "ra", "vao", "len", "xuong"}
    return {w for w in t.split() if len(w) > 1 and w not in stop}


def to_pinyin(text: str) -> str:
    parts = get_pinyin(text, style=Style.TONE, heteronym=False, errors="default")
    out = []
    for p in parts:
        tok = p[0]
        if tok in "，。！？、；：""''（）《》—…,.!?;:()":
            if out:
                out[-1] = out[-1] + tok
            else:
                out.append(tok)
        else:
            out.append(tok)
    return unicodedata.normalize("NFC", " ".join(out))


def load_lessons():
    files = sorted(
        glob.glob(os.path.join(RAW_DIR, "lesson_*.json")),
        key=lambda p: int(re.search(r"lesson_(\d+)\.json$", p).group(1)),
    )
    lessons = []
    for fp in files:
        with open(fp, "r", encoding="utf-8") as fh:
            lessons.append(nfc(json.load(fh)))
    return lessons


def pick_vocab_distractors(item, all_vocab, rng):
    """Chọn 3 đáp án nhiễu tiếng Việt: ưu tiên cùng loại từ, cùng bài/bài lân cận,
    độ dài tương đương, không trùng nghĩa với đáp án đúng hoặc từ gần nghĩa."""
    ans = item["meaning_vi"]
    ans_norm = norm_kw(ans)
    ans_toks = meaning_tokens(ans)
    ans_len = len(ans)
    rel = item.get("related") or ""

    candidates = []
    for other in all_vocab:
        if other["hanzi"] == item["hanzi"]:
            continue
        if rel and other["hanzi"] == rel:
            continue
        if (other.get("related") or "") == item["hanzi"]:
            continue
        m = other["meaning_vi"]
        mn = norm_kw(m)
        if not mn or mn == ans_norm:
            continue
        # Tránh nhiễu vô tình đúng nghĩa (trùng quá nhiều từ khoá nội dung)
        otoks = meaning_tokens(m)
        if ans_toks and otoks:
            overlap = len(ans_toks & otoks) / min(len(ans_toks), len(otoks))
            if overlap >= 0.6:
                continue
        if ans_norm in mn or mn in ans_norm:
            continue

        same_pos = 1 if (item.get("pos") and other.get("pos") == item.get("pos")) else 0
        same_lesson = 1 if other["lesson"] == item["lesson"] else 0
        lesson_dist = abs(other["lesson"] - item["lesson"])
        len_diff = abs(len(m) - ans_len)
        score = (
            same_pos * 100
            + same_lesson * 40
            - lesson_dist * 5
            - min(len_diff, 30) * 1.2
            + rng.uniform(0, 8)
        )
        candidates.append((score, m, mn))

    candidates.sort(key=lambda x: x[0], reverse=True)
    chosen = []
    seen_norms = {ans_norm}
    for _, m, mn in candidates:
        if mn in seen_norms:
            continue
        # Tránh 2 nhiễu trùng nghĩa nhau
        if any(mn in s or s in mn for s in seen_norms):
            continue
        chosen.append(m)
        seen_norms.add(mn)
        if len(chosen) == 3:
            break
    return chosen


def build_vocab_questions(lessons, rng):
    all_vocab = []
    for les in lessons:
        for v in les.get("vocab", []):
            entry = dict(v)
            entry["lesson"] = les["lesson"]
            all_vocab.append(entry)

    ef_enrich_path = os.path.join(SEED_DIR, "error_find_enrichment.json")
    ef_enrich = {}
    if os.path.exists(ef_enrich_path):
        with open(ef_enrich_path, "r", encoding="utf-8") as fh:
            ef_enrich = nfc(json.load(fh))

    questions = []
    for les in lessons:
        lno = les["lesson"]
        idx = 0
        seen_hanzi = set()
        for v in les.get("vocab", []):
            hz = v["hanzi"]
            if hz in seen_hanzi or not v.get("meaning_vi"):
                continue
            seen_hanzi.add(hz)
            idx += 1
            item = dict(v)
            item["lesson"] = lno
            distractors = pick_vocab_distractors(item, all_vocab, rng)
            if len(distractors) < 3:
                continue
            options = [v["meaning_vi"]] + distractors
            rng.shuffle(options)
            ans_idx = options.index(v["meaning_vi"])
            expl = f"{hz} ({v.get('pinyin', '')})"
            if v.get("pos"):
                expl += f" [{v['pos']}]"
            expl += f": {v['meaning_vi']}."
            if v.get("definition_zh"):
                expl += f" Chú giải sách: {v['definition_zh']}"
            questions.append({
                "id": f"L{lno}-vocab-{idx:03d}",
                "lesson": lno,
                "type": "vocab",
                "source": "pdf" if v.get("vi_source") == "pdf" else "generated",
                "page": v.get("page"),
                "needs_review": bool(v.get("needs_review", False)),
                "explanation": expl,
                "hanzi": hz,
                "pinyin": v.get("pinyin", ""),
                "pos": v.get("pos", ""),
                "definition_zh": v.get("definition_zh", ""),
                "options": options,
                "answerIndex": ans_idx,
            })
    return questions


def build_seed_questions(lessons, rng):
    # Từ điển pinyin chuẩn theo sách in từ bảng từ vựng của các bài + nạp vào jieba
    vocab_py = {}
    for les in lessons:
        for v in les.get("vocab", []):
            hz = v.get("hanzi")
            py = v.get("pinyin")
            if hz:
                jieba.add_word(hz)
                if py and hz not in vocab_py:
                    vocab_py[hz] = py

    PUNCT_RE = re.compile(r"^[\s，。！？、；：“”‘’（）《》—…,.!?;:()\"'·]+$")

    def tokenize_words(sentence: str):
        toks = [t.strip() for t in jieba.lcut(sentence, cut_all=False)]
        return [t for t in toks if t and not PUNCT_RE.match(t)]

    def word_pinyin(w: str) -> str:
        if w in vocab_py:
            return vocab_py[w]
        return to_pinyin(w)

    ef_enrich_path = os.path.join(SEED_DIR, "error_find_enrichment.json")
    ef_enrich = {}
    if os.path.exists(ef_enrich_path):
        with open(ef_enrich_path, "r", encoding="utf-8") as fh:
            ef_enrich = nfc(json.load(fh))

    questions = []
    for les in lessons:
        lno = les["lesson"]
        seed_path = os.path.join(SEED_DIR, f"lesson_{lno}_seeds.json")
        if not os.path.exists(seed_path):
            print(f"[CẢNH BÁO] Thiếu file seed: {seed_path}")
            continue
        with open(seed_path, "r", encoding="utf-8") as fh:
            seeds = nfc(json.load(fh))

        # 2) synonym_antonym
        for i, item in enumerate(seeds.get("synonym_antonym", []), 1):
            opts = [item["answer"]] + list(item["distractors"][:3])
            rng.shuffle(opts)
            questions.append({
                "id": f"L{lno}-syn-{i:03d}",
                "lesson": lno,
                "type": "synonym_antonym",
                "source": item.get("source", "generated"),
                "page": item.get("page"),
                "needs_review": bool(item.get("needs_review", False)),
                "explanation": item.get("explanation", ""),
                "target": item["target"],
                "targetPinyin": word_pinyin(item["target"]),
                "answerPinyin": word_pinyin(item["answer"]),
                "relation": item.get("relation", "synonym"),
                "options": opts,
                "answerIndex": opts.index(item["answer"]),
            })

        # 3) explain (đổi sang trắc nghiệm 4 đáp án)
        # Lưu tạm để sinh nhiễu từ toàn bộ ngân hàng explain sau vòng lặp
        pass

        # 4) error_find
        for i, item in enumerate(seeds.get("error_find", []), 1):
            qid = f"L{lno}-err-{i:03d}"
            tpl = item["template"]
            segs = item["segments"]
            widx = int(item["wrongIndex"])
            corr = item["correction"]
            acc = list(item.get("acceptedCorrections") or [corr])
            if corr not in acc:
                acc.insert(0, corr)
            marked = tpl
            corrected = tpl
            for k, ltr in enumerate(["A", "B", "C", "D"]):
                marked = marked.replace("{" + ltr + "}", f"({ltr}){segs[k]}")
                corrected = corrected.replace("{" + ltr + "}", corr if k == widx else segs[k])
            enr = ef_enrich.get(qid)
            assert enr, f"Thiếu enrichment trong error_find_enrichment.json cho {qid}"
            for req in ("wrongPinyin", "correctionPinyin", "correctedPinyin", "translationVi", "grammarDetail"):
                assert str(enr.get(req, "")).strip(), f"{qid} thiếu '{req}' trong error_find_enrichment.json"
            questions.append({
                "id": qid,
                "lesson": lno,
                "type": "error_find",
                "source": item.get("source", "generated"),
                "page": item.get("page"),
                "needs_review": bool(item.get("needs_review", False)),
                "explanation": enr["grammarDetail"],
                "template": tpl,
                "segments": segs,
                "sentenceWithMarks": marked,
                "correctedSentence": corrected,
                "correctedPinyin": enr["correctedPinyin"],
                "translationVi": enr["translationVi"],
                "wrongIndex": widx,
                "wrongPinyin": enr["wrongPinyin"],
                "correction": corr,
                "correctionPinyin": enr["correctionPinyin"],
                "acceptedCorrections": acc,
            })

        # 5) sentence_order
        for i, item in enumerate(seeds.get("sentence_order", []), 1):
            ordered = list(item["fragments_in_order"])
            k = len(ordered)
            assert 3 <= k <= 5, f"L{lno} sentence_order #{i} phải có 3-5 mảnh"

            full_sent = item.get("fullSentence") or "".join(ordered)
            end_punct = full_sent[-1] if full_sent[-1] in "。！？" else "。"
            if full_sent[-1] not in "。！？":
                full_sent += end_punct

            # Tách câu thành từng từ và xáo trộn cho phần đề (ngăn cách bằng '/')
            words = tokenize_words(full_sent)
            fragments = list(words)
            if len(fragments) > 1:
                for _ in range(20):
                    rng.shuffle(fragments)
                    if fragments != words:
                        break

            def join_frags(seq):
                s = "".join(seq)
                return s if s[-1] in "。！？" else s + end_punct

            correct_opt = join_frags(ordered)
            # Sinh 3 phương án câu sai từ các hoán vị khác của các mảnh
            all_perms = list(itertools.permutations(range(k)))
            rng.shuffle(all_perms)
            wrong_opts = []
            seen_opts = {correct_opt}
            for p in all_perms:
                cand = join_frags([ordered[idx] for idx in p])
                if cand not in seen_opts:
                    seen_opts.add(cand)
                    wrong_opts.append(cand)
                    if len(wrong_opts) == 3:
                        break
            opts = [correct_opt] + wrong_opts
            rng.shuffle(opts)

            py_str = item.get("pinyin") or to_pinyin(full_sent)
            questions.append({
                "id": f"L{lno}-ord-{i:03d}",
                "lesson": lno,
                "type": "sentence_order",
                "source": item.get("source", "generated"),
                "page": item.get("page"),
                "needs_review": bool(item.get("needs_review", False)),
                "explanation": item.get("explanation", "Thứ tự đúng: " + " → ".join(ordered)),
                "fragments": fragments,
                "options": opts,
                "answerIndex": opts.index(correct_opt),
                "fullSentence": full_sent,
                "pinyin": py_str,
                "translationVi": item["translationVi"],
            })

        # 6) phrase_function (đáp án chỉ hiển thị tiếng Trung; tiếng Việt hiện trong giải thích)
        def zh_func_label(s: str) -> str:
            m = re.search(r"[（(]([^（）()]+)[）)]", s)
            return m.group(1).strip() if m else s

        for i, item in enumerate(seeds.get("phrase_function", []), 1):
            ans_zh = zh_func_label(item["answer"])
            opts = [ans_zh] + [zh_func_label(d) for d in item["distractors"][:3]]
            rng.shuffle(opts)
            questions.append({
                "id": f"L{lno}-phr-{i:03d}",
                "lesson": lno,
                "type": "phrase_function",
                "source": item.get("source", "generated"),
                "page": item.get("page"),
                "needs_review": bool(item.get("needs_review", False)),
                "explanation": item.get("explanation", ""),
                "sentence": item["sentence"],
                "targetPhrase": item["targetPhrase"],
                "answerVi": item["answer"],
                "options": opts,
                "answerIndex": opts.index(ans_zh),
            })
    return questions


def build_explain_questions(lessons, rng):
    """Sinh toàn bộ câu hỏi dạng 'explain' (Cụm từ 4 chữ & Giải thích) theo dạng 4 đáp án."""
    ef_enrich_path = os.path.join(SEED_DIR, "error_find_enrichment.json")
    ef_enrich = {}
    if os.path.exists(ef_enrich_path):
        with open(ef_enrich_path, "r", encoding="utf-8") as fh:
            ef_enrich = nfc(json.load(fh))

    questions = []

    # Phần A: 70 cụm từ 4 chữ (từ tài liệu Ôn Tập Bài 6, 7, 8 + Bài 1)
    four_path = os.path.join(SEED_DIR, "four_char_phrases.json")
    four_items = []
    if os.path.exists(four_path):
        with open(four_path, "r", encoding="utf-8") as fh:
            four_items = nfc(json.load(fh))

    def fmt_four_opt(it):
        return it["simple_zh"]

    simple_meta = {
        it["simple_zh"]: {
            "pinyin": it.get("simple_pinyin", ""),
            "meaningVi": it["meaning_vi"],
        }
        for it in four_items
    }

    per_lesson_idx = {}
    for it in four_items:
        lno = it["lesson"]
        per_lesson_idx[lno] = per_lesson_idx.get(lno, 0) + 1
        idx = per_lesson_idx[lno]
        correct_opt = fmt_four_opt(it)
        ans_norm = norm_kw(it["meaning_vi"])
        ans_toks = meaning_tokens(it["meaning_vi"])

        cands = []
        for other in four_items:
            if other["phrase"] == it["phrase"]:
                continue
            onorm = norm_kw(other["meaning_vi"])
            if not onorm or onorm == ans_norm or ans_norm in onorm or onorm in ans_norm:
                continue
            otoks = meaning_tokens(other["meaning_vi"])
            if ans_toks and otoks:
                if len(ans_toks & otoks) / min(len(ans_toks), len(otoks)) >= 0.6:
                    continue
            same_l = 1 if other["lesson"] == lno else 0
            score = same_l * 50 - abs(len(other["meaning_vi"]) - len(it["meaning_vi"])) + rng.uniform(0, 15)
            cands.append((score, fmt_four_opt(other), onorm))
        cands.sort(key=lambda x: x[0], reverse=True)
        dists = []
        seen = {ans_norm}
        for _, opt_txt, onorm in cands:
            if onorm in seen:
                continue
            dists.append(opt_txt)
            seen.add(onorm)
            if len(dists) == 3:
                break
        opts = [correct_opt] + dists
        rng.shuffle(opts)
        option_meta = {}
        for opt in opts:
            meta = simple_meta.get(opt)
            assert meta and meta.get("pinyin") and meta.get("meaningVi"), (
                f"L{lno} four_char thiếu simple_pinyin/meaningVi cho '{opt}'"
            )
            option_meta[opt] = {
                "pinyin": meta["pinyin"],
                "meaningVi": meta["meaningVi"],
            }
        expl = f"{it['phrase']} ({it['pinyin']}): {it['meaning_vi']}. Cách diễn đạt dễ hơn: {it['simple_zh']}."
        questions.append({
            "id": f"L{lno}-exp-{idx:03d}",
            "lesson": lno,
            "type": "explain",
            "isFourChar": True,
            "source": it.get("source", "pdf"),
            "page": it.get("page"),
            "needs_review": False,
            "explanation": expl,
            "prompt": it["phrase"],
            "phrase": it["phrase"],
            "pinyin": it["pinyin"],
            "meaningVi": it["meaning_vi"],
            "simpleZh": it["simple_zh"],
            "referenceAnswer": f"{it['meaning_vi']} ({it['simple_zh']})",
            "options": opts,
            "answerIndex": opts.index(correct_opt),
            "optionMeta": option_meta,
        })

    # Phần B: Các câu giải thích ngữ pháp / phân biệt từ trong lesson_*_seeds.json (chuyển sang 4 đáp án)
    raw_explains = []
    for les in lessons:
        lno = les["lesson"]
        seed_path = os.path.join(SEED_DIR, f"lesson_{lno}_seeds.json")
        if not os.path.exists(seed_path):
            continue
        with open(seed_path, "r", encoding="utf-8") as fh:
            seeds = nfc(json.load(fh))
        for item in seeds.get("explain", []):
            entry = dict(item)
            entry["lesson"] = lno
            raw_explains.append(entry)

    for item in raw_explains:
        lno = item["lesson"]
        per_lesson_idx[lno] = per_lesson_idx.get(lno, 0) + 1
        idx = per_lesson_idx[lno]
        ans = item["referenceAnswer"]
        ans_norm = norm_kw(ans)
        is_diff = item["prompt"].startswith("Phân biệt")

        cands = []
        for other in raw_explains:
            if other["prompt"] == item["prompt"]:
                continue
            oans = other["referenceAnswer"]
            onorm = norm_kw(oans)
            if not onorm or onorm == ans_norm:
                continue
            same_kind = 1 if (other["prompt"].startswith("Phân biệt") == is_diff) else 0
            same_l = 1 if other["lesson"] == lno else 0
            score = same_kind * 60 + same_l * 30 - abs(len(oans) - len(ans)) * 0.2 + rng.uniform(0, 12)
            cands.append((score, oans, onorm))
        cands.sort(key=lambda x: x[0], reverse=True)
        dists = []
        seen = {ans_norm}
        for _, oans, onorm in cands:
            if onorm in seen:
                continue
            dists.append(oans)
            seen.add(onorm)
            if len(dists) == 3:
                break
        opts = [ans] + dists
        rng.shuffle(opts)
        questions.append({
            "id": f"L{lno}-exp-{idx:03d}",
            "lesson": lno,
            "type": "explain",
            "isFourChar": False,
            "source": item.get("source", "generated"),
            "page": item.get("page"),
            "needs_review": bool(item.get("needs_review", False)),
            "explanation": item.get("explanation") or ans,
            "prompt": item["prompt"],
            "referenceAnswer": ans,
            "options": opts,
            "answerIndex": opts.index(ans),
        })

    return questions


def build_fill_blank_questions(lessons, rng):
    """Sinh câu hỏi dạng 'fill_blank' (Điền vào chỗ trống) từ extract/content/fill_blank_seeds.json."""
    fp = os.path.join(SEED_DIR, "fill_blank_seeds.json")
    if not os.path.exists(fp):
        return []
    with open(fp, "r", encoding="utf-8") as fh:
        raw_items = nfc(json.load(fh))

    # Gộp từ điển (ưu tiên thấp -> cao): lesson vocab < four_char_phrases < fill_blank_glossary
    word_dict = {}
    for les in lessons:
        for v in les.get("vocab", []):
            hz = v.get("hanzi")
            if hz and hz not in word_dict:
                word_dict[hz] = {"pinyin": v.get("pinyin", ""), "meaningVi": v.get("meaning_vi", "")}

    four_path = os.path.join(SEED_DIR, "four_char_phrases.json")
    if os.path.exists(four_path):
        with open(four_path, "r", encoding="utf-8") as fh:
            for it in nfc(json.load(fh)):
                hz = it.get("phrase")
                if hz and hz not in word_dict:
                    word_dict[hz] = {"pinyin": it.get("pinyin", ""), "meaningVi": it.get("meaning_vi", "")}

    glossary_path = os.path.join(SEED_DIR, "fill_blank_glossary.json")
    if os.path.exists(glossary_path):
        with open(glossary_path, "r", encoding="utf-8") as fh:
            for hz, entry in nfc(json.load(fh)).items():
                word_dict[hz] = {"pinyin": entry.get("pinyin", ""), "meaningVi": entry.get("meaning_vi", "")}

    ef_enrich_path = os.path.join(SEED_DIR, "error_find_enrichment.json")
    ef_enrich = {}
    if os.path.exists(ef_enrich_path):
        with open(ef_enrich_path, "r", encoding="utf-8") as fh:
            ef_enrich = nfc(json.load(fh))

    questions = []
    per_lesson = {}
    for item in raw_items:
        lno = item["lesson"]
        per_lesson[lno] = per_lesson.get(lno, 0) + 1
        idx = per_lesson[lno]
        ans = item["answer"]
        opts = [ans] + list(item["distractors"][:3])
        rng.shuffle(opts)
        full_sent = item["sentence"].replace("（ ）", ans)

        option_meta = {}
        for opt in opts:
            meta = word_dict.get(opt)
            assert meta and meta.get("pinyin") and meta.get("meaningVi"), (
                f"L{lno} fill_blank thiếu pinyin/nghĩa trong từ điển cho đáp án: {opt}"
            )
            option_meta[opt] = {
                "pinyin": meta["pinyin"],
                "meaningVi": meta["meaningVi"],
            }

        questions.append({
            "id": f"L{lno}-fib-{idx:03d}",
            "lesson": lno,
            "type": "fill_blank",
            "source": item.get("source", "pdf"),
            "page": item.get("page"),
            "needs_review": bool(item.get("needs_review", False)),
            "explanation": item["explanation"],
            "sentence": item["sentence"],
            "answer": ans,
            "options": opts,
            "answerIndex": opts.index(ans),
            "optionMeta": option_meta,
            "fullSentence": full_sent,
            "pinyin": to_pinyin(full_sent),
            "translationVi": item["translation_vi"],
        })
    return questions


def main():
    rng = random.Random(20261207)
    lessons = load_lessons()
    if not lessons:
        print("Không tìm thấy data/raw/lesson_*.json")
        sys.exit(1)

    vocab_qs = build_vocab_questions(lessons, rng)
    seed_qs = build_seed_questions(lessons, rng)
    explain_qs = build_explain_questions(lessons, rng)
    fib_qs = build_fill_blank_questions(lessons, rng)
    questions = vocab_qs + seed_qs + explain_qs + fib_qs

    meta = [
        {
            "lesson": les["lesson"],
            "title": les["title"],
            "title_pinyin": les.get("title_pinyin", ""),
            "book_pages": les.get("book_pages", []),
            "vocab_count": len(les.get("vocab", [])),
        }
        for les in lessons
    ]

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)

    with open(OUT_JS, "w", encoding="utf-8") as fh:
        fh.write("// Tự động sinh bởi extract/build_questions.py — chạy offline không cần server.\n")
        fh.write("window.LESSON_META = ")
        json.dump(meta, fh, ensure_ascii=False, indent=2)
        fh.write(";\nwindow.QUESTIONS = ")
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write(";\n")

    print(f"Đã xuất {len(questions)} câu hỏi -> {OUT_JSON} và {OUT_JS}")

    # In 3 câu mẫu mỗi dạng
    types = ["vocab", "synonym_antonym", "explain", "error_find", "sentence_order", "phrase_function", "fill_blank"]
    print("\n=== 3 CÂU MẪU MỖI DẠNG ===")
    for t in types:
        print(f"\n--- {t} ---")
        samples = [q for q in questions if q["type"] == t][:3]
        for s in samples:
            print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
