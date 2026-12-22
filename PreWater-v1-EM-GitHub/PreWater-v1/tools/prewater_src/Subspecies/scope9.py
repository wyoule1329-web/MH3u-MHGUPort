from pathlib import Path
p=Path('Subspecies/code9.py')
a=p.read_text()
a=a.replace('  if ismodel or other:',"""  native=n.endswith(('em085_00_bodydata','em085_00_dttune'))
  missile=n.startswith('shell/em/em085_02_') or n=='effect/pel/em/em085_02u'
  if ismodel or other or native or missile:""").replace("nn=n.replace('em085_02','em085_13')","nn=n.replace('em085_02','em085_13').replace('em085_00','em085_13')").replace('if t==MRL:b=b.replace','if t in (MRL,DEF):b=b.replace')
a=a.replace('    cmpne r1,#123\n    bne 0x180ac4','    cmpne r1,#123\n    cmpne r1,#125\n    bne 0x180ac4').replace('    cmpeq r1,#123\n    moveq r1,#241','    bne exitcam\n    cmp r1,#123\n    cmpne r1,#125\n    moveq r1,#241\n exitcam:')
a=a.replace('    bhi 0x180300\n    push {r4-r6,lr}', '    bhi 0x182900\n    push {r4-r6,lr}')
p.write_text(a)
p=Path('Subspecies/actors9.py');a=p.read_text()
a=a.replace('  elif h==42 and t==plume.EFL',"""  elif h==42 and t==TEX and n.endswith(('em042_00_000_HQ_NOMIP','em042_00_001_HQ_NOMIP')):
   # Keep the particle alpha and silhouette. Remove the cold blue tint.
   im=np.array(tex.decode(b));im[:,:,:3]=(im[:,:,:3].max(2)[:,:,None]*np.array([1.,.88,.68])).astype('u1')
   b=encode(b,im)
  elif h==42 and t==plume.EFL""")
p.write_text(a)
