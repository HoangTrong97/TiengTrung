import sys, warnings, os
warnings.filterwarnings("ignore")
import pymupdf
sys.stdout.reconfigure(encoding="utf-8")
FILES = {"A": r"C:\Users\Trong\Downloads\Han ngu Boya CC1.pdf",
         "B": r"C:\Users\Trong\Downloads\Han ngu Boya CC1 (1).pdf"}
OUT = r"D:\boya-cc1-quiz\data\raw\pages"
os.makedirs(OUT, exist_ok=True)
for k, f in FILES.items():
    d = pymupdf.open(f)
    for i, p in enumerate(d):
        out = os.path.join(OUT, f"{k}_{i+1:03d}.png")
        if os.path.exists(out):
            continue
        pix = p.get_pixmap(dpi=130)
        pix.save(out)
    print(k, len(d), d[0].rect)
