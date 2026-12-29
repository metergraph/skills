# Metergraph

[Privacy Policy](https://www.metergraph.dev/privacy) ·
[Support](https://github.com/metergraph/skills/issues) ·
[Documentation](https://www.metergraph.dev/docs/) ·
[Terms of Service](https://www.metergraph.dev/terms)

Draft eval cases for a feature, reuse Langfuse checks and decide whether to test
fine-tuning. Review suite results, estimate comparisons and investigate traffic
alongside the existing price, setup and model swap workflows.

## Get started

The plugin includes its skills and hosted MCP connection. No CLI is required
for hosted access. For optional command-line tools and application setup,
follow the [first trace guide](https://www.metergraph.dev/docs/start/first-trace/) yourself.

Price checks and draft evals need no account. For hosted workspace questions,
open `/mcp` in Claude Code, select the plugin's Metergraph server and authenticate
in your browser. Check the account, workspace and **Metadata** permission before
approving. Cancel if the request includes content or replay. Ask Claude to verify
the workspace and show your busiest routes. Never paste a key or code into chat.

The plugin declares a remote HTTP server at `https://app.metergraph.dev/v1/agent/mcp`.
Claude handles OAuth. Your client may contact Metergraph for discovery when the
plugin loads. Results you request go to your client and are subject to its data
policies. For customer-operated deployments, leave the hosted connection unused
and follow the separate setup guide. Some workflows require a shell and Docker.

Try asking

- "Help me design evals for my feature before it has traffic."
- "Is fine-tuning worth trying given my quality target?"
- "How do I reuse my Langfuse judge?"
- "Check this repository's models against public prices. Do not change the code."
- "Show my Metergraph workspace's busiest routes for the last seven days."
- "Help me plan a cheaper-model evaluation for one workload. Ask before running it."

## Data handling and external services

- **Repository inspection:** price-check reads relevant source and sanitized example
  configuration. It excludes secret files. Only model identifiers and provider/channel
  names are sent to `https://app.metergraph.dev/v1/pricing/`; no account is required.
- **Separately authorized connections:** authorized CLI/MCP calls go to the user's selected
  Metergraph deployment (hosted at `https://app.metergraph.dev`, or a customer-operated
  deployment). Reads can return usage metadata and, where scoped and authorized,
  retained trace content. Trace content may contain personal data supplied by the
  customer's application. Setup can configure application telemetry; imports and
  evaluation workflows can create retained workspace records.
- **Model evaluations and replay:** separately approved runs can send selected
  captured prompts to the model providers configured for that workspace. The user
  chooses models, scope and budget before execution. Provider retention and privacy
  terms also apply; review those for the selected provider before authorizing a run.
- **Public guides and releases:** setup may access https://www.metergraph.dev and
  public GitHub releases. Customer-local installation requires the signed bundle's
  documented verification and supported transport. Installation and execution are
  explicit setup actions, not background behavior on plugin installation.

The plugin has no independent storage service. Metergraph's hosted service retains
workspace data according to its [retention and deletion notice](https://www.metergraph.dev/retention):
free workspace traces are queryable for 90 days; managed retention depends on the
customer agreement. Customer-operated deployments and model providers have their
own retention settings. Reports can also be saved locally when the user requests it.
Never put credentials or raw trace content in support reports.

See [Privacy Policy](https://www.metergraph.dev/privacy), the applicable
[PSL privacy policy](https://www.psl.com/legal), and
[Terms of Service](https://www.metergraph.dev/terms). For data access or deletion,
contact studio-legal@psl.com.

## Help and troubleshooting

If the connection is missing or access is denied, reconnect to the intended workspace
using the client's supported private authentication settings. Never provide secrets
in chat. Missing provider, content or transport capabilities are explicit blockers;
a successful connection alone does not prove a completed analysis.

- [Documentation](https://www.metergraph.dev/docs/)
- [Setup guide](https://www.metergraph.dev/docs/start/first-trace/)
- [Support](https://github.com/metergraph/skills/issues)
- [Private security reports](https://github.com/metergraph/skills/security/advisories/new)

Source: [metergraph/skills](https://github.com/metergraph/skills). Apache-2.0 license.
