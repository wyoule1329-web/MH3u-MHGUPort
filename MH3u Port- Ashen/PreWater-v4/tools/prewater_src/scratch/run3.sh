set -eo pipefail
python -u Lucent-v3/src/make3.py Lucent-v2/build/MH3U-Port-Lucent.zip scratch/gu/nativeNX scratch/3u Lucent-v3/build MH3U-Port/build/MH3U-Port-fixed.zip 2>&1 | tee Lucent-v3/build/Checks.txt
