from test17 import *
from pathlib import Path
def regress(old,data):
    new={**old,NS:data}
    esd=test_assets(old,new)
    lifetime(old,new)
    test_hatch(new[NS],new[BOSS],esd)
    edges(new[NS],new[BOSS],esd)
    test_visibility(new[NS],new[BOSS])
    test_size(new[NS],new[BOSS])
    break_tests(new[NS],new[BOSS])
    regression(old[NS],new[NS],new[BOSS])
if __name__=='__main__':
    regress({p:(Path('prior')/p).read_bytes() for p in INPUTS},(Path('Patch')/NS).read_bytes())
