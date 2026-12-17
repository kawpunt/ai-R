# Stack-to-Action Router (append confirmed patterns after engagements)
# Match detected stack from httpx -> run ONLY the relevant high-signal checks.

## Tech Stack Checks
- **SPA / Heavy JS (React, Vue, Next.js, Angular)**: Pull main + chunk `.js` bundles and check `.js.map` source maps; extract hidden API routes, feature flags, and client config before any directory fuzzing.
- **REST / JSON API**: Build the Access Control Matrix in `surface.md` (Unauth vs User A vs User B vs Admin) -> test IDOR/BOLA, BFLA, mass assignment, and HTTP method switching.
- **GraphQL**: Check introspection / schema suggestions, batching, and object-level authorization across roles.
- **OAuth / SSO / JWT**: Inspect `redirect_uri` validation, missing `state`, token audience/issuer/signature validation, and cross-tenant session isolation.
- **Next.js / Nuxt / SSR**: Check `_next/data` routes, middleware auth bypasses, server actions, and exposed public env vars.
- **Spring Boot**: Check `/actuator`, `/actuator/env`, `/actuator/mappings`, `/v3/api-docs`, `/swagger-ui.html`.
- **Laravel**: Check `/.env`, debug/Ignition error pages, and exposed storage/log paths.
- **WordPress**: `wpscan --url URL --enumerate vp,vt,u` + `nuclei -tags wordpress -severity high,critical`.
- **Checkout / Credits / Invites / Limits**: Test parallel race conditions (single-packet / concurrent requests).
- **CDN / Reverse Proxy**: Test cache key behavior (unkeyed headers, path normalization, cache deception on authenticated endpoints).
- **Dangling CNAME (S3, GitHub Pages, Azure, Zendesk, Heroku)**: Verify DNS CNAME + unconfigured vendor response; follow program rules before claiming.

## CVE Variant & Patch-Bypass Playbook
- **Query**: Run `cve_search(product=..., cwe=..., public_poc=True)` and `cve_get(cve_id=...)` via CVE MCP for detected frameworks, libraries, and versions.
- **Extract Pattern**: Identify the exact sink, parser assumption, auth check, or deserialization/template gadget—not just the fixed URL path.
- **Adapt & Mutate**:
  - Test sibling/custom endpoints using the same library or pattern.
  - Test patch bypasses: path normalization (`..;/`, `%2e%2e/`, double encoding), `Content-Type` / parser switching, alternative HTTP methods, or unpatched gadget chains.
  - Document new variants as independent findings with root cause and diff against the reference CVE.

## Vulnerability Chaining Matrix (Primitives -> High/Critical)
- **Open Redirect + OAuth / SSO**: Leak `code` or `token` via relaxed `redirect_uri` + open redirect on whitelisted domain.
- **Info Leak (IDs / Emails / Tokens) + IDOR / Reset**: Pivot leaked internal UUIDs/IDs into unauthorized read/write or account takeover.
- **CORS (`ACAO: *` / reflected Origin + `ACAC: true`) + Sensitive Read / CSRF**: Exfiltrate authenticated API data cross-origin.
- **Self-XSS / Stored-Low + CSRF / Login-CSRF / Clickjacking**: Escalate self-only execution to victim session compromise.
- **Path Traversal / Arbitrary File Write + SSTI / Config / Cron / Plugin**: Escalate file primitives to code execution.
- **Blind SSRF + Internal Admin / Cloud Metadata / Protocol Smuggling**: Pivot internal reachability to unauthenticated internal APIs or credentials.

## Targeted Fuzzing Playbook
- **API / Parameter Fuzzing**: Extract routes/schemas from JS/OpenAPI/GraphQL first, then fuzz hidden query/JSON keys, HTTP methods, and headers (`ffuf` with `-mc all -fc 404` + response size/word filtering, or `nuclei` DAST/fuzzing templates).
- **Type Confusion & Mutation Fuzzing**: Send unexpected types (`[]`, `{}`, `null`, `true`, `-1`, `0`, `1e309`, `%00`, `../`, `${7*7}`, `{{7*7}}`) to JSON/GraphQL/form fields to trigger unhandled exceptions, auth bypasses, or parser differentials.
- **State Machine & Race Fuzzing**: Fuzz step order (jump `step1 -> confirm`), replay single-use tokens/coupons, and send parallel bursts on balance/invite/limit endpoints.
- **Local Binary / Parser Targets (when in scope)**: Build minimal harness for `AFL++` / `libFuzzer` / `atheris` (Python) with valid seed corpus; triage unique crashes with ASan/UBSan.

## Root-Cause & Variant Research Checklist
1. Pull reference advisory/CVE via `cve_get(cve_id=...)` and identify the exact **CWE**, **input vector**, and **validation gap**.
2. Map the same pattern across the target's other endpoints, microservices, or parsers (e.g., if `/api/v1/export` validates paths, check `/api/v2/export`, `/webhook`, and PDF/CSV/image processors).
3. Record whether the target is patched, partially patched (bypassable via encoding/method/content-type), or affected by a novel variant.

## Fuzzing Triage & Noise Reduction
- Always establish a **baseline response** (status, length, word count, timing) before fuzzing an endpoint.
- Filter out baseline status/size/word counts first; investigate only **structural anomalies** (5xx stack traces, auth-state flips, unexpected JSON keys, timing spikes, or differential responses between roles).
- Promote an anomaly to a finding only after minimizing it to the smallest reproducible request.

## Confirmed Patterns Log
-
