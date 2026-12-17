"""Apply changes found in the board pass to the editable plan, notes and the directions for Tela."""
from prep import *
if any(x["raw"] for x in rows(E/"Cuts.csv")):sys.exit("This board pass predates the live edit. Use conform.py.")
def change(key,**kwargs):
 c=plan['cuts'][int(key)-1]
 if 'start' in kwargs:kwargs['from']=kwargs.pop('start')
 c.update(kwargs)
 for field,nam in [('k1','from'),('k2','to')]:
  f=plan['frame'][int(c[field][1:])]
  if f['shot']!=c['shot']:continue
  f.update(pose=c[nam],camera=c['camera'],set=c['set'])
change(5,to='the last three beads fade completely out as the shutter closes to a thin emerald edge, absolute signal silence')
change(10,start='only a hairline of violet between leaves. Empty black sky at left, no beads yet')
change(12,start='in the doorway the broken antler prisoner holds a glowing lantern, two guards push each leaf toward center. All three clasps still unlatched')
change(15,start='hands lower toward amber orb while both operators look ahead. Sudden movement of the lead palm drives the orb forward')
change(25,to='a green wave overruns the room. Write one last blue stroke, release the stylus abruptly, torso slumps out of frame as the teal and gold mask and robes collapse against the base of the wall. No gore')
change(32,set='Three-eyed stone face of the memory sculpture on timber pedestal, centered, warm observatory. Three eyes only; one in forehead')
change(38,start='Hatchling has drawn tablet against padded chest with both hands and begins to look up as Solanum finishes the open palm gesture')
change(48,set='Extreme detail on the same two feathered hands only. The upper hand enters from upper right, lower hand from lower left. Timber wall in soft darkness. No faces in shot. A real projection expands between the hands',camera='lift only a little, macro, the hands remain at opposite sides, lit by the expanding miniature star field')
change(50,set='Extreme detail only. Long fingers of one hand entering from upper right touch one padded glove entering from lower left. Miniature galaxy fades to a mote. Do not cut away to faces.')
change(53,start='gloved fingers begin turning the control under panel, right edge of wrist rotates toward us',to='glove finishes turning, eases grip and pulls back a fraction, blue pinpoint follows a clockwise arc around the rim to upper right and teal reflections roll over visor. No writing or obstructions on flat blank glass')
change(54,set='First-person view of the astronaut, two ochre sleeves from bottom corners ending in two thick black gloves. The glass hourglass with two upright gold handgrips is locked into the brass mount in the center. Behind it are gold masks. No other hands or people.',start='the two separated hands open, palms approaching handles. Wrist angle adjusts independently',to='both gloves close firmly on corresponding handles, thumbs oppose the fingers, elbows draw slightly inward as stops release. Hands stay in contact',camera='first person, shift a few centimeters toward core while bracing, cool violet from center lights both palms')
change(55,start='both grips locked inside mittens, knees flexed and shoulders bear weight of core in open clamps',to='core slides entirely up and out toward left at constant physical scale, visitor steps back to counterbalance, pulls it against torso with both hands. Empty pedestal, masks go dim.')
change(64,to='right hand lands on membrane as left rises for following soft stroke, wrists relax, helmet dips forward to beat')
change(67,set='Close on one blue four-eyed musician with orange open helmet, holding a small rectangular harmonica to lips. Other players outside frame.')
change(71,camera='very slow backward drift from center of circle at human eye height. Warm firelight bounces off every instrument')
change(77,start='macro view inside the incandescent pearl, cinders flying inward, near black edges framing the compressed molten center')
(E/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
with (E/'Beats.psv').open('w') as out:
 for c in plan['cuts']:
  print('|'.join([str(c['b']),('+' if c['join'] else '')+c['name'],'Prompts/'+c['k1']+'.json',c['title'],c['set'],c['from'],c['to'],c['camera'],c['sound']]),file=out)
main()
rws=rows(E/'Assembly.csv')
assert not any(r['raw'] for r in rows(E/'Cuts.csv'))
for r in rws:
 i=int(r['shot'][1:])
 if i in [8,9,12,13,39,40,41,42,43,44,45,46,47,48,49,50,51]:r['color']='vault'
 if i in [16,17,24,31,52,56,61,62,63,76]:r['color']='storm'
 if i in [23,27,77,78,79,80]:r['color']='sun'
 if i in [9,11,37,43,50,64,70,72]:r['fit']='fit'
write(E/'Cuts.csv',rws)
