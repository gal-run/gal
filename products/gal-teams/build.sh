#!/bin/sh
# Build from an explicit file list. The output directory must be new.
set -eu
cd "$(dirname "$0")"
dest=${1:?supply a new output directory}
export GOTOOLCHAIN=local GOENV=off GOWORK=off GOPROXY=off GOSUMDB=off CGO_ENABLED=0
export GOFLAGS= GOEXPERIMENT= GOOS=linux GOARCH=amd64 GOAMD64=v1 LC_ALL=C
test "$(go env GOVERSION)" = go1.26.12
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir "$dest"
version=$(awk -F '"' '/^const[[:space:]]*Version[[:space:]]*=/{print $2}' teams.go)
test "$version" = 0.1.0
prefix=gal-teams-$version
pack() {
    tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@1798848000 \
        --mode='u=rwX,go=rX' --format=ustar -cf "$stage/archive.tar" -C "$stage" "$1"
    gzip -n -9 -c "$stage/archive.tar" >"$dest/$2.tar.gz"
}
docs="README.md CONTRACT.md CHECKS.md RELEASE.md CHANGELOG.md LICENSE LICENSE-TEXT examples/edition.tsv"
sources="go.mod teams.go decision.go teams_test.go formal_test.go cmd/gal-teams/main.go
cmd/gal-teams/main_test.go formal/Team.lean formal/Wave.lean formal/Division.lean build.sh check.sh"
bin=$prefix-linux-amd64
for file in $docs $sources; do
    test -f "$file" && test ! -L "$file" || exit 1
    mkdir -p "$stage/$prefix/$(dirname "$file")"
    cp "$file" "$stage/$prefix/$file"
    chmod 644 "$stage/$prefix/$file"
done
chmod 755 "$stage/$prefix/build.sh" "$stage/$prefix/check.sh"
mkdir -p "$stage/$bin/examples"
for file in $docs; do cp "$stage/$prefix/$file" "$stage/$bin/$file"; done
go build -trimpath -buildvcs=false -o "$stage/$bin/gal-teams" ./cmd/gal-teams
cp "$(go env GOROOT)/LICENSE" "$stage/$bin/GO-LICENSE"
cp "$(go env GOROOT)/PATENTS" "$stage/$bin/GO-PATENTS"
pack "$prefix" "$prefix-source"
pack "$bin" "$bin"
(cd "$dest" && sha256sum "$prefix"-*.tar.gz >SHA256SUMS)
