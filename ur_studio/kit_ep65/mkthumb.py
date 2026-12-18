#!/usr/bin/env python3
"""EP65 thumbnail 1280x720 — English text, manuscript right."""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import brand as B

W, H = 1280, 720
canv = B.bg_base(W, H, seed=23)

# right: the manuscript page (bright paper on dark ground)
ms = Image.open('/home/user/.cache/ep65/plate/bss_manuscript.jpg').convert('RGB')
# plate is a letterboxed doc; crop the page itself from the centre
w0, h0 = ms.size
pw = int(w0 * 0.40); ph = int(pw * H / (W * 0.44))
left = int(w0 * 0.30); top = max(0, int(h0 * 0.5) - ph // 2)
ms = ms.crop((left, top, left + pw, min(h0, top + ph)))
ms = ms.resize((int(W * 0.44), H), Image.LANCZOS)
ms = ImageEnhance.Brightness(ms).enhance(1.10)
ms = ImageEnhance.Contrast(ms).enhance(1.12)
ms = ms.filter(ImageFilter.GaussianBlur(0.4))
canv.paste(ms, (W - ms.width, 0))

seam = Image.new('L', (W, H), 0)
sdr = ImageDraw.Draw(seam)
x0 = W - ms.width
for x in range(max(0, x0 - 60), min(W, x0 + 150)):
    sdr.line([(x, 0), (x, H)], fill=int(240 * (1 - (x - (x0 - 60)) / 210)))
canv = Image.composite(Image.new('RGB', (W, H), (5, 9, 20)), canv, seam.filter(ImageFilter.GaussianBlur(10)))

sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    sd.line([(x, 0), (x, H)], fill=int(247 * max(0.0, 1 - (x / (W * 0.72))) ** 1.05))
canv = Image.composite(Image.new('RGB', (W, H), (4, 8, 20)), canv, sc.filter(ImageFilter.GaussianBlur(8)))

d = ImageDraw.Draw(canv)
X = 72
d.rectangle((X, 84, X + 92, 90), fill=B.CYAN)
d.text((X, 102), 'INDIA, 628 CE', font=B.font(28), fill=B.CYAN)

d.text((X - 10, 140), 'ZERO', font=B.font(190), fill=B.WHITE)
d.text((X + 6, 362), 'BECAME A NUMBER', font=B.font(58), fill=B.PEACH)
d.text((X + 6, 444), 'Brahmagupta, chapter 18', font=B.font(30, bold=False), fill=B.MUTED)

d.rectangle((X, 522, X + 300, 528), fill=B.CYAN)
d.text((X - 2, 544), '3,000 YEARS OF "NO"', font=B.font(40), fill=B.CYAN)
d.text((X + 4, 660), 'UNSEEN REALITY', font=B.font(22), fill=B.MUTED)

B.paste_logo(canv, 96, 26, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.30)
canv.save('/home/user/ep65_thumbnail.jpg', quality=93)
print('ep65_thumbnail.jpg', canv.size)
