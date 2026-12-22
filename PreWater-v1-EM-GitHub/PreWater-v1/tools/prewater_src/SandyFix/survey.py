from group import *
from collections import Counter,defaultdict
from functools import lru_cache
reg=[q for q,_ in s.Sim(v9).table()]
custom=reg[-36:]
@lru_cache(None)
def getb(q):
 try:return qq(q)[-1][2]
 except:return None
def target(q):
 try:return en(q)[4].decode().replace('Hunt a ','').replace('Hunt an ','').replace('Hunt the ','').split('\r')[0]
 except:return '?'
def details(q):
 b=getb(q)
 if b is None:return str(q)+'?'
 return f'{q}({b[18]})'+target(q)
def survey():
 out={}
 for p in range(0x180000,len(v9)-12,4):
  q=f.u(v9,p)
  if q in reg and f.u(v9,p+4)in order:out[q]=(p,f.u(v9,p+4),v9[p+8])
 return out
board=survey()
if __name__=='__main__':
 print(len(reg),len(custom),len(board),[hex(i[0]) for i in list(board.values())[:2]], [hex(i[0]) for i in list(board.values())[-2:]])
 print('missing',[(q,getb(q)[18]if getb(q)else '-')for q in reg[:-36] if q not in board][:32])
 print('native',Counter(getb(q)[18]if getb(q) else -1 for q in order if 11100<q<11500))
 print('group differences',set(reg)&set(order))
 for i in range(11,15):
  print('G',i-10)
  original=[q for q in order if 11100<q<11500 and getb(q)and getb(q)[18]==i]
  print(' '.join(str(q%100)+'.'+target(q)[:13]for q in original if not order[q] and getb(q)[16]in [0,1,3])[:850])
  print('DE',', '.join(str(q)+'>'+str(board[q][1])+':'+target(q)[:16]for q in reg[:-36] if q in board and getb(q)and getb(q)[18]==i)[:850])
  print('new',', '.join(str(q)+':'+target(q)[:17]for q in custom if getb(q)and getb(q)[18]==i))
