from scan import *
import xf
from functools import lru_cache
@lru_cache(None)
def refs():return {k.replace(chr(92),'/'):d for k,t,d in read(v('loc/arc/stage/map_com/m38.arc'))[1]}
