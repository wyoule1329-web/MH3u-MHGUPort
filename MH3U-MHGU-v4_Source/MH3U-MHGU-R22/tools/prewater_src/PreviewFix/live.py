from wbase import *
ZFILES=['NoSwim-1-Weapon-Textures.zip','NoSwim-2-Lucent-Icon.zip']
@lru_cache(None)
def live(n):
 for p in ZFILES:
  with zipfile.ZipFile(p)as z:
   if n in z.namelist():return z.read(n)
 return snapshot(n)
runtime=live(f.SUB)
d7.raw=runtime
