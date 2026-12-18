#!/usr/bin/env python3
"""EP65 spec + music bed. Titles English, narration Hinglish."""
import json, subprocess
EP = 65
W = '/home/user/.cache/ep65'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 34.0

def dur(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())

def shot(img, cap, stat=None, dim=None):
    return {'type':'hero','img':f'{IMG}/{img}','caption':cap,'credit':'','note':'','stat':stat,'dim':dim}

BSS, BAK, BAKN = 'bss_manuscript.jpg','bakhshali.jpg','bakhshali_num.jpg'
GW, UJ, ARY = 'gwalior.jpg','ujjain.jpg','aryabhata.jpg'
KHW, FIB, PALM, CYC = 'khwarizmi.jpg','fibonacci.jpg','palmleaf.jpg','cyclicquad.jpg'

chapters = [
 ('S00', [
   shot(BSS, '628 CE. Ujjain. One book.'),
   shot(BAKN, 'And one small round mark.'),
   shot(PALM, 'Behind it: three thousand years of argument.'),
 ]),
 ('X1', [
   shot(BAK, 'First a placeholder. Then a number.'),
   shot(UJ, 'The line was drawn in India.'),
 ]),
 ('S01', [
   shot(BAK, 'A placeholder only holds a place.'),
   shot(PALM, 'Roman numerals had no zero at all.'),
   shot(BAKN, '105 and 15: one empty space apart.', ['1 gap', 'two very different numbers']),
 ]),
 ('S02', [
   shot(BSS, 'Dhana. Rina. Shunya.'),
   shot(BSS, 'Chapter 18, sutras 30 to 35.', ['0', 'finally a number']),
   shot(PALM, 'Written in verse, in Sanskrit.'),
 ]),
 ('S03', [
   shot(UJ, '598: Bhinmal. 628: Ujjain.', ['628 CE', 'Brahmasphutasiddhanta']),
   shot(BSS, 'Twenty-five chapters: astronomy, algebra, geometry.'),
   shot(CYC, "Brahmagupta's formula: area of a cyclic quadrilateral."),
 ]),
 ('S04', [
   shot(BSS, 'And in one place, he was wrong.'),
   shot(BAK, 'Zero divided by zero is NOT zero.'),
   shot(PALM, 'Five centuries later: "infinite quantity".'),
 ]),
 ('S05', [
   shot(KHW, 'Baghdad, 8th century: al-Khwarizmi.'),
   shot(FIB, '1202: Liber Abaci carries it to Europe.'),
   shot(BAKN, 'Florence, 1299: a ban on "infidel numerals".'),
 ]),
 ('S06', [
   shot(GW, '876 CE. Chaturbhuj temple, Gwalior.'),
   shot(GW, 'Cut into the stone: 270.', ['270', 'a zero, in stone']),
   shot(BAKN, 'Not in a book. In the bazaar.'),
 ]),
 ('X2', [
   shot(ARY, '499 CE: Aryabhata had already done the hard part.'),
   shot(PALM, 'A tradition, century after century.'),
 ]),
 ('S07', [
   shot(BAKN, 'No zero, no place value.'),
   shot(CYC, 'No zero, no algebra, no calculus.'),
   shot(UJ, 'And no computer: only 0 and 1.'),
 ]),
 ('S08', [
   shot(ARY, 'Aryabhata, 499 CE.'),
   shot(KHW, '"Arabic numerals" is the wrong name.'),
   shot(PALM, 'India to Baghdad to Europe.'),
 ]),
 ('X3', [
   shot(GW, 'Stone does not lie.'),
   shot(FIB, 'Paper carried it further.'),
 ]),
 ('S09', [
   shot(BSS, 'No portrait of Brahmagupta survives.'),
   shot(PALM, 'Only his book, in later copies.'),
   shot(BAKN, 'And one small round mark.'),
   shot(UJ, 'So: what would not exist without zero?'),
 ]),
 ('X4', [
   shot(GW, '876 to 2026.'),
   shot(BAK, 'The smallest number. The biggest idea.'),
 ]),
]

ch = [{'id':cid,'audio':f'{W}/audio/{cid}.mp3','shots':s} for cid,s in chapters]
spec = {
 'ep': EP,
 'title': 'Brahmagupta: The Man Who Made Zero a Number',
 'tagline': '628 CE, Ujjain, chapter 18',
 'cta': 'If zero had never been a number, which of these would not exist today — phone, money, or science? Tell us in the comments.',
 'outro_sub': 'Sources and image credits: description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep65_zero.mp4',
 'short_prefix': '/home/user/ep65_short',
 'short_chapters': ['S02','S04','S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep65_spec.json','w'), indent=1, ensure_ascii=False)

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
order = [A,B,C]; chain = dur(A)+dur(B)+dur(C)-10
while chain < need:
    chain += dur(A)+dur(B)-10; order = order + [A,B]
n = len(order)
ins = [x for p in order for x in ('-i',p)]
fg=''; prev='0:a'
for i in range(1,n):
    fg += f'[{prev}][{i}:a]acrossfade=d=5:c1=tri:c2=tri[x{i}];'; prev=f'x{i}'
fg += f"[{prev}]volume=eval=frame:volume='{expr}',afade=t=in:st=0:d=2.5[a2]"
subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',fg,'-map','[a2]','-t',f'{need:.2f}',
  '-ar','48000','-ac','2','-c:a','libmp3lame','-b:a','192k',f'{W}/music/bed.mp3'], check=True)
print('bed %.2f s (%d segments)' % (dur(f'{W}/music/bed.mp3'), n))
