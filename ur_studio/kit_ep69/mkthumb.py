#!/usr/bin/env python3
"""EP69 thumbnail 1280x720 — full-bleed Bharati, left scrim, brand type."""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import sys
sys.path.insert(0, '/home/user/ur_studio')
import brand as B

W, H = 1280, 720
src = Image.open('raw/bharati.jpg').convert('RGB')
w0, h0 = src.size

# cover-crop to 16:9, keeping the station building and the northern sky
tw = w0; th = int(w0 * H / W)
if th > h0:
    th = h0; tw = int(h0 * W / H)
top = max(0, int((h0 - th) * 0.42))
left = max(0, int((w0 - tw) * 0.5))
img = src.crop((left, top, left + tw, top + th)).resize((W, H), Image.LANCZOS)
img = img.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=3))
img = ImageEnhance.Color(img).enhance(1.06)
img = ImageEnhance.Contrast(img).enhance(1.08)

canv = img
sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    v = int(250 * max(0.0, 1 - (x / (W * 0.70))) ** 1.15)
    sd.line([(x, 0), (x, H)], fill=v)
canv = Image.composite(Image.new('RGB', (W, H), (4, 8, 20)), canv, sc.filter(ImageFilter.GaussianBlur(9)))
# top and bottom weighting so type never sits on bright snow
gb = Image.new('L', (W, H), 0)
gd = ImageDraw.Draw(gb)
for y in range(int(H * 0.62), H):
    t = max(0.0, (y - H * 0.62) / (H * 0.38))
    gd.line([(0, y), (W, y)], fill=int(150 * (t ** 1.4)))
canv = Image.composite(Image.new('RGB', (W, H), (4, 8, 20)), canv, gb.filter(ImageFilter.GaussianBlur(30)))

d = ImageDraw.Draw(canv)
X = 70
d.rectangle((X, 82, X + 92, 88), fill=B.CYAN)
d.text((X, 102), 'ANTARCTICA', font=B.font(30), fill=B.CYAN)

d.text((X - 6, 142), 'INDIA BUILT', font=B.font(96), fill=B.WHITE)
d.text((X - 6, 244), 'A CITY OF', font=B.font(96), fill=B.PEACH)
d.text((X - 6, 346), 'CONTAINERS', font=B.font(96), fill=B.WHITE)

d.text((X, 470), '134 shipping containers. 127 days.', font=B.font(34, bold=False), fill=B.MUTED)
d.rectangle((X, 522, X + 260, 528), fill=B.CYAN)
d.text((X - 2, 544), 'BHARATI', font=B.font(64), fill=B.CYAN)
d.text((X + 4, 626), 'UNSEEN REALITY  \u00b7  EPISODE 69', font=B.font(24), fill=B.MUTED)

B.paste_logo(canv, 96, 20, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.34)
canv.save('/home/user/ep69_thumbnail.jpg', quality=93)
print('ep69_thumbnail.jpg', canv.size)
