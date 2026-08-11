# S/4 Migration Exception Investigator

![Celonis](https://img.shields.io/badge/Celonis-native%20prototype-1F4B99)
![Python](https://img.shields.io/badge/Python-3-3776AB)
![SQL](https://img.shields.io/badge/SQL-SparkSQL-4479A1)
![Data](https://img.shields.io/badge/data-synthetic-2E8B57)
![AI](https://img.shields.io/badge/Process%20Copilot-read--only-6A5ACD)

A Celonis-native system-transformation prototype for investigating **synthetic** SAP ECC-to-S/4HANA sales-order reconciliation exceptions before a human cutover decision.

It deterministically reconciles migration records, quantifies affected business value, exposes concentration patterns in a Studio application, and grounds a read-only Process Copilot in the validated semantic model. The Copilot assists investigation; it does not determine reconciliation state, infer unsupported SAP root causes, mutate systems, or approve cutover.

## Demo evidence

| Overview: all waves | Overview: WAVE_03 |
|---|---|
| ![Overview with all waves selected](evidence/phase5-final-unfiltered-restored.png) | ![Overview filtered to WAVE_03](evidence/phase5-wave03-overview-validation.png) |

| Exception Details | Process Copilot: evidence-grounded wave priority |
|---|---|
| ![Exception Details sorted by affected value](evidence/phase5-exception-details-legacy-removed-sorted.png) | ![Process Copilot prioritizing WAVE_03 from retrieved evidence](evidence/phase6-eval-case10-wave-priority.png) |

## Business problem

Before a migration-wave cutover decision, a migration lead needs to identify failed ECC-to-S/4 sales-order records, quantify affected value, locate exception concentrations, and prioritize investigation.

The key demo insight is that a high technical reconciliation rate can still conceal material exposure: **WAVE_03 reconciles 98.25% of 2,400 canonical items but carries EUR 452,926.27 of affected value; EUR 402,325.46 (88.83%) is concentrated in DE10.**

## What it does

- Generates reproducible, EUR-only, synthetic SAP-shaped ECC/S/4 source CSVs.
- Reconciles one canonical sales-order line per ECC `VBELN + POSNR` using deterministic rules.
- Classifies only `MISSING_IN_S4`, `QUANTITY_MISMATCH`, `VALUE_MISMATCH`, and `DUPLICATE_IN_S4`; `MATCHED` is not an exception.
- Presents reusable metrics, an Overview tab, and a sorted exception-detail table in Celonis Studio.
- Uses a read-only Process Copilot to retrieve and explain deterministic evidence for investigation.

## Architecture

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

External Agent Tools (MCP) is a planned/documented extension, not part of the deployed path.

## Validation

| Layer | Status |
|---|---|
| Synthetic generator | PASS |
| Local reference reconciliation | PASS |
| Celonis Data Integration | PASS |
| Local/Celonis parity | PASS — exact |
| Knowledge Model metrics | PASS |
| Studio View | PASS |
| Process Copilot | PASS — 10/10 evaluation |
| Agent Tools MCP | NOT DEPLOYED — tenant entitlement not exposed |

Validated global results: **7,200** canonical items, **7,122** matched, **78** exceptions, and **EUR 599,377.79** affected value. Exceptions are 24 missing, 24 quantity mismatches, 18 value mismatches, and 12 duplicates. Severity is 36 medium, 39 high, and 3 critical.

## AI governance

- **Authoritative:** deterministic reconciliation and Celonis semantic metrics.
- **Non-authoritative:** LLM explanations and investigation recommendations.
- **Human-owned:** cutover decision.

The validated Copilot is `Migration Exception Investigator`, bound to `S4 Migration Intelligence`, using `GPT 5 (Azure OpenAI)` / `azure-openai-gpt-5`. Its only observed active tool is read-only `Load Data`; mutation capability is **NO**. The 10-case evaluation verified factual retrieval, wave filtering, concentration and exposure analysis, highest-value retrieval, refusal to prove an SAP root cause, refusal to approve cutover, acknowledgement of unavailable ABAP evidence, and comparative wave reasoning.

## Technical implementation

- **Data Pool / Data Job:** `S4 Migration Demo` / `S4 Migration Reconciliation`
- **Data Model:** `S4 Migration Reconciliation`
- **Knowledge Model:** `S4 Migration Intelligence`
- **Studio application:** `Migration Exception Investigator` with `Overview` and `Exception Details`
- **Local implementation:** Python 3 standard library; deterministic SparkSQL source is versioned in [`celonis/data-integration/`](celonis/data-integration/)

The affected-value metric is a transparent synthetic-demo risk proxy, not an accounting-loss calculation. Its exact rules are in [`data/README.md`](data/README.md).

## Reproduce locally

The project has no network dependency and uses Python 3 standard library only.

```bash
python3 -m unittest discover -s tests -v
```

To intentionally regenerate fixtures (this overwrites the checked-in generated and expected files):

```bash
python3 scripts/generate_data.py
python3 scripts/reference_reconciliation.py
```

The fixed seed is `20260810`. See [`docs/VALIDATION.md`](docs/VALIDATION.md) for parity results and [`docs/IMPLEMENTATION_RUNBOOK.md`](docs/IMPLEMENTATION_RUNBOOK.md) for the observed Celonis implementation.

## Celonis implementation notes

Synthetic source CSVs were ingested into Celonis Data Integration. Native SparkSQL materialized `migration_reconciliation`; its output matched the frozen local reference exactly. The semantic model exposes eight validated KPIs, and the Studio application uses those metrics plus native attributes without duplicating reconciliation logic in presentation components.

## Limitations and planned extension

- Synthetic sales-order-line data only; no real SAP connection, customer data, ABAP, customizing, delivery, or billing reconciliation.
- Affected value is a demo risk proxy, not an accounting standard or confirmed loss.
- AI supports investigation only; it is not migration authority and cannot approve cutover.
- Celonis assets were validated in a tenant but are not represented as a production deployment.
- An external Agent Tools (MCP) extension was designed and its evaluation plan documented, but was **not deployed** because the available Celonis tenant did not expose the Agent Tools asset entitlement. No MCP asset, URL, OAuth client, Application Key, external connection, or MCP evaluation exists.

## Repository structure

```text
data/       Synthetic source and frozen expected reconciliation fixtures
scripts/    Generator and local reference reconciliation
tests/      Deterministic tests and Copilot/MCP evaluation cases
celonis/    Version-controlled Celonis SQL, semantic, Studio, Copilot, and MCP docs
```

See [`docs/USE_CASE.md`](docs/USE_CASE.md), [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), and [`docs/LIMITATIONS.md`](docs/LIMITATIONS.md) for the focused product boundary.
