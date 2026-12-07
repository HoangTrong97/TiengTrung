# ĐẶC TẢ CÔNG VIỆC CHO TỪNG BÀI (đọc kỹ)

Dự án: D:\boya-cc1-quiz  — web app luyện tiếng Trung từ giáo trình scan "Boya Chinese 高级飞翔篇 I (Advanced I) / 课本".
Bạn phụ trách **MỘT bài**. Chỉ ghi file của bài mình (đường dẫn bên dưới). KHÔNG sửa file của bài khác, KHÔNG sửa code chung.

## Nguồn
- OCR (RapidOCR, đã chuẩn hoá NFC): `D:\boya-cc1-quiz\data\raw\book_A.txt` (file A: bài 6,7,8) / `book_B.txt` (file B: bài 1). Mỗi trang có dòng `##### [A] PDF trang N = trang sách M #####`. Cũng có từng trang riêng trong `data\raw\ocr\<A|B>_<NNN>.txt`.
- Ảnh trang (PNG 130dpi): `D:\boya-cc1-quiz\data\raw\pages\<A|B>_<NNN>.png` — dùng công cụ read_file để XEM ẢNH.
- Text layer thật của PDF (chỉ có ít trang, gồm chú thích tiếng Việt màu đỏ ở trang từ vựng 3 của file B): `data\raw\textlayer.json`.
- Python: dùng `py` (Windows). `pypinyin` đã cài. Luôn ghi file UTF-8 (`encoding="utf-8"`, `ensure_ascii=False`). Chuẩn hoá Unicode NFC.

## Chất lượng OCR — BẮT BUỘC kiểm tra bằng mắt
OCR tốt với chữ Hán nhưng: (1) mất toàn bộ dấu thanh pinyin (guguai thay vì gǔguài), (2) hay bỏ sót/đọc sai chữ được tô xám (từ cần phân biệt trong mục 答疑解惑 – ví dụ ngoặc trống `（ ）` thực ra có từ in xám như 踌躇/犹豫), chữ nhỏ, chú thích ①②, số thứ tự, một số chữ sai (艾亲→父亲, 迷语→谜语, 眼晴→眼睛, 咪→眯...). Mọi chỗ nghi ngờ phải mở ảnh trang để đối chiếu. Đừng đoán bừa; nếu vẫn không chắc → `needs_review: true`.

## NGUYÊN TẮC DỮ LIỆU
- Chỉ dùng nội dung trong PDF làm nguồn. KHÔNG bịa nghĩa/ví dụ. Câu ví dụ lấy từ chính bài.
- Sách KHÔNG có đáp án. Đừng giả vờ có đáp án sách; đáp án các bài tập trong sách (牛刀小试, 练习, 课文理解练习) chỉ được dùng khi bạn suy ra chắc chắn từ phần 答疑解惑/课文 của chính bài → nếu dùng thì ghi trong explanation.
- Ô điền / ghi chú tiếng Việt: viết tiếng Việt chuẩn có dấu.
- `source`: `"pdf"` nếu câu hỏi tái hiện trực tiếp một mục có sẵn trong PDF (VD: cặp từ gần nghĩa PDF liệt kê dạng （古怪——奇怪）, định nghĩa 【解释】/注释 có sẵn, bài 牛刀小试/练习 có sẵn đã suy ra được đáp án) — kèm `page`. `"generated"` nếu bạn tự dựng câu hỏi từ nội dung PDF.
- `page` = SỐ TRANG IN TRONG SÁCH (ví dụ 106), không phải số trang PDF.
- `needs_review: true` khi không chắc (OCR mờ, nghĩa trừu tượng, dịch tiếng Việt khó, phản nghĩa tự suy ra, câu sai tự dựng...).

## SẢN PHẨM 1 — `data\raw\lesson_<N>.json`  (trích xuất thô đã sửa lỗi OCR)
```
{
 "lesson": N, "title": "天才梦", "title_pinyin": "...", "source_file": "A|B",
 "pdf_pages": [a,b], "book_pages": [m,n],
 "pre_reading_questions": ["..."],
 "text": [ {"part": 1, "page": 106, "paragraph": "…(đã sửa OCR, giữ nguyên số chú thích ①…)"} ],
 "vocab": [ {"no":1,"hanzi":"古怪","pinyin":"gǔguài","pos":"形","definition_zh":"…","related":"奇怪" hoặc null,
             "meaning_vi":"kỳ quặc, kỳ lạ","vi_source":"pdf"|"translated","page":106,"needs_review":false} ],
 "notes": [ {"mark":"①","term":"…","text":"…","page":108} ],
 "word_discrimination": [ {"words":["踌躇","犹豫"],"page":113,"exercise":["câu 牛刀小试 đã sửa OCR…"],"semantic":"…","usage":"…","register":"…","examples":["…"]} ],
 "grammar_points": [ {"pattern":"被视为","text_sentence":"…","explanation":"【解释】…","examples":["…"],"link":"…","exercises":["…"],"page":115} ],
 "exercises": [ {"kind":"fill|true_false|multiple_choice|discussion","page":120,"instruction":"…","items":["…"]} ],
 "unreadable": ["liệt kê chỗ KHÔNG đọc được / không chắc, kèm trang"]
}
```
Quy tắc vocab (RẤT QUAN TRỌNG):
- Lấy đủ MỌI từ trong các bảng từ vựng của bài (đánh số 1..n). Kiểm tra số thứ tự liên tục; OCR có thể sót/nhầm dòng (VD "l心" = 鹿 lù).
- `pinyin`: có dấu thanh đúng như sách in (nhìn ảnh). Có thể dùng `pypinyin` (Style.TONE) làm bản nháp rồi đối chiếu với pinyin không dấu OCR + ảnh; chữ đa âm/qinhsheng phải theo sách.
- `pos`: 名 动 形 副 连 量 拟声 … như sách (có thể rỗng nếu sách không ghi; đừng bịa).
- `related`: từ trong ngoặc kiểu （古怪——奇怪）→ đây là cặp gần nghĩa PDF liệt kê. Ghi từ còn lại của cặp (so với hanzi hiện tại). Ghi cặp là đồng nghĩa/gần nghĩa.
- `meaning_vi`: nghĩa tiếng Việt NGẮN GỌN (kiểu từ điển, ≤ 8 từ), dịch sát `definition_zh`. Nếu ảnh/text layer trong PDF đã có chú thích tiếng Việt (file B trang 3, một vài chỗ trang 127–128 file A) → dùng đúng cái đó, `vi_source:"pdf"`. Còn lại tự dịch từ `definition_zh`, `vi_source:"translated"`; `needs_review:true` chỉ khi nghĩa trừu tượng/thành ngữ/nhiều nghĩa và bạn không chắc.
- Từ vựng trùng giữa các bài: vẫn để trong bài của nó.

## SẢN PHẨM 2 — `extract\content\lesson_<N>_seeds.json`  (câu hỏi tự soạn cho 5 dạng; dạng vocab do script tự sinh từ vocab ở trên)
Tối thiểu mỗi bài: synonym_antonym ≥ 10 (≥ 6 synonym + ≥ 2 antonym), explain ≥ 10, error_find ≥ 10, sentence_order ≥ 12, phrase_function ≥ 12. Nhiều hơn càng tốt nếu nội dung cho phép, nhưng ưu tiên ĐÚNG hơn NHIỀU. Mọi câu phải đúng ngữ pháp/ngữ nghĩa tiếng Trung chuẩn, không mơ hồ.

```
{
 "synonym_antonym": [ {"page":106,"target":"古怪","relation":"synonym"|"antonym","answer":"奇怪",
     "distractors":["…","…","…"],"explanation":"…tiếng Việt, ngắn…","source":"pdf|generated","needs_review":false} ],
 "explain": [ {"page":115,"prompt":"Giải thích ý nghĩa/cách dùng của「被视为」","referenceAnswer":"…tiếng Việt, 1–3 câu…",
     "acceptedKeywords":["bi","coi la","xem nhu", ...],"source":"pdf|generated","needs_review":false} ],
 "error_find": [ {"page":114,"template":"他{A}昨天{B}去了{C}北京{D}。","segments":["…","…","…","…"],"wrongIndex":2,
     "correction":"…(từ/cụm ĐÚNG thay cho segments[wrongIndex])","acceptedCorrections":["…","…"],
     "explanation":"…tiếng Việt: vì sao sai, quy tắc theo bài (nêu trang)…","source":"generated","needs_review":false} ],
 "sentence_order": [ {"page":106,"fragments_in_order":["…","…","…","…"],"translationVi":"…","source":"generated","needs_review":false} ],
 "phrase_function": [ {"page":106,"sentence":"…câu nguyên văn…","targetPhrase":"…(chuỗi con CHÍNH XÁC của sentence)…",
     "answer":"Trạng ngữ (状语)","distractors":["…","…","…"],"explanation":"…","source":"generated","needs_review":false} ]
}
```
### Quy ước từng dạng
**synonym_antonym**: `target`/`answer`/`distractors` là TỪ TIẾNG TRUNG. Ưu tiên cặp gần nghĩa mà PDF nêu (dạng （A——B) ở bảng từ vựng, các mục 答疑解惑 "A——B", mục 【链接】). 3 đáp án nhiễu cùng trường nghĩa/cùng từ loại, nhưng KHÔNG được vô tình cũng là đồng nghĩa (hoặc trái nghĩa) của target. `antonym` chỉ dùng khi bạn chắc chắn là trái nghĩa phổ thông (ghi `generated`, `needs_review:true` nếu không từ PDF).
**explain**: hỏi về một từ/cụm/chữ khó hoặc cấu trúc (语言点 trong bài, sự khác nhau của cặp từ gần nghĩa ở 答疑解惑, chú thích văn hoá/thành ngữ). `referenceAnswer` viết tiếng Việt từ nội dung PDF (dịch/tóm tắt phần 【解释】/语义/用法/注释). `acceptedKeywords`: 4–8 từ khoá TIẾNG VIỆT KHÔNG DẤU, chữ thường (vd "ket qua", "dong tu") — người học gõ tiếng Việt; có thể kèm vài từ Hán ngắn. Chỉ chọn từ khoá thật sự mang ý chính.
**error_find**: `template` chứa đúng 4 chỗ `{A}{B}{C}{D}`, `segments` là 4 đoạn (từ/cụm) điền vào theo thứ tự A–D; đúng MỘT đoạn sai (`wrongIndex` 0–3). Câu đã sửa = template với segments[wrongIndex] thay bằng `correction`. Lỗi phải RÕ RÀNG, có căn cứ trong bài: dùng sai từ gần nghĩa (theo phần 语义/用法/搭配/语体 của 答疑解惑), lặp sai (VD 重叠 AABB/ABAB không được), sai cấu trúc 语言点 (VD “式” không thêm “的”), thiếu/thừa từ, sai vị trí trạng ngữ, v.v. KHÔNG dựng lỗi mơ hồ mà người bản ngữ có thể chấp nhận. `acceptedCorrections`: mọi cách sửa chấp nhận được (gồm cả `correction`), 1–4 mục, chữ Hán (bỏ dấu câu).
**sentence_order**: lấy câu (hoặc vế câu) NGUYÊN VĂN trong bài (hoặc ví dụ 【举例】), tách thành 3–5 mảnh theo ranh giới ngữ pháp tự nhiên (mỗi mảnh ≥ 1 từ có nghĩa), liệt kê theo thứ tự ĐÚNG. Trật tự phải duy nhất hợp lý (tránh câu có nhiều cách sắp đúng). Script sẽ tự xáo, gắn nhãn A–E, sinh 4 phương án, sinh pinyin. `translationVi`: dịch tiếng Việt tự nhiên của cả câu. Không dùng dấu câu cuối trong mảnh trừ khi cần (bỏ dấu câu ở các mảnh; script không thêm).
**phrase_function**: câu nguyên văn trong bài/ví dụ. `targetPhrase` là chuỗi con chính xác. `answer` và `distractors` CHỈ lấy từ danh sách chuẩn dưới đây (chép đúng từng ký tự):
  - "Chủ ngữ (主语)"  - "Vị ngữ (谓语)"  - "Tân ngữ (宾语)"  - "Định ngữ (定语)"  - "Trạng ngữ (状语)"
  - "Bổ ngữ kết quả (结果补语)"  - "Bổ ngữ xu hướng (趋向补语)"  - "Bổ ngữ trạng thái (状态补语)"  - "Bổ ngữ khả năng (可能补语)"  - "Bổ ngữ số lượng (数量补语)"
  Chức năng phải đúng 100% theo ngữ pháp tiếng Trung chuẩn; 3 đáp án nhiễu phải chắc chắn SAI và phải khác nhau (ưu tiên nhiễu hợp lý: ví dụ nếu đáp án là Trạng ngữ thì có Định ngữ, Bổ ngữ…). Cụm không nên mơ hồ (tránh cụm có nhiều cách phân tích).

## Sau khi làm xong
1. Chạy kiểm tra nhanh bằng Python: JSON đọc được, đủ số lượng tối thiểu, `targetPhrase in sentence`, `template` có đủ 4 chỗ, mọi `distractors` khác `answer`, v.v.
2. Báo cáo ngắn gọn cho agent mẹ (qua tin nhắn): số từ vựng, số câu mỗi dạng, những chỗ không đọc được / cần review, các trang bạn phải sửa OCR nhiều. KHÔNG dán toàn bộ nội dung vào báo cáo.
