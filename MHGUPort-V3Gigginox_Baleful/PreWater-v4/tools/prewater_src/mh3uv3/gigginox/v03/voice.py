"""Cafe DSPW mono Nintendo DSP-ADPCM -> NX native wave resource.
The sample payload already uses the same 14-sample frames on both systems."""
from scan import *
import csv
def convert(src,base):
 assert src[:4]==b'DSPW' and up('>I',src,24)[0]==1
 assert base[:8]==b'\2\0\0\0\1\0\0\1' and not any(base[56:96])
 count,nibbles,rate=up('>3I',src,32);raw=(nibbles+1)//2
 assert rate==48000 and raw==(count+1)//2+(count+13)//14
 assert not any(src[96:100])
 header=bytearray(base[:120]);header[8:16]=pk('<If',raw,count/rate)
 header[24:56]=pk('<16h',*up('>16h',src,60))
 header[96:120]=pk('<6I',count,rate,0,0,count-1,0)
 size=(raw+255)&~255
 assert len(src)>=128+raw
 body=src[128:128+raw];assert max(body[::8])<128
 return bytes(header)+body.ljust(size,b'\0')

def voices():
 # Use only the monster's own 43 wave keys in em003_12. Player and common
 # cues have separate files and stay byte-identical.
 data=w.cafe('arc/sound/se/em/em004/snd_em004.arc')
 mapping={
 'se_fs':'FS_WalkM','se_fs_ceiling':'FS_Wall','se_landing':'landing','se_sliding':'SlidingL',
 'se_fly_mvmt':'se_mvmt_A','se_mvmt_rubber01':'BD_02','se_mvmt_rubber02':'Else_kishimi',
 'se_bite':'Mouth_05','se_wing':'WS_Heavy','se_whoosh':'WS_Lite','se_whoosh02':'WS_Middle',
 'vo_atk':'vc_attack1','vo_pre_breath_atk':'vc_yocho2','vo_breath_atk':'vc_bress1',
 'vo_bite':'vc_attack3','vo_threat01':'vc_yocho3','vo_threat02':'vc_tuika1',
 'vo_atk_new01':'vc_egg2','vo_atk_new02':'vc_press1','vo_atk_new03':'vc_gas2',
 'vo_growl':'vc_unaru','vo_breath':'vc_caution2','vo_sniff':'vc_caution3',
 'vo_eat01':'vc_eat1','vo_eat02':'vc_eat2','vo_dmg01':'vc_wound1',
 'vo_dmg02':'vc_wound2','vo_dmg03':'vc_wound3','vo_para':'vc_trap2',
 'vo_yawn':'vc_caution4','vo_sleep02':'vc_sleep_B','vo_bind':'vc_bind',
 'vf_shell_atk':'Else_Spit','vf_slobber_atk':'Else_poison','vf_arc':'Else_Gas1',
 'vf_elec':'Else_Gas2','vf_save_elec':'Else_Egg','se_fall':'Impact_04',
 'vf_elec_bomb_atk':'Else_EggBomb','vf_elec_bomb_hit':'Impact_03','vf_elec_bomb_imp':'Impact_02',
 'vf_shell_sunder_loop':'Else_remainGas','se_angry_fx':'BD_03'}
 src={k.split('\\')[-1][6:]:d for k,t,d in data if t==0x617b0c47}
 out={}
 with open('sounds.csv','w',newline='')as fp:
  wr=csv.writer(fp);wr.writerow(['Host key','MH3U source','Samples'])
  for k,t,d in ku[16:59]:
   tag=k.split('\\')[-1][6:];assert t==0x79c47b59
   name=mapping[tag]
   out[k]=convert(src[name],d);wr.writerow([tag,name,up('<I',out[k],96)[0]])
   assert out[k]!=d
 assert len(out)==len(mapping)==43
 return out

def cuepoints(d,order='<'):
 tab=1040 if order=='<' else 4112
 for j in range((up(order+'I',d,tab+4)[0]-tab)//8):
  id,o=up(order+'II',d,tab+8*j)
  assert id==up(order+'I',d,o)[0]
  n=up(order+'H',d,o+4)[0]
  for i in range(n):
   h=o+up(order+'I',d,o+12+8*i)[0]
   f,num=up(order+'HH',d,h)
   for r in range(num):
    pos=h+up(order+'I',d,h+4+4*r)[0]
    c,k=up('<HH',d,pos)
    if c==0x163 and k==3:yield id,f,*up(order+'3H',d,pos+16),pos+16

def call(d):
 # Protect the one roar request from overlapping echoes of the same
 # waveform. Convert the additional layers to movement and impact sounds.
 out=bytearray(d)
 src=list(cuepoints(pe[10][2],'>'))
 assert any((i,f,q,b)==(5,106,97,3) for i,f,q,b,*_ in src)
 for i,f,q,b,flag,pos in cuepoints(d):
  if i in (36,5036) and q in (199,152,153):
   out[pos:pos+6]=pk('<3H',{199:34,152:1,153:2}[q],{199:1,152:7,153:11}[q],0)

  else:
   # Re-use the host's existing spatial event points. Keep the projectile
   # and impact events separate from the monster's voice.
   cue={
    (46,64,21):32, (46,64,22):32, (2074,52,103):109, (2064,74,109):103, (2064,4,108):102,
    (2041,80,108):103,(2051,124,108):103,
    (2043,92,102):103,(2059,92,102):103,(2060,92,102):103,
    (2066,116,109):103,(2067,116,109):103,
    (2003,116,102):108,(2012,58,102):108,(2012,88,77):34,(2028,88,77):110,(2037,58,102):108,(2037,88,77):110,
    (2036,4,108):102,(2061,4,108):102,(2066,4,108):102,(2067,4,108):102,
   }.get((i,f,q))
   if cue is not None:out[pos:pos+2]=pk('<H',cue)
 return bytes(out)
