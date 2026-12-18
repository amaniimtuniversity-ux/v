#!/usr/bin/env python3
"""Assemble an Unseen Reality episode from a JSON spec.

Usage: python3 build_ep.py spec.json [master|shorts|all]
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image
import brand as B
import motion as M

WORK = Path('/home/user')

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', str(p)]).strip())

def silence(sec, fp):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-t', f'{sec:.3f}', '-c:a', 'pcm_s16le', str(fp)], check=True)
    return fp

def chapter_clip(spec, ch, span, w, h, out, crf):
    """Animated chapter: chapter card + N photo shots, joined with varied transitions."""
    shots = ([{'img': None, 'caption': ch['title'], 'credit': ''}] if spec.get('chapter_cards', True)
             else []) + ch['shots']
    n = len(shots)
    f = B.FADE
    D = (span + (n - 1) * f) / n
    N = max(2, int(round(D * B.FPS)))
    D = N / B.FPS
    animate = bool(spec.get('motion', True))
    parts = []
    for i, s in enumerate(shots):
        clip = out.parent / f"{out.stem}_c{i}.mp4"
        if clip.exists() and clip.stat().st_size > 10000:
            try:
                if dur(clip) > 1.0:
                    parts.append(clip)
                    continue
            except Exception:
                pass
            clip.unlink(missing_ok=True)
        if s['img'] is None:
            if animate:
                L = M.chapter_layers(w, h, ch['num'], ch['title'], ch['sub'], spec['ep'])
                M.render_chapter_shot(L, N, D, clip)
            else:
                png = out.parent / f"{out.stem}_s{i}.png"
                B.chapter_card(w, h, ch['num'], ch['title'], ch['sub'], spec['ep']).save(png)
                B.render_shot(png, N, clip, zoom_in=True, crf='22')
                png.unlink(missing_ok=True)
        else:
            img_path = WORK / s['img'] if not Path(s['img']).is_absolute() else Path(s['img'])
            if animate and s.get('type') == 'hero':
                L = M.hero_layers(w, h, img_path, s['caption'], s['credit'], spec['ep'],
                                  note=s.get('note'), crop=s.get('crop'), stat=s.get('stat'),
                                  motion=i, tag=s.get('kicker', spec.get('kicker')),
                                  dim=s.get('dim'))
                M.render_hero_shot(L, N, D, clip, motion=i)
            elif animate:
                L = M.photo_layers(w, h, img_path,
                                   s['caption'], s['credit'], s.get('kicker', spec.get('kicker')),
                                   spec['ep'], note=s.get('note'), crop=s.get('crop'),
                                   stat=s.get('stat'), motion=i)
                M.render_photo_shot(L, N, D, clip, motion=i)
            else:
                png = out.parent / f"{out.stem}_s{i}.png"
                B.photo_card(w, h, WORK / s['img'] if not Path(s['img']).is_absolute() else Path(s['img']),
                             s['caption'], s['credit'], ch['title'], spec['ep'],
                             crop=s.get('crop'), note=s.get('note')).save(png)
                B.render_shot(png, N, clip, zoom_in=(i % 2 == 0), crf='22')
                png.unlink(missing_ok=True)
        parts.append(clip)
    # memory-safe join: concat the shot clips without a filter graph.
    # (a 6-input xfade OOMs on the 2 GB box; each shot already carries its own
    # motion, so cuts land cleanly)
    lst = out.parent / f"{out.stem}_clips.txt"
    lst.write_text(''.join(f"file '{c}'\n" for c in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst),
                    '-c', 'copy', '-r', str(B.FPS), str(out)], check=True)
    for c in parts:
        c.unlink(missing_ok=True)
    got = dur(out)
    print(f"  {out.name}: target {span:.2f}s got {got:.2f}s")
    return out


def build(spec, vertical=False):
    w, h = (1080, 1920) if vertical else (1920, 1080)
    tag = 'short' if vertical else 'master'
    crf = os.environ.get('SHORT_CRF', '28') if vertical else os.environ.get('MASTER_CRF', '27')
    segdir = Path(spec['workdir']) / f'seg_{tag}'
    segdir.mkdir(parents=True, exist_ok=True)
    lead = 1.2 if vertical else float(spec.get('lead', 5.0))
    outro_secs = 3.0 if vertical else float(spec.get('outro', 12.0))
    gap = 0.0 if vertical else float(spec.get('gap', 1.0))

    adur = {c['id']: dur(WORK / c['audio']) for c in spec['chapters']}
    extra = {c['id']: (len(c['shots']) - 1) * B.FADE for c in spec['chapters']}
    total = lead + sum(adur[c['id']] + extra[c['id']] + gap for c in spec['chapters']) + outro_secs

    clips = []
    # branded opener
    intro = segdir / '000_intro.mp4'
    B.frames_to_video(B.intro_frames(w, h, spec['ep'], spec['title'], spec.get('tagline', ''),
                                     int(round(lead * B.FPS))), intro, w, h)
    clips.append(intro)
    reuse = os.environ.get('REUSE_SEGMENTS') == '1'
    for c in spec['chapters']:
        out = segdir / f"{c['id']}.mp4"
        cached = (reuse and out.exists()
                  and out.stat().st_mtime > (WORK / c['audio']).stat().st_mtime)
        if cached:
            print(f"  {c['id']}: reusing cached segment")
        else:
            chapter_clip(spec, c, adur[c['id']] + gap, w, h, out, crf)
        clips.append(out)
    outro = segdir / '999_outro.mp4'
    B.frames_to_video(B.outro_frames(w, h, spec['ep'], spec.get('cta', 'Next topic? Tell us in the comments.'),
                                     spec.get('outro_sub', 'Sources, image credits and music attribution are in the description.'),
                                     int(round(outro_secs * B.FPS))), outro, w, h)
    clips.append(outro)

    lst = segdir / 'list.txt'
    lst.write_text(''.join(f"file '{c}'\n" for c in clips))
    vid = segdir / 'video.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst),
                    '-c', 'copy', str(vid)], check=True)

    # narration track
    parts = [silence(lead, segdir / 'sil_lead.wav')]
    for i, c in enumerate(spec['chapters']):
        norm = segdir / f"n_{c['id']}.wav"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(WORK / c['audio']), '-ar', '48000',
                        '-ac', '2', '-c:a', 'pcm_s16le', str(norm)], check=True)
        parts.append(norm)
        parts.append(silence(gap + extra[c['id']], segdir / f'sil_{c["id"]}.wav'))
    parts.append(silence(outro_secs, segdir / 'sil_outro.wav'))
    alist = segdir / 'alist.txt'
    alist.write_text(''.join(f"file '{p}'\n" for p in parts))
    nar = segdir / 'narration.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(alist),
                    '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', str(nar)], check=True)

    bed = segdir / 'music.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(WORK / spec['music']), '-t', f'{total:.3f}',
                    '-af', f'afade=t=in:st=0:d=2.5,afade=t=out:st={max(0, total-4):.2f}:d=4,volume=' + str(spec.get('music_vol', 0.16)),
                    '-ar', '48000', '-ac', '2', str(bed)], check=True)
    mix = segdir / 'mix.wav'
    # music sits under the voice AND ducks whenever the narration speaks
    duck = ('[1:a][0:a]sidechaincompress=threshold=0.045:ratio=7:attack=20:release=420:makeup=1[bd];'
            '[0:a][bd]amix=inputs=2:duration=first:normalize=0,') if spec.get('duck', True) else \
           ('[0:a]volume=1.0[n];[1:a]volume=1.0[m];[n][m]amix=inputs=2:duration=first:normalize=0,')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(nar), '-i', str(bed), '-filter_complex',
                    duck + 'loudnorm=I=-16:TP=-2:LRA=9,aresample=48000[out]',
                    '-map', '[out]', '-c:a', 'pcm_s16le', str(mix)], check=True)

    out_mp4 = WORK / spec['out_short' if vertical else 'out']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(mix), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '112k', '-ar', '48000', '-ac', '2',
                    '-movflags', '+faststart', '-shortest', str(out_mp4)], check=True)
    print(f"{out_mp4.name}: {dur(out_mp4):.2f}s  {out_mp4.stat().st_size/1e6:.1f} MB  (total target {total:.2f}s)")
    return out_mp4

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    mode = sys.argv[2] if len(sys.argv) > 2 else 'all'
    if mode in ('master', 'all'):
        build(spec, vertical=False)
    if mode in ('shorts', 'all'):
        for i, cid in enumerate(spec.get('short_chapters', []), 1):
            s = dict(spec)
            s['chapters'] = [c for c in spec['chapters'] if c['id'] == cid]
            s['out_short'] = spec.get('short_prefix', 'short') + f'{i}.mp4'
            print(f"Short {i} <- {cid}")
            build(s, vertical=True)
