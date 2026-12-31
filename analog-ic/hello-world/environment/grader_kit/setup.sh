#!/bin/sh
set -eu
cd /app/data
for f in task/*; do
    base=${f#task/}
    case "$base" in
        design.spice|Makefile|spice.json|tb_*.spice|*.md|*.csv) ;;
        *) echo "Unsupported task file: $base" >&2; exit 1;;
    esac
    test -f "$f" && test ! -L "$f" && test ! -e "$base" || exit 1
    mv "$f" "$base"
done
rmdir task
test -s design.spice && test -s spice.json && test -s Makefile
