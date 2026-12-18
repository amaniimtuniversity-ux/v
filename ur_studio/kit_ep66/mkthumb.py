#!/usr/bin/env python3
"""EP66 thumbnail 1280x720 — English, Vikram on the Moon right."""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import brand as B

W, H = 1280, 720
canv = B.bg_base(W, H, seed=31)

st = Image.open('/home/user/.cache/ep66/plate/ch3_stereo.jpg').convert('RGB')
w0, h0 = st.size
# the lander sits centre-left of the plate; take the wider scene
pw = int(w0 * 0.78); ph = int(pw * H / (W * 0.54))
left = int(w0 * 0.10); top = max(0, int(h0 * 0.5) - ph // 2)
st = st.crop((left, top, min(w0, left + pw), min(h0, top + ph)))
st = st.resize((int(W * 0.54), H), Image.LANCZOS)
st = ImageEnhance.Brightness(st).enhance(1.25)
st = ImageEnhance.Contrast(st).enhance(1.12)
st = st.filter(ImageFilter.GaussianBlur(0.4))
canv.paste(st, (W - st.width, 0))

seam = Image.new('L', (W, H), 0)
sdr = ImageDraw.Draw(seam)
x0 = W - st.width
for x in range(max(0, x0 - 60), min(W, x0 + 150)):
    sdr.line([(x, 0), (x, H)], fill=int(242 * (1 - (x - (x0 - 60)) / 210)))
canv = Image.composite(Image.new('RGB', (W, H), (5, 9, 20)), canv, seam.filter(ImageFilter.GaussianBlur(10)))

sc = Image.new('L', (W, H), 0)
sd = ImageDraw.Draw(sc)
for x in range(W):
    sd.line([(x, 0), (x, H)], fill=int(247 * max(0.0, 1 - (x / (W * 0.70))) ** 1.05))
canv = Image.composite(Image.new('RGB', (W, H), (4, 8, 20)), canv, sc.filter(ImageFilter.GaussianBlur(8)))

d = ImageDraw.Draw(canv)
X = 70
d.rectangle((X, 82, X + 92, 88), fill=B.CYAN)
d.text((X, 100), 'CHANDRAYAAN-4', font=B.font(30), fill=B.CYAN)

d.text((X - 8, 146), 'BRINGING', font=B.font(96), fill=B.WHITE)
d.text((X - 8, 246), 'THE MOON', font=B.font(96), fill=B.PEACH)
d.text((X - 8, 346), 'BACK', font=B.font(96), fill=B.WHITE)

d.text((X + 4, 470), 'Two rockets. One docking.', font=B.font(30, bold=False), fill=B.MUTED)
d.rectangle((X, 522, X + 300, 528), fill=B.CYAN)
d.text((X - 2, 544), '3 kg · 2028', font=B.font(58), fill=B.CYAN)
d.text((X + 4, 656), 'UNSEEN REALITY', font=B.font(22), fill=B.MUTED)

B.paste_logo(canv, 96, 26, opacity=0.95, disc=True)
canv = B.vignette(canv, 0.30)
canv.save('/home/user/ep66_thumbnail.jpg', quality=93)
print('ep66_thumbnail.jpg', canv.size)
