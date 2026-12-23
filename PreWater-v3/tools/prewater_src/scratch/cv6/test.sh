set -eu
s=Coastal-Volcano-v6/src
b=Coastal-Volcano-v6/build
base=Lucent-v5/build/MH3U-Port-Lucent-v5.zip
q=$b/CoastalVolcanoV6.zip
python -u $s/shorecheck.py $q >$b/water.log
python -u $s/migration.py $q $base >$b/migration.log
python $s/fieldcheck.py $q $base CoastalVolcanoV4.zip >$b/field.log
python $s/regression.py Sandy-Plains-v8/src $base SandyPlainsV8.zip $q >$b/regression.log
python $s/edges.py $q >$b/edges.log
python $s/burrowcheck.py $q >$b/uroktor.log
python $s/particlecheck.py $q >>$b/uroktor.log
tail -n 1 $b/{migration,field,regression,edges,uroktor,water}.log
