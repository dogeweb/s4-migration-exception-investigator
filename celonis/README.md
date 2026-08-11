# Celonis Implementation

This directory records the verified Celonis-native implementation of the
synthetic reconciliation prototype. It is not a production deployment or a real
SAP integration.

## Validated path

1. Synthetic ECC/S/4 source CSVs were ingested into Data Pool `S4 Migration Demo`.
2. Global Data Job `S4 Migration Reconciliation` executed the versioned SparkSQL
   in [`data-integration/`](data-integration/) and materialized
   `migration_reconciliation`.
3. The native output matched the frozen local reference exactly: 7,200 canonical
   rows, 78 exceptions, and EUR 599,377.79 affected value.
4. Data Model `S4 Migration Reconciliation` and Knowledge Model `S4 Migration
   Intelligence` expose the validated semantics.
5. Studio View `Migration Exception Investigator` provides Overview and
   Exception Details investigation paths.
6. Process Copilot `Migration Exception Investigator` uses `GPT 5 (Azure
   OpenAI)` and read-only `load_data`; its bounded evaluation passed 10 / 10.

See [`model/README.md`](model/README.md), [`pql/`](pql/),
[`studio/VIEW_SPEC.md`](studio/VIEW_SPEC.md), and [`copilot/`](copilot/) for
configuration evidence and boundaries.

## Agent Tools (MCP)

The tenant did not expose Agent Tools (MCP) / MCP Server as an available Studio
asset type. MCP is therefore a planned/documented extension only: no asset, URL,
OAuth client, Application Key, external connection, deployment, or evaluation
exists. See [`mcp/CONFIGURATION.md`](mcp/CONFIGURATION.md).
