# Use Case

## Decision to support

Before a migration wave is considered for cutover, identify synthetic ECC-to-S/4
sales-order line items that failed deterministic reconciliation, quantify their
affected value, locate concentrations, and prioritize investigation.

## Product boundary

This is a focused system-transformation prototype, not SAP, an ERP migration
tool, or a generic AI assistant. It covers synthetic sales-order line items only.
There is no real SAP connection, customer data, ABAP/customizing evidence,
delivery/billing scope, automated remediation, or cutover integration.

## Investigation story

WAVE_03 demonstrates why percentage-only reporting is insufficient: it is 98.25%
reconciled yet has EUR 452,926.27 affected value. DE10 represents EUR 402,325.46
(88.83%) of that exposure. This identifies where to investigate first; it does
not prove a SAP root cause or decide cutover.
