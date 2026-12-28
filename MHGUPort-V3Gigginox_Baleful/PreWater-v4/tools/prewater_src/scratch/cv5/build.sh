set -e
s=Coastal-Volcano-v5/src
b=Coastal-Volcano-v5/build
base=Lucent-v5/build/MH3U-Port-Lucent-v5.zip
q=$b/CoastalVolcanoV5.zip
python -u $s/fifth.py "$base" SandyPlainsV8.zip CoastalVolcanoV4.zip $b >$b/build.log
python -u $s/fieldcheck.py $q "$base" CoastalVolcanoV4.zip >$b/field.log
python -u $s/verify.py "$base" SandyPlainsV8.zip $b >$b/test.log
python -u $s/migration.py $q "$base" >$b/migration.log
python $s/edges.py $q >$b/edges.log
python $s/burrowcheck.py $q >$b/uroktor.log
python $s/particlecheck.py $q >>$b/uroktor.log
python $s/regression.py Sandy-Plains-v8/src "$base" SandyPlainsV8.zip $q >$b/regression.log
tail -n 1 $b/{test,field,migration,regression,edges,uroktor}.log
