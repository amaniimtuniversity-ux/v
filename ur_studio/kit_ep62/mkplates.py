#!/usr/bin/env python3
"""EP62: turn accepted plates into 16:9 hero plates (2800x1575).

hero_layers() cover-crops whatever it gets to 16:9; composing the plate first
means the framing is chosen by eye (EP60 lesson).
"""
import os
from PIL import Image, ImageDraw, ImageFilter

SRC = '/home/user/.cache/ep62/raw'
OUT = '/home/user/.cache/ep62/plate'
os.makedirs(OUT, exist_ok=True)
TW, TH = 2800, 1575

CROPS = {
    # name: vertical anchor 0..1
    'mughal_astrolabe':  (0.50, None),
    'persian_astrolabe': (0.35, None),
    'fullmoon':          (0.50, None),
    'eclipse_corona':    (0.50, None),
    'eclipse_2024':      (0.45, None),
    'konark':            (0.50, None),
    'nadivalaya':        (0.45, None),
    'samrat2':           (0.45, 'box:0,250,2600,1713'),
    'ujjain':            (0.45, 'box:0,500,3900,2694'),
    'varahamihira_ms':   (0.50, None),
    'globe':             (0.50, None),
}

for name, (anchor, box) in CROPS.items():
    im = Image.open(f'{SRC}/{name}.jpg').convert('RGB')
    if isinstance(box, str) and box.startswith('box:'):
        b = [int(v) for v in box[4:].split(',')]
        im = im.crop((b[0], b[1], min(b[2], im.width), min(b[3], im.height)))
    tw = im.width
    th = int(round(im.width * 9 / 16))
    if th > im.height:
        th = im.height
        tw = int(round(im.height * 16 / 9))
    x = (im.width - tw) // 2
    y = int((im.height - th) * anchor)
    im = im.crop((x, y, x + tw, y + th))
    im = im.resize((TW, TH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 55, 2))
    im.save(f'{OUT}/{name}.jpg', quality=93, optimize=True)
    print(f'{name}: {im.size}')

files = sorted(os.listdir(OUT))
cols, cw, ch = 2, 640, 380
rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cw, rows * ch), (12, 12, 18))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(f'{OUT}/{f}')
    im.thumbnail((cw - 8, ch - 22))
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x + 4, y + 4))
    d.text((x + 6, y + ch - 16), f, fill=(255, 255, 255))
sheet.save('/tmp/plates62.jpg', quality=88)
print('sheet /tmp/plates62.jpg')
