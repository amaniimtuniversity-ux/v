#!/usr/bin/env python3
"""EP67 spec + music bed. English titles, Hinglish narration."""
import json, subprocess
EP = 67
W = '/home/user/.cache/ep67'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 34.0

def dur(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())

def shot(img, cap, stat=None, dim=None):
    return {'type':'hero','img':f'{IMG}/{img}','caption':cap,'credit':'','note':'','stat':stat,'dim':dim}

T1, TL, LOC = 'terls1.jpg','terls_launch.jpg','terls_loc.jpg'
BEACH, SAR, SAR2, SARST = 'thumba_beach.jpg','sarabhai.jpg','sarabhai2.jpg','sarabhai_statue.jpg'
KAL, NIKE, EXH = 'kalam.jpg','nikeapache.jpg','vssc_exhibit.jpg'

chapters = [
 ('S00', [
   shot(T1, '21 November 1963. 6:25 pm. Thumba.'),
   shot(TL, 'A rocket lifted off from a church courtyard.'),
   shot(BEACH, 'Kerala coast. A fishing village.'),
 ]),
 ('X1', [
   shot(LOC, 'Almost exactly on the magnetic equator.'),
   shot(NIKE, 'A two-stage sounding rocket, from NASA.'),
 ]),
 ('S01', [
   shot(LOC, 'Why here: the equatorial electrojet passes overhead.',
        ['0\u00b0', 'dip angle at Thumba']),
   shot(BEACH, 'And to the west: open sea. Nothing to hit.'),
   shot(NIKE, 'Balloons cannot reach it. Satellites fly above it.'),
 ]),
 ('S02', [
   shot(EXH, 'The church is a space museum today.'),
   shot(BEACH, 'The village agreed to move. It took about 100 days.',
        ['100 days', 'to relocate the whole parish']),
   shot(T1, 'The nave became the rocket workshop.'),
 ]),
 ('S03', [
   shot(SAR, 'Vikram Sarabhai, physicist, Ahmedabad.'),
   shot(SAR2, '1962: INCOSPAR formed. He chairs it.'),
   shot(EXH, 'Under the Department of Atomic Energy, with Homi Bhabha.'),
 ]),
 ('S04', [
   shot(T1, 'No roads. No cranes. No vehicles.'),
   shot(NIKE, 'The nose cone came on a bicycle.'),
   shot(TL, 'After the launch he wired: "Gee whiz, wonderful rocket show."'),
 ]),
 ('S05', [
   shot(TL, 'The first flight: 21 November 1963.'),
   shot(NIKE, 'Nike-Apache: two stages, sodium vapour payload.',
        ['~200 km', 'apogee']),
   shot(BEACH, 'A glowing sodium cloud, tracked by cameras on the ground.'),
 ]),
 ('X2', [
   shot(SARST, 'The programme was bigger than one rocket.'),
   shot(LOC, 'A range open to the world.'),
 ]),
 ('S06', [
   shot(LOC, '2 February 1968: dedicated to the United Nations.'),
   shot(NIKE, 'US, USSR, France, Japan, Germany all flew from here.'),
   shot(EXH, '1969: ISRO. 1972: Vikram Sarabhai Space Centre.'),
 ]),
 ('S07', [
   shot(KAL, 'One of the young engineers: A. P. J. Abdul Kalam.'),
   shot(KAL, 'Trained at Wallops Island, then worked at Thumba.'),
   shot(SARST, 'Later: SLV-3, the missile programme, the presidency.'),
 ]),
 ('S08', [
   shot(BEACH, '1975: SITE took television to 2,400 villages.',
        ['2,400', 'villages, 1975-76']),
   shot(SAR2, 'Sarabhai died on 30 December 1971, aged 52.'),
   shot(TL, 'Aryabhata, India\u2019s first satellite, flew in 1975.'),
 ]),
 ('X3', [
   shot(EXH, 'The church, the office, the sheds.'),
   shot(T1, 'All of it improvised.'),
 ]),
 ('S09', [
   shot(EXH, 'Today: a museum, not a workshop.'),
   shot(TL, 'One church. One bicycle. One telegram.'),
   shot(SARST, 'Which mission helps the ordinary Indian most?'),
 ]),
 ('X4', [
   shot(BEACH, '1963 to 2026.'),
   shot(T1, 'It started on this beach.'),
 ]),
]

ch = [{'id':cid,'audio':f'{W}/audio/{cid}.mp3','shots':s} for cid,s in chapters]
spec = {
 'ep': EP,
 'title': "Thumba: The Church Where India's Space Program Began",
 'tagline': '21 November 1963, 6:25 pm',
 'cta': 'Sarabhai said space is for the poor. Which mission helps the ordinary Indian most: weather, internet, or GPS? Tell us in the comments.',
 'outro_sub': 'Sources and image credits: description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep67_thumba.mp4',
 'short_prefix': '/home/user/ep67_short',
 'short_chapters': ['S02','S04','S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep67_spec.json','w'), indent=1, ensure_ascii=False)

t = LEAD; windows = []
for c in ch:
    n = len(c['shots']); seg = dur(c['audio']) + GAP + (n-1)*FADE
    if c['id'].startswith('X'): windows.append((t, t+seg))
    t += seg
total = t + OUTRO
print('chapters', len(ch), 'shots', sum(len(c['shots']) for c in ch))
print('interludes', [(round(a,1),round(b,1)) for a,b in windows])
print('total %.2f s (%.2f min)' % (total, total/60))

BASE, LIFT_, R = 0.13, 0.215, 1.6
expr = f'{BASE}'
for a,b in windows:
    expr += f'+{LIFT_-BASE}*(min(max((t-{a:.2f})/{R},0),1)-min(max((t-{b:.2f})/{R},0),1))'
A = f'{W}/music/Controlled_Chaos.mp3'; B = f'{W}/music/Meditation_Impromptu_02.mp3'; C = f'{W}/music/Firesong.mp3'
need = total + 6
order=[A,B,C]; chain=dur(A)+dur(B)+dur(C)-10
while chain < need:
    chain += dur(A)+dur(B)-10; order = order + [A,B]
n=len(order); ins=[x for p in order for x in ('-i',p)]
fg=''; prev='0:a'
for i in range(1,n):
    fg += f'[{prev}][{i}:a]acrossfade=d=5:c1=tri:c2=tri[x{i}];'; prev=f'x{i}'
fg += f"[{prev}]volume=eval=frame:volume='{expr}',afade=t=in:st=0:d=2.5[a2]"
subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',fg,'-map','[a2]','-t',f'{need:.2f}',
  '-ar','48000','-ac','2','-c:a','libmp3lame','-b:a','192k',f'{W}/music/bed.mp3'], check=True)
print('bed %.2f s (%d segments)' % (dur(f'{W}/music/bed.mp3'), n))
