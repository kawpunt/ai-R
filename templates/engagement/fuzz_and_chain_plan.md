# Fuzzing, CVE Variant & Chaining Worksheet

Use this worksheet during Phase 3 to structure novel bug hunting, CVE variant checks, targeted fuzzing, and primitive chaining without losing track of anomalies.

## 1. Stack -> CVE Variant Mapping (via CVE MCP)
| Component / Version | `cve_search` Query | Reference CVE / CWE | Root-Cause Pattern | Target Endpoints to Check | Status |
|---------------------|--------------------|---------------------|--------------------|---------------------------|--------|
| | | | | | OPEN |

## 2. Targeted Schema / Parameter Fuzzing Matrix
| Endpoint | Method | Field / Header | Expected Type | Boundary / Mutation Cases | Baseline (Status/Len) | Anomaly Observed |
|----------|--------|----------------|---------------|---------------------------|-----------------------|------------------|
| `/api/...` | POST | | string/int | `null`, `[]`, `{}`, `-1`, long str, encoding | | |

## 3. State-Machine & Logic Hypotheses
- **Workflow**: `Step 1 -> Step 2 -> Step 3`
- **Checks**: Step skipping, token/coupon replay, negative/zero/overflow values, concurrent burst (race), role mismatch.
- **Observed Result**:

## 4. Primitive Chain Builder
| Chain ID | Primitive A | Primitive B | Combined Impact | Verification Status |
|----------|-------------|-------------|-----------------|---------------------|
| CH-01 | | | | OPEN |
