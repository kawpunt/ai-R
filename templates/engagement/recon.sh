#!/usr/bin/env bash
# Fast, timeout-bounded recon starter (replaces 15 slow sequential turns)
# Usage: ./recon.sh <root-domain> [rate-limit]
# Ensure target is authorized in scope.txt before running.

set -euo pipefail

DOMAIN="${1:-}"
RL="${2:-30}"

if [[ -z "$DOMAIN" ]]; then
  echo "Usage: $0 <root-domain> [rate-limit]" >&2
  exit 1
fi

OUT="recon_${DOMAIN}"
mkdir -p "$OUT"

echo "[1/5] Passive subdomains (subfinder, 120s timeout)..."
if command -v subfinder >/dev/null 2>&1; then
  timeout 120 subfinder -d "$DOMAIN" -silent -o "$OUT/subs.txt" || true
else
  echo "$DOMAIN" > "$OUT/subs.txt"
fi
echo "$DOMAIN" >> "$OUT/subs.txt"
sort -u "$OUT/subs.txt" -o "$OUT/subs.txt"
echo "  -> $(wc -l < "$OUT/subs.txt") subdomains"

echo "[2/5] Live HTTP probe (httpx, 180s timeout)..."
if command -v httpx >/dev/null 2>&1; then
  timeout 180 httpx -l "$OUT/subs.txt" -silent -status-code -title -tech-detect -location \
    -rl "$RL" -timeout 8 -o "$OUT/httpx.txt" || true
  # Extract CLEAN URLs (column 1 only) for downstream tools
  awk '{print $1}' "$OUT/httpx.txt" | sort -u > "$OUT/live_urls.txt"
else
  echo "  -> httpx not found; skipping"
  touch "$OUT/httpx.txt" "$OUT/live_urls.txt"
fi
echo "  -> $(wc -l < "$OUT/live_urls.txt") live URLs"

echo "[3/5] Prioritize high-value hosts..."
grep -iE 'admin|login|auth|sso|api|graphql|swagger|dev|stage|staging|uat|qa|internal|portal|jenkins|gitlab|jira|vpn|console|grafana|kibana' \
  "$OUT/httpx.txt" > "$OUT/priority_httpx.txt" || true
awk '{print $1}' "$OUT/priority_httpx.txt" | sort -u > "$OUT/priority_urls.txt"
if [[ ! -s "$OUT/priority_urls.txt" ]]; then
  head -n 10 "$OUT/live_urls.txt" > "$OUT/priority_urls.txt"
fi
echo "  -> $(wc -l < "$OUT/priority_urls.txt") priority URLs"

echo "[4/5] Dangling CNAME candidates (dnsx, 90s timeout)..."
if command -v dnsx >/dev/null 2>&1; then
  timeout 90 dnsx -l "$OUT/subs.txt" -silent -cname -resp -o "$OUT/cnames.txt" || true
  echo "  -> $(wc -l < "$OUT/cnames.txt") CNAME records"
fi

echo "[5/5] Quick API/config probe on top 10 priority hosts..."
PATHS=(
  ".git/HEAD" ".env" "swagger.json" "openapi.json" "v3/api-docs"
  "api/swagger.json" "graphql" "actuator/health" ".well-known/openid-configuration"
  "robots.txt" "sitemap.xml"
)
: > "$OUT/quick_probes.txt"
while IFS= read -r host; do
  [[ -z "$host" ]] && continue
  for p in "${PATHS[@]}"; do
    code=$(curl -sk -m 5 -o /dev/null -w "%{http_code}" "${host%/}/${p}" || echo "000")
    if [[ "$code" =~ ^(200|201|204|301|302|401|403)$ ]]; then
      echo "$code ${host%/}/${p}" >> "$OUT/quick_probes.txt"
    fi
  done
done < <(head -n 10 "$OUT/priority_urls.txt")

echo "Done. Review:"
echo "  $OUT/priority_httpx.txt"
echo "  $OUT/quick_probes.txt"
echo "  $OUT/cnames.txt"
