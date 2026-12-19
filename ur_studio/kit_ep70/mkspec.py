#!/usr/bin/env python3
"""EP70 spec + music bed."""
import json, subprocess
EP = 70
W = '/home/user/.cache/ep70'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 34.0
FF = '/home/user/ur_studio/bin/ffprobe'

def dur(p):
    return float(subprocess.check_output([FF, p]).decode().strip().split(': ')[-1])

def shot(img, cap, stat=None):
    return {'type':'hero','img':f'{IMG}/{img}.jpg','caption':cap,'credit':'','note':'','stat':stat,'dim':None}

RAM, RCAM, HARDY, TRIN, WREN = 'ramanujan','ramanujan_cam','hardy','trinity','wren'
HOUSE, ERODE, TEMP, STAT, ROG = 'house','erode','sarangapani','statue','rogers400'

chapters = [
 ('S00', [
   shot(RAM,   'Ek clerk ne Cambridge ko chitthi likhi.'),
   shot(HARDY, 'Hardy ko pehle shak tha: dhokha?',
        ['Jan 1913','9 page, 120 theorems']),
   shot(RCAM,  'Chaar saal baad woh Cambridge mein tha.'),
 ]),
 ('S01', [
   shot(ERODE, 'Erode, battis December unnees sau sattasi.',
        ['22 Dec 1887','janam']),
   shot(HOUSE, 'Kumbakonam: bachpan ka ghar.'),
   shot(TEMP,  'Ek mandir wala kasba, aur ek slate.'),
 ]),
 ('X1', [
   shot(HOUSE, 'Ek chhota ghar.'),
   shot(ERODE, 'Ek badi zindagi.'),
   shot(TEMP,  'Kumbakonam, Tamil Nadu.'),
 ]),
 ('S02', [
   shot(RAM,   '"Sir, main apna parichay dena chahta hoon."'),
   shot(HARDY, '"Inhe main bilkul samajh nahi paaya."'),
   shot(STAT,  'May 1913: Madras University ki scholarship.',
        ['May 1913','research scholarship']),
 ]),
 ('S03', [
   shot(TRIN,  'April 1914: Trinity College, Cambridge.',
        ['1914','WWI se pehle']),
   shot(RAM,   'Result the. Proof nahi the.'),
   shot(RCAM,  '1918: FRS, aur Trinity ka Fellow.',
        ['2 May 1918','FRS']),
 ]),
 ('S04', [
   shot(RAM,   'Putney nursing home, 1918.'),
   shot(HARDY, 'Hardy ki taxi: number 1729.'),
   shot(ROG,   '1729 = 1\u00b3+12\u00b3 = 9\u00b3+10\u00b3.',
        ['1729','sabse chhota taxicab number']),
 ]),
 ('S05', [
   shot(ROG,   'Partition: ek number ko todne ke kitne tareeke.',
        ['3,972,999,029,388','p(200), exactly']),
   shot(RAM,   'Paanch: saat. Bees: chhe sau sattais.',
        ['p(5) = 7','p(20) = 627']),
   shot(STAT,  'Aur Hardy ke saath: ek formula, jo kareeb se bata de.'),
 ]),
 ('X2', [
   shot(WREN,  'Proof baad mein aata hai.'),
   shot(TRIN,  'Result pehle.'),
   shot(TEMP,  'Kumbakonam se Cambridge.'),
 ]),
 ('S06', [
   shot(WREN,  'Lost notebook: Wren Library, Trinity.'),
   shot(RAM,   '1919-20: chhe sau se zyada formula, bina proof.',
        ['600+','formula, aakhri saal']),
   shot(HOUSE, 'India wapasi, 1919.'),
 ]),
 ('S07', [
   shot(ROG,   'Mock theta functions: ek so saal baad physics mein.'),
   shot(WREN,  'Aaj bhi prove ho rahe hain.'),
   shot(RCAM,  'Paanch volumes: Bruce Berndt.'),
 ]),
 ('X3', [
   shot(STAT,  'Ek statue Kumbakonam mein.'),
   shot(RAM,   'Ek tasveer 1913 ki.'),
   shot(HOUSE, 'Ek ghar, jahan sab shuru hua.'),
 ]),
 ('S08', [
   shot(STAT,  'Chhabbis April unnees sau bees. Umar battis.',
        ['26 Apr 1920','age 32']),
   shot(RCAM,  'Peechhe: teen hazaar nau sau se zyada result.'),
   shot(TEMP,  'Baees December: National Mathematics Day.'),
 ]),
 ('S09', [
   shot(RAM,   'Sirf ek notebook, ek slate, aur zid.'),
   shot(TEMP,  'Sawaal: genius paida hota hai, ya banaya jaata hai?'),
   shot(HOUSE, 'Kumbakonam, Tamil Nadu.'),
 ]),
 ('X4', [
   shot(TRIN,  'Trinity College.'),
   shot(WREN,  'Wren Library.'),
   shot(ROG,   'Ek formula jo abhi bhi khula hai.'),
 ]),
]
ch = [{'id':cid,'audio':f'{W}/audio/{cid}.mp3','shots':s} for cid,s in chapters]
spec = {
 'ep': EP,
 'title': 'Ramanujan: The Clerk Who Rewrote Mathematics',
 'tagline': '1913 ki ek chitthi, aur ek so saal ka kaam',
 'cta': 'Genius paida hota hai, ya banaya jaata hai? Comments mein likhiye.',
 'outro_sub': 'Sources and image credits: description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep70_ramanujan.mp4',
 'short_prefix': '/home/user/ep70_short',
 'short_chapters': ['S02','S04','S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep70_spec.json','w'), indent=1)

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
A = f'{W}/music/Snowdrop.mp3'; B = f'{W}/music/Bittersweet.mp3'; C = f'{W}/music/Fretless.mp3'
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
