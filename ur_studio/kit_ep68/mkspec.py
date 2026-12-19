#!/usr/bin/env python3
"""EP68 spec + music bed."""
import json, subprocess
EP = 68
W = '/home/user/.cache/ep68'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 34.0
FF = '/home/user/ur_studio/bin/ffprobe'

def dur(p):
    out = subprocess.check_output([FF, p]).decode().strip()
    return float(out.split(': ')[-1])

def shot(img, cap, stat=None):
    return {'type':'hero','img':f'{IMG}/{img}.jpg','caption':cap,'credit':'','note':'','stat':stat,'dim':None}

AUR, APOL, CARR, CME, FLR = 'aurora','aurora_polar','carrington','cme68','flare2026'
HAL, COR = 'sun_halpha','corona'
GRID, PSLV, SDO, STAR, TEL = 'grid','pslv68','sdo_sun','starlink','telegraph'

chapters = [
 ('S00', [
   shot(AUR,   'Pehli September, 1859.'),
   shot(CARR,  'Carrington ne sooraj par safed roshni dekhi.',
        ['1 Sep 1859','pehla solar flare, records mein']),
   shot(TEL,   'Satrah ghante baad: telegraph lines mein current.'),
   shot(APOL,  'Us raat aurora Panama tak dikha.'),
 ]),
 ('S01', [
   shot(CME,   'Teen khatre: flare, CME, aur solar wind.',
        ['CME','1-3 din ka safar']),
   shot(SDO,   'Flare ki roshni aath minute mein pahunchti hai.',
        ['8 min','sooraj se zameen']),
   shot(FLR,   '2026: ek X-class flare, bilkul aisa hi.'),
 ]),
 ('X1', [
   shot(CARR,  '1859. Ek raat.'),
   shot(APOL,  'Poori duniya ne dekha.'),
 ]),
 ('S02', [
   shot(TEL,   'Battery nikaal do — line phir bhi chalti rahi.'),
   shot(CARR,  'Bombay ke Colaba magnetometer ne woh raat record ki.'),
   shot(APOL,  'Aurora Panama tak. Akhbaar roshni mein padhi.',
        ['-1750 nT','Carrington storm, estimated']),
 ]),
 ('S03', [
   shot(HAL,   'March 1989: ek active region, kai flares.',
        ['-589 nT','Dst, 13 March 1989']),
   shot(GRID,  'Quebec ka grid 92 second mein gir gaya.',
        ['92 s','poora grid collapse']),
   shot(AUR,   'Aurora Texas aur Florida tak.'),
 ]),
 ('S04', [
   shot(GRID,  'GIC: transformer ka core saturate, aur garam.'),
   shot(AUR,   'Aasman ka current zameen par voltage banaata hai.'),
 ]),
 ('X2', [
   shot(TEL,   'Battery nahi. Aasman.'),
   shot(GRID,  '1989. Quebec. Andhera.'),
 ]),
 ('S05', [
   shot(STAR,  'Feb 2022: 38 Starlink satellites jalke wapas.',
        ['38 of 49','G1 storm, Feb 2022']),
   shot(SDO,   'Hawa garam hui — aur drag badh gaya.'),
   shot(AUR,   'May 2024, G5: 10,000 satellites ne orbit badla.',
        ['G5','May 2024']),
 ]),
 ('S06', [
   shot(FLR,   'Jan 2026: AR 4341, X1.9 flare.',
        ['X1.9','18 January 2026']),
   shot(CME,   'Full halo CME — seedha hamari taraf.',
        ['25 h','Sun se Earth tak']),
   shot(AUR,   'G4 storm. Aurora Alabama tak. S4 radiation storm.',
        ['S4','first since 2003']),
 ]),
 ('S07', [
   shot(CME,   'Waqt: 8 minute, 15-60 ghante, ya 1 ghanta.',
        ['L1','~1 ghanta pehle alert']),
   shot(APOL,  'L1 point par ek satellite — wahi trick.'),
   shot(SDO,   'Isliye sooraj ke aur paas jaana padta hai.'),
 ]),
 ('X3', [
   shot(STAR,  '2022. 38 satellites.'),
   shot(AUR,   '2024. G5.'),
 ]),
 ('S08', [
   shot(PSLV,  'Sep 2023: PSLV-C57, Aditya-L1.',
        ['L1','halo orbit, 6 Jan 2024']),
   shot(FLR,   'Feb 2025: SUIT ne pehli baar X6.3 ka kernel dekha.'),
   shot(CME,   'VELC: 1.3 lakh km upar shock, 1,700 km/s.',
        ['1,700 km/s','27 May 2024']),
   shot(COR,   '2026: Aditya-L1 + Proba-3, pehla CME energy budget.'),
 ]),
 ('S09', [
   shot(GRID,  'India: lambi lines, purane transformers.'),
   shot(AUR,   'Agla storm bina bulaye aayega.'),
   shot(SDO,   'Ek din pehle warning mile to?'),
 ]),
 ('X4', [
   shot(PSLV,  '2023. Aditya-L1.'),
   shot(COR,   'Ab aankh sooraj par hai.'),
 ]),
]

ch = [{'id':cid,'audio':f'{W}/audio/{cid}.mp3','shots':s} for cid,s in chapters]
spec = {
 'ep': EP,
 'title': 'Solar Storms: The Day the Sun Could Switch Off the World',
 'tagline': '1859, 1989, 2026 — aur agla',
 'cta': 'Ek din pehle warning mil jaaye to aap sabse pehle kya band karte? Comments mein likhiye.',
 'outro_sub': 'Sources and image credits: description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep68_solarstorm.mp4',
 'short_prefix': '/home/user/ep68_short',
 'short_chapters': ['S02','S04','S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep68_spec.json','w'), indent=1)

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
A = f'{W}/music/Interloper.mp3'; B = f'{W}/music/Anguish.mp3'; C = f'{W}/music/Decline.mp3'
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
