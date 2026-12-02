"""Convert site images to WebP.

    python scripts/to_webp.py assets/images/news/new-photo.jpg [more files...] [--max-width 1280] [--quality 84]

Writes a .webp beside each file (the original is left for you to delete or
keep out of the repo), flattens transparency onto white, and downsizes
anything wider than --max-width. Needs Pillow: pip install pillow.
Content images (news, research, members, publication figures) ship as WebP;
logos and the share image stay PNG.
"""
import argparse, os, sys
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+")
ap.add_argument("--max-width", type=int, default=1280)
ap.add_argument("--quality", type=int, default=84)
a = ap.parse_args()

for src in a.files:
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        if im.getchannel("A").getextrema()[0] == 255:
            im = im.convert("RGB")
        else:
            bg = Image.new("RGB", im.size, (255, 255, 255)); bg.paste(im, mask=im.getchannel("A")); im = bg
    else:
        im = im.convert("RGB")
    if im.width > a.max_width:
        im = im.resize((a.max_width, round(im.height * a.max_width / im.width)), Image.LANCZOS)
    dst = os.path.splitext(src)[0] + ".webp"
    im.save(dst, "WEBP", quality=a.quality, method=6)
    print(f"{os.path.getsize(src):>8} -> {os.path.getsize(dst):>7} bytes  {im.width}x{im.height}  {dst}")
