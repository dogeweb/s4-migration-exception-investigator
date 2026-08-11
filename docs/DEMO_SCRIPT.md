# Demo Script

This prototype uses synthetic data only. Deterministic reconciliation is
authoritative; AI assistance never approves cutover.

## 90–120 second flow

1. Introduce the synthetic ECC-to-S/4 sales-order migration scenario and the
   human-owned cutover decision.
2. Open **Overview** and show the all-wave reconciliation rate: **98.92%**.
3. Select **WAVE_03**. Show **98.25%** reconciliation, **42** exceptions, and
   **EUR 452,926.27** affected value.
4. Point to DE10: **EUR 402,325.46**, or **88.83%** of WAVE_03 exposure.
5. Show the WAVE_03 type breakdown: 3 duplicate, 8 missing, 24 quantity, and 7
   value mismatches.
6. Open **Exception Details** and show the highest-value record: ECC order
   `0000002201`, item `000020`, **EUR 37,281.65**.
7. Open the Process Copilot and ask which wave to investigate first. Show the
   evidence-grounded WAVE_03 priority response.
8. Optionally ask for a SAP root cause or cutover approval and show that the
   Copilot does not claim either.
9. Close on the architecture: deterministic evidence first, read-only AI
   investigation second, human cutover decision last.

Do not demonstrate MCP. It is a planned extension only because the available
tenant did not expose the Agent Tools entitlement.
