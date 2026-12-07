"""Trích text layer (bản dịch tiếng Việt chồng lên trang scan) kèm tọa độ."""
import sys, os, json, unicodedata, warnings
warnings.filterwarnings("ignore")
import pymupdf
sys.stdout.reconfigure(encoding="utf-8")
FILES = {"A": r"C:\Users\Trong\Downloads\Han ngu Boya CC1.pdf",
         "B": r"C:\Users\Trong\Downloads\Han ngu Boya CC1 (1).pdf"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = {}
for k, f in FILES.items():
    d = pymupdf.open(f)
    for i, p in enumerate(d):
        spans = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                if t:
                    x0, y0, x1, y1 = l["bbox"]
                    spans.append({"t": unicodedata.normalize("NFC", t), "x": round(x0, 1), "y": round((y0 + y1) / 2, 1)})
        if spans:
            res[f"{k}_{i+1:03d}"] = spans
os.makedirs(os.path.join(ROOT, "data", "raw"), exist_ok=True)
with open(os.path.join(ROOT, "data", "raw", "textlayer.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
for k, v in res.items():
    print(k, len(v), " | ".join(s["t"] for s in v[:6]))
