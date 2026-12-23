set -eo pipefail
python -u Lucent-v5/src/make5.py Lucent-v4/build/MH3U-Port-Lucent-v4.zip scratch/gu/nativeNX Lucent-v5/build MH3U-Port/build/MH3U-Port-fixed.zip 2>&1 | tee Lucent-v5/build/Checks.txt
