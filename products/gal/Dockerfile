# One image with all of GAL: the command, the services and the web app. A container is the web app, or a service if its entry point is one (/app/bin/accounts-api).
# Build it from the top folder of the repository, because the command holds tables of our studies:   docker build -f products/gal/Dockerfile -t gal .
FROM rust:1.88-slim-trixie@sha256:9a7159329166b45f453351a077367f501aa3e98378f7e327530e7966a139d05f AS command
WORKDIR /src
COPY research research
COPY products/gal/cli products/gal/cli
RUN cd products/gal/cli && cargo build --release --locked

FROM golang:1.26-trixie@sha256:b2c8c53becd3d01a624909c470eb30447fd04bbdd6785b24dfc6ec9842f73045 AS services
WORKDIR /src
COPY products/gal/services .
RUN mkdir /out /data && CGO_ENABLED=0 go build -trimpath -ldflags=-s -o /out/ ./accounts-api ./compliance-api ./configurations-api ./enforcements-api ./governance-api ./repositories-api

FROM node:24-trixie-slim@sha256:fc3d17e5f2086c620cceb5410af6a7b1e44e6e3079865fbd991101784c896fe6 AS web
WORKDIR /src/web
COPY products/gal/web/package.json products/gal/web/package-lock.json ./
RUN npm ci --ignore-scripts --no-fund --no-audit
COPY products/gal/web .
RUN GAL_IMAGE=1 NEXT_TELEMETRY_DISABLED=1 npm run build

# No shell and no package manager from here on, and nothing runs as root.
FROM gcr.io/distroless/nodejs24-debian13:nonroot@sha256:5fdb66b60fd1637afb585b529db7d4a3c58df77d6deecae93e6fb918844497fe
COPY --from=command /src/products/gal/cli/target/release/gal /app/bin/gal
COPY --from=services /out /app/bin
COPY --from=services --chown=65532:65532 /data /data
COPY --from=web /src/web/.next/standalone /app/web
COPY --from=web /src/web/.next/static /app/web/.next/static
COPY products/gal/web/public /app/web/public
COPY products/gal/docs /app/docs
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 HOSTNAME=0.0.0.0 PORT=3000 GAL_DATA=/data GAL_BIN=/app/bin/gal
WORKDIR /app/web
EXPOSE 3000
# The entry point of the base is Node.
CMD ["server.js"]
