#!/bin/sh
# Build a private development kit. Does not tag, publish or change the host.
set -eu
cd "$(dirname "$0")"
dest=${1:?use a new output directory}
export GOTOOLCHAIN=local GOPROXY=off GOWORK=off GOENV=off CGO_ENABLED=0
export GOOS=linux GOAMD64=v1 GOARM64=v8.0
export LC_ALL=C
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
version=$(awk -F '"' '/^[[:space:]]*Version[[:space:]]*=/{print $2}' capacity.go)
test "$version" = 0.1.0-dev.3
prefix=gal-capacity-$version
mkdir "$dest"
for arch in amd64 arm64; do
    GOARCH=$arch go build -trimpath -buildvcs=false -o "$dest/$prefix-linux-$arch" ./cmd/gal-capacity
done
mkdir -p "$tmp/$prefix"
for file in go.mod capacity.go input.go order.go cmd/gal-capacity/main.go \
    residual_test.go \
    authority_test.go binary_test.go comparison_test.go capacity_test.go \
    examples/shared.json LICENSE LICENSE-TEXT mark.svg README.md CONTRACT.md \
    CHECKS.md RELEASE.md CHANGELOG.md check.sh build.sh
do
    test -f "$file" && test ! -L "$file" || exit 1
    mkdir -p "$tmp/$prefix/$(dirname "$file")"
    cp "$file" "$tmp/$prefix/$file"
done
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@1798761600 \
    --mode='u=rwX,go=rX' --format=ustar -czf "$dest/$prefix-source.tar.gz" -C "$tmp" "$prefix"
(cd "$dest" && sha256sum "$prefix"-* > SHA256SUMS)
