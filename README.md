# Luyện tập Hán ngữ Boya CC1 (高级飞翔篇 I) — Web App Offline

Ứng dụng web chạy **hoàn toàn offline** trên máy cá nhân để luyện tập tiếng Trung dựa trên giáo trình **Boya Chinese Cao cấp 1 (高级飞翔篇 I)**, với đủ 6 dạng bài tập:

1. **Từ vựng (`vocab`)**: hiển thị chữ Hán lớn, bật/tắt pinyin, 4 đáp án tiếng Việt gần nghĩa.
2. **Đồng nghĩa / trái nghĩa (`synonym_antonym`)**: 4 đáp án tiếng Trung cùng trường nghĩa + giải thích.
3. **Giải thích cụm từ (`explain`)**: ô gõ tiếng Việt, chấm tự động theo từ khoá (≥ 60%), kèm nút tự chấm Đúng/Sai.
4. **Tìm lỗi sai (`error_find`)**: chọn phần sai (A/B/C/D) và điền từ thay thế, chấm riêng 2 phần.
5. **Sắp xếp câu (`sentence_order`)**: chọn thứ tự đúng của các mảnh câu, hiện câu hoàn chỉnh + pinyin + nghĩa.
6. **Chức năng cụm từ (`phrase_function`)**: xác định thành phần câu của cụm được tô sáng.

## Cách chạy ứng dụng

### Cách 1: Mở trực tiếp (nhanh nhất)
Nháy đúp vào file `index.html` để mở bằng trình duyệt (Chrome, Edge, Firefox...). Nhờ file `data/questions.js`, ứng dụng chạy trực tiếp qua `file://` mà không bị lỗi CORS và không cần mạng.

### Cách 2: Chạy qua local server (khuyên dùng)
Nháy đúp vào `start.bat` (hoặc chạy trong PowerShell):
```powershell
cd D:\boya-cc1-quiz
py -m http.server 8000
```
Sau đó mở trình duyệt tại http://localhost:8000.

## Cấu trúc thư mục

```text
boya-cc1-quiz/
  extract/
    inspect_pdfs.py         # Kiểm tra cấu trúc PDF nguồn
    render_pages.py         # Xuất ảnh trang PDF để đối chiếu OCR
    extract_textlayer.py    # Trích lớp chữ có sẵn (chú thích tiếng Việt)
    ocr_pdfs.py             # Chạy RapidOCR (offline) trên 82 trang scan
    merge_ocr.py            # Gộp OCR thành book_A.txt, book_B.txt
    build_questions.py      # Sinh data/questions.json và data/questions.js
    content/                # File seed từng bài (lesson_*_seeds.json)
  data/
    raw/                    # Dữ liệu trích xuất thô (lesson_*.json, OCR, ảnh)
    questions.json          # Bộ câu hỏi chuẩn JSON (UTF-8)
    questions.js            # Bản JS (window.QUESTIONS) để mở file://
  css/style.css             # Giao diện sáng/tối, responsive
  js/                       # util.js, storage.js, grading.js, app.js
  index.html                # Trang ứng dụng chính
  validate.py               # Kiểm tra chất lượng dữ liệu
  start.bat                 # Khởi động server local và mở trình duyệt
```

## Cách thêm hoặc sửa câu hỏi mới

1. **Sửa từ vựng hoặc bổ sung bài mới**: chỉnh `data/raw/lesson_<N>.json` (thêm mục vào `vocab`) và `extract/content/lesson_<N>_seeds.json` (thêm câu vào 5 dạng còn lại).
2. **Dựng lại bộ câu hỏi**:
   ```powershell
   cd D:\boya-cc1-quiz
   py extract\build_questions.py
   ```
3. **Kiểm tra chất lượng**:
   ```powershell
   py validate.py
   ```
   Script sẽ báo lỗi nếu có câu thiếu trường, trùng đáp án, sai ký tự Unicode hoặc lỗi font.

## Phím tắt khi làm bài
- `1`–`4` hoặc `A`–`D`: chọn đáp án.
- `Enter`: kiểm tra / sang câu tiếp theo (trong ô giải thích: `Ctrl+Enter` để kiểm tra).
