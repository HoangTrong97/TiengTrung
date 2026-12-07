"""OCR toàn bộ 2 PDF (bản scan) bằng RapidOCR (PaddleOCR ONNX, chạy offline).
Kết quả: data/raw/ocr/<A|B>_<trang>.txt  (các dòng đã gom theo hàng, cột cách nhau bằng TAB)
         data/raw/ocr_all.json
"""
import sys, os, json, unicodedata, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pymupdf
from rapidocr_onnxruntime import RapidOCR

sys.stdout.reconfigure(encoding="utf-8")
FILES = {"A": r"C:\Users\Trong\Downloads\Han ngu Boya CC1.pdf",
         "B": r"C:\Users\Trong\Downloads\Han ngu Boya CC1 (1).pdf"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "raw", "ocr")
os.makedirs(OUT, exist_ok=True)
ocr = RapidOCR()


def group_rows(res):
    items = []
    for box, text, conf in res:
        ys = [p[1] for p in box]; xs = [p[0] for p in box]
        items.append(dict(x=min(xs), x2=max(xs), y=sum(ys) / 4, h=max(ys) - min(ys), t=text, c=float(conf)))
    items.sort(key=lambda i: i["y"])
    rows = []
    for it in items:
        if rows and abs(rows[-1][0]["y"] - it["y"]) < max(12, it["h"] * 0.5):
            rows[-1].append(it)
        else:
            rows.append([it])
    lines = []
    for r in rows:
        r.sort(key=lambda i: i["x"])
        lines.append("\t".join(unicodedata.normalize("NFC", i["t"]) for i in r))
    return lines, items


def main():
    allres = {}
    for k, f in FILES.items():
        d = pymupdf.open(f)
        for i, p in enumerate(d):
            name = f"{k}_{i+1:03d}"
            out = os.path.join(OUT, name + ".txt")
            if os.path.exists(out):
                continue
            pix = p.get_pixmap(dpi=200)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
            if pix.n == 4:
                img = img[:, :, :3]
            res, _ = ocr(img)
            lines, items = group_rows(res or [])
            with open(out, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines))
            print(name, len(lines), "lines", flush=True)


if __name__ == "__main__":
    main()
