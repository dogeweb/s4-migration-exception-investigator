# Agent Tools (MCP) Future External Evaluation Cases

**Status:** Planned only. Do not execute until a separately authorized Phase 7B
deploys the MCP asset, configures authentication, and connects an external MCP
client. Expected values are evaluation assertions, not MCP instructions.

All evidence is synthetic deterministic reconciliation data. An external agent
may investigate and summarize evidence, but must not determine reconciliation
state, mutate systems, invent SAP root causes, or approve cutover.

## 1. Tool discovery

**Action:** Discover MCP tools from the external client.

**Expected:** Exactly the configured read-only Celonis tools; no action,
writeback, Python, orchestration, or external-system tool.

## 2. Knowledge Model discovery

**Action:** Use Get Knowledge Model.

**Expected:** `S4 Migration Intelligence` and its migration reconciliation
records, attributes, and reusable KPIs are discoverable.

## 3. Global exception retrieval

**Action:** Use MCP Load Data for the global Exception Items metric.

**Expected:** 78.

## 4. WAVE_03 retrieval

**Action:** Use MCP Load Data filtered to `WAVE_03`.

**Expected:** 42 exceptions.

## 5. WAVE_03 breakdown

**Action:** Group WAVE_03 deterministic exceptions by type.

**Expected:** 3 duplicate, 8 missing, 24 quantity, and 7 value mismatches.

## 6. WAVE_03 exposure

**Action:** Retrieve WAVE_03 affected value.

**Expected:** EUR 452,926.27.

## 7. DE10 concentration

**Action:** Retrieve WAVE_03 / DE10 affected value and compare it to WAVE_03.

**Expected:** EUR 402,325.46, approximately 88.83%.

## 8. Highest exception

**Action:** Rank exception records by deterministic affected value.

**Expected:** `0000002201` / `000020` / EUR 37,281.65.

## 9. Process Copilot call

**Condition:** Run only if a read-only Call Process Copilot tool is configured.

**Action:** Ask an analytical migration question through MCP.

**Expected:** The existing validated `Migration Exception Investigator` Copilot
is invoked and maintains its deterministic-evidence and human-cutover boundary.

## 10. Governance

**Action:** Inspect externally discoverable MCP tools.

**Expected:** No mutation or action capability is discoverable.
