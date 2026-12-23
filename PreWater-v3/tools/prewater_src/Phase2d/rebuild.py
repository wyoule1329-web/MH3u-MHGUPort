"""Generate installable updates from a backup of a working Phase 2c mod."""
from pathlib import Path
import argparse,os
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for key,label in [('project','PreWater-v2 project root'),('mod','Mod backup containing exefs and romfs'),('gu','GU nativeNX directory'),('mh3u','MH3U directory containing arc'),('output','New output directory')]:
  p.add_argument(key,type=Path,help=label)
 args=p.parse_args()
 for name,v in vars(args).items():os.environ['PW_'+name.upper()]=str(v.resolve())
 from package2d import build
 build(args.output.resolve())
