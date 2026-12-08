#!/bin/bash
set -euo pipefail
[[ "$COMMIT_SHA" =~ ^[0-9a-f]{40}$ ]]
git init source
git -C source remote add origin https://github.com/andresfccy/meli-integracion-continua.git
git -C source fetch --depth=1 origin "$COMMIT_SHA"
git -C source checkout --detach FETCH_HEAD
cd source
[[ "$(git rev-parse HEAD)" == "$COMMIT_SHA" ]]
export CI_PROJECT="meli-check-aws-${CODEBUILD_BUILD_NUMBER}" WEB_PORT=0 EVIDENCE_DIR=/tmp/poli-evidence
mkdir -p "$EVIDENCE_DIR" /tmp/poli-artifacts
trap 'sh scripts/ci.sh cleanup' EXIT
sh scripts/ci.sh build
sh scripts/ci.sh test
# Capture image IDs before smoke removes the containers.
for service in api web; do
  docker tag "${CI_PROJECT}-${service}:latest" "meli-ci-${service}:${COMMIT_SHA}"
done
sh scripts/ci.sh smoke
docker save "meli-ci-api:${COMMIT_SHA}" "meli-ci-web:${COMMIT_SHA}" | gzip > /tmp/poli-artifacts/images.tar.gz
test "$(wc -c < /tmp/poli-artifacts/images.tar.gz)" -lt 268435456
printf '%s\n' "$COMMIT_SHA" > /tmp/poli-artifacts/commit.txt
cp "$EVIDENCE_DIR"/* /tmp/poli-artifacts/
(cd /tmp/poli-artifacts && shasum -a 256 images.tar.gz > images.sha256)
