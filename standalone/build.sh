#!/usr/bin/env bash
# Build on x86-64 Ubuntu with a dedicated CPython installation from setup-python.
set -euo pipefail
root=$PWD
dest=$root/dist/runtime
bin=$dest/bin
mkdir -p "$bin"
cp -a "$pythonLocation"/. "$dest/"
version=$(python -c 'import sys;print("%d.%d"%sys.version_info[:2])')
site=$dest/lib/python$version/site-packages
rm -rf "$site" "$dest/lib/python$version/test" "$dest/include"
uv pip install --python "$pythonLocation/bin/python" --prefix "$dest" -r docker/requirements.txt
# Python console entry points must resolve the *extracted* interpreter.
python - "$bin" <<'PY'
from pathlib import Path
import sys
for f in Path(sys.argv[1]).iterdir():
    if f.is_file() and not f.is_symlink():
        data=f.read_bytes()
        first,sep,rest=data.partition(b'\n')
        if first.startswith(b'#!') and b'python' in first:
            f.write_bytes(b'#!/usr/bin/env python3\n'+rest)
PY
cp -a dist/native/. "$bin/"
export PATH="$bin:$PATH" LD_LIBRARY_PATH="$dest/lib" PYTHONNOUSERSITE=1
mkdir -p "$dest/pipeline"
cp -r Snakefile VERSION default.yaml src workflow docker/entrypoint standalone/run.py "$dest/pipeline/"
find "$dest" -type d -name __pycache__ -prune -exec rm -rf {} +
rm -rf "$site/pulp/solverdir/cbc/"{osx,win,linux/arm64,linux/i32}
# Keep the runtime modules and shared libraries used by every assay.
find "$site" -type d \( -name tests -o -name test -o -name docs -o -name examples \) -prune -exec rm -rf {} +
find "$site/pysam" -name '*.c' -delete
find "$dest/lib" -name '*.a' -delete
find "$dest/lib" -type f \( -name '*.so' -o -name '*.so.*' \) -exec strip --strip-debug {} +
rm -f "$bin"/pip* "$bin"/python*-config
du -sh "$site"/* | sort -hr | head -20 || true
python3 -c 'import sys, snakemake, pysam, polars, numpy, yaml, coralsnake, prismalign; print(sys.executable)'
for cmd in snakemake markdup coralsnake countmut prismalign cutseq; do "$cmd" --help >/dev/null; done
python3 standalone/check_inputs.py
python3 tests/release/verify_sif.py < docker/requirements.txt
tar -C "$dest" -cf - . | xz -T2 -6 > standalone/runtime.tar.xz
find "$dest" -type f -name "*.so*" -exec readelf -V {} + 2>/dev/null | grep -oE "GLIBC_2\.[0-9]+" | sort -Vu | tail -1 || true
for exe in "$bin"/{python3,samtools,bgzip,hisat3n,hisat2-align-s,falco}; do ldd "$exe" || true; done
du -sh "$dest" "$site" standalone/runtime.tar.xz
export CGO_ENABLED=0
go build -trimpath -ldflags="-s -w -X main.version=$(cat VERSION) -X main.digest=$(sha256sum standalone/runtime.tar.xz | cut -d' ' -f1)" -o dist/litmus standalone/main.go
(cd dist && sha256sum litmus > litmus.sha256 && stat -c "%n %s bytes" litmus)
