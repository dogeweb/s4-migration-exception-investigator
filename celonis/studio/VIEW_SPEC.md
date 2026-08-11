# Migration Exception Investigator — Studio View

## Current state

`PHASE_5_STUDIO_VIEW_VALIDATED`

The project has one unpublished new Studio View named `Migration Exception
Investigator`, bound to Knowledge Model `S4 Migration Intelligence`.

## Saved components

1. Global Filter dropdown: **Migration Wave**, bound to native
   `migration_reconciliation.wave_id`; available values observed: `WAVE_01`,
   `WAVE_02`, and `WAVE_03`; default remains all waves.
2. KPI card: **Reconciliation Rate**, directly bound to the Knowledge Model
   Metric; observed unfiltered 98.92%.
3. KPI card: **Exception Items**, directly bound to the Knowledge Model Metric;
   observed unfiltered 78.
4. KPI card: **Affected Order Value**, directly bound to the Knowledge Model
   Metric; observed unfiltered EUR 599,377.79.
5. KPI card: **Critical Exceptions**, directly bound to the Knowledge Model
   Metric; observed unfiltered 3.
6. Bar chart: **Exceptions by Type**, directly bound to native
   `exception_type` and the Knowledge Model `Exception Items` Metric.
7. Bar chart: **Affected Value by Sales Organization**, directly bound to native
   `sales_org` and the Knowledge Model `Affected Order Value` Metric.
8. **Exception Details** tab: one compact native detail table with `Ecc Order
   Id`, `Item Id`, `Sales Org`, `Exception Type`, `Affected Value`, `Severity`,
   `Wave Id`, `Material Id`, `Ecc Quantity`, and `S4 Quantity`. It sorts
   `Affected Value` descending.

## Validation

The View has two tabs: **Overview** and **Exception Details**. With `WAVE_03`
selected, the saved KPIs showed 98.25% reconciliation, 42 exceptions, EUR
452,926.27 affected value, and 3 critical exceptions. The sales-organization
chart showed DE10 at EUR 402,325.46 (88.83% of WAVE_03 exposure). The global
filter propagated to the detail table.

Read-only local verification of the frozen Phase 2.5 fixture established the
WAVE_03 exception breakdown as 3 `DUPLICATE_IN_S4`, 8 `MISSING_IN_S4`, 24
`QUANTITY_MISMATCH`, and 7 `VALUE_MISMATCH`. This exactly matches the Studio
chart accessibility values. No component uses custom business-logic PQL. The
separately validated Process Copilot is not a Studio View component.
