#!/bin/sh
# Build a private development kit. Does not tag, publish or change the host.
set -eu
cd "$(dirname "$0")"
dest=${1:?use a new output directory}
export GOTOOLCHAIN=local GOPROXY=off GOWORK=off GOENV=off CGO_ENABLED=0
export GOFLAGS= GOEXPERIMENT=
export GOOS=linux GOAMD64=v1 GOARM64=v8.0
export LC_ALL=C
test "$(go env GOVERSION)" = go1.26.12
root=$(go env GOROOT)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
version=$(awk -F '"' '/^[[:space:]]*Version[[:space:]]*=/{print $2}' capacity.go)
test "$version" = 0.1.0-dev.3
prefix=gal-capacity-$version
mkdir "$dest"
archive(){
    tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@1798761600 \
        --mode='u=rwX,go=rX' --format=ustar -czf "$1" -C "$tmp" "$2"
}
for arch in amd64 arm64; do
    name="$prefix-linux-$arch"
    mkdir "$tmp/$name"
    GOARCH=$arch go build -trimpath -buildvcs=false -o "$tmp/$name/gal-capacity" ./cmd/gal-capacity
    cp LICENSE LICENSE-TEXT README.md CONTRACT.md RELEASE.md CHANGELOG.md CHECKS.md mark.svg "$tmp/$name/"
    mkdir "$tmp/$name/examples"
    cp examples/shared.json "$tmp/$name/examples/"
    cp "$root/LICENSE" "$tmp/$name/GO-LICENSE"
    cp "$root/PATENTS" "$tmp/$name/GO-PATENTS"
    archive "$dest/$name.tar.gz" "$name"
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
archive "$dest/$prefix-source.tar.gz" "$prefix"
(cd "$dest" && sha256sum "$prefix"-* > SHA256SUMS)
