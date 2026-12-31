#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p run-os
cp os.img run-os/os.img
sed 's/boundary.img/os.img/' bochsrc > run-os/bochsrc
cd run-os
set +e
timeout 30s "../${BOCHS_BUILD:-build}/bochs" -q -f bochsrc >../os-bochs.stdout 2>../os-bochs.stderr
code=$?
set -e
printf 'Bochs exit code: %s\n' "$code"
tail -c 10 ../os-bochs.stdout
printf '\n'
expected=${EXPECT:-P!A}
[ "$code" -eq 124 ] && [ "$(tail -c ${#expected} ../os-bochs.stdout)" = "$expected" ]
