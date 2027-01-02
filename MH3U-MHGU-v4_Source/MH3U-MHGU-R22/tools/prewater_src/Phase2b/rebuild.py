"""Rebuild both install ZIPs from the user's local PreWater materials."""
from pathlib import Path
import os,argparse
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('project',type=Path,help='PreWater-v2 source directory')
 ap.add_argument('archive',type=Path,help='V2 installation ZIP')
 ap.add_argument('phase2',type=Path,help='PreWater-Phase2.zip')
 ap.add_argument('narga',type=Path,help='Your existing GU em037_00.arc')
 ap.add_argument('output',type=Path,help='New output directory')
 ap.add_argument('--extra',action='store_true',help='Also build combined and rollback ZIPs')
 a=ap.parse_args()
 helper=Path(__file__).resolve().parents[1]/'Phase2'
 keys=dict(PW_PROJECT=a.project,PW_V2=a.archive,PW_PHASE2=a.phase2,PW_GU=a.narga,
           PW_PRIOR=helper,PW_MANIFEST=helper/'manifest.json')
 for k,v in keys.items():os.environ[k]=str(v.resolve(strict=True))
 from package2b import build
 build(a.output,a.extra)
