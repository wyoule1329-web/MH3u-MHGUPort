from find import *
from volcanic import *
z=zipfile.ZipFile('CoastalVolcanoV4.zip')
Path('scratch/cv5/common.arc').write_bytes(common(z.read(ROOT+NX+'loc/arc/stage/map_com/m42.arc'),read))
