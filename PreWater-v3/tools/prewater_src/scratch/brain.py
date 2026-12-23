from probe import *
lens=Path('scratch/3u.elf').read_bytes()[0xe31770:0xe31770+0x72]
v=emc3(61);w=emcg()
def filt(s):return emc.em_only(s,61,lens)
def tokens(s):return emc.tokens(s,lens)
if __name__=='__main__':
 for k,l in enumerate(v):
  ops=set()
  for i,s in enumerate(l):
   try:
    t=tokens(filt(s))
    assert t[-1]==b'\xff'
    ops|=set(x[0] for x in t)
   except:print('bad',k,i)
  print(k,'ops',' '.join('%02x'%op for op in sorted(ops)))
 print('g8',filt(v[8][0]).hex(),w[8][0].hex())
 print('v0',filt(v[0][0]).hex(),w[0][0].hex())
