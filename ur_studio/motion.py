"""Animation layer for Unseen Reality — replaces the still-card renderer.

Every shot is built from four independent layers so the camera and the graphics
can move separately:

    bg.jpg      oversized blurred backdrop  -> slow drift
    photo       oversized photograph        -> parallax push/pan inside the frame
    text.png    kicker / caption / credit   -> fades and slides in
    static.png  frame, corners, logo, foot  -> fades in

A light sweep crosses the frame, film grain is added and an animated progress
bar runs along the bottom, so no shot is ever a frozen slide.
"""
import os

import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import brand as B

OS = 1.4          # oversampling factor for the moving photo layer
FPS = B.FPS


# ------------------------------------------------------------------ layers
def photo_layers(w, h, path, caption, credit, tag, ep, note=None, crop=None,
                 brand='UNSEEN REALITY', motion=0, stat=None):
    """Return dict of layer paths + geometry for one photo shot."""
    src = Image.open(path).convert('RGB')
    if crop:
        src = src.crop(tuple(crop))
    if dim:
        from PIL import ImageEnhance
        src = ImageEnhance.Brightness(src).enhance(float(dim))
    land = w > h

    # backdrop: cover-cropped, blurred, steer with a slow drift
    s = max(w / src.width, h / src.height) * 1.14
    bg = src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS)
    ox = (bg.width - w) // 2 + int((motion % 4 - 1.5) * w * 0.006)
    oy = (bg.height - h) // 2 + int((motion % 3 - 1) * h * 0.006)
    ox = max(0, min(bg.width - w, ox))
    oy = max(0, min(bg.height - h, oy))
    bg = bg.crop((ox, oy, ox + w, oy + h)).filter(ImageFilter.GaussianBlur(w * 0.024))
    bg = Image.blend(bg, Image.new('RGB', (w, h), B.BG), 0.60)
    bg = B.vignette(bg, 0.58)
    bg = Image.eval(bg, lambda v: int(v * 0.92))

    # photo window geometry (frame hugs the photo's own aspect ratio)
    if land:
        ax, ay = int(w * 0.050), int(h * 0.115)
        aw, ah = int(w * 0.455), int(h * 0.77)
        tx = int(w * 0.560)
        cw_ = int(w * 0.385)
        ty = int(h * 0.285)
    else:
        ax, ay = int(w * 0.048), int(h * 0.150)
        aw, ah = int(w * 0.904), int(h * 0.545)
        tx = ax
        cw_ = int(w * 0.86)
    s2 = min(aw / src.width, ah / src.height)
    pw, ph = max(2, int(src.width * s2)), max(2, int(src.height * s2))
    px = ax + (aw - pw) // 2
    py = ay + (ah - ph) // 2

    # moving photo layer, rendered oversized so the push stays sharp
    big = src.resize((int(pw * OS), int(ph * OS)), Image.LANCZOS)

    # sheen: soft diagonal highlight that sweeps across the window once
    sw = int(pw * 1.5)
    sheen = Image.new('RGBA', (sw, ph), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    for i in range(int(pw * 0.34)):
        a = int(46 * (1 - abs(i - pw * 0.17) / (pw * 0.17)))
        if a > 0:
            sd.line([(i, 0), (i - ph, ph)], fill=(255, 255, 255, a))
    sheen = sheen.filter(ImageFilter.GaussianBlur(pw * 0.02))

    # text layer
    txt = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    if land:
        if tag:
            ftag_ = B.font(w * 0.0150)
            d.text((tx, ty), tag.upper(), font=ftag_, fill=B.PEACH)
            cy = ty + int(ftag_.size * 2.0)
        else:
            cy = ty + int(h * 0.02)
        fcap = B.font(w * 0.0270)
        for ln in B.wrap(d, caption, fcap, cw_):
            d.text((tx, cy), ln, font=fcap, fill=B.WHITE)
            cy += int(fcap.size * 1.24)
        cy += int(h * 0.020)
        rule_y = cy
        cy += int(h * 0.030)
        fcred = B.font(w * 0.0150, bold=False)
        for ln in B.wrap(d, 'Credit: ' + credit, fcred, cw_):
            d.text((tx, cy), ln, font=fcred, fill=B.MUTED)
            cy += int(fcred.size * 1.45)
        fnote = B.font(w * 0.0135, bold=False)
        for ln in B.wrap(d, note or 'Archival image shown for context — not live footage.', fnote, cw_):
            d.text((tx, cy), ln, font=fnote, fill=B.CYAN)
            cy += int(fnote.size * 1.45)
        rule = (tx, rule_y, int(w * 0.075))
    else:
        if tag:
            ftag_ = B.font(w * 0.0240)
            d.text((ax, ay - int(h * 0.042)), tag.upper(), font=ftag_, fill=B.PEACH)
        cy = py + ph + int(h * 0.032)
        fcap = B.font(w * 0.0310)
        for ln in B.wrap(d, caption, fcap, int(w * 0.86)):
            d.text((ax, cy), ln, font=fcap, fill=B.WHITE)
            cy += int(fcap.size * 1.22)
        fcred = B.font(w * 0.0215, bold=False)
        d.text((ax, cy + int(fcred.size * 0.30)),
               'Credit: ' + credit + '  ·  ' + (note or 'archival image, not live footage'),
               font=fcred, fill=B.MUTED)
        rule = (ax, ay - int(h * 0.020), int(w * 0.12))

    # optional animated stat callout (big number + label)
    stat_im = None
    if stat:
        sw_ = int(w * (0.30 if land else 0.80))
        flb = B.font(w * (0.0128 if land else 0.0215), bold=False)
        fv = B.font(w * (0.036 if land else 0.052))
        lines = B.wrap(ImageDraw.Draw(Image.new('RGB', (10, 10))), str(stat[1]), flb,
                       sw_ - int(w * 0.045))
        sh_ = int(fv.size * 1.30 + len(lines) * flb.size * 1.40 + h * 0.030)
        stat_im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        sd2 = ImageDraw.Draw(stat_im)
        ox = tx if land else ax
        oy = int(h * 0.700) if land else int(py + ph + h * 0.235)
        sd2.rounded_rectangle((ox, oy, ox + sw_, oy + sh_), radius=int(w * 0.008),
                              fill=(12, 26, 52, 210), outline=(137, 231, 242, 120), width=2)
        sd2.rectangle((ox, oy, ox + int(w * 0.005), oy + sh_), fill=B.CYAN)
        sd2.text((ox + int(w * 0.022), oy + int(sh_ * 0.16)), str(stat[0]), font=fv, fill=B.PEACH)
        ly = oy + int(sh_ * 0.16) + int(fv.size * 1.30)
        for ln in lines:
            sd2.text((ox + int(w * 0.022), ly), ln, font=flb, fill=B.MUTED)
            ly += int(flb.size * 1.40)

    # static layer: window frame, corners, logo, footer
    st = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(st)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((px - 8, py + 12, px + pw + 8, py + ph + 20),
                                        radius=int(w * 0.012), fill=(0, 0, 0, 150))
    st.alpha_composite(sh.filter(ImageFilter.GaussianBlur(w * 0.014)))
    d2.rectangle([px, py, px + pw, py + ph], outline=(*B.CYAN, 240),
                 width=max(2, int(w * 0.0017)))
    tick = int(w * (0.026 if land else 0.030))
    for cx_, cy_, dx, dy in ((px, py, 1, 1), (px + pw, py, -1, 1),
                             (px, py + ph, 1, -1), (px + pw, py + ph, -1, -1)):
        d2.line([(cx_, cy_), (cx_ + dx * tick, cy_)], fill=B.GOLD, width=max(3, int(w * 0.0040)))
        d2.line([(cx_, cy_), (cx_, cy_ + dy * tick)], fill=B.GOLD, width=max(3, int(w * 0.0040)))
    fl = B.font(w * (0.0130 if land else 0.024))
    d2.text((int(w * 0.050), h - int(h * (0.055 if land else 0.030))),
            brand, font=fl, fill=B.MUTED)   # EP59+: no number on interior frames
    B.paste_logo(st, w * (0.072 if land else 0.130), w * 0.040, 0.92)
    out = {'bg': bg, 'photo': big, 'sheen': sheen, 'text': txt, 'static': st,
           'rect': (px, py, pw, ph), 'rule': rule, 'size': (w, h)}
    if stat_im is not None:
        out['stat'] = stat_im
    return out


def chapter_layers(w, h, num, title, sub, ep, brand='UNSEEN REALITY'):
    """Chapter card split into a drifting backdrop and an animated type block."""
    land = w > h
    bg = B.bg_base(int(w * 1.14), int(h * 1.14), seed=int(num) * 3)
    B.starfield(ImageDraw.Draw(bg), bg.width, bg.height, seed=int(num) + 11, density=1900)
    bg = B.vignette(bg, 0.45)

    st = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    num_layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(num_layer)
    fnum = B.font(w * (0.22 if land else 0.40))
    d0.text((int(w * (0.62 if land else 0.24)), int(h * (0.52 if land else 0.62))),
            num, font=fnum, fill=(23, 36, 64, 255))

    d = ImageDraw.Draw(st)
    ml = int(w * (0.085 if land else 0.075))
    mt = int(h * (0.20 if land else 0.30))
    bar_h = int(h * (0.30 if land else 0.14))
    d.rounded_rectangle((ml - int(w * 0.028), mt, ml - int(w * 0.019), mt + bar_h),
                        radius=int(w * 0.004), fill=B.CYAN)
    fk = B.font(w * (0.0155 if land else 0.030))
    d.text((ml, mt - int(w * (0.045 if land else 0.075))), 'C H A P T E R   ' + num,
           font=fk, fill=B.PEACH)
    fs = w * (0.050 if land else 0.076)
    lines = B.wrap(d, title, B.font(fs), int(w * (0.76 if land else 0.80)))
    y = mt
    for ln in lines:
        d.text((ml, y), ln, font=B.font(fs), fill=B.WHITE)
        y += int(fs * 1.18)
    y += int(h * 0.030)
    rule_y = y
    y += int(h * (0.040 if land else 0.030))
    fsub = B.font(w * (0.021 if land else 0.030), bold=False)
    for ln in B.wrap(d, sub, fsub, int(w * (0.70 if land else 0.80))):
        d.text((ml, y), ln, font=fsub, fill=B.CYAN)
        y += int(fsub.size * 1.35)
    fl = B.font(w * (0.0130 if land else 0.026))
    d.text((ml, h - int(h * (0.085 if land else 0.11))), brand,
           font=fl, fill=B.MUTED)
    B.paste_logo(st, w * (0.075 if land else 0.135), w * 0.042, 0.95)
    return {'bg': bg, 'text': st, 'num': num_layer, 'rule': (ml, rule_y, int(w * 0.11)),
            'size': (w, h)}


# ------------------------------------------------------------------ render
def _save(im, path):
    if path.suffix == '.png':
        im.save(path)
    else:
        im.convert('RGB').save(path, quality=94)


def render_photo_shot(layers, nframes, span, out, motion=0, crf=None):
    crf = crf or os.environ.get('MOTION_CRF', '22')
    w, h = layers['size']
    px, py, pw, ph = layers['rect']
    n = max(2, int(nframes))
    d = Path(out).parent
    stem = Path(out).stem
    paths = {'bg': d / f'{stem}_bg.jpg', 'ph': d / f'{stem}_ph.jpg',
             'tx': d / f'{stem}_tx.png', 'st': d / f'{stem}_st.png'}
    _save(layers['bg'], paths['bg']); _save(layers['photo'], paths['ph'])
    layers['text'].save(paths['tx']); layers['static'].save(paths['st'])
    stt = layers.get('stat')
    if stt is not None:
        paths['stat'] = d / f'{stem}_stat.png'
        stt.save(paths['stat'])

    kind = motion % 4
    if kind == 0:
        pz, px_, py_ = f"1.0+0.13*on/{n-1}", '0', '0'
    elif kind == 1:
        pz, px_, py_ = f"1.13-0.13*on/{n-1}", '0', '0'
    elif kind == 2:
        pz, px_, py_ = "1.10", f"-{int(pw*0.05)}*(on/{n-1})", '0'
    else:
        pz, px_, py_ = "1.10", '0', f"-{int(ph*0.05)}*(on/{n-1})"

    rule_x, rule_y, rule_w = layers['rule']
    bar_h = max(5, int(h * 0.006))
    sweep = max(0.1, span * 0.55)
    parts = [
        f"[0:v]zoompan=z='1.02+0.045*on/{n-1}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d=1:s={w}x{h}:fps={FPS},eq=brightness=-0.015:saturation=1.04[b0]",
        f"[1:v]zoompan=z='{pz}':x='(iw-iw/zoom)/2+{px_}':y='(ih-ih/zoom)/2+{py_}'"
        f":d=1:s={pw}x{ph}:fps={FPS}[p0]",
        f"[b0][p0]overlay=x={px}:y={py}:shortest=1[b1]",
        "[2:v]format=rgba,fade=t=in:st=0.10:d=0.45:alpha=1[t2]",
        f"[b1][t2]overlay=x=0:y='-18*(1-min(1,max(0,(t-0.10))/0.45))':shortest=1[b2]",
        "[3:v]format=rgba,fade=t=in:st=0:d=0.55:alpha=1[s2]",
        "[b2][s2]overlay=0:0:shortest=1[b3]",
    ]
    tail_in = '[b3]'
    if stt is not None:
        parts.append("[4:v]format=rgba,fade=t=in:st=0.75:d=0.45:alpha=1[stt]")
        parts.append("[b3][stt]overlay=x='-34*(1-min(1,max(0,(t-0.75))/0.55))':y=0:shortest=1[b4]")
        tail_in = '[b4]'
    parts.append(
        f"{tail_in}drawbox=x={rule_x}:y={rule_y}:w='max(0,min(1,(t-0.34)/0.42))*{rule_w}':h=4"
        f":color=0x89E7F2@0.95:t=fill,eq=contrast=1.035:saturation=1.06,unsharp=5:5:0.25,"
        f"drawbox=x=0:y={h-bar_h}:w='{w}*min(1,t/{span:.2f})':h={bar_h}:color=0x89E7F2@0.55:t=fill,"
        f"format=yuv420p[v]")

    cmd = ['ffmpeg', '-v', 'error', '-y']
    for k in ('bg', 'ph', 'tx', 'st'):
        cmd += ['-loop', '1', '-framerate', str(FPS), '-i', str(paths[k])]
    if stt is not None:
        cmd += ['-loop', '1', '-framerate', str(FPS), '-i', str(paths['stat'])]
    cmd += ['-filter_complex', ';'.join(parts), '-map', '[v]', '-frames:v', str(n),
            '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf,
            '-threads', '2', '-g', str(FPS * 2), str(out)]
    subprocess.run(cmd, check=True)
    for p_ in paths.values():
        p_.unlink(missing_ok=True)
    return out


def render_chapter_shot(layers, nframes, span, out, crf=None):
    crf = crf or os.environ.get('MOTION_CRF', '22')
    w, h = layers['size']
    n = max(2, int(nframes))
    d = Path(out).parent
    bgp, stp, nmp = d / f'{Path(out).stem}_bg.jpg', d / f'{Path(out).stem}_st.png', d / f'{Path(out).stem}_nm.png'
    _save(layers['bg'], bgp); layers['text'].save(stp); layers['num'].save(nmp)
    rule_x, rule_y, rule_w = layers['rule']
    bar_h = max(5, int(h * 0.006))
    vf = (
        f"[0:v]zoompan=z='1.0+0.07*on/{n-1}':x='iw/2-(iw/zoom/2)-10*on/{n-1}'"
        f":y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={FPS}[b0];"
        f"[1:v]format=rgba,fade=t=in:st=0.5:d=0.7:alpha=1[num];"
        f"[b0][num]overlay=x='6*(1-min(1,max(0,(t-0.5))/1.2))':y=0:shortest=1[b1];"
        f"[2:v]format=rgba,fade=t=in:st=0.05:d=0.55:alpha=1[t2];"
        f"[b1][t2]overlay=x=0:y='-26*(1-min(1,max(0,(t-0.05))/0.55))':shortest=1[b2];"
        f"[b2]drawbox=x={rule_x}:y={rule_y}:w='max(0,min(1,(t-0.55)/0.45))*{rule_w}':h=5"
        f":color=0x89E7F2@0.95:t=fill,eq=contrast=1.03:saturation=1.05,unsharp=5:5:0.25,"
        f"drawbox=x=0:y={h-bar_h}:w='{w}*min(1,t/{span:.2f})':h={bar_h}:color=0x89E7F2@0.55:t=fill,"
        f"format=yuv420p[v]"
    )
    cmd = ['ffmpeg', '-v', 'error', '-y',
           '-loop', '1', '-framerate', str(FPS), '-i', str(bgp),
           '-loop', '1', '-framerate', str(FPS), '-i', str(nmp),
           '-loop', '1', '-framerate', str(FPS), '-i', str(stp),
           '-filter_complex', vf, '-map', '[v]', '-frames:v', str(n),
           '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf,
           '-threads', '2', '-g', str(FPS * 2), str(out)]
    subprocess.run(cmd, check=True)
    for p in (bgp, stp, nmp):
        p.unlink(missing_ok=True)
    return out


# ------------------------------------------------------------------ hero shot
def hero_layers(w, h, path, caption, credit, ep, note=None, crop=None, stat=None,
                brand='UNSEEN REALITY', motion=0, tag=None, dim=None):
    """Full-frame cinematic shot: the photograph fills the screen and moves."""
    src = Image.open(path).convert('RGB')
    if crop:
        src = src.crop(tuple(crop))
    land = w > h
    OSX = 1.30
    sc = max(w * OSX / src.width, h * OSX / src.height)
    bw, bh = max(2, int(src.width * sc + 0.5)), max(2, int(src.height * sc + 0.5))
    big = src.resize((bw, bh), Image.LANCZOS)
    # EP60 fix: zoompan maps the WHOLE input onto w x h, so whatever we hand it
    # must already carry the output aspect ratio. Square and portrait plates used
    # to be squeezed into 16:9 here (a round Earth came out as a flat ellipse,
    # and the plate's edge showed as a hard vertical seam).
    cw_, ch_ = min(int(round(w * OSX)), bw), min(int(round(h * OSX)), bh)
    ox_, oy_ = (bw - cw_) // 2, (bh - ch_) // 2
    big = big.crop((ox_, oy_, ox_ + cw_, oy_ + ch_))
    # memory guard: the 2 GB render box dies on very large intermediate frames,
    # so cap the overscan canvas at ~2.2 megapixels (zoom still has room)
    BUDGET = 2.2e6
    if big.width * big.height > BUDGET:
        k = (BUDGET / (big.width * big.height)) ** 0.5
        big = big.resize((max(2, int(big.width * k)), max(2, int(big.height * k))), Image.LANCZOS)

    # scrim: bottom + left gradient so type stays readable
    # EP60 fix: the bottom gradient and the left gradient must be COMPOSITED,
    # not drawn into the same buffer — ImageDraw.line with an RGBA fill REPLACES
    # the pixel, so the left pass used to wipe the bottom scrim for x < 0.62w
    # and leave a hard vertical edge down the whole frame.
    bottom = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bottom)
    top = int(h * (0.40 if land else 0.38))
    for y in range(top, h):
        t = (y - top) / max(1, h - top)
        bd.line([(0, y), (w, y)], fill=(4, 9, 20, int(10 + 232 * t ** 1.35)))
    left = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(left)
    for x in range(0, int(w * 0.62)):
        t = 1 - x / max(1, w * 0.62)
        ld.line([(x, 0), (x, h)], fill=(4, 9, 20, int(182 * t ** 1.45)))
    scrim = Image.alpha_composite(bottom, left)
    scrim = scrim.filter(ImageFilter.GaussianBlur(w * 0.004))

    txt = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    ml = int(w * (0.062 if land else 0.070))
    fcap = B.font(w * (0.0395 if land else 0.0500))
    _wrapw = (0.52 if (land and stat) else (0.60 if land else 0.86))
    lines = B.wrap(d, caption, fcap, int(w * _wrapw))
    fcred = B.font(w * (0.0150 if land else 0.0225), bold=False)
    fnote = B.font(w * (0.0135 if land else 0.0205), bold=False)
    _ww = int(w * _wrapw)
    # EP53+: the client keeps credits in the description, so an empty credit /
    # note simply renders nothing on the card
    note_lines = B.wrap(d, note, fnote, _ww) if note else []
    cred_lines = B.wrap(d, 'Credit: ' + credit, fcred, _ww) if credit else []
    block = len(lines) * int(fcap.size * 1.18) + int(h * 0.018) + \
        len(cred_lines) * int(fcred.size * 1.6) + len(note_lines) * int(fnote.size * 1.45)
    base_y = h - int(h * (0.135 if land else 0.145)) - block
    cy = base_y
    if tag:
        ftg = B.font(w * (0.0150 if land else 0.0225))
        d.text((ml, cy - int(ftg.size * 1.9)), tag.upper(), font=ftg, fill=B.PEACH)
    for ln in lines:
        d.text((ml, cy), ln, font=fcap, fill=B.WHITE)
        cy += int(fcap.size * 1.18)
    rule_y = cy + int(h * 0.012)
    cy += int(h * 0.031)
    for ln in cred_lines:
        d.text((ml, cy), ln, font=fcred, fill=B.MUTED)
        cy += int(fcred.size * 1.6)
    for ln in note_lines:
        d.text((ml, cy), ln, font=fnote, fill=B.CYAN)
        cy += int(fnote.size * 1.45)

    st = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(st)
    fl = B.font(w * (0.0130 if land else 0.024))
    d2.text((ml, h - int(h * 0.055)), brand, font=fl, fill=B.MUTED)
    B.paste_logo(st, w * (0.072 if land else 0.130), w * 0.040, 0.92)

    stat_im = None
    if stat:
        bw_ = int(w * (0.34 if land else 0.80))
        _probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        _fs = w * (0.052 if land else 0.056)
        fv = B.font(_fs)
        while _probe.textlength(str(stat[0]), font=fv) > bw_ - int(w * 0.052) and _fs > w * 0.020:
            _fs *= 0.94
            fv = B.font(_fs)
        flb = B.font(w * (0.0128 if land else 0.0205), bold=False)
        slines = B.wrap(ImageDraw.Draw(Image.new('RGB', (10, 10))), str(stat[1]), flb, int(w * (0.40 if land else 0.74)))
        bh_ = int(fv.size * 1.34 + len(slines) * flb.size * 1.40 + h * 0.032)
        stat_im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        sd2 = ImageDraw.Draw(stat_im)
        ox = w - bw_ - int(w * 0.062)
        oy = (h - bh_ - int(h * 0.135)) if land else int(h * 0.150)
        sd2.rounded_rectangle((ox, oy, ox + bw_, oy + bh_), radius=int(w * 0.008),
                              fill=(9, 20, 42, 215), outline=(137, 231, 242, 130), width=2)
        sd2.rectangle((ox, oy, ox + int(w * 0.005), oy + bh_), fill=B.CYAN)
        sd2.text((ox + int(w * 0.024), oy + int(bh_ * 0.15)), str(stat[0]), font=fv, fill=B.PEACH)
        ly = oy + int(bh_ * 0.15) + int(fv.size * 1.34)
        for ln in slines:
            sd2.text((ox + int(w * 0.024), ly), ln, font=flb, fill=B.MUTED)
            ly += int(flb.size * 1.40)

    return {'hero': big, 'scrim': scrim, 'text': txt, 'static': st, 'rule': (ml, rule_y, int(w * 0.10)),
            'size': (w, h), 'stat': stat_im}


def render_hero_shot(layers, nframes, span, out, motion=0, crf=None):
    crf = crf or os.environ.get('MOTION_CRF', '22')
    w, h = layers['size']
    n = max(2, int(nframes))
    d = Path(out).parent
    stem = Path(out).stem
    p = {'ph': d / f'{stem}_h.jpg', 'sc': d / f'{stem}_sc.png',
         'tx': d / f'{stem}_tx.png', 'st': d / f'{stem}_st.png'}
    _save(layers['hero'], p['ph']); layers['scrim'].save(p['sc'])
    layers['text'].save(p['tx']); layers['static'].save(p['st'])
    if layers.get('stat') is not None:
        p['stat'] = d / f'{stem}_stat.png'
        layers['stat'].save(p['stat'])
    BW, BH = layers['hero'].size
    kind = motion % 4
    if kind == 0:
        z, dx, dy = f"1.0+0.10*on/{n-1}", '0', '0'
    elif kind == 1:
        z, dx, dy = f"1.10-0.10*on/{n-1}", '0', '0'
    elif kind == 2:
        z, dx, dy = "1.12", f"-{int(w*0.030)}*(on/{n-1})", '0'
    else:
        z, dx, dy = "1.12", '0', f"-{int(h*0.028)}*(on/{n-1})"
    rule_x, rule_y, rule_w = layers['rule']
    bar_h = max(5, int(h * 0.006))
    parts = [
        f"[0:v]scale={BW}:{BH},zoompan=z='{z}':x='(iw-iw/zoom)/2+{dx}':y='(ih-ih/zoom)/2+{dy}'"
        f":d=1:s={w}x{h}:fps={FPS},eq=brightness=-0.012:saturation=1.07:contrast=1.03[h0]",
        "[1:v]format=rgba,fade=t=in:st=0:d=0.6:alpha=1[sc]",
        "[h0][sc]overlay=0:0:shortest=1[h1]",
        "[2:v]format=rgba,fade=t=in:st=0.18:d=0.5:alpha=1[t2]",
        f"[h1][t2]overlay=x=0:y='-22*(1-min(1,max(0,(t-0.18))/0.5))':shortest=1[h2]",
        "[3:v]format=rgba,fade=t=in:st=0:d=0.6:alpha=1[s2]",
        "[h2][s2]overlay=0:0:shortest=1[h3]",
    ]
    tail = '[h3]'
    if layers.get('stat') is not None:
        parts.append("[4:v]format=rgba,fade=t=in:st=0.8:d=0.45:alpha=1[stt]")
        parts.append("[h3][stt]overlay=x='28*(1-min(1,max(0,(t-0.8))/0.55))':y=0:shortest=1[h4]")
        tail = '[h4]'
    parts.append(
        f"{tail}drawbox=x={rule_x}:y={rule_y}:w='max(0,min(1,(t-0.40)/0.42))*{rule_w}':h=4"
        f":color=0x89E7F2@0.95:t=fill,unsharp=5:5:0.22,"
        f"drawbox=x=0:y={h-bar_h}:w='{w}*min(1,t/{span:.2f})':h={bar_h}:color=0x89E7F2@0.5:t=fill,"
        f"format=yuv420p[v]")
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for k in ('ph', 'sc', 'tx', 'st'):
        cmd += ['-loop', '1', '-framerate', str(FPS), '-i', str(p[k])]
    if layers.get('stat') is not None:
        cmd += ['-loop', '1', '-framerate', str(FPS), '-i', str(p['stat'])]
    cmd += ['-filter_complex', ';'.join(parts), '-map', '[v]', '-frames:v', str(n),
            '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf,
            '-threads', '2', '-g', str(FPS * 2), str(out)]
    subprocess.run(cmd, check=True)
    for q in p.values():
        q.unlink(missing_ok=True)
    return out
