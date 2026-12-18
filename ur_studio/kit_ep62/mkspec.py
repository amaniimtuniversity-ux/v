#!/usr/bin/env python3
"""EP62 spec + music bed. Episode number: start + end only."""
import json, subprocess
EP = 62
W = '/home/user/.cache/ep62'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 36.0


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', p]).strip())


def shot(img, cap, stat=None):
    return {'type': 'hero', 'img': f'{IMG}/{img}', 'caption': cap, 'credit': '',
            'note': '', 'stat': stat, 'dim': 0.95}


MS = 'varahamihira_ms.jpg'; MOON = 'fullmoon.jpg'; EC = 'eclipse_corona.jpg'; E24 = 'eclipse_2024.jpg'
KON = 'konark.jpg'; NAD = 'nadivalaya.jpg'; SAM = 'samrat2.jpg'; UJ = 'ujjain.jpg'
GLB = 'globe.jpg'; MA = 'mughal_astrolabe.jpg'; PA = 'persian_astrolabe.jpg'

chapters = [
 ('S00', [
   shot(MS, '499 CE. A hundred and twenty-one verses. No telescope.',
        ['499 CE', '121 verses, four sections']),
   shot(MOON, 'And one of them says the Earth turns.'),
   shot(SAM, 'A commentator later changed a single word to erase it.'),
 ]),
 ('X1', [
   shot(MOON, 'Before him, the sky was a moving roof.'),
   shot(NAD, 'The instruments were a stick, a shadow, and water.'),
   shot(KON, 'Time, carved into stone.'),
 ]),
 ('S01', [
   shot(KON, 'Twenty-seven nakshatras: the Moon\u2019s stations.'),
   shot(UJ, 'Vedanga Jyotisha: a five-year cycle of months.'),
   shot(NAD, 'A shadow measured the year.'),
 ]),
 ('S02', [
   shot(MS, 'The Aryabhatiya: 121 verses, four sections.'),
   shot(GLB, 'Written to be memorised, then explained for centuries.'),
   shot(MA, 'Letters as numbers: every syllable a digit.'),
 ]),
 ('S03', [
   shot(GLB, 'Pi: 62,832 over 20,000. He called it \u201capproaching\u201d.',
        ['3.1416', 'written as an approximation']),
   shot(SAM, 'A sine table every 3.75 degrees, radius 3,438.'),
   shot(PA, 'jya \u2192 jiba \u2192 jaib \u2192 sinus \u2192 sine.'),
 ]),
 ('S04', [
   shot(UJ, 'A man in a boat sees the shore move backwards.'),
   shot(KON, '1,582,237,500 rotations in a yuga.',
        ['1,582,237,500', 'Earth turns per yuga']),
   shot(MOON, 'A day: 23 h 56 m 4.1 s. Modern value: 23:56:4.09.'),
 ]),
 ('S05', [
   shot(EC, 'Eclipse: a shadow, not a demon.'),
   shot(E24, 'The Moon\u2019s shadow on Earth. The Earth\u2019s shadow on the Moon.'),
   shot(MOON, 'And the Moon shines by reflected sunlight.'),
 ]),
 ('S06', [
   shot(MA, '628 CE: Brahmagupta attacked him, sixty times over.'),
   shot(SAM, 'His argument: a spinning Earth would throw things off.'),
   shot(MS, 'A later commentator changed one word. The rotation vanished.'),
 ]),
 ('X2', [
   shot(UJ, 'Being right is not the same as being heard.'),
   shot(EC, 'An idea waits for a better argument.'),
 ]),
 ('S07', [
   shot(PA, 'c. 820 CE: the Zij al-Arjabhar, in Arabic.'),
   shot(GLB, 'al-Biruni: his followers say the Earth rotates.'),
   shot(MA, 'The word for half-chord arrives in Latin as sinus.'),
 ]),
 ('S08', [
   shot(MOON, 'None of this was modern science.'),
   shot(UJ, 'Geocentric. Epicycles. Yugas of millions of years.'),
   shot(MS, 'But the numbers were good to minutes.'),
 ]),
 ('X3', [
   shot(E24, 'No telescope. No clock. No computer.'),
   shot(KON, 'Observation, arithmetic, correction.'),
 ]),
 ('S09', [
   shot(MOON, 'A crater on the Moon is named Aryabhata.'),
   shot(GLB, '1975: India\u2019s first satellite carried his name.'),
   shot(MS, 'So: whose idea is nobody listening to now?'),
 ]),
 ('X4', [
   shot(EC, 'Two thousand years ago, one line.'),
   shot(UJ, 'Still turning.'),
 ]),
]

ch = [{'id': cid, 'audio': f'{W}/audio/{cid}.mp3', 'shots': s} for cid, s in chapters]

spec = {
 'ep': EP,
 'title': 'Aryabhata & the Ancient Indian Star Watchers',
 'tagline': '499 CE: 121 verses, and a spinning Earth',
 'cta': 'What do you believe that nobody around you accepts? Tell us below.',
 'outro_sub': 'Full credits and sources are in the description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep62_aryabhata.mp4',
 'short_prefix': '/home/user/ep62_short',
 'short_chapters': ['S00', 'S04', 'S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep62_spec.json', 'w'), indent=1)

t = LEAD
windows = []
for c in ch:
    n = len(c['shots'])
    seg = dur(c['audio']) + GAP + (n - 1) * FADE
    if c['id'].startswith('X'):
        windows.append((t, t + seg))
    t += seg
total = t + OUTRO
print('chapters', len(ch), 'shots', sum(len(c['shots']) for c in ch))
print('interludes', [(round(a, 1), round(b, 1)) for a, b in windows])
print('total %.2f s (%.2f min)' % (total, total / 60))

BASE, LIFT, R = 0.13, 0.215, 1.6
expr = f'{BASE}'
for a, b in windows:
    expr += f'+{LIFT-BASE}*(min(max((t-{a:.2f})/{R},0),1)-min(max((t-{b:.2f})/{R},0),1))'
A = f'{W}/music/Lightless_Dawn.mp3'
B = f'{W}/music/Long_Road_Ahead.mp3'
need = total + 6
chain = dur(A) * 2 + dur(B) * 2 - 15
while chain < need:
    chain += dur(A) + dur(B) - 5
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', A, '-i', B,
       '-filter_complex',
       '[0:a][1:a]acrossfade=d=5:c1=tri:c2=tri[x1];'
       '[x1][0:a]acrossfade=d=5:c1=tri:c2=tri[x2];'
       '[x2][1:a]acrossfade=d=5:c1=tri:c2=tri[x3];'
       f"[x3]volume=eval=frame:volume='{expr}',afade=t=in:st=0:d=2.5[a2]",
       '-map', '[a2]', '-t', f'{need:.2f}', '-ar', '48000', '-ac', '2',
       '-c:a', 'libmp3lame', '-b:a', '192k', f'{W}/music/bed.mp3']
subprocess.run(cmd, check=True)
print('bed', round(dur(f'{W}/music/bed.mp3'), 2), 's (chain est', round(chain, 2), ')')
