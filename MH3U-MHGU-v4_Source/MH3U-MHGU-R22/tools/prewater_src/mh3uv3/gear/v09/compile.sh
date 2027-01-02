#!/bin/sh
set -eu
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
clang-19 --target=armv7a-none-eabi -marm -mfloat-abi=soft -fpie -fvisibility=hidden -Oz -ffreestanding -fno-builtin -fno-unwind-tables -fno-stack-protector -Wall -Wextra -Werror -c preview.c -o "$out/preview.o"
ld.lld-19 -T preview.ld -e preview_read "$out/preview.o" -o "$out/preview.elf"
readelf -S "$out/preview.elf" | grep -E 'text|got|bss'
readelf -s "$out/preview.elf" | grep 'preview_'
ld.lld-19 --oformat=binary -T preview.ld -e preview_read "$out/preview.o" -o preview.bin
