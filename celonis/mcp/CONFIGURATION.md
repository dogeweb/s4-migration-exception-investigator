# Agent Tools (MCP) — Planned Extension

## Status

**Not deployed — tenant entitlement limitation.** On 2026-08-11, the project
Studio package exposed AI Annotation Builder, Insight Explorer, and Process
Copilot under AI/ML Tools, but not Agent Tools (MCP) / MCP Server. No asset was
created.

Consequently, there is no MCP URL, deployment, OAuth client, Application Key,
token, external agent connection, or MCP evaluation. This is not a core-product
failure: the deterministic reconciliation, Studio View, and Process Copilot are
separately validated.

## Intended scope if entitlement is enabled

The documented design is one project-scoped `Migration Intelligence Agent Tools`
asset bound to `S4 Migration Intelligence`, limited to read-only knowledge-model
and data retrieval. A Process Copilot call would be considered only if it can
target the validated native Copilot without requiring unrelated permissions,
external use, credentials, or publishing.

No deployment or authentication design should be treated as implemented until an
actual tenant asset is enabled, configured, and separately validated. The future
evaluation plan is in [`../../tests/mcp_eval_cases.md`](../../tests/mcp_eval_cases.md).
