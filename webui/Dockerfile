# Each base by tag and digest (ADR-0305): the digest decides what the build starts
# from, and Dependabot follows the tag when it proposes a newer digest.
#
# The builder runs Alpine's Node.js, because the node image is built for no linux/riscv64 and
# this image was built on riscv64 hosts (ADR-0370). Alpine's release fixes the
# major version: Alpine 3.22 has Node.js 22 on every platform, the same major version as the
# frontend job of .github/workflows/test.yml and "engines" in package.json
# (supervisor/tests/test_deploy_scripts.py checks it).
#
# The builder runs on the platform that builds, whatever the image's (BuildKit, which docker
# compose and buildx use): the static files are the same on every platform, and the build tools
# (Vite's Rolldown and Lightning CSS) publish no binaries for linux/riscv64 nor for linux/arm/v7
# with musl (ADR-0456): .github/workflows/release.yml builds the riscv64 image on its runner, and an
# ARMv7 host's is built on another machine (`docker buildx build --platform linux/arm/v7`).
FROM --platform=$BUILDPLATFORM alpine:3.22@sha256:49340b346798875b5592e5d420241f2f9cfba5f47e62ebb1446a1b34734e898f AS builder

RUN apk add --no-cache nodejs~22 npm

WORKDIR /app

COPY package*.json ./
# Install exactly what package-lock.json pins.
RUN npm ci

COPY . .
# On a SpacemiT K1, Node.js crashes now and then in the middle of this build (ADR-0373): a riscv64
# host pulls the release's image, whose static files .github/workflows/release.yml builds on its
# runner's platform (deploy.riscv64-release-images).
RUN npm run build

# Caddy, the release that caddy/go.mod names with the modules and build tags of its published binary,
# built here with the current Go and golang.org/x/net: the published binary keeps those of its
# release's day (ADR-0537). It runs on the platform that builds too; Go compiles for the image's.
FROM --platform=$BUILDPLATFORM golang:1.27-alpine@sha256:8a75a689dd0c842764e6df05ff6d8a06fd2c2824f3668352f747bef28e6b39fa AS caddy

ARG TARGETOS TARGETARCH TARGETVARIANT

WORKDIR /caddy

COPY caddy/go.mod caddy/go.sum caddy/main.go ./
RUN if [ "$TARGETARCH" = arm ]; then export GOARM="${TARGETVARIANT#v}"; fi; \
    CGO_ENABLED=0 GOOS="$TARGETOS" GOARCH="$TARGETARCH" \
    go build -mod=readonly -trimpath -tags nobadger,nomysql,nopgx -ldflags "-s -w" -o /out/caddy .

# The base of caddy:2-alpine without its Caddy, which would stay in the image below ours.
FROM alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf

# Alpine's fixes published since the base's digest was built (ADR-0517).
RUN apk upgrade --no-cache
# As caddy:2-alpine sets it up: the public CAs, /etc/mime.types for the static files, and Caddy's
# directories, which deploy/docker-compose.yml mounts as volumes.
RUN apk add --no-cache ca-certificates mailcap && mkdir -p /config/caddy /data/caddy
ENV XDG_CONFIG_HOME=/config XDG_DATA_HOME=/data
WORKDIR /srv

COPY --from=caddy /out/caddy /usr/bin/caddy
COPY --from=builder /app/build /srv
COPY Caddyfile /etc/caddy/Caddyfile
# Both TLS sites of the Caddyfile, Caddy's local CA and the served certificate (ADR-0404), adapt:
# a Caddyfile that does not fails the build, not the web UI's start. Adapting loads no certificate.
RUN caddy adapt --config /etc/caddy/Caddyfile > /dev/null && UNOS_TLS=served caddy adapt --config /etc/caddy/Caddyfile > /dev/null

EXPOSE 80 443

CMD ["caddy", "run", "--config", "/etc/caddy/Caddyfile"]
