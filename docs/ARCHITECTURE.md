# Architecture

## Current validated analytical path

The deployed analytical path uses synthetic SAP-shaped ECC/S/4 source CSVs and
one authoritative deterministic output, `migration_reconciliation`. It contains
one canonical row per ECC sales-order line.

```text
Synthetic ECC/S4-shaped CSVs
            ↓
Celonis Data Integration
            ↓
Deterministic Reconciliation
            ↓
S4 Migration Reconciliation Data Model
            ↓
S4 Migration Intelligence Knowledge Model
       ┌───────────────┴───────────────┐
       ↓                               ↓
Studio View                     Process Copilot
Overview + Details              GPT 5 + Load Data (read-only)
                                       ↓
                             Human investigation
```

The Data Model has exactly one table, `migration_reconciliation`. No raw SAP
source tables are included in the semantic model. No joins, Objects & Events,
events, process model, or action flow are part of this architecture.

## Knowledge Model design boundary

The configured Knowledge Model has one business entity: `Migration
Reconciliation Item`. Its table-backed PQL is `"migration_reconciliation"`.
An Identifier is not required for the target new Studio View/general Process
Copilot path, so no formula or schema change has been introduced. The
redesigned editor exposes the physical table columns through its PQL data
browser; no Calculated Attributes duplicate native data. Eight reusable
validated Metrics provide the later Studio/Copilot semantic layer.

Affected Order Value is the deterministic financial-exposure proxy associated
with unresolved reconciliation exceptions. It is a demo risk metric, not
confirmed financial loss. Reconciliation Rate is the share of canonical ECC
sales-order line items with no supported exception.

## Studio View status

One unpublished new Studio View, `Migration Exception Investigator`, is bound
to the Knowledge Model. Its saved components use only Knowledge Model Metrics
and native table attributes; no presentation-layer PQL duplicates deterministic
logic. The View is validated with an Overview tab and an Exception Details tab,
including the sales-organization chart and compact detail table.

## Process Copilot status

One project-scoped Process Copilot, `Migration Exception Investigator`, is
bound to `S4 Migration Intelligence`. Its deployed model is `GPT 5 (Azure
OpenAI)` and its sole observed active tool is read-only `load_data` (`Load
Data`); no mutation capability was observed. It has eight KPI and ten native
Record-attribute Knowledge Inputs. Its bounded ten-case evaluation passed with
observed `load_data` retrieval, no mutation capability, evidence-grounded
answers, and human cutover ownership where requested.

## Planned extension: Agent Tools (MCP)

Agent Tools (MCP) is deliberately outside the deployed path. The available
tenant did not expose the Agent Tools (MCP) / MCP Server asset type, so no MCP
asset, endpoint, deployment, OAuth client, Application Key, external connection,
or MCP evaluation exists. The local architecture and evaluation plan are
documentation only; this tenant-entitlement limitation is not a core-product
failure.
