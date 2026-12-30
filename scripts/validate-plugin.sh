#!/usr/bin/env bash
# Run the Grafana plugin validator the way the Grafana catalog review does:
# plugin archive + source code. Without -sourceCodeUri the osv-scanner
# (package-lock.json) and govulncheck analyzers have nothing to scan and
# silently pass.
#
# Usage: scripts/validate-plugin.sh <plugin.zip>
# The source is taken from the committed HEAD, not from the working tree.
set -euo pipefail

archive="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
work="$(mktemp -d)"
trap 'rm -rf "${work}"' EXIT

mkdir "${work}/source"
git archive HEAD | tar -x -C "${work}/source"
curl -fsSL https://github.com/grafana/plugin-validator/raw/main/config/strict.yaml -o "${work}/strict.yaml"

docker run --rm --pull=always \
  -v "${archive}:/archive.zip:ro" \
  -v "${work}/source:/source:ro" \
  -v "${work}/strict.yaml:/strict.yaml:ro" \
  grafana/plugin-validator-cli -config /strict.yaml -sourceCodeUri file:///source /archive.zip
