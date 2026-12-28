from find import read
from crater import *
z=zipfile.ZipFile('CoastalVolcanoV4.zip')
raw=patch(z.read(ROOT+'exefs/subsdk1'),read)
Path('scratch/cv5/subsdk1').write_bytes(raw)
from sim import Sim
print(Sim(raw).table()[-16:])
