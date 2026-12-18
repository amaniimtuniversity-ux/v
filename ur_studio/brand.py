"""Unseen Reality brand kit + episode renderer.

Reusable for every episode: pass a spec dict (see ep37_spec.json) and get a
1080p master plus 1080x1920 Shorts, all with the channel logo animating at the
opening and closing, English on-screen text and external narration audio.
"""
import json, math, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
LOGO_PATH = '/home/user/unseen_reality_logo.png'

BG      = (8, 15, 31)
BG2     = (18, 31, 60)
INK     = (3, 7, 16)
PEACH   = (247, 197, 132)
WHITE   = (255, 255, 255)
CYAN    = (137, 231, 242)
MUTED   = (158, 176, 200)
GOLD    = (255, 172, 74)

FPS = 30
FADE = 0.45


def font(size, bold=True):
    return ImageFont.truetype(FB if bold else FR, int(size))


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def wrap(d, s, f, maxw):
    out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if tw(d, t, f) <= maxw:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def logo(size):
    lg = Image.open(LOGO_PATH).convert('RGBA')
    return lg.resize((int(size), int(size)), Image.LANCZOS)


def paste_logo(canvas, size, margin, opacity=1.0, disc=False):
    size = int(size)
    x, y = canvas.width - size - int(margin), int(margin)
    if disc:
        pad = int(size * 0.22)
        sh = Image.new('RGBA', (size + 2 * pad, size + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((0, 0, sh.width, sh.height), fill=(3, 6, 14, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(size * 0.10))
        canvas.alpha_composite(sh, (x - pad, y - pad)) if canvas.mode == 'RGBA' else canvas.paste(sh, (x - pad, y - pad), sh)
    lg = logo(size)
    if opacity < 1.0:
        a = lg.getchannel('A').point(lambda v: int(v * opacity))
        lg.putalpha(a)
    if canvas.mode == 'RGBA':
        canvas.alpha_composite(lg, (x, y))
    else:
        canvas.paste(lg, (x, y), lg)


def starfield(d, w, h, seed=0, density=5200):
    rnd = random.Random(seed)
    for _ in range(int(w * h / density)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        v = rnd.randint(22, 48)
        d.point((x, y), fill=(v, v + 7, v + 18))


def bg_base(w, h, seed=0, glow=True):
    im = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        c = tuple(int(BG[i] + (BG2[i] - BG[i]) * (0.18 + 0.82 * t)) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    starfield(d, w, h, seed)
    if glow:
        g = Image.new('L', (w, h), 0)
        gd = ImageDraw.Draw(g)
        gd.ellipse((int(w * 0.52), -int(h * 0.5), int(w * 1.2), int(h * 0.5)), fill=60)
        g = g.filter(ImageFilter.GaussianBlur(w * 0.12))
        im = Image.composite(Image.new('RGB', (w, h), (28, 46, 84)), im, g)
    return im


def add_glow_ring(canvas, cx, cy, radius, colour=GOLD, strength=120):
    """Soft orange halo ring behind the logo, like the channel mark."""
    w, h = canvas.size
    layer = Image.new('RGB', (w, h), (0, 0, 0))
    ld = ImageDraw.Draw(layer)
    wd = max(2, int(radius * 0.30))
    ld.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=colour, width=wd)
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.26))
    sc = (strength / 255.0) * 0.95
    layer = layer.point(lambda v: int(v * sc))
    return ImageChops.screen(canvas, layer)


def vignette(im, strength=0.5):
    w, h = im.size
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).ellipse((-w * 0.25, -h * 0.35, w * 1.25, h * 1.35), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(w * 0.08))
    m = Image.eval(m, lambda v: int(v * strength + 255 * (1 - strength)))
    return Image.composite(im, Image.new('RGB', (w, h), (0, 0, 0)), m)


# ---------------------------------------------------------------- chapter card
def chapter_card(w, h, num, title, sub, ep, brand='UNSEEN REALITY'):
    im = bg_base(w, h, seed=int(num) * 3)
    d = ImageDraw.Draw(im)
    land = w > h
    # ghost chapter numeral
    fnum = font(w * (0.22 if land else 0.40))
    gcol = (23, 36, 64)
    gx = int(w * (0.62 if land else 0.24))
    gy = int(h * (0.52 if land else 0.62))
    d.text((gx, gy), num, font=fnum, fill=gcol)
    ml = int(w * (0.085 if land else 0.075))
    mt = int(h * (0.20 if land else 0.30))
    # accent bar
    bar_h = int(h * (0.30 if land else 0.14))
    d.rounded_rectangle((ml - int(w * 0.028), mt, ml - int(w * 0.019), mt + bar_h),
                        radius=int(w * 0.004), fill=CYAN)
    fk = font(w * (0.0155 if land else 0.030))
    d.text((ml, mt - int(w * (0.045 if land else 0.075))), 'C H A P T E R   ' + num,
           font=fk, fill=PEACH)
    fs = w * (0.050 if land else 0.076)
    lines = wrap(d, title, font(fs), int(w * (0.76 if land else 0.80)))
    y = mt
    for ln in lines:
        d.text((ml, y), ln, font=font(fs), fill=WHITE)
        y += int(fs * 1.18)
    y += int(h * 0.030)
    d.line([(ml, y), (ml + int(w * 0.11), y)], fill=CYAN, width=max(3, int(w * 0.0035)))
    y += int(h * (0.040 if land else 0.030))
    fsub = font(w * (0.021 if land else 0.030), bold=False)
    for ln in wrap(d, sub, fsub, int(w * (0.70 if land else 0.80))):
        d.text((ml, y), ln, font=fsub, fill=CYAN)
        y += int(fsub.size * 1.35)
    fl = font(w * (0.0130 if land else 0.026))
    d.text((ml, h - int(h * (0.085 if land else 0.11))), brand, font=fl, fill=MUTED)
    paste_logo(im, w * (0.075 if land else 0.135), w * 0.042, 0.95)
    return im


# ------------------------------------------------------------------ photo card
def photo_card(w, h, path, caption, credit, tag, ep, brand='UNSEEN REALITY', crop=None, note=None):
    src = Image.open(path).convert('RGB')
    if crop:
        src = src.crop(tuple(crop))
    land = w > h
    s = max(w / src.width, h / src.height)
    bg = src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS)
    bg = bg.crop(((bg.width - w) // 2, (bg.height - h) // 2,
                  (bg.width - w) // 2 + w, (bg.height - h) // 2 + h)).filter(
        ImageFilter.GaussianBlur(w * 0.022))
    im = vignette(Image.blend(bg, Image.new('RGB', (w, h), BG), 0.68), 0.55)
    d = ImageDraw.Draw(im)

    if land:
        # left: large photo frame, right: readable text block
        ax, ay = int(w * 0.050), int(h * 0.115)
        aw, ah = int(w * 0.455), int(h * 0.77)
    else:
        ax, ay = int(w * 0.048), int(h * 0.150)
        aw, ah = int(w * 0.904), int(h * 0.545)

    s2 = min(aw / src.width, ah / src.height)
    ph = src.resize((max(1, int(src.width * s2)), max(1, int(src.height * s2))), Image.LANCZOS)
    px = ax + (aw - ph.width) // 2
    py = ay + (ah - ph.height) // 2

    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((px - 8, py + 12, px + ph.width + 8, py + ph.height + 20),
                                        radius=int(w * 0.012), fill=(0, 0, 0, 150))
    shd = sh.filter(ImageFilter.GaussianBlur(w * 0.014))
    im = Image.alpha_composite(im.convert('RGBA'), shd)
    im.paste(ph, (px, py))
    d = ImageDraw.Draw(im)
    d.rectangle([px, py, px + ph.width, py + ph.height], outline=(*CYAN, 240), width=max(2, int(w * 0.0017)))
    tick = int(w * (0.026 if land else 0.030))
    for cx, cy, dx, dy in ((px, py, 1, 1), (px + ph.width, py, -1, 1),
                           (px, py + ph.height, 1, -1), (px + ph.width, py + ph.height, -1, -1)):
        d.line([(cx, cy), (cx + dx * tick, cy)], fill=GOLD, width=max(3, int(w * 0.0040)))
        d.line([(cx, cy), (cx, cy + dy * tick)], fill=GOLD, width=max(3, int(w * 0.0040)))

    if land:
        tx = int(w * 0.560)
        cw_ = int(w * 0.385)
        ftag = font(w * 0.0150)
        ty = int(h * 0.285)
        d.text((tx, ty), tag.upper(), font=ftag, fill=PEACH)
        ty += int(ftag.size * 2.0)
        fcap = font(w * 0.0270)
        for ln in wrap(d, caption, fcap, cw_):
            d.text((tx, ty), ln, font=fcap, fill=WHITE)
            ty += int(fcap.size * 1.24)
        ty += int(h * 0.020)
        d.line([(tx, ty), (tx + int(w * 0.075), ty)], fill=CYAN, width=4)
        ty += int(h * 0.030)
        fcred = font(w * 0.0150, bold=False)
        for ln in wrap(d, 'Credit: ' + credit, fcred, cw_):
            d.text((tx, ty), ln, font=fcred, fill=MUTED)
            ty += int(fcred.size * 1.45)
        fnote = font(w * 0.0135, bold=False)
        note_txt = note or 'Archival image shown for context — not live footage.'
        for ln in wrap(d, note_txt, fnote, cw_):
            d.text((tx, ty), ln, font=fnote, fill=CYAN)
            ty += int(fnote.size * 1.45)
    else:
        ftag = font(w * 0.0240)
        d.text((ax, ay - int(h * 0.042)), tag.upper(), font=ftag, fill=PEACH)
        cy = py + ph.height + int(h * 0.032)
        fcap = font(w * 0.0310)
        for ln in wrap(d, caption, fcap, int(w * 0.86)):
            d.text((ax, cy), ln, font=fcap, fill=WHITE)
            cy += int(fcap.size * 1.22)
        fcred = font(w * 0.0215, bold=False)
        d.text((ax, cy + int(fcred.size * 0.30)), 'Credit: ' + credit + '  ·  ' + (note or 'archival image, not live footage'),
               font=fcred, fill=MUTED)

    fl = font(w * (0.0130 if land else 0.024))
    # EP59 onward: no episode number on interior frames (client rule).
    d.text((int(w * 0.050), h - int(h * (0.055 if land else 0.030))),
           brand, font=fl, fill=MUTED)
    paste_logo(im, w * (0.072 if land else 0.130), w * 0.040, 0.92)
    return im.convert('RGB')


# ------------------------------------------------------------ animated frames
def title_block(d, text, w, land=True, max_lines=3, maxw_frac=0.84,
                start_frac=0.030, min_frac=0.015):
    """Wrap a title string into at most `max_lines` centred lines that fit the
    frame width, shrinking the font until it does. Returns (lines, font)."""
    if isinstance(text, (list, tuple)):
        text = ' '.join(str(t) for t in text)
    text = ' '.join(str(text).split())
    frac = start_frac if land else start_frac * 1.55
    minf = min_frac if land else min_frac * 1.55
    maxw = int(w * maxw_frac)
    while frac >= minf:
        f = font(w * frac)
        lines = wrap(d, text, f, maxw)
        if len(lines) <= max_lines:
            return lines, f
        frac *= 0.93
    f = font(w * minf)
    return wrap(d, text, f, maxw), f


def intro_frames(w, h, ep, title, tagline, n_frames):
    """Logo-first branded opener. `title` may be a string or a list of lines."""
    land = w > h
    base = bg_base(w, h, seed=99)
    d0 = ImageDraw.Draw(base)
    starfield(d0, w, h, seed=5, density=2600)

    probe = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    tlines, ftitle = title_block(probe, title, w, land, max_lines=3,
                                 maxw_frac=0.84, start_frac=0.031, min_frac=0.016)
    ftag = font(w * (0.0135 if land else 0.024))
    ftag_s = font(w * (0.016 if land else 0.026), bold=False)
    tag_lines = wrap(probe, tagline or '', ftag_s, int(w * (0.86 if land else 0.88)))[:2]
    fbrand = font(w * (0.020 if land else 0.034))

    ls = int(min(w, h) * (0.28 if land else 0.30))
    cx, cy = w // 2, int(h * (0.31 if land else 0.30))

    # vertical rhythm below the logo
    y_brand = cy + ls // 2 + int(h * (0.042 if land else 0.035))
    y_title = y_brand + int(fbrand.size * 2.0)
    line_h = int(ftitle.size * 1.18)
    y_tag = y_title + len(tlines) * line_h + int(h * (0.030 if land else 0.022))
    block_bottom = y_tag + len(tag_lines) * int(ftag_s.size * 1.45)
    # keep the whole stack inside the safe area and roughly vertically centred
    safe_top = int(h * 0.065)
    safe_bottom = int(h * 0.93)
    if block_bottom > safe_bottom:
        cy = max(int(h * 0.22), cy - (block_bottom - safe_bottom))
        y_brand = cy + ls // 2 + int(h * (0.042 if land else 0.035))
        y_title = y_brand + int(fbrand.size * 2.0)
        y_tag = y_title + len(tlines) * line_h + int(h * (0.030 if land else 0.022))
        block_bottom = y_tag + len(tag_lines) * int(ftag_s.size * 1.45)
    block_top = cy - ls // 2 - int(h * (0.070 if land else 0.055)) - ftag.size
    slack = (safe_bottom - block_bottom) - (block_top - safe_top)
    if slack > int(h * 0.06):
        dy = slack // 3
        cy += dy
        y_brand += dy
        y_title += dy
        y_tag += dy
        y_brand = cy + ls // 2 + int(h * (0.042 if land else 0.035))
        y_title = y_brand + int(fbrand.size * 2.0)
        y_tag = y_title + len(tlines) * line_h + int(h * (0.030 if land else 0.022))

    for i in range(n_frames):
        t = i / max(1, n_frames - 1)
        im = base.copy()
        grow = 0.86 + 0.14 * min(1.0, t / 0.55)
        size = int(ls * grow)
        glow = add_glow_ring(im, cx, cy, int(size * 0.62), GOLD,
                             strength=int(70 + 60 * min(1.0, t / 0.5)))
        lg = logo(size)
        alpha = min(1.0, t / 0.35)
        if alpha < 1:
            lg.putalpha(lg.getchannel('A').point(lambda v: int(v * alpha)))
        glow.paste(lg, (cx - size // 2, cy - size // 2), lg)
        im = glow
        d = ImageDraw.Draw(im)

        a2 = max(0.0, min(1.0, (t - 0.20) / 0.28))
        if a2 > 0:
            col = tuple(int(BG[k] + (WHITE[k] - BG[k]) * a2) for k in range(3))
            s = 'U N S E E N   R E A L I T Y'
            d.text((cx - tw(d, s, fbrand) // 2, y_brand - int(h * 0.005)), s, font=fbrand, fill=col)

        a3 = max(0.0, min(1.0, (t - 0.34) / 0.26))
        if a3 > 0:
            col = tuple(int(BG[k] + (PEACH[k] - BG[k]) * a3) for k in range(3))
            s = f'EPISODE {ep}'
            yy = cy - size // 2 - int(h * (0.070 if land else 0.055))
            d.text((cx - tw(d, s, ftag) // 2, yy), s, font=ftag, fill=col)

        a4 = max(0.0, min(1.0, (t - 0.42) / 0.30))
        if a4 > 0:
            col = tuple(int(BG[k] + (WHITE[k] - BG[k]) * a4) for k in range(3))
            y = y_title
            for ln in tlines:
                d.text((cx - tw(d, ln, ftitle) // 2, y), ln, font=ftitle, fill=col)
                y += line_h

        a5 = max(0.0, min(1.0, (t - 0.58) / 0.28))
        if a5 > 0 and tag_lines:
            col = tuple(int(BG[k] + (CYAN[k] - BG[k]) * a5) for k in range(3))
            y = y_tag
            for ln in tag_lines:
                d.text((cx - tw(d, ln, ftag_s) // 2, y), ln, font=ftag_s, fill=col)
                y += int(ftag_s.size * 1.45)
        yield im.convert('RGB')


def outro_frames(w, h, ep, cta, sub, n_frames, brand='UNSEEN REALITY'):
    """Clean branded end card: big logo, CTA to suggest the next topic."""
    land = w > h
    base = bg_base(w, h, seed=41)
    starfield(ImageDraw.Draw(base), w, h, seed=7, density=2600)
    ls = int(min(w, h) * (0.27 if land else 0.33))
    cx, cy = w // 2, int(h * (0.30 if land else 0.32))
    fbrand = font(w * (0.030 if land else 0.052))
    fcta = font(w * (0.021 if land else 0.030))
    fsub = font(w * (0.0140 if land else 0.0225), bold=False)
    fep = font(w * (0.0125 if land else 0.022))
    probe = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    cta_lines = wrap(probe, cta or '', fcta, int(w * (0.78 if land else 0.86)))[:2]
    for i in range(n_frames):
        t = i / max(1, n_frames - 1)
        pulse = 0.5 + 0.5 * math.sin(2 * math.pi * t * 1.6)
        im = add_glow_ring(base.copy(), cx, cy, int(ls * 0.60), GOLD, strength=int(80 + 55 * pulse))
        lg = logo(ls)
        im.paste(lg, (cx - ls // 2, cy - ls // 2), lg)
        d = ImageDraw.Draw(im)
        s = 'U N S E E N   R E A L I T Y'
        f = font(w * (0.028 if land else 0.048))
        d.text((cx - tw(d, s, f) // 2, cy + ls // 2 + int(h * 0.045)), s, font=f, fill=WHITE)
        a = max(0.0, min(1.0, (t - 0.2) / 0.35))
        col = tuple(int(BG[k] + (PEACH[k] - BG[k]) * a) for k in range(3))
        y = cy + ls // 2 + int(h * (0.135 if land else 0.125))
        for ln in cta_lines:
            d.text((cx - tw(d, ln, fcta) // 2, y), ln, font=fcta, fill=col)
            y += int(fcta.size * 1.45)
        y2 = y + int(fcta.size * 0.55)
        colw = tuple(int(BG[k] + (WHITE[k] - BG[k]) * a) for k in range(3))
        for ln in wrap(d, sub, fsub, int(w * (0.72 if land else 0.84))):
            d.text((cx - tw(d, ln, fsub) // 2, y2), ln, font=fsub, fill=colw)
            y2 += int(fsub.size * 1.5)
        d.text((cx - tw(d, f'EPISODE {ep}', fep) // 2, h - int(h * 0.075)),
               f'EPISODE {ep}', font=fep, fill=MUTED)
        yield im.convert('RGB')


def frames_to_video(frames, out, w, h, crf='20'):
    proc = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-pix_fmt', 'yuv420p',
         '-threads', '2', '-g', str(FPS * 2), str(out)], stdin=subprocess.PIPE)
    for f in frames:
        proc.stdin.write(f.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise RuntimeError('frame encode failed')
    return out


# ------------------------------------------------------------------- assembly
def render_shot(png, nframes, out, zoom_in=True, crf='26'):
    n = max(2, nframes)
    z = (f"1+0.050*on/{n-1}" if zoom_in else f"1.050-0.050*on/{n-1}")
    with Image.open(png) as im:
        W, H = im.size
    vf = (f"scale={int(W*1.3)}:{int(H*1.3)},"
          f"zoompan=z='{z}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', str(png),
                    '-vf', vf, '-frames:v', str(n), '-r', str(FPS), '-pix_fmt', 'yuv420p',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-threads', '2',
                    '-g', str(FPS * 2), str(out)], check=True)
    return out


def render_shot_with_fade(png, nframes, out, zoom_in=True, crf='26'):
    """Shot clip with a short crossfade tail so chapters can xfade cleanly."""
    return render_shot(png, nframes, out, zoom_in, crf)
