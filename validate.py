"""Kiểm tra chất lượng bộ dữ liệu câu hỏi data/questions.json và data/questions.js.
Chạy: py validate.py
"""
import json
import os
import sys
import unicodedata
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.abspath(__file__))
Q_JSON = os.path.join(ROOT, "data", "questions.json")
Q_JS = os.path.join(ROOT, "data", "questions.js")

ALL_TYPES = ["vocab", "synonym_antonym", "explain", "fill_blank", "error_find", "sentence_order", "phrase_function"]
CHOICE_TYPES = {"vocab", "synonym_antonym", "explain", "fill_blank", "sentence_order", "phrase_function"}
COMMON_REQUIRED = ["id", "lesson", "type", "source", "explanation"]


def find_bad_chars(obj, path=""):
    errs = []
    if isinstance(obj, str):
        if "\ufffd" in obj:
            errs.append(f"{path}: chứa ký tự lỗi font ()")
        if unicodedata.normalize("NFC", obj) != obj:
            errs.append(f"{path}: không chuẩn Unicode NFC")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            errs.extend(find_bad_chars(v, f"{path}[{i}]"))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            errs.extend(find_bad_chars(v, f"{path}.{k}"))
    return errs


def main():
    if not os.path.exists(Q_JSON):
        print(f"LỖI: Không tìm thấy {Q_JSON}")
        sys.exit(1)

    with open(Q_JSON, "r", encoding="utf-8") as fh:
        questions = json.load(fh)

    errors = []
    seen_ids = set()
    by_lesson_type = defaultdict(Counter)
    review_count = 0
    source_counts = Counter()

    for idx, q in enumerate(questions):
        qid = q.get("id", f"#{idx}")
        if qid in seen_ids:
            errors.append(f"{qid}: trùng id")
        seen_ids.add(qid)

        for field in COMMON_REQUIRED:
            val = q.get(field)
            if val is None or (isinstance(val, str) and not val.strip()):
                errors.append(f"{qid}: thiếu hoặc rỗng trường '{field}'")

        if q.get("source") not in ("pdf", "generated"):
            errors.append(f"{qid}: source không hợp lệ ({q.get('source')})")
        source_counts[q.get("source")] += 1

        if q.get("needs_review"):
            review_count += 1

        qtype = q.get("type")
        if qtype not in ALL_TYPES:
            errors.append(f"{qid}: type không hợp lệ ({qtype})")
            continue

        by_lesson_type[q["lesson"]][qtype] += 1
        errors.extend(find_bad_chars(q, qid))

        if qtype in CHOICE_TYPES:
            opts = q.get("options")
            ai = q.get("answerIndex")
            if not isinstance(opts, list) or len(opts) != 4:
                errors.append(f"{qid}: phải có đúng 4 options")
            else:
                cleaned = [str(o).strip() for o in opts]
                if any(not c for c in cleaned):
                    errors.append(f"{qid}: có option rỗng")
                if len(set(c.lower() for c in cleaned)) != 4:
                    errors.append(f"{qid}: có option trùng nhau: {opts}")
            if not isinstance(ai, int) or not (0 <= ai <= 3):
                errors.append(f"{qid}: answerIndex không hợp lệ ({ai})")

        if qtype == "vocab":
            for f in ("hanzi", "pinyin"):
                if not str(q.get(f, "")).strip():
                    errors.append(f"{qid}: thiếu '{f}'")
        elif qtype == "synonym_antonym":
            if not str(q.get("target", "")).strip():
                errors.append(f"{qid}: thiếu 'target'")
            if q.get("relation") not in ("synonym", "antonym"):
                errors.append(f"{qid}: relation không hợp lệ ({q.get('relation')})")
        elif qtype == "explain":
            for f in ("prompt", "referenceAnswer"):
                if not str(q.get(f, "")).strip():
                    errors.append(f"{qid}: thiếu '{f}'")
            if q.get("isFourChar"):
                ometa = q.get("optionMeta")
                opts = q.get("options") or []
                if not isinstance(ometa, dict):
                    errors.append(f"{qid}: thiếu optionMeta")
                else:
                    for opt in opts:
                        entry = ometa.get(opt)
                        if not isinstance(entry, dict) or not str(entry.get("pinyin", "")).strip() or not str(entry.get("meaningVi", "")).strip():
                            errors.append(f"{qid}: optionMeta thiếu pinyin/meaningVi cho '{opt}'")
        elif qtype == "fill_blank":
            sent = str(q.get("sentence", ""))
            if "（ ）" not in sent:
                errors.append(f"{qid}: sentence phải chứa chỗ trống '（ ）'")
            for f in ("answer", "fullSentence", "pinyin", "translationVi"):
                if not str(q.get(f, "")).strip():
                    errors.append(f"{qid}: thiếu '{f}'")
            opts = q.get("options") or []
            if q.get("answer") not in opts:
                errors.append(f"{qid}: answer không nằm trong options")
            ometa = q.get("optionMeta")
            if not isinstance(ometa, dict):
                errors.append(f"{qid}: thiếu optionMeta")
            else:
                for opt in opts:
                    entry = ometa.get(opt)
                    if not isinstance(entry, dict) or not str(entry.get("pinyin", "")).strip() or not str(entry.get("meaningVi", "")).strip():
                        errors.append(f"{qid}: optionMeta thiếu pinyin/meaningVi cho '{opt}'")
        elif qtype == "error_find":
            segs = q.get("segments")
            if not isinstance(segs, list) or len(segs) != 4 or any(not str(s).strip() for s in segs):
                errors.append(f"{qid}: segments phải gồm 4 phần không rỗng")
            if not isinstance(q.get("wrongIndex"), int) or not (0 <= q["wrongIndex"] <= 3):
                errors.append(f"{qid}: wrongIndex không hợp lệ")
            if not str(q.get("correction", "")).strip():
                errors.append(f"{qid}: thiếu correction")
            acc = q.get("acceptedCorrections")
            if not isinstance(acc, list) or len(acc) < 1 or q.get("correction") not in acc:
                errors.append(f"{qid}: acceptedCorrections phải chứa correction")
            if not str(q.get("sentenceWithMarks", "")).strip():
                errors.append(f"{qid}: thiếu sentenceWithMarks")
            for f in ("correctedSentence", "wrongPinyin", "correctionPinyin", "correctedPinyin", "translationVi"):
                if not str(q.get(f, "")).strip():
                    errors.append(f"{qid}: thiếu '{f}'")
            tpl = str(q.get("template", ""))
            for m in ("{A}", "{B}", "{C}", "{D}"):
                if m not in tpl:
                    errors.append(f"{qid}: template thiếu {m}")
        elif qtype == "sentence_order":
            frags = q.get("fragments")
            if not isinstance(frags, list) or len(frags) < 3 or any(not str(x).strip() for x in frags):
                errors.append(f"{qid}: fragments phải có ít nhất 3 từ không rỗng")
            for f in ("fullSentence", "pinyin", "translationVi"):
                if not str(q.get(f, "")).strip():
                    errors.append(f"{qid}: thiếu '{f}'")
        elif qtype == "phrase_function":
            sent = str(q.get("sentence", ""))
            tp = str(q.get("targetPhrase", ""))
            if not sent.strip() or not tp.strip():
                errors.append(f"{qid}: thiếu sentence hoặc targetPhrase")
            elif tp not in sent:
                errors.append(f"{qid}: targetPhrase '{tp}' không nằm trong sentence")

    # Kiểm tra mỗi bài có đủ 6 dạng
    lessons = sorted(by_lesson_type.keys())
    for lno in lessons:
        for t in ALL_TYPES:
            if by_lesson_type[lno][t] == 0:
                errors.append(f"Bài {lno}: thiếu dạng bài '{t}'")

    # Kiểm tra questions.js tồn tại
    if not os.path.exists(Q_JS):
        errors.append(f"Thiếu file {Q_JS}")
    else:
        js_txt = open(Q_JS, "r", encoding="utf-8").read()
        if "window.QUESTIONS" not in js_txt:
            errors.append("data/questions.js không gán window.QUESTIONS")

    # In bảng thống kê
    print("\n=== THỐNG KÊ BỘ CÂU HỎI (BÀI x DẠNG) ===")
    header = f"{'Bài':<6}" + "".join(f"{t:<17}" for t in ALL_TYPES) + f"{'Tổng':<7}"
    print(header)
    print("-" * len(header))
    col_totals = Counter()
    for lno in lessons:
        row_total = sum(by_lesson_type[lno].values())
        line = f"{lno:<6}"
        for t in ALL_TYPES:
            c = by_lesson_type[lno][t]
            col_totals[t] += c
            line += f"{c:<17}"
        line += f"{row_total:<7}"
        print(line)
    print("-" * len(header))
    tot_line = f"{'Tổng':<6}" + "".join(f"{col_totals[t]:<17}" for t in ALL_TYPES) + f"{len(questions):<7}"
    print(tot_line)
    print(f"\nNguồn: pdf = {source_counts['pdf']}, generated = {source_counts['generated']}")
    print(f"Số câu needs_review = true: {review_count}")

    if errors:
        print(f"\nPHÁT HIỆN {len(errors)} LỖI:")
        for e in errors[:50]:
            print("  -", e)
        if len(errors) > 50:
            print(f"  ... và {len(errors) - 50} lỗi khác")
        sys.exit(1)
    else:
        print("\nTẤT CẢ KIỂM TRA ĐỀU ĐẠT (0 lỗi).")
        sys.exit(0)


if __name__ == "__main__":
    main()
