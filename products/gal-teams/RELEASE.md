# GAL Teams 0.1.0

The Go module is `github.com/gal-run/gal/products/gal-teams`.
Its repository tag is `products/gal-teams/v0.1.0`. Its version and
downloads are independent of the GAL application.

Compare the SHA-256 of each download with the checksum in the release
notes for that exact tag before unpacking. Check that the release comes
from the intended project. A checksum alone cannot establish origin.

On Linux x86-64 with Go 1.26.12, Lean 4.36.0, a C compiler for the race detector,
GNU tar, gzip and coreutils, run the following from the source directory.

```sh
sh check.sh
out=$(mktemp -d)
sh build.sh "$out/first"
(cd "$out/first" && sha256sum -c SHA256SUMS)
tar -xzf "$out/first/gal-teams-0.1.0-source.tar.gz" -C "$out"
(cd "$out/gal-teams-0.1.0" && sh build.sh "$out/second")
diff -r "$out/first" "$out/second"
```

The source kit includes the contract, Lean models and tests. The Linux
x86-64 download includes the command, example, documentation and runtime
notices. No installation, credential or running service is required.

Drain existing teams before switching versions. Reconcile work and remaining budget at the
host. If necessary, return to a verified earlier host for new work. Publish
a corrected version without moving the old tag or replacing downloads.
