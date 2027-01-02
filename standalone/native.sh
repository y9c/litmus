#!/usr/bin/env bash
set -euo pipefail
bin=$PWD/dist/native
mkdir -p "$bin"
v=$(sed -n 's/^ARG SAMTOOLS_VERSION="\(.*\)"/\1/p' Dockerfile)
falco=$(sed -n 's/^ARG FALCO_VERSION="\(.*\)"/\1/p' Dockerfile)
hisat=$(sed -n 's|.*y9c/hisat2/archive/refs/tags/\([^/]*\).tar.gz -o.*|\1|p' Dockerfile)
: "${v:?}" "${falco:?}" "${hisat:?}"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
for tool in samtools htslib;do
    mkdir "$tool"
    curl -fsSL --retry 4 "https://github.com/samtools/$tool/releases/download/$v/$tool-$v.tar.bz2" | tar xj -C "$tool" --strip-components 1
    (
        cd "$tool"
        if [[ $tool == samtools ]]; then
            ./configure --without-curses
            make -j4 samtools
            install -s samtools "$bin"
        else
            ./configure
            make -j4 bgzip
            install -s bgzip "$bin"
        fi
    )
done
curl -fsSL --retry 4 "https://github.com/smithlabcode/falco/releases/download/v$falco/falco-$falco-Linux.tar.gz" | tar xz --strip-components 2 -C "$bin" "falco-$falco-Linux/bin/falco"
chmod +x "$bin/falco"
curl -fsSL --retry 4 "https://github.com/y9c/hisat2/archive/refs/tags/$hisat.tar.gz" | tar xz --strip-components 1
make -j4 hisat2-align-s hisat2-build-s hisat2-inspect-s EXTRA_FLAGS="-static-libstdc++ -static-libgcc -mavx2"
g++ -O3 -o hisat3n hisat2_wrapper.cpp -static-libstdc++ -static-libgcc
install -s hisat2-align-s hisat2-build-s hisat2-inspect-s hisat3n "$bin"
ln -s hisat3n "$bin/hisat-3n"
printf '%s\n' '#!/bin/sh' 'exec hisat3n build --3N "$@"' > "$bin/hisat-3n-build"
chmod +x "$bin/hisat-3n-build"
