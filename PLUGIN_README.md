# Metergraph

Draft evals in chat or use read-only workspace metadata to investigate cost, latency and errors and compare completed experiments.

## Try it

- Draft three eval cases for a support bot that must wait for refund approval.
- Which model cost the most over the last seven complete UTC days?
- Compare my latest experiment with its baseline. What evidence is missing?

## Connect one workspace

For workspace questions, open Metergraph in Claude connection settings or /mcp in Claude Code. Sign in, check the workspace and approve Metadata only. Leave workspace management off. Ask Claude to confirm the workspace before using results. If it differs, disconnect and reconnect. If no traffic appears, check your time range and the [first trace guide](https://www.metergraph.dev/docs/start/first-trace/).

Claude may contact https://app.metergraph.dev/v1/agent/mcp for discovery when the plugin loads. Claude handles OAuth. Requested queries send filters to Metergraph and return metadata to Claude. The skills ask before sending repository-derived model or provider identifiers. They do not inspect repositories, install software, write to your workspace or run models. Draft evals require no Metergraph account.

[Privacy policy](https://www.metergraph.dev/privacy) · [Support](https://www.metergraph.dev/help/) · [Terms](https://www.metergraph.dev/terms)
