# syntax=docker/dockerfile:1
# The environment the contributor checks (make check) are tested in: Ubuntu 24.04, whose Python 3.12 and git 2.43 are what the scripts were
# written against, and Node v24.19.0 for the scanner. The base image is pinned by digest and Node by the checksum nodejs.org publishes in
# SHASUMS256.txt, so a rebuild means the same bytes. The few apt packages are those of the pinned release plus its security updates at build
# time: they float inside Ubuntu 24.04, and the base digest is what to raise when they should move.
FROM ubuntu:24.04@sha256:b70dd3c4c01054b2d52f59986b17a9b070612a0a8eee1bc8a8dde885bd120e18

ARG NODE_VERSION=v24.19.0
ARG NODE_SHA256_AMD64=14b342e71204f811bde6153be8e04b62aef63c236fef92b55f9c83154b409647
ARG NODE_SHA256_ARM64=01443c1e1a29e531ccad5a46fefa6df490d2189c49f7955904aecdbb0fe86fdc

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl xz-utils git make python3 \
 && set -eu; arch="$(dpkg --print-architecture)"; \
    case "$arch" in amd64) file=linux-x64; sum="$NODE_SHA256_AMD64";; arm64) file=linux-arm64; sum="$NODE_SHA256_ARM64";; *) echo "unsupported: $arch" >&2; exit 1;; esac; \
    tarball="node-${NODE_VERSION}-${file}.tar.xz"; \
    curl -fsSLO "https://nodejs.org/dist/${NODE_VERSION}/${tarball}"; \
    echo "${sum}  ${tarball}" | sha256sum -c -; \
    tar -xJf "${tarball}" -C /usr/local --strip-components=1 --no-same-owner; rm "${tarball}"; \
    apt-get purge -y --auto-remove curl xz-utils; rm -rf /var/lib/apt/lists/*; \
    node --version; python3 --version; git --version

RUN useradd --create-home --uid 1000 contributor
USER contributor
WORKDIR /work
CMD ["make", "check"]
