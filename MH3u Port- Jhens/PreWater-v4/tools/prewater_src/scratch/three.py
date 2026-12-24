from pathlib import Path
import subprocess,re,struct
wua=next(Path('scratch').glob('*.wua'))
files={p.split('nativeCafe/')[-1]:p for s in Path('scratch/wualist').read_text().splitlines() if 'nativeCafe/' in (p:=s.split('\t')[0])}
def pull(p):
 path=Path('scratch/3u',p)
 if not path.exists():
  path.parent.mkdir(exist_ok=True,parents=True)
  path.write_bytes(subprocess.check_output(['scratch/wua',wua,files[p]]))
 return path.read_bytes()
if __name__=='__main__':
 for p in files:
  if re.match('arc/enemy/em[0-9]{3}.arc$',p):pull(p)
import zlib
def arc3(b):
 assert b[:4]==b'\x00CRA'
 for i in range(struct.unpack_from('>H',b,6)[0]):
  name,kind,n,raw,off=struct.unpack_from('>64sIIII',b,12+i*80)
  name=name.split(b'\0')[0].decode().replace('\\','/')
  data=b[off:off+n]
  if n!=raw>>3:data=zlib.decompress(data)
  assert len(data)==raw>>3
  yield name,kind,data
