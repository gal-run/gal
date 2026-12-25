# syntax=docker/dockerfile:1
# The environment the contributor checks (make check) are tested in: Ubuntu 24.04, whose Python 3.12 and git 2.43 are what the scripts were
# written against. The base image is pinned by digest. The three apt packages are those of the pinned release plus its security updates at build
# time: they float inside Ubuntu 24.04, and the base digest is what to raise when they should move.
FROM ubuntu:24.04@sha256:b70dd3c4c01054b2d52f59986b17a9b070612a0a8eee1bc8a8dde885bd120e18

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends git make python3 \
 && rm -rf /var/lib/apt/lists/* \
 && python3 --version && git --version

RUN useradd --create-home --uid 1000 contributor
USER contributor
WORKDIR /work
CMD ["make", "check"]
