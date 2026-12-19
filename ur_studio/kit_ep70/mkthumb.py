#!/usr/bin/env python3
"""EP70 thumbnail 1280x720 — 1913 portrait right, type left."""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import sys
sys.path.insert(0, '/home/user/ur_studio')
import brand as B

W, H = 1280, 720
canv = B.bg_base(W, H, seed=23)

src = Image.open('raw/ramanujan1.jpg').convert('RGB')
w0, h0 = src.size
pw = int(W * 0.46)
ch = int(w0 * H / pw)
if ch <= h0:
    top = int((h0 - ch) * 0.06)          # landscape window, keep the head
    box = (0, top, w0, top + ch)
else:
    cw = int(h0 * pw / H)
    left = int((w0 - cw) * 0.5)
    box = (left, 0, left + cw, h0)
img = src.crop(box).resize((pw, H), Image.LANCZOS)
img = ImageEnhance.Brightness(img).enhance(1.16)
img = ImageEnhance.Contrast(img).enhance(1.10)
img = img.filter(ImageFilter.UnsharpMask(radius=1.5, percent=55, threshold=3))
canv.paste(img, (W - pw, 0))

seam = Image.new('L', (W, H), 0)
sdr = ImageDraw.Draw(seam)
x0 = W - pw
for x in range(x0, min(W, x0 + 170)):
    sdr.line([(x, 0), (x, H)], fill=int(240 * (1 - (x - x0) / 170)))
canv = Image.composite(Image.new('RGB', (W, H), (5, 8, 18)), canv, seam.filter(ImageFilter.GaussianBlur(10)))

sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    v = int(248 * max(0.0, 1 - (x / (W * 0.72))) ** 1.05)
    sd.line([(x, 0), (x, H)], fill=v)
canv = Image.composite(Image.new('RGB', (W, H), (4, 7, 18)), canv, sc.filter(ImageFilter.GaussianBlur(8)))

d = ImageDraw.Draw(canv)
X = 70
d.rectangle((X, 84, X + 92, 90), fill=B.CYAN)
d.text((X, 104), 'MADRAS, 1913', font=B.font(30), fill=B.CYAN)

d.text((X - 6, 146), 'A CLERK', font=B.font(104), fill=B.WHITE)
d.text((X - 6, 262), 'WROTE TO', font=B.font(100), fill=B.PEACH)
d.text((X - 6, 376), 'CAMBRIDGE', font=B.font(88), fill=B.WHITE)

d.text((X, 496), '120 theorems. No proofs.', font=B.font(34, bold=False), fill=B.MUTED)
d.rectangle((X, 548, X + 230, 554), fill=B.CYAN)
d.text((X - 2, 570), 'RAMANUJAN', font=B.font(58), fill=B.CYAN)
d.text((X + 4, 650), 'UNSEEN REALITY  \u00b7  EPISODE 70', font=B.font(24), fill=B.MUTED)

B.paste_logo(canv, 96, 20, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.30)
canv.save('/home/user/ep70_thumbnail.jpg', quality=93)
print('ep70_thumbnail.jpg', canv.size)
