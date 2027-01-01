# Qualifying the first release

**0.1.0-dev.2 is an unpublished development build.** The first proposed stable version is 0.1.0. Research versions and product versions are independent. The development module path reserves no public name.

## Local reproduction

Use Go 1.26.12 on Linux with a POSIX shell, GNU tar, gzip and coreutils. Set the toolchain to local and use a fresh output directory. The checks and builds use no network dependencies. A native test must run on each architecture proposed for support.

```sh
set -eu
sh check.sh
sh build.sh out
(cd out && sha256sum -c SHA256SUMS)
tmp=$(mktemp -d)
tar -xzf out/gal-capacity-0.1.0-dev.2-source.tar.gz -C "$tmp"
(cd "$tmp/gal-capacity-0.1.0-dev.2" && sh build.sh "$tmp/rebuilt")
diff -r out "$tmp/rebuilt"
```

## Release evidence

1. Confirm the project maintainer, distribution channel, version availability, licenses and approval. Reconcile the current accepted GAL repository base, review the scoped patches, sign off through the maintainer process and record the accepted commit. No author or maintainer approval is implied by these files.
2. Review the compatibility policy, update the version and release notes on the accepted source and repeat the [complete verification](CHECKS.md). Prove each supported build by running on that architecture. Remove unqualified targets from the release. Record all test results, source identity, toolchain, dependency list, source archive, binaries, independent rebuilds and checksums.
3. Use the authorized publisher to associate a project-specific immutable version tag and signed provenance with those exact bytes. For nested Go modules the tag includes the module directory. Verify the current module path first. Never replace a published file or move an existing tag.
4. Independently retrieve the exact released files. Verify origin, version, checksums and provenance, rebuild from source, rerun the example and contract suite, and archive the readback. A locally computed checksum alone cannot establish the publisher.
5. Only a verified stable release is eligible for a consumer to pin. Recheck the consumer's own compatibility and operational approvals separately. On withdrawal, preserve the current service path, identify affected consumers and publish a corrected version through the same process.

The build script creates local files only. It cannot approve, sign, tag, publish or deploy a release.
