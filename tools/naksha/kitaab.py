"""python kitaab.py PICTURES TARGET   the sheets as light pictures (256 colours) and all of them in one PDF. Needs Pillow and img2pdf."""
import sys, os, glob, io
import img2pdf
from PIL import Image

src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); out = []
for f in sorted(glob.glob(src + "/*.png")):
    n = os.path.basename(f); im = Image.open(f).convert("RGB"); q = im.quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=1, dither=Image.Dither.NONE); q.save(f"{dst}/{n}", optimize=True); out.append(f"{dst}/{n}"); print(n, im.size, os.path.getsize(f) // 1024, "->", os.path.getsize(f"{dst}/{n}") // 1024, "KB")
W = 842  # every page equally wide, so a phone fills the screen with it
def layout(w, h, dpi): k = W / w; return W, h * k, W, h * k
open(f"{dst}/2-15_AM_naksha.pdf", "wb").write(img2pdf.convert(out, layout_fun=layout)); print("PDF", os.path.getsize(f"{dst}/2-15_AM_naksha.pdf") // 1024, "KB,", len(out), "pages")
