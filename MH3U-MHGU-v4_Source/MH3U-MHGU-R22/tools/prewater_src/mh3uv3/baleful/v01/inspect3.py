from scan import *
import gx
from cafe_tables import rodata,txt
msgs={k.split(chr(92))[-1][:-4]:txt(d)for k,t,d in w.cafe('arc/ID/ID_res_eng.arc')if d[:4]==b'\x00DMG'}
