#!/usr/bin/env bash
# Deterministic PoC replay script — run from this finding directory
set -euo pipefail

TARGET="${1:-https://target.example}"
TOKEN="${2:-REPLACE_TOKEN}"

curl -sk -i \
  -H "Authorization: Bearer ${TOKEN}" \
  "${TARGET}/api/example"
