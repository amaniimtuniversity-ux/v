#!/usr/bin/env python3
"""EP64 thumbnail 1280x720 — number + 3 words. Moon right, text left."""
from PIL import Image, ImageDraw, ImageFilter
import brand as B

W, H = 1280, 720
canv = B.bg_base(W, H, seed=17)

# --- right: the Moon, sharp and big --------------------------------------
mo = Image.open('/home/user/.cache/ep64/plate/moon.jpg').convert('RGB')
# plate is 2800x1575 with a scrim; take the upper-left clean region
mo = mo.crop((0, 0, 1750, 1575))
w0, h0 = mo.size
cw = int(w0 * 0.52); ch = int(cw * H / (W * 0.50))
left = int(w0 * 0.36); top = max(0, int(h0 * 0.06))
mo = mo.crop((left, top, left + cw, top + ch)).resize((int(W * 0.50), H), Image.LANCZOS)
from PIL import ImageEnhance
mo = ImageEnhance.Brightness(mo).enhance(1.22)
mo = ImageEnhance.Contrast(mo).enhance(1.08)
mo = mo.filter(ImageFilter.GaussianBlur(0.5))
canv.paste(mo, (W - mo.width, 0))

# soften the seam
seam = Image.new('L', (W, H), 0)
sdr = ImageDraw.Draw(seam)
x0 = W - mo.width
for x in range(max(0, x0 - 40), min(W, x0 + 160)):
    sdr.line([(x, 0), (x, H)], fill=int(238 * (1 - (x - (x0 - 40)) / 200)))
canv = Image.composite(Image.new('RGB', (W, H), (5, 9, 20)), canv, seam.filter(ImageFilter.GaussianBlur(11)))

# --- scrim ---------------------------------------------------------------
sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    sd.line([(x, 0), (x, H)], fill=int(248 * max(0.0, 1 - (x / (W * 0.74))) ** 1.05))
canv = Image.composite(Image.new('RGB', (W, H), (4, 8, 20)), canv, sc.filter(ImageFilter.GaussianBlur(8)))

d = ImageDraw.Draw(canv)
X = 72

d.rectangle((X, 84, X + 92, 90), fill=B.CYAN)
d.text((X, 102), 'ASTEROID 2024 YR4', font=B.font(28), fill=B.CYAN)

# the number is the story: 3.1% -> 0
d.text((X - 8, 146), '3.1%', font=B.font(150), fill=B.WHITE)
d.text((X + 8, 330), 'PHIR NISHANA', font=B.font(52), fill=B.MUTED)
d.text((X - 8, 392), 'CHAAND', font=B.font(124), fill=B.PEACH)

d.rectangle((X, 552, X + 300, 558), fill=B.CYAN)
d.text((X - 2, 572), '22 DEC 2032', font=B.font(62), fill=B.CYAN)
d.text((X + 4, 660), 'DO KHATRE  \u00b7  EK PATHHAR', font=B.font(24), fill=B.MUTED)

B.paste_logo(canv, 96, 26, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.30)
canv.save('/home/user/ep64_thumbnail.jpg', quality=93)
print('ep64_thumbnail.jpg', canv.size)
