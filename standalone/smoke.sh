#!/usr/bin/env bash
set -euo pipefail
export PATH=/usr/bin:/bin XDG_CACHE_HOME="$RUNNER_TEMP/empty-cache"
exe=$PWD/dist/litmus
"$exe" --version
"$exe" --help
curl -fsSL --retry 3 https://github.com/y9c/litmus/releases/download/data-v1/litmus-data-v1.tar.xz -o data.tar.xz
echo '47e625dec03ea428914fb7bdf9950c9f2b4e9763f8e93948aae272fd4825cbdb  data.tar.xz' | sha256sum -c -
mkdir data
tar xJf data.tar.xz -C data
sed 's|/benchmark/|../|g' data/mixed/config.yaml > data/mixed/test.yaml
"$exe" --memory-mib 4096 -j 4 -c data/mixed/test.yaml -o results data/mixed/R1.fq data/mixed/R2.fq || { tail -80 results/litmus_LOG*;exit 1; }
cd results
cp ../data/mixed/truth .
python=("$XDG_CACHE_HOME"/litmus/*/bin/python3)
export LD_LIBRARY_PATH="$(dirname "${python[0]}")/../lib"
export PATH="$(dirname "${python[0]}"):$PATH"
"$python" ../tests/release/by_length.py
"$python" ../tests/release/score.py mixed | diff - <(grep -P '^mixed\t' ../tests/release/expected.tsv)
test -s report.html && test -s genome/sim.bam && test -s genome/sim.bam.bai

# Verify that the default target traverses the workflow on a second invocation.
trap 'tail -n 40 litmus_LOG* 2>/dev/null || true' ERR
# A missing final report should not invalidate any completed upstream job.
stat -c '%n %y %i' genome/sim.bam genome/sim.bam.bai report_sites/filtered.tsv \
  report_sites/sites.html report_reads/*.html > ../upstream.before
mv report.html ../initial-report.html
export XDG_CACHE_HOME="$RUNNER_TEMP/second-cache"
export PATH=/usr/bin:/bin
unset LD_LIBRARY_PATH
cd ..
"$exe" --memory-mib 4096 -j 4 -c data/mixed/test.yaml -o results data/mixed/R1.fq data/mixed/R2.fq
cd results
stat -c '%n %y %i' genome/sim.bam genome/sim.bam.bai report_sites/filtered.tsv \
  report_sites/sites.html report_reads/*.html | diff - ../upstream.before
test -s report.html
grep -q 'class="site-rate"' report.html
