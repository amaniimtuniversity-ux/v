#!/usr/bin/env python3
"""EP69 spec + music bed."""
import json, subprocess
EP = 69
W = '/home/user/.cache/ep69'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 34.0
FF = '/home/user/ur_studio/bin/ffprobe'

def dur(p):
    return float(subprocess.check_output([FF, p]).decode().strip().split(': ')[-1])

def shot(img, cap, stat=None):
    return {'type':'hero','img':f'{IMG}/{img}.jpg','caption':cap,'credit':'','note':'','stat':stat,'dim':None}

BHAR, MAIT, GANG, GBUI, SCHI = 'bharati','maitri','gangotri','gangotri_build','schirmacher'
LARS, LAKE, ICE, MFLAG, MAP, SHIP = 'larsemann','lake','ice','maitri_flag','larsemann_map','ship'

chapters = [
 ('S00', [
   shot(ICE,  'December 1981. Goa se ek jahaz chala.'),
   shot(SHIP, 'Kisi ko bataya nahi gaya ki woh kahan ja rahe hain.'),
   shot(BHAR, 'Aaj wahan India ke do station chalte hain.'),
 ]),
 ('S01', [
   shot(LARS, 'Larsemann Hills: Gondwana ka ek tukda.',
        ['96 million yrs','India + Antarctica, ek zameen']),
   shot(ICE,  'Antarctic ki barf mausam ka engine hai.'),
   shot(MAP,  'Aur jo wahan kaam karta hai, woh table par baithta hai.'),
 ]),
 ('X1', [
   shot(GBUI, '1983.'),
   shot(SHIP, 'Sattattar din ka rasta.'),
   shot(ICE,  'Ek mahadeep, jahan sirf science chalti hai.'),
 ]),
 ('S02', [
   shot(SHIP, 'Polar Circle, chhe December 1981.',
        ['21 log','pehli expedition']),
   shot(ICE,  'Sattattar din, ikkees hazaar kilometre.',
        ['77 din','21,000 km']),
   shot(LARS, 'Das din: barf aur chattanon par kaam.'),
 ]),
 ('S03', [
   shot(GBUI, '1983: Dakshin Gangotri, aath hafton mein.',
        ['81 log','8 hafte']),
   shot(GANG, 'Wahan India ka pehla Antarctic daak ghar khula.'),
   shot(GANG, 'Aur 1990: station barf ke neeche chala gaya.',
        ['1990','decommissioned']),
 ]),
 ('S04', [
   shot(MAIT, '1989: Maitri, Schirmacher Oasis.',
        ['1989','doosra station']),
   shot(SCHI, 'Novolazarevskaya se sirf paanch kilometre door.',
        ['5 km','Russian station']),
 ]),
 ('X2', [
   shot(LAKE,  'Ek oasis.'),
   shot(SCHI,  'Barf ke beech zameen.'),
   shot(LARS,  'Chattanein, jo kahani sunti hain.'),
 ]),
 ('S05', [
   shot(BHAR, 'Bharati, atharah March do hazaar baarah.',
        ['134 containers','127 din mein assemble']),
   shot(LAKE, 'Larsemann Hills: do hazaar ek sau baisath square metre.'),
   shot(MAP,  'Maitri se teen hazaar kilometre door.',
        ['3,000 km','East Antarctica']),
 ]),
 ('S06', [
   shot(BHAR, 'AGEOS: ISRO ka ground station, Bharati ke paas.',
        ['AGEOS','ISRO, Bharati']),
   shot(ICE,  'Cartosat aur Resourcesat ka data, seedha NRSC.'),
   shot(LARS, 'Polar orbit ka gap: Antarctica se bharta hai.'),
 ]),
 ('S07', [
   shot(ICE,  '2022: Indian Antarctic Act.',
        ['Act No. 13','2022']),
   shot(MAP,  'Bina permit Antarctica jaana — ab galat hai.'),
 ]),
 ('X3', [
   shot(BHAR,  'Stilts par khadi building.'),
   shot(MAIT,  'Container se bana ghar.'),
   shot(MFLAG, 'Aur bahar, sirf barf.'),
 ]),
 ('S08', [
   shot(MAP,   '1983: consultative status, voting ka haq.',
        ['12 Sep 1983','consultative member']),
   shot(MFLAG, 'Larsemann Hills par ek jhagda bhi hua.'),
   shot(LAKE,  'Kochi, 2024: chhiyalisvin Antarctic Treaty meeting.',
        ['ATCM 46','Kochi, 2024']),
 ]),
 ('S09', [
   shot(ICE,  'Ek ship. Hazaaron kilometre. Ek winter.'),
   shot(MAIT, 'Aur Maitri ab purana ho raha hai.'),
   shot(LAKE, 'Ek cheez le ja sakte hain. Kya le jaate?'),
 ]),
 ('X4', [
   shot(LAKE,  'Sawaal khaali hai.'),
   shot(ICE,   'Agli expedition.'),
   shot(BHAR,  'Larsemann Hills, Antarctica.'),
 ]),
]
ch = [{'id':cid,'audio':f'{W}/audio/{cid}.mp3','shots':s} for cid,s in chapters]
spec = {
 'ep': EP,
 'title': 'Bharati: The Container City India Built in Antarctica',
 'tagline': '1981 se aaj tak, teen station',
 'cta': 'Antarctica mein poora saal bitana pade, ek cheez le ja sakte hain — kya le jaate? Comments mein likhiye.',
 'outro_sub': 'Sources and image credits: description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep69_bharati.mp4',
 'short_prefix': '/home/user/ep69_short',
 'short_chapters': ['S02','S04','S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep69_spec.json','w'), indent=1)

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
A = f'{W}/music/Snowdrop.mp3'; B = f'{W}/music/Fretless.mp3'; C = f'{W}/music/Bittersweet.mp3'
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
cmd = ['/home/user/ur_studio/bin/ffmpeg','-v','error','-y'] + ins + ['-filter_complex',fg,'-map','[a2]','-t',f'{need:.2f}',
       '-ar','48000','-ac','2','-c:a','libmp3lame','-b:a','192k',f'{W}/music/bed.mp3']
subprocess.run(cmd, check=True)
print('bed %.2f s (%d segments)' % (dur(f'{W}/music/bed.mp3'), n))
