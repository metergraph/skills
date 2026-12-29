# Changelog

## Unreleased

- Claude directory candidate 0.9.4 limits workspace access to hosted metadata. The GitHub marketplace retains the full set of skills.

- Share feature eval design, fine-tuning decisions, Langfuse import guidance and experiment and report review across both plugins.
- Build the hosted Codex package with read-only metadata access and a first-use path for projects without traces.

- `metergraph-local-bundle` accepts a customer-local release signed by the release workflow under either the `PioneerSquareLabs` or the `metergraph` GitHub owner. The issuer, repository, workflow and ref stay pinned; only the owner may differ, matching the identity the release pages publish.
- `metergraph-price-check` hands off to setup correctly when only the workflow skills are installed: it uses the `metergraph` setup skill if present, otherwise https://www.metergraph.dev/SKILL.md, then `metergraph-onboarding`. It also names the catalog's `model_id` field and shows how aliases map code IDs such as `claude-opus-5-5` to it.
- Add `metergraph-price-check`, which needs no Metergraph account: it finds the model IDs a repository calls, prices them with one batched request to the public Pricing API, flags calls that look overpriced for their task as leads with list prices and rough per-call estimates, and offers Metergraph setup to validate a swap on real traffic. It says that the open-source server records and prices traffic but does not run swap analysis.
- Start a classification from the agent with `metergraph_start_classification` when nothing is classified yet and the person does not want to wait, or the traffic has changed. It needs Allow analysis starts, asks for approval first because it sends captured content to the provider, and is never a routine step before an analysis.
- Work through the `metergraph` CLI or the Agent Access MCP server, whichever the agent has. The model-swap skills share one discovery step that uses the CLI's `tools` commands when the installed CLI has them and MCP otherwise, and each tool is called the same way on both paths. From the CLI, a call that writes, starts work or calls a provider takes `--yes` only after the person approves that exact call. The skills no longer report a missing MCP server when the CLI works, or the reverse, and setup and investigation fall back to the other path instead of stopping.
- Name access by its role and permissions, with the Keys page's labels: the Metadata role reads; writing and testing evals and starting analyses need the Debug role plus Allow evaluation writes, Allow evaluation previews and Allow analysis starts. `metergraph-model-swap` checks them once before it starts, from `data.access` in `metergraph status --json` or the MCP capabilities, and says how to get them on each deployment: `metergraph login --role debug` with the `--allow-*` flags, or a Debug key from the Keys page with the three permissions ticked under Connection access, on the hosted service; `bin/agent-key` with the same flags on the customer-local bundle; and not offered on customer-owned AWS or the open-source server.
- Correct the access needed to start an analysis: the Debug role plus Allow analysis starts.
- Refer to workspaces by slug, never by ID, in commands, examples and confirmations.
- Make the CLI the default setup path for agents with a shell, and describe MCP for clients without one or when the person prefers it.

## 0.7.0

- On the customer-local bundle, give a coding agent analysis access with `bin/agent-key` when the bundle has it. The agent explains each grant and the person chooses which to give; the key goes to a private file the agent never opens or prints. Bundles without the command keep the Keys page route, and the agent never uses the local admin login.

## 0.6.0

- Add the local-bundle skill for verifying and starting the signed customer-local bundle.
- Guide setup according to where the agent runs, including Metadata-key reads for remote agents and the open-source server's static-token route.
- Prefer the installed CLI for bounded investigation reads, with capability checks and MCP fallback.
- Answer cost questions using grouped usage and exact metadata filters, with explicit coverage, missing-value and attribution limits.
- Require comparable observed usage before describing a code change's cost impact.
- Show returned analysis stages and report availability without inventing progress or completion estimates.
- Use the latest stable CLI fallback and keep workspace identity out of public repositories and CI logs.
- Keep non-hosted setup and unpinned CLI sessions on the appropriate supported path.
- Match investigation windows, bounds and trace fields to the CLI contract, including rolling legacy windows and filtered trace reads.
- Preserve successful anomalies and distinguish route latency from per-call latency.

## 0.5.0

Previous tagged release. See the GitHub release notes for its changes.
