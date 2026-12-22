from collect import *
def name(q):
 if q not in ref:return str(q)+'?'
 t=ref[q][3]
 for r in ['Hunt an ','Hunt a ','Hunt the ','Hunt ','Slay a ','Slay an ','Slay ','Survive until time expires or deliver a Paw Pass Ticket']:t=t.replace(r,'')
 return str(q)+'.'+(t or 'TOUR')[:19]
if __name__=='__main__':
 print('missing',de.keys()-ref.keys())
 for i in range(11,15):
  print(' '.join(name(q)for q in order if q in ref and ref[q][1]==i and q<20000 and not order[q]))
  print('OUR',' '.join(name(q)for q in custom+[11369]if q in ref and ref[q][1]==i))
 print('our',(set(custom)-ref.keys()))
 a=np.frombuffer(v9,'<u4',1589248//4,256)
 def offs(val):return np.where((a&0xfff00fff)==(f.u(asm(0,f'ldrh r1,[r0,#{val}]'))&0xfff00fff))[0]
 print([hex(int(i)*4)for i in offs(92) if min(abs(offs(98)-i))<40])
