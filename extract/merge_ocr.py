"""Gộp OCR từng trang thành data/raw/book_A.txt, book_B.txt (có đánh dấu trang PDF + trang sách)."""
import os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OCR = os.path.join(ROOT, "data", "raw", "ocr")
for k, n, start in (("A", 62, 105), ("B", 20, 1)):
    out = []
    for i in range(1, n + 1):
        t = open(os.path.join(OCR, f"{k}_{i:03d}.txt"), encoding="utf-8").read()
        out.append(f"\n##### [{k}] PDF trang {i} = trang sách {start + i - 1} #####\n{t}")
    open(os.path.join(ROOT, "data", "raw", f"book_{k}.txt"), "w", encoding="utf-8").write("\n".join(out))
    print(k, "ok")
