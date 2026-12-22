"""Rerun the Sandy Plains tests with the packaged Coastal Volcano plugin."""
from pathlib import Path
import os,sys,tempfile,subprocess,zipfile
from port import ROOT
def test(tools,base,v8,current):
    tools=Path(tools)
    with tempfile.TemporaryDirectory() as td:
        merged=Path(td)/'overlay.zip'
        with zipfile.ZipFile(v8) as before,zipfile.ZipFile(current) as new,zipfile.ZipFile(merged,'w') as out:
            for key in sorted(set(before.namelist())|set(new.namelist())):
                out.writestr(key,(new if key in new.namelist() else before).read(key))
        subprocess.run([sys.executable,str(tools/'movecheck.py'),str(merged),base],check=True,env=dict(os.environ,PYTHONPATH=str(tools)))
if __name__=='__main__':test(*sys.argv[1:])
