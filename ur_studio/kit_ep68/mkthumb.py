#!/usr/bin/env python3
"""EP68 thumbnail 1280x720 — 1859 / 2026 on the left, the 2026 flare right."""
from PIL import Image, ImageDraw, ImageFilter
import sys
sys.path.insert(0, '/home/user/ur_studio')
import brand as B

W, H = 1280, 720
canv = B.bg_base(W, H, seed=17)

src = Image.open('raw/flare2026.jpg').convert('RGB')
w0, h0 = src.size
pw = int(W * 0.52)
ch = int(w0 * H / pw)
top = max(0, min(h0 - ch, int(h0 * 0.10)))
src = src.crop((int(w0*0.06), top, int(w0*0.97), top + ch)).resize((pw, H), Image.LANCZOS)
src = src.filter(ImageFilter.UnsharpMask(radius=1.5, percent=55, threshold=3))
canv.paste(src, (W - pw, 0))

seam = Image.new('L', (W, H), 0)
sdr = ImageDraw.Draw(seam)
x0 = W - pw
for x in range(x0, min(W, x0 + 170)):
    sdr.line([(x, 0), (x, H)], fill=int(240 * (1 - (x - x0) / 170)))
canv = Image.composite(Image.new('RGB', (W, H), (5, 8, 18)), canv, seam.filter(ImageFilter.GaussianBlur(10)))

sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    v = int(248 * max(0.0, 1 - (x / (W * 0.74))) ** 1.05)
    sd.line([(x, 0), (x, H)], fill=v)
canv = Image.composite(Image.new('RGB', (W, H), (4, 7, 18)), canv, sc.filter(ImageFilter.GaussianBlur(8)))

d = ImageDraw.Draw(canv)
X = 70
d.rectangle((X, 84, X + 92, 90), fill=B.CYAN)
d.text((X, 104), 'SOLAR STORM', font=B.font(30), fill=B.CYAN)

d.text((X - 6, 146), 'THE SUN', font=B.font(120), fill=B.WHITE)
d.text((X - 6, 272), 'TURNED OFF', font=B.font(84), fill=B.PEACH)
d.text((X - 6, 368), 'A COUNTRY', font=B.font(96), fill=B.WHITE)

d.text((X, 492), '1989, Quebec: 6 million in the dark', font=B.font(34, bold=False), fill=B.MUTED)
d.rectangle((X, 544, X + 260, 550), fill=B.CYAN)
d.text((X - 2, 566), '1859  \u00b7  2026', font=B.font(64), fill=B.CYAN)
d.text((X + 4, 648), 'UNSEEN REALITY  \u00b7  EPISODE 68', font=B.font(24), fill=B.MUTED)

B.paste_logo(canv, 96, 20, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.28)
canv.save('/home/user/ep68_thumbnail.jpg', quality=93)
print('ep68_thumbnail.jpg', canv.size)
