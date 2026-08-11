# Evidence

The evidence directory contains public-safe screenshots and observed validation
records for this **synthetic-data** prototype. It contains no credentials,
cookies, session data, browser profiles, or private URLs with embedded tokens.

## Public README screenshots

- `phase5-final-unfiltered-restored.png` — Overview, all waves.
- `phase5-wave03-overview-validation.png` — Overview filtered to WAVE_03.
- `phase5-exception-details-legacy-removed-sorted.png` — Exception Details,
  descending affected-value sort.
- `phase6-eval-case10-wave-priority.png` — Process Copilot response grounded in
  retrieved wave-level evidence.

These images show synthetic records and product UI only. They do not establish
publication, production readiness, customer use, or real SAP integration.

## Validation evidence

- Phase 3 native Data Integration output was observed with 7,200 canonical rows
  and exact parity to the frozen local reference; values are summarized in
  [`../docs/VALIDATION.md`](../docs/VALIDATION.md).
- Phase 5 validated the Studio Overview and Exception Details paths, global wave
  filtering, WAVE_03 exposure, DE10 concentration, and sorted high-value record.
- Phase 6 captured the read-only deployed Copilot configuration and demonstrated
  10 / 10 bounded evaluation cases with observed `load_data` retrieval.
- Agent Tools (MCP) was observed as unavailable in the tenant and remains not
  deployed; this public release candidate does not include its audit screenshot.

Historical troubleshooting screenshots are retained for technical audit but are
not part of the public product narrative.
