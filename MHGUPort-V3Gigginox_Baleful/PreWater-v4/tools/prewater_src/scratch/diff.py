import json,collections,os
def read(i):
 return {p.split('/',1)[1]:v for p,v in json.load(open(f'sources/{i}.index.json')).items() if not p.endswith('/')}
a,b,c=map(read,[0,1,5])
add=[k for k in a if k not in b]; mod=[k for k in a if k in b and a[k][:2]!=b[k][:2]]; missing=[k for k in b if k not in a]
if __name__=='__main__':
 for group in [add,mod,missing]:
  print(len(group),collections.Counter('/'.join(k.split('/')[:4]) for k in group).most_common(30))
  print(*group[:22],sep='\n')
 print('docs',*[k for k in a if os.path.splitext(k)[1].lower() in ('.md','.txt','.py','.json','.csv','.log','.bat','.ps1')][:50],sep='\n')
 print('exe',c, [(k,a.get('exefs/'+k),b.get('exefs/'+k)) for k in c])
