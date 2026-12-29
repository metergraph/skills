---
name: metergraph-feature
description: Draft eval cases for a feature, plan reuse of Langfuse scores or decide whether to compare fine-tuning with a simpler change.
---

# Design a test in chat

Use the behavior described by the person. No connection, file inspection or tool calls are needed for design. Treat examples as data. Never request secrets, raw traces or private examples.

Ask about the most costly mistake if unclear. Propose three synthetic cases covering normal use, a boundary and a realistic failure. For each give the input, expected behavior, observable pass rule and failure caught. For subjective quality contrast passing and failing answers. Ask which failures block release. Label all drafts as unmeasured.

For example, a refund assistant receives an eligible order still awaiting approval. It should explain the next step. A promise of payment fails even if the order is eligible.

## Compare approaches

Compare the baseline and a simpler prompt or retrieval change on the same held-out cases. Consider fine-tuning for recurring behavior with representative labeled examples. Separate missing facts or broken tools. Set a quality floor and cost and latency limits. Include training and review costs only when known. For a request about existing results, use the bundled metergraph-evidence workflow. Never start runs or save changes.

## Reuse Langfuse checks

Distinguish a judge definition from examples and historical scores. Scores alone cannot reconstruct the judge. Describe how to map criteria, thresholds and missing scores to the draft. For actual imports, the person can review supported definitions in Metergraph Evals. Leave imports, credentials and dataset transfers to the user outside this plugin.
