# GAL Capacity 0.1.0

The distribution consists of `gal-capacity-0.1.0-source.tar.gz` and `gal-capacity-0.1.0-linux-amd64.tar.gz`. Linux x86-64 is the only supported binary target. A local build can have the same version string as a published one. Verify the signed provenance, artifact digests and immutable tag before relying on a download.

The Go module is `github.com/gal-run/gal/products/gal-capacity` at `v0.1.0`. Its repository tag is `products/gal-capacity/v0.1.0`. The main GAL release and the research papers have independent versions. The JSON schema is `gal-capacity/1`. Pin the exact module version. Review the schema and rerun the contract tests when upgrading. A different valid choice between equal optima is permitted.

## Local reproduction

Use Go 1.26.12 on Linux with a POSIX shell, GNU tar, gzip and coreutils. Set the toolchain to local and use a fresh output directory. The checks and builds use no network dependencies. A native test must run on each architecture proposed for support.

```sh
set -eu
sh check.sh
sh build.sh out
(cd out && sha256sum -c SHA256SUMS)
tmp=$(mktemp -d)
tar -xzf out/gal-capacity-0.1.0-source.tar.gz -C "$tmp"
(cd "$tmp/gal-capacity-0.1.0" && sh build.sh "$tmp/rebuilt")
diff -r out "$tmp/rebuilt"
```

Also run the full check from a read-only copy as an ordinary user. Set both paths in [CHECKS.md](CHECKS.md) to the absolute locations of the study tables before running these commands. This exercises the deliberate failures in the same conditions as a Go module download. Use only the disposable source tree extracted above.

```sh
src="$tmp/gal-capacity-0.1.0"
chmod -R a-w "$src"
(cd "$src" && sh check.sh "$CAPACITY_ORACLE" "$CAPACITY_GRID")
chmod -R u+w "$src"
```

Check each executable after extraction on its intended architecture. Retain the license files, Go runtime notices, documentation and example with the executable. A full check also needs the independent research tables linked in [CHECKS.md](CHECKS.md).

## Release evidence

1. Confirm the project maintainer, distribution channel, version availability, licenses and approval. Reconcile the current accepted GAL repository base, review the scoped patches, sign off through the maintainer process and record the accepted commit. No author or maintainer approval is implied by these files.
2. Review the compatibility policy, update the version and release notes on the accepted source and repeat the [complete verification](CHECKS.md). Prove each supported build by running on that architecture. Remove unqualified targets from the release. Record all test results, source identity, toolchain, dependency list, source archive, binaries, independent rebuilds and checksums.
3. Verify the accepted module path and [nested tag](https://go.dev/ref/mod#vcs-version) are available. Use the authorized publisher to associate release notes, the immutable tag and signed provenance with those exact bytes. Preserve the main GAL project's default download. Reconcile any concurrent release before proceeding. Never replace a published file or move an existing tag.
4. Independently retrieve the exact released files. Verify origin, version, checksums and provenance, rebuild from source, rerun the example and contract suite, and archive the readback. A locally computed checksum alone cannot establish the publisher.
5. Only a verified stable release is eligible for a consumer to pin. Recheck the consumer's own compatibility and operational approvals separately. On withdrawal, preserve the current service path, identify affected consumers and publish a corrected version through the same process.

The build script creates local files only. It cannot approve, sign, tag, publish or deploy a release.
