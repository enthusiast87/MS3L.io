"""Regenerate the share image, assets/images/logo/ms3l-og.png (1200x630).

    python scripts/make_og_image.py

The lockup on white with the institution line and the CI gradient as a base
bar. It is the og:image / twitter:image for every page (set once in
_layouts/default.html), so re-run this if the lockup or the palette changes.
Needs Pillow and the Pretendard font (the type the slide template uses);
falls back to Segoe UI if Pretendard is not installed.
"""
import os
from PIL import Image, ImageDraw, ImageFont

def font(size):
    for d in (os.environ.get("LOCALAPPDATA", "") + "/Microsoft/Windows/Fonts", "C:/Windows/Fonts"):
        for name in ("Pretendard-Medium.ttf", "segoeui.ttf"):
            p = f"{d}/{name}"
            if os.path.exists(p): return ImageFont.truetype(p, size)
    raise SystemExit("no usable font found")

W, H = 1200, 630
im = Image.new("RGB", (W, H), "#ffffff")
d = ImageDraw.Draw(im)

lock = Image.open("assets/images/logo/ms3l-lockup-horizontal.png").convert("RGB")
lw = 1000; lh = round(lock.height * lw / lock.width)
lock = lock.resize((lw, lh), Image.LANCZOS)
im.paste(lock, ((W - lw) // 2, 190))

f = font(30)
txt = "Korea Research Institute of Chemical Technology"
d.text(((W - d.textlength(txt, font=f)) / 2, 190 + lh + 54), txt, font=f, fill="#4f6478")

# --ms3l-gradient: KRICT blue -> light blue at 45% -> teal
c0, c1, c2 = (0x00, 0x75, 0xC2), (0x00, 0x99, 0xD9), (0x00, 0xAD, 0xA9)
def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
for x in range(W):
    t = x / (W - 1)
    c = lerp(c0, c1, t / 0.45) if t < 0.45 else lerp(c1, c2, (t - 0.45) / 0.55)
    d.line([(x, H - 16), (x, H)], fill=c)

out = "assets/images/logo/ms3l-og.png"
im.save(out, "PNG", optimize=True)
print(out, os.path.getsize(out), "bytes")
