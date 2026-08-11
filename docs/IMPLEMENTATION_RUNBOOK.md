# Implementation Runbook

This is a record of the observed, validated implementation. All sources and
results are synthetic; do not use this prototype to make a cutover decision.

## Data Integration

1. Create Data Pool `S4 Migration Demo`.
2. Upload only the five synthetic CSVs in `data/generated/`.
3. In Global Data Job `S4 Migration Reconciliation`, execute the versioned
   SparkSQL in order: `00_validate_sources.sql`, `10_ecc_normalized.sql`,
   `20_s4_normalized.sql`, `30_reconciliation.sql`, and
   `40_reconciliation_checks.sql`.
4. Use `41_focus_validation.sql` as a read-only preview helper when needed.
5. Compare the materialized `migration_reconciliation` output to the frozen
   local reference before using downstream semantics.

The validated final table has 7,200 canonical ECC line-item rows. Duplicate S/4
records are ranked before aggregation so they cannot be hidden.

## Semantic layer and Studio

- Data Model: `S4 Migration Reconciliation` using only
  `migration_reconciliation`.
- Knowledge Model: `S4 Migration Intelligence` with Record `Migration
  Reconciliation Item` and eight validated KPIs documented in `celonis/pql/`.
- Studio View: `Migration Exception Investigator`, with `Overview` and
  `Exception Details`, native wave filtering, KPI cards, exception and sales-org
  charts, and a descending affected-value detail table.

## Process Copilot

The validated project-scoped Copilot is `Migration Exception Investigator`. It
is bound to `S4 Migration Intelligence`, uses `GPT 5 (Azure OpenAI)`, and has
only read-only `load_data` active. Its observed mutation capability is NO. The
saved configuration representation is in `celonis/copilot/PROCESS_COPILOT.yaml`;
its ten-case manual evaluation passed.

## Not deployed

Agent Tools (MCP) was not available as a tenant asset type. Do not infer an MCP
endpoint, external agent, OAuth client, Application Key, or external connection.
The local MCP documentation is a planned extension only.
