from test7 import *
def deliver():
 version1=unpack()
 b=module7()
 update=Path('SteelGreen-V2-Update.zip')
 restore=Path('SteelGreen-Restore-V1.zip')
 items={f.SUB:b,**{n:d for n,d in version1.items() if '0011293' in n}}
 assert len(items)==11
 ship.write(update,items)
 ship.write(restore,{f.SUB:raw})
 def install(files,path):
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None
   for n in z.namelist():
    assert n.startswith(ROOT) and n[len(ROOT):] in version1
    files[n[len(ROOT):]]=z.read(n)
  return files
 trial=install(version1.copy(),update)
 assert {n for n in trial if trial[n]!=version1[n]}=={f.SUB}
 assert install(trial.copy(),restore)==version1
 assert install({n:d for n,d in version1.items() if '0011293' not in n},update)==trial
 for path in (update,restore):path.chmod(0o644)
 verify(trial[f.SUB])
 print('Four original packages + update merged. Exact restore, missing Steel quest recovery and V2 content verified.')
if __name__=='__main__':deliver()
