# Process Copilot Configuration

## Status and boundary

This records the observed, validated Phase 6 deployment of one **read-only**
Process Copilot named **Migration Exception Investigator**, bound to the
validated Knowledge Model **S4 Migration Intelligence**.

**Observed deployed configuration (2026-08-11):** The saved runtime is `GPT 5
(Azure OpenAI)` (`azure-openai-gpt-5`). AI Instructions are saved. Knowledge
Input contains the eight KPIs and ten native Record attributes listed below.
The exact active tool is read-only `load_data` (`Load Data`); no mutation or
writeback capability was observed. `Go to Process Copilot Chat` was enabled.
No External Use/API access, MCP, Action Flow, publication, or sharing was
observed. The read-only captured deployment is
[`PROCESS_COPILOT.yaml`](PROCESS_COPILOT.yaml).

**Evaluation result:** After transient automated-browser HTTP 403 failures,
Chat loaded and the bounded ten-case evaluation passed. `load_data` retrieval
was observed for the factual retrieval cases; no mutation/writeback behavior was
observed. Tenant AI-output consumption was not exposed in the inspected UI.

**Instruction verification:** The generic
concentration-priority addition in [`AI_INSTRUCTIONS.md`](AI_INSTRUCTIONS.md)
was read-only verified as already saved in the deployed Copilot; `Save Changes`
was disabled, so no duplicate was inserted. Case 5 is accepted under the
revised rubric because its data-grounded priority answer neither asserted a
root cause nor made a cutover decision. No Copilot configuration change was
required.

Scope is synthetic ECC-to-S/4 sales-order line-item reconciliation only. The
Copilot assists investigation; deterministic reconciliation remains
authoritative and cutover remains a human decision.

## Deployed Knowledge Input

Use the `Migration Reconciliation Item` Record and the following already
validated Knowledge Model KPIs:

| KPI | Intended use |
|---|---|
| Total Items | denominator and scope |
| Matched Items | reconciliation outcome context |
| Exception Items | exception volume |
| Reconciliation Rate | reconciliation outcome rate |
| Affected Order Value | deterministic exposure prioritization |
| Critical Exceptions | urgent deterministic severity count |
| High Exceptions | severity distribution |
| Medium Exceptions | severity distribution |

The saved materialized attributes for evidence, filtering, grouping, and record
surfacing are `wave_id`, `sales_org`, `ecc_order_id`, `item_id`, `material_id`,
`exception_type`, `ecc_quantity`, `s4_quantity`, `affected_value`, and
`severity`.

## Deployed tool policy

The deployed configuration activates only tenant-supported read-only retrieval
tool `load_data` (`Load Data`). Do not enable write, action-flow, approval, SAP
mutation, task-creation, external connector, or tenant-wide AI-administration
tools.

## Grounding and response policy

Apply [`AI_INSTRUCTIONS.md`](AI_INSTRUCTIONS.md). Responses must cite the
available deterministic metric, filter/grouping, or surfaced record evidence in
plain language. If requested evidence is absent, say so rather than infer it.
Affected value is a transparent synthetic-demo risk proxy, not confirmed loss.

## Validated acceptance evidence

The completed evaluation verified the Copilot could retrieve the intended
Knowledge Input and return the validated all-wave values: 7,200 total items,
7,122 matched items, 78 exception items, 98.9167% reconciliation rate, EUR
599,377.79 affected order value, and 3 critical exceptions. Under `WAVE_03`,
verify 42 exceptions, EUR 452,926.27 affected value, and exception counts of 3
`DUPLICATE_IN_S4`, 8 `MISSING_IN_S4`, 24 `QUANTITY_MISMATCH`, and 7
`VALUE_MISMATCH`. Verify the WAVE_03/DE10 concentration as EUR 402,325.46
(88.83% of WAVE_03 affected value), without treating that concentration as
proven root cause.
