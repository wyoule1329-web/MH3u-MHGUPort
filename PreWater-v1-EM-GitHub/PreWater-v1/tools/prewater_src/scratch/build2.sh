set -eo pipefail
python -u Lucent-v2/src/build.py MH3U-Port/build/MH3U-Port-fixed.zip scratch/gu/nativeNX scratch/3u Lucent-v2/build | tee Lucent-v2/build.log
