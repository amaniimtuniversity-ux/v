#!/usr/bin/env python3
"""EP62 thumbnail, 1280x720 — manuscript band left, full Moon right, text column on dark."""
from PIL import Image, ImageDraw, ImageFilter
import brand as B

W, H = 1280, 720
canv = B.bg_base(W, H, seed=4)

# ---- left band: 1399 CE manuscript ----------------------------------------
ms = Image.open('/home/user/.cache/ep62/raw/varahamihira_ms.jpg').convert('RGB')
band = 246
sw = int(ms.height * (band / H))
x0 = int(ms.width * 0.28)
ms = ms.crop((x0, 0, x0 + sw, ms.height)).resize((band, H), Image.LANCZOS)
ms = ms.filter(ImageFilter.GaussianBlur(0.5))
canv.paste(ms, (0, 0))
bsc = Image.new('L', (band, H), 0)
bd = ImageDraw.Draw(bsc)
for x in range(band):
    bd.line([(x, 0), (x, H)], fill=int(152 + 88 * (x / band)))
canv.paste(Image.new('RGB', (band, H), (5, 10, 22)), (0, 0), bsc.filter(ImageFilter.GaussianBlur(3)))

# ---- right: the Moon, round, pushed to the edge ---------------------------
mo = Image.open('/home/user/.cache/ep62/raw/fullmoon.jpg').convert('RGB')
w0, h0 = mo.size
sq = min(w0, h0)
mo = mo.crop(((w0 - sq) // 2, (h0 - sq) // 2, (w0 + sq) // 2, (h0 + sq) // 2))
side = int(H * 0.94)
mo = mo.resize((side, side), Image.LANCZOS)
mask = Image.new('L', (side, side), 0)
ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(1.4))
cx, cy = int(W * 0.905), int(H * 0.44)

gd = Image.new('L', (W, H), 0)
ImageDraw.Draw(gd).ellipse((cx - side // 2 - 40, cy - side // 2 - 40,
                            cx + side // 2 + 40, cy + side // 2 + 40), fill=120)
gd = gd.filter(ImageFilter.GaussianBlur(46))
canv = Image.composite(Image.new('RGB', (W, H), (34, 46, 68)), canv, gd)
canv.paste(mo, (cx - side // 2, cy - side // 2), mask)

# ---- scrim: text owns everything left of ~72% -----------------------------
sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    v = int(242 * max(0.0, 1 - (x / (W * 0.74))) ** 1.05)
    sd.line([(x, 0), (x, H)], fill=v)
canv = Image.composite(Image.new('RGB', (W, H), (4, 8, 20)), canv, sc.filter(ImageFilter.GaussianBlur(8)))

d = ImageDraw.Draw(canv)
X = 296

d.rectangle((X, 92, X + 92, 98), fill=B.CYAN)
d.text((X, 112), 'UNSEEN REALITY  \u2022  HISTORY OF ASTRONOMY', font=B.font(26), fill=B.CYAN)

d.text((X - 4, 156), 'ARYABHATA', font=B.font(88), fill=B.WHITE)
d.text((X - 4, 262), 'SAID THE', font=B.font(60), fill=B.PEACH)
d.text((X - 4, 330), 'EARTH TURNS.', font=B.font(60), fill=B.PEACH)

d.text((X, 434), '499 CE  \u00b7  121 VERSES', font=B.font(33), fill=B.MUTED)
d.text((X, 482), 'NO TELESCOPE  \u00b7  NO CLOCKS', font=B.font(33), fill=B.MUTED)

d.text((X - 2, 556), '23 h 56 m 4.1 s', font=B.font(52), fill=B.CYAN)
d.text((X, 620), 'HIS SIDEREAL DAY \u2014 MODERN VALUE 4.09 s',
       font=B.font(21), fill=B.MUTED)

B.paste_logo(canv, 100, 26, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.32)
canv.save('/home/user/ep62_thumbnail.jpg', quality=92)
print('ep62_thumbnail.jpg', canv.size)
