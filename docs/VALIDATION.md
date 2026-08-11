# Validation

All figures below are from synthetic data. The frozen local reference and the
observed native Celonis reconciliation matched exactly, with no rounding
difference.

## Deterministic reconciliation parity

| Metric | Local reference | Celonis | Status |
|---|---:|---:|---|
| Canonical items | 7,200 | 7,200 | PASS |
| Matched | 7,122 | 7,122 | PASS |
| Exceptions | 78 | 78 | PASS |
| Missing in S/4 | 24 | 24 | PASS |
| Quantity mismatch | 24 | 24 | PASS |
| Value mismatch | 18 | 18 | PASS |
| Duplicate in S/4 | 12 | 12 | PASS |
| Affected value | EUR 599,377.79 | EUR 599,377.79 | PASS |
| Critical / High / Medium | 3 / 39 / 36 | 3 / 39 / 36 | PASS |
| WAVE_03 affected value | EUR 452,926.27 | EUR 452,926.27 | PASS |
| WAVE_03 / DE10 affected value | EUR 402,325.46 / 88.83% | EUR 402,325.46 / 88.83% | PASS |

Source validation observed 2,400 ECC headers, 7,200 ECC items, 2,400 S/4
headers, 7,188 physical S/4 item rows, and three waves. The expected nonzero
integrity condition was 12 duplicate S/4 canonical-key groups.

## Semantic and application validation

| Layer | Observed result | Status |
|---|---|---|
| Data Model | `S4 Migration Reconciliation`, one `migration_reconciliation` table | PASS |
| Knowledge Model | `S4 Migration Intelligence`, eight validated KPIs | PASS |
| Studio View | Overview and Exception Details; global wave filtering and sorted details | PASS |
| Process Copilot | GPT 5 (Azure OpenAI), read-only `load_data`, no mutation observed | PASS |
| Copilot evaluation | 10 bounded cases, 10 / 10 pass | PASS |
| Agent Tools MCP | Asset type not exposed in tenant | NOT DEPLOYED |

Under `WAVE_03`, Studio values were 98.25% reconciliation, 42 exceptions, EUR
452,926.27 affected value, and 3 critical exceptions. DE10 accounted for EUR
402,325.46 (88.83%). Its authoritative exception distribution is 3 duplicate,
8 missing, 24 quantity, and 7 value mismatches.

The Copilot evaluation demonstrated evidence retrieval, WAVE_03 filtering,
exception breakdown, exposure and concentration analysis, highest-value record
retrieval, non-assertion of an unsupported SAP root cause, human ownership of
cutover, acknowledgement of unavailable ABAP evidence, and wave comparison.

## Local reproducibility

`python3 -m unittest discover -s tests -v` passed all seven tests. A temporary
generation and reference-reconciliation run matched the frozen `data/generated/`
and `data/expected/` fixtures byte-for-byte. The generator seed is `20260810`;
the local implementation uses no network dependency.

Agent Tools MCP is a tenant-entitlement limitation, not a core-product failure:
no MCP asset, endpoint, OAuth client, Application Key, external connection, or
MCP evaluation exists.
