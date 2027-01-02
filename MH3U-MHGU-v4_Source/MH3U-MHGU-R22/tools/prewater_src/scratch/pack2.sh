set -eo pipefail
dir=Lucent-v2/build
base=MH3U-Port/build/MH3U-Port-fixed.zip
(
cat Lucent-v2/build.log
python -u Lucent-v2/src/test_runtime.py "$base"
python -u Lucent-v2/src/verify.py "$dir"
python -u Lucent-v2/src/package.py "$base" "$dir"
python -u Lucent-v2/src/release.py Lucent/build "$dir"
) | tee "$dir/Checks.txt"
