#!/usr/bin/env python3
"""EP66 spec + music bed. English titles, Hinglish narration."""
import json, subprocess
EP = 66
W = '/home/user/.cache/ep66'
IMG = f'{W}/plate'
FADE, GAP, LEAD, OUTRO = 0.45, 5.5, 11.0, 34.0

def dur(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())

def shot(img, cap, stat=None, dim=None):
    return {'type':'hero','img':f'{IMG}/{img}','caption':cap,'credit':'','note':'','stat':stat,'dim':dim}

ORB, STE, RAMP = 'ch3_orbiter.jpg','ch3_stereo.jpg','pragyan_ramp.jpg'
CR, PAD, MOX = 'ch3_cleanroom.jpg','lvm3_pad.jpg','mox.jpg'
SP, SP2, SAM = 'southpole.jpg','southpole2.jpg','sample.jpg'
SPL, REG = 'splash1.jpg','regolith.jpg'

chapters = [
 ('S00', [
   shot(STE, 'August 2023: Vikram on the lunar surface.'),
   shot(ORB, 'Seen from orbit: India landed near the south pole.'),
   shot(MOX, 'Then the hard question: how do you bring it back?'),
 ]),
 ('X1', [
   shot(SP, 'The south pole: 14 days of light, 14 days of night.'),
   shot(CR, 'And a spacecraft nobody has built in India before.'),
 ]),
 ('S01', [
   shot(PAD, 'LVM3 can send about 8,000 kg toward the Moon.',
        ['8,000 kg', 'LVM3 capacity']),
   shot(CR, 'Chandrayaan-4 needs 9,200 kg.', ['9,200 kg', 'assembled stack']),
   shot(MOX, 'Two launches. One docking.'),
 ]),
 ('S02', [
   shot(MOX, 'Sriharikota, 30 December 2024.'),
   shot(CR, 'Two satellites, 220 kg each.'),
   shot(ORB, '16 January 2025: they docked.', ['SpaDeX', 'India\u2019s first docking']),
 ]),
 ('S03', [
   shot(CR, 'Propulsion module: pushes the stack to the Moon.'),
   shot(STE, 'Descender: the lander, with scoop and drill.'),
   shot(REG, 'Ascender: carries the sample off the surface.'),
   shot(ORB, 'Transfer module: waits in lunar orbit.'),
   shot(SPL, 'Re-entry module: comes home through the air.'),
 ]),
 ('S04', [
   shot(STE, 'Nobody has ever launched from the Moon except 3 nations.'),
   shot(ORB, 'Rendezvous in lunar orbit.'),
   shot(SP2, 'Automatic: the signal takes over a second each way.'),
 ]),
 ('S05', [
   shot(RAMP, 'A robotic arm with a scoop.'),
   shot(REG, 'A drill, two metres into the ground.'),
   shot(SAM, 'Vacuum-sealed containers, or the sample is ruined.',
        ['2-3 kg', 'scooped + drilled']),
 ]),
 ('S06', [
   shot(SAM, 'Apollo brought back 382 kg in total.', ['382 kg', 'Apollo, six landings']),
   shot(REG, 'The Soviets: 300 grams. China: 1.9 kg.'),
   shot(SP, 'This time: the south pole, where water ice may be.'),
 ]),
 ('X2', [
   shot(MOX, 'Fourteen days to do all of it.'),
   shot(PAD, 'And no second attempt if the window closes.'),
 ]),
 ('S07', [
   shot(SP, 'Near Shiv Shakti point, between two craters.'),
   shot(SP2, 'In 2026: studies near Mons Mouton.'),
   shot(STE, 'Fourteen Earth days of sunlight. That is the budget.'),
 ]),
 ('S08', [
   shot(MOX, '18 September 2024: approved at \u20b92,104 crore.', ['\u20b92,104 cr', 'Cabinet approval']),
   shot(PAD, '36 months meant late 2027. ISRO now says 2028.'),
   shot(CR, 'SpaDeX-2 and SpaDeX-3 are still "under study".'),
 ]),
 ('X3', [
   shot(ORB, 'Four things India has never done.'),
   shot(STE, 'All four in one mission.'),
 ]),
 ('S09', [
   shot(SPL, 'Docking. Launch from the Moon. Re-entry. Clean sample.'),
   shot(SAM, 'Only three nations have brought the Moon back.', ['3', 'nations so far']),
   shot(SP, 'India could be the fourth.'),
   shot(MOX, 'What should those 3 kg be tested for first?'),
 ]),
 ('X4', [
   shot(ORB, '2028, if the docking tests are done.'),
   shot(SPL, 'The hard part is not the Moon. It is the joining.'),
 ]),
]

ch = [{'id':cid,'audio':f'{W}/audio/{cid}.mp3','shots':s} for cid,s in chapters]
spec = {
 'ep': EP,
 'title': 'Chandrayaan-4: Five Modules, Two Rockets, 3 kg of Moon',
 'tagline': 'India ka pehla sample return, 2028',
 'cta': 'Those 3 kg of Moon soil: what should ISRO test first — water, age, or mining? Tell us in the comments.',
 'outro_sub': 'Sources and image credits: description.',
 'chapter_cards': False, 'motion': True,
 'workdir': W, 'music': f'{W}/music/bed.mp3', 'music_vol': 1.0, 'duck': True,
 'lead': LEAD, 'outro': OUTRO, 'gap': GAP,
 'out': '/home/user/ep66_chandrayaan4.mp4',
 'short_prefix': '/home/user/ep66_short',
 'short_chapters': ['S02','S04','S06'],
 'chapters': ch,
}
json.dump(spec, open('/home/user/ur_studio/ep66_spec.json','w'), indent=1, ensure_ascii=False)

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
A = f'{W}/music/Controlled_Chaos.mp3'; B = f'{W}/music/Impact_Moderato.mp3'; C = f'{W}/music/Firesong.mp3'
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
