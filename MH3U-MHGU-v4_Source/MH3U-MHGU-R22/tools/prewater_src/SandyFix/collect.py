from qmap import *
import json
path=Path('SandyFix/reference.json')
def getdata(r):
 b=r[-1][2];en=next(a[58:].split(b'\0')for n,t,a in r if n.startswith('eng/'))
 return [b[16],b[18],b[31],en[4].decode().replace('\r\n',' '),en[0].decode()]
if not path.exists():
 refs={}
 entries=sorted((v[2],v[3],v[0],v[1],int(Path(k).stem[1:])) for k,v in idx.items() if re.search(r'/nativeNX/loc/arc/quest/q\d+\.arc$',k) and int(Path(k).stem[1:])in order)
 start=entries[0][0];raw=Remote(3).fetch(start,sum(entries[-1][:2])+400)
 for o,cs,size,crc,q in entries:
  p=o-start;p+=30+sum(struct.unpack_from('<HH',raw,p+26));d=zlib.decompress(raw[p:p+cs],-15)
  assert len(d)==size and zlib.crc32(d)==crc
  try:refs[q]=getdata(list(arc(d)))
  except:continue
 for q in reg:
  try:refs[q]=getdata(qq(q))
  except:pass
 path.write_text(json.dumps(refs))
ref={int(q):p for q,p in json.loads(path.read_text()).items()}
if __name__=='__main__': print(len(ref),len(order),len(de.keys()-ref.keys()),ref[11101],ref[11197])
