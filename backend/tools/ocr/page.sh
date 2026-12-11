#!/bin/bash
# usage: page.sh <pdf> <page> <lang> <outdir>
set -e
pdf="$1"; p="$2"; lang="$3"; out="$4"
f=$(printf "%s/p%03d" "$out" "$p")
[ -s "$f.txt" ] && exit 0
pdftoppm -r 220 -gray -f "$p" -l "$p" -singlefile "$pdf" "$f"
OMP_THREAD_LIMIT=1 tesseract "$f.pgm" "$f" -l "$lang" --psm 3 >/dev/null 2>&1
rm -f "$f.pgm"
