from fields import *
def tracks(b):
 assert b[:4]==b'\0LDS'
 st=struct.unpack_from('>I',b,20)[0]
 for i in range(struct.unpack_from('>H',b,6)[0]):
  typ,parent,key,ext,time,pos=struct.unpack_from('>6I',b,24+24*i)
  name=b[st+key:].split(b'\0')[0].decode('ascii','replace')
  yield i,typ>>24,parent,name,typ&65535,pos,st

def placements(a):
    result={}
    for n,t,b in stage(a):
        if t!=0x4c0db839 or n.endswith('-f'):continue
        parents={};props={};models={}
        for i,typ,parent,name,count,pos,st in tracks(b):
            parents[i]=parent
            if not pos or count==0:continue
            if name=='mpModel':
                off=st+struct.unpack_from('>I',b,pos)[0]
                if struct.unpack_from('>I',b,off)[0]!=0x58a15856:continue
                models[parent]=b[off+4:].split(b'\0')[0].decode().replace('\\','/')
            if name in ('mPos','mInitPos','mRot','mInitRot','mScale','mScl','mTransparency'):
                obj=parents[parent] if name.startswith('mInit') else parent
                props.setdefault(obj,{})[name]=np.frombuffer(b,'>f4',3 if typ==7 else 1,pos).astype('<f4')
        for obj,key in models.items():
            result.setdefault(key,[]).append(props.get(obj,{}))
    return result
