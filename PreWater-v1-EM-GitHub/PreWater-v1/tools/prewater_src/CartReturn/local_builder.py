"""Optional offline ZIP builder. Only the four existing V4 files are read."""
from pathlib import Path
import hashlib,struct,sys,zipfile,json
NAME='MHGU Definitive Edition-MH3uPort'
def apply_delta(data,meta):
    if hashlib.sha256(data).hexdigest()!=meta['input']:
        raise ValueError("This file does not match the V4 release. Check your mod version.")
    at=meta['index']
    size,_,pos=struct.unpack_from('<3I',data,at+68)
    replacement=bytes.fromhex(meta['blob'])
    result=bytearray(data[:pos])+replacement+data[pos+size:]
    struct.pack_into('<I',result,at+68,len(replacement))
    for index in range(at+80,12+80*struct.unpack_from('<H',data,6)[0],80):
        old,=struct.unpack_from('<I',data,index+76)
        struct.pack_into('<I',result,index+76,old+len(replacement)-size)
    if hashlib.sha256(result).hexdigest()!=meta['output']:
        raise ValueError("V5 output check failed.")
    return bytes(result)
def make(folder,delta,dest):
    files={}
    for n,meta in delta.items():
        data=(folder/n).read_bytes()
        files[NAME+'/'+n]=apply_delta(data,meta)
    with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for p,raw in files.items():z.writestr(p,raw)
    with zipfile.ZipFile(dest) as z:
        if z.testzip()or any(z.read(p)!=data for p,data in files.items()):
            raise ValueError('ZIP check failed.')
if __name__=='__main__':
    here=Path(__file__).resolve().parent
    path=Path(sys.argv[1] if len(sys.argv)>1 else input('Path to the V4 mod folder containing romfs\n').strip().strip('"'))
    dest=here/'CampReturns-V5-local.zip'
    make(path,json.loads((here/'camp_changes.json').read_text()),dest)
    print('Update built and verified in',dest)
