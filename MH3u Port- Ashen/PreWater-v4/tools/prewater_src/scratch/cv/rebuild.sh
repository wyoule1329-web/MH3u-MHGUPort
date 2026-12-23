set -e
s=Coastal-Volcano/src
b=Coastal-Volcano/build
base=Lucent-v5/build/MH3U-Port-Lucent-v5.zip
python -u $s/release.py "$base" SandyPlainsV8.zip $b scratch/cv/cache "$@" >$b/build.log 2>&1
python -u $s/verify.py "$base" SandyPlainsV8.zip $b >$b/test.log 2>&1
tail -9 $b/test.log
