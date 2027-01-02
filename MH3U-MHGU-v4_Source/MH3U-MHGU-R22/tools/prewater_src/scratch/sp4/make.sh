set -e
src=Sandy-Plains-v4/src
out=Sandy-Plains-v4/build
base=Lucent-v5/build/MH3U-Port-Lucent-v5.zip
python -u "$src/release.py" "$base" "$out" --reuse-scenes > "$out/build.log" 2>&1 || { tail -20 "$out/build.log";exit 1; }
python -u "$src/verify.py" "$base" "$out" > "$out/test.log" 2>&1 || { tail -24 "$out/test.log";exit 1; }
tail -18 "$out/test.log"
