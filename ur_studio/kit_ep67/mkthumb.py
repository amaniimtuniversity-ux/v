#!/usr/bin/env python3
"""EP67 thumbnail 1280x720 — English, 1963 Nike-Apache at Thumba right."""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import brand as B

W, H = 1280, 720
canv = B.bg_base(W, H, seed=41)

src = Image.open('/home/user/.cache/ep67/raw/terls1.jpg').convert('RGB')
w0, h0 = src.size
# the rocket is centre-right of the frame; take the upper 3/4
panel_w = int(W * 0.52)
crop_h = int(w0 * H / panel_w)          # landscape window, full source width
top = max(0, min(h0 - crop_h, int(h0 * 0.16)))
src = src.crop((0, top, w0, top + crop_h))
src = src.resize((panel_w, H), Image.LANCZOS)
src = ImageEnhance.Brightness(src).enhance(1.12)
src = ImageEnhance.Contrast(src).enhance(1.18)
src = src.filter(ImageFilter.UnsharpMask(radius=1.4, percent=90, threshold=2))
canv.paste(src, (W - src.width, 0))

seam = Image.new('L', (W, H), 0)
sdr = ImageDraw.Draw(seam)
x0 = W - src.width
for x in range(max(0, x0 - 60), min(W, x0 + 150)):
    sdr.line([(x, 0), (x, H)], fill=int(240 * (1 - (x - (x0 - 60)) / 210)))
canv = Image.composite(Image.new('RGB', (W, H), (5, 9, 20)), canv, seam.filter(ImageFilter.GaussianBlur(10)))

sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    sd.line([(x, 0), (x, H)], fill=int(248 * max(0.0, 1 - (x / (W * 0.70))) ** 1.05))
canv = Image.composite(Image.new('RGB', (W, H), (4, 8, 20)), canv, sc.filter(ImageFilter.GaussianBlur(8)))

d = ImageDraw.Draw(canv)
X = 70
d.rectangle((X, 82, X + 92, 88), fill=B.CYAN)
d.text((X, 100), 'THUMBA, 1963', font=B.font(30), fill=B.CYAN)

d.text((X - 8, 146), "INDIA'S", font=B.font(92), fill=B.WHITE)
d.text((X - 8, 244), 'FIRST', font=B.font(112), fill=B.PEACH)
d.text((X - 8, 360), 'ROCKET', font=B.font(112), fill=B.WHITE)

d.text((X + 4, 490), 'Launched from a church.', font=B.font(32, bold=False), fill=B.MUTED)
d.rectangle((X, 540, X + 300, 546), fill=B.CYAN)
d.text((X - 2, 562), 'BY BICYCLE', font=B.font(56), fill=B.CYAN)
d.text((X + 4, 660), 'UNSEEN REALITY', font=B.font(22), fill=B.MUTED)

B.paste_logo(canv, 96, 26, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.32)
canv.save('/home/user/ep67_thumbnail.jpg', quality=93)
print('ep67_thumbnail.jpg', canv.size)
