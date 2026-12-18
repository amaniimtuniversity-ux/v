#!/usr/bin/env python3
"""EP64 spec + music bed. Episode number: opener + end card only."""
import json, subprocess
EP = 64
W = '/home/user/.cache/ep64'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 34.0

def dur(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())

def shot(img, cap, stat=None, dim=None):
    return {'type':'hero','img':f'{IMG}/{img}','caption':cap,'credit':'','note':'','stat':stat,'dim':dim}

YR, WEB, COR, TUN, CHE = 'yr4_vlt.jpg','yr4_webb.jpg','corridor.jpg','tunguska.jpg','chelyabinsk.jpg'
DART, JWST, MOON, MSURF, MRO = 'dart.jpg','jwst.jpg','moon.jpg','moonsurface.jpg','mro.jpg'
EARTH, BENNU = 'earth.jpg','bennu.jpg'

chapters = [
 ('S00', [
   shot(YR, '27 December 2024. Chile. Ek chhota sa dhabba.'),
   shot(COR, 'Do mahine baad: 22 December 2032 ka raasta.',
        ['3.1%', 'peak impact probability']),
   shot(MOON, 'Aur phir nishana badal gaya.'),
 ]),
 ('X1', [
   shot(BENNU, 'Ek pathhar. Ek grah.'),
   shot(TUN, 'Yeh pehle bhi hua hai.'),
 ]),
 ('S01', [
   shot(MRO, 'Duniya bhar ki survey telescopes aasman scan karti hain.'),
   shot(BENNU, '60 meter: bees manzil ki building jitna.',
        ['60 m', 'JWST measurement, \\u00b1 7 m']),
   shot(TUN, '1908, Tunguska: usi size ka pathhar, 2,000 km\\u00b2 jungle.'),
 ]),
 ('S02', [
   shot(COR, 'Har raat photo, aur chance badhta gaya.',
        ['3.1%', '18 February 2025']),
   shot(CHE, 'Jo pathhar roshni kam dete hain, woh aakhri mein dikhte hain.'),
   shot(EARTH, 'Ek pathhar, poora grah.'),
 ]),
 ('S03', [
   shot(MRO, 'Phir data aaya — aur dar gir gaya.'),
   shot(YR, '8 March 2025: 2032 ka takrao khatam.',
        ['0.001%', 'residual risk']),
   shot(MOON, 'Par raaste mein ek aur cheez thi.'),
 ]),
 ('S04', [
   shot(MOON, '22 December 2032: Chaand se takrao?',
        ['4.3%', 'peak lunar impact probability']),
   shot(EARTH, 'Earth ke liye nahi. Chaand ke liye.'),
   shot(MSURF, 'Aur yeh number girta nahi tha.'),
 ]),
 ('S05', [
   shot(MSURF, 'Chaand par koi rehta nahi. Insaan safe.'),
   shot(MOON, 'Gravity kam — malba door tak udta hai.'),
   shot(EARTH, 'Lunar orbiters, satellites, Artemis ka raasta.'),
 ]),
 ('S06', [
   shot(JWST, '18 February 2026: James Webb ne dekha.',
        ['mag 30.5', 'faintest asteroid ever measured']),
   shot(WEB, 'Do observations. 291 din ka naya data.'),
   shot(MOON, 'Takrab to nahi — 22,900 km door se guzrega.',
        ['22,900 km', 'miss distance, \\u00b1 800 km']),
 ]),
 ('X2', [
   shot(YR, 'Ek telescope. Do saal bachaye.'),
   shot(EARTH, 'Aur ek sawaal khaali.'),
 ]),
 ('S07', [
   shot(JWST, 'Gaia ke stars reference bane.'),
   shot(WEB, 'NIRCam: ek pixel ke dasve hisse tak.'),
   shot(EARTH, 'Ground telescopes 2028 tak kuch nahi dekh sakti.'),
 ]),
 ('S08', [
   shot(DART, '2022: DART ne asteroid ka orbit badal diya.',
        ['DART', 'first planetary defence test']),
   shot(EARTH, '2027: NEO Surveyor infrared mein scan karega.'),
   shot(COR, '1% chance aur 50 saal: alert ka rule.'),
 ]),
 ('X3', [
   shot(BENNU, 'Aur jo abhi nahi mila?'),
   shot(EARTH, 'Woh sawaal baaki hai.'),
 ]),
 ('S09', [
   shot(CHE, '2013: 20 meter, kisi ne pehle nahi dekha.'),
   shot(BENNU, '140 meter se bade: ek bada hissa abhi bhi gayab.',
        ['~40%', 'not yet discovered']),
   shot(MSURF, 'Warning time hi sab kuch hai.'),
   shot(MOON, '22 December 2032: aasman khaali. Aapka jawaab?'),
 ]),
 ('X4', [
   shot(EARTH, 'Agla pathhar.'),
   shot(MOON, 'Agli baar, taiyaari.'),
 ]),
]

ch = [{'id':cid,'audio':f'{W}/audio/{cid}.mp3','shots':s} for cid,s in chapters]
spec = {
 'ep': EP,
 'title': '2024 YR4: Woh Pathhar Jo Chaand Se Takra Sakta Tha',
 'tagline': 'Ek asteroid, do khatre, do saal',
 'cta': 'Agar pata chale ki das saal baad asteroid aa raha hai, sabse pehle kya karna chahiye? Comments mein likhiye.',
 'outro_sub': 'Sources and image credits: description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep64_asteroid.mp4',
 'short_prefix': '/home/user/ep64_short',
 'short_chapters': ['S02','S04','S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep64_spec.json','w'), indent=1)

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
A = f'{W}/music/Controlled_Chaos.mp3'; B = f'{W}/music/The_Descent.mp3'; C = f'{W}/music/Firesong.mp3'
need = total + 6
chain = dur(A)+dur(B)+dur(C)-10; order = [A,B,C]
while chain < need:
    chain += dur(A)+dur(B)-10; order = order + [A,B]
n = len(order)
ins = [x for p in order for x in ('-i',p)]
fg = ''; prev = '0:a'
for i in range(1,n):
    fg += f'[{prev}][{i}:a]acrossfade=d=5:c1=tri:c2=tri[x{i}];'; prev = f'x{i}'
fg += f"[{prev}]volume=eval=frame:volume='{expr}',afade=t=in:st=0:d=2.5[a2]"
cmd = ['ffmpeg','-v','error','-y'] + ins + ['-filter_complex',fg,'-map','[a2]','-t',f'{need:.2f}',
       '-ar','48000','-ac','2','-c:a','libmp3lame','-b:a','192k',f'{W}/music/bed.mp3']
subprocess.run(cmd, check=True)
print('bed %.2f s (%d segments)' % (dur(f'{W}/music/bed.mp3'), n))
