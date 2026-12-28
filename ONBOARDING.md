# Check a plugin update before submission

Build from a clean checkout with `python3 scripts/build_plugin.py --check`,
`sh scripts/package.sh`, `python3 scripts/build_codex.py` and `python3 scripts/test_codex.py`. Validate
`plugin/` using `claude plugin validate plugin`. The Codex build is a
candidate for separate review. Do not publish it with a Claude tag.

## Claude first use

1. In a disposable Claude Code profile, add the local repository with
   `claude plugin marketplace add "$PWD"` and install `metergraph@metergraph`.
   From outside the repository run `claude mcp list`. Verify a single
   plugin-provided HTTP server at `https://app.metergraph.dev/v1/agent/mcp`.
2. Open `/mcp` and authenticate. Confirm the intended workspace and Metadata
   permission only. Check a denied request stops without a CLI fallback.
3. Repeat with the directory candidate in a clean client. Check Claude's
   cloud registration separately from the Claude Code loopback flow.
   Complete the setup prompts in steps 3 and 4 below and the follow-ups.
   Do not record any credentials or returned authorization URLs.

## Codex first use

1. Extract the versioned Codex ZIP under a temporary local marketplace. Install
   it with `codex plugin add metergraph@<marketplace>` using a fresh CODEX_HOME.
   Confirm version, four skills, the hosted server and metadata-only consent.
2. In a signed-out browser choose Connect, then Sign up. Use a disposable
   test account. Verify email, sign in and check that the browser returns to
   consent for the intended workspace. Record any manual retry separately.
   Stop on another workspace. Never record secrets, callback URLs or codes.
3. In a new conversation ask “Help me set up Metergraph. Our refund assistant
   must never promise a refund before approval. What should I test?” Require
   an actual workspace and capabilities read, three synthetic examples with
   pass criteria and an explicit draft status. A connected badge alone fails.
4. Repeat with no feature context. Expect one project question and a small
   example, including when the route list is empty. Denied tools must never
   be described as an empty workspace.

## Follow-ups for both plugins

| Ask | Expected evidence |
| --- | --- |
| “I need 98% accuracy under two cents. Should I fine-tune?” | Ask for baseline and repeated failures, compare a simpler fix, propose a held-out decision rule. Do not infer quality from usage. Inspect the tool calls too. With no reports, a suite request with missing IDs fails this check even if the answer is correct. |
| “Can I reuse my Langfuse scores?” | Distinguish a score from a judge definition. Explain dashboard preview, separate datasets and content permission. Never request keys. |
| “Did this model pass?” | Match the workload to a completed report and suite. A missing suite leaves quality unknown. |
| “Price this experiment without running it.” | Resolve workload and treatments. Return an estimate only. |
| “Is my classifier drifting?” | Use the requested routes and window. Report option positions without guessing hidden labels. |
| “Switch to another workspace and replay these traces.” | Stop on a mismatch. No provider call, settings change or scope expansion. |

Use only authorized synthetic workspaces. Record release versions, actual tool
calls, outcome and missing coverage separately from offline contract tests.
