import sys, unicodedata, warnings
warnings.filterwarnings("ignore")
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
FILES = [r"C:\Users\Trong\Downloads\Han ngu Boya CC1.pdf",
         r"C:\Users\Trong\Downloads\Han ngu Boya CC1 (1).pdf"]
for f in FILES:
    d = pymupdf.open(f)
    print("=" * 80)
    print(f, "pages:", len(d), "meta:", d.metadata)
    with_text = 0
    for i, p in enumerate(d):
        t = p.get_text()
        if len(t.strip()) > 30:
            with_text += 1
    print("pages with text layer:", with_text, "/", len(d))
    imgs = sum(len(p.get_images()) for p in d)
    print("images:", imgs)
    for i in [0, 1, 2, 5, 10, len(d) // 2]:
        if i < len(d):
            t = unicodedata.normalize("NFC", d[i].get_text())
            print(f"--- page {i+1} ---")
            print(t[:700])
