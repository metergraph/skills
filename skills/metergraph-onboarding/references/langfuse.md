# Route: "I use Langfuse"

Use this when the application already traces with Langfuse (Python
`langfuse`, `@langfuse/*` packages, `LANGFUSE_*` variables, or the person
says so). Its calls can reach MeterGraph without new instrumentation. Do not
add the MeterGraph SDK's provider wrappers on top of Langfuse unless the
person asks; that records each call twice.

Public guide for every step below:
https://www.metergraph.dev/docs/import/langfuse/

## 1. Ask three questions

1. **Where does Langfuse run?** Langfuse Cloud, or self-hosted. If
   self-hosted: which version, and can the public internet reach it over
   `https://`?
2. **Which Cloud region?** The person's Langfuse URL shows it:
   `us.cloud.langfuse.com` is US, `cloud.langfuse.com` is EU. Keys work in one
   region only. Every MeterGraph path defaults to EU, so a US project needs
   `https://us.cloud.langfuse.com` set explicitly (a HIPAA-cloud project,
   `https://hipaa.cloud.langfuse.com`).
3. **Do they want history, or live capture?** An import reads what Langfuse
   already has, back to a start date. Dual export sends new calls only, as
   they happen, and needs a code change.

## 2. Pick one path

| Situation | Path |
| --- | --- |
| Langfuse Cloud, or self-hosted v4+ reachable from the internet | **Hosted connector** (default) |
| Self-hosted on a private network MeterGraph cannot reach | **Relay** (`metergraphrelay` 0.8.0 or newer) |
| Wants live calls beside Langfuse and can change code; Python with Langfuse SDK 3+ or JS/TS with Langfuse JS 4+ | **Dual export** |
| Self-hosted Langfuse older than v4, or v4 in legacy mode | Neither import path reads it: upgrade Langfuse, or use dual export if the SDK qualifies |

Use one path per Langfuse project. Two paths over the same traffic store
each call twice. Record the chosen path and why in the setup report.

## 3a. Hosted connector

No code change and no ingest key. The human does this in the MeterGraph
dashboard, because it takes the Langfuse secret key:

1. **Imports**, **Connect**, Langfuse.
2. **Public key** (`pk-lf-...`), a stable **Project label** (it keys the
   checkpoint; never change it), and the **Secret key** (`sk-lf-...`).
3. Optional filters, which limit what is imported (calls outside them are
   never imported): **Environment filter** (one environment), **Trace name
   filter** (any of these names), **Tag filter** (traces carrying every one
   of these tags). Trace names and tags are fixed once connected. Confirm the
   filters with the person; an empty filter imports the whole project.
4. **Keep agent and tool steps** (off by default, fixed once connected)
   keeps content-free agent, tool and chain steps beside the calls. If
   **Connect** says the workspace cannot keep steps yet, connect without it.
5. **Import prompts and responses** is off by default. Leave it off unless
   the workspace owner explicitly wants prompt and response text copied in.
6. **Import from** (up to 90 days back on hosted MeterGraph) and **Run**
   interval.
7. Region, at the bottom of the form: EU leaves the base URL blank. For US,
   open **US region or self-hosted** and enter
   `https://us.cloud.langfuse.com`; a self-hosted Langfuse enters its own
   `https://` origin there.
8. **Test connection**, then **Connect**.

Never ask for the Langfuse keys in chat. If the person wants the agent to
fill the form, they enter the keys themselves.

## 3b. Relay (private network)

Runs where it can reach both Langfuse and MeterGraph. Needs an ingest key
from the MeterGraph **Keys** page, never the agent's Agent Access key.

If the relay is missing, stop and direct the operator to the
[Langfuse relay guide](https://www.metergraph.dev/docs/import/langfuse/).
Resume only with a separately installed compatible relay (0.8.0 or newer).

`.env` in the directory the relay runs from (values from the person's secret
store, never from chat or the repository):

```sh
METERGRAPH_APP_TOKEN=<ingest key>
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=https://langfuse.internal.example.com
```

Backfill a bounded window first, without content unless the owner opted in:

```sh
metergraphrelay pull langfuse --trace-name <name> --since <ISO time> --until <ISO time> --exclude-content --output langfuse.jsonl
metergraphrelay push langfuse.jsonl
```

Show the person the row count and the first row's route, model and cost
before `push`. Then, only if they want it kept current, schedule
`metergraphrelay sync langfuse --source-scope <permanent label> --initial-since <ISO time>`
with the same selectors. Give a backfill `pull` the same `--source-scope` so
the two never store an observation twice. `sync` omits content unless
`--include-content` is passed. Selectors: `--trace-name` (any of), `--tag`
(all of), `--environment`, `--user-id`, `--session-id`, `--metadata KEY=VALUE`.

## 3c. Dual export

Show the person the diff before applying it, and keep Langfuse's own setup
unchanged.

**Python** (Langfuse SDK 3 or newer), with `metergraph[otel]>=0.6.24`:

```python
from langfuse import Langfuse
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from metergraph.opentelemetry import MetergraphGenAIExporter

provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(MetergraphGenAIExporter()))
langfuse = Langfuse(tracer_provider=provider)
```

The exporter reads `METERGRAPH_APP_TOKEN` (an ingest key) from the
environment.

**JavaScript or TypeScript** (Langfuse JS 4, 5 or 6): no MeterGraph package.
Add a second processor to the **same** `NodeTracerProvider` as
`LangfuseSpanProcessor`:

```ts
new BatchSpanProcessor(new OTLPTraceExporter({
  url: process.env.METERGRAPH_OTLP_URL,
  headers: { Authorization: `Bearer ${process.env.METERGRAPH_APP_TOKEN}` },
}))
```

`METERGRAPH_OTLP_URL` is the full `/v1/traces` URL of the selected
deployment, from its OTLP guide
(https://www.metergraph.dev/docs/instrument/otlp/). In Next.js, build the
provider in a module that `instrumentation.ts` imports inside `register()`
for the Node.js runtime only; the guide shows both files. A separate
provider loses the user, session, tags, environment and release that
`LangfuseSpanProcessor` writes onto each span. With
`@langfuse/otel` 6, pin `@opentelemetry/exporter-trace-otlp-http` below
0.300.

**Content leaves the application on this path unless you strip it.** The
standard `OTLPTraceExporter` sends every span attribute as it is, including
Langfuse's `langfuse.observation.input` and `.output`, and Langfuse's `mask`
does not apply to it. Ask the workspace owner whether prompt and response
text may be sent to MeterGraph. If not, wrap the exporter so it drops the
content attributes and span events before sending: `langfuse.trace.input`,
`langfuse.trace.output`, `langfuse.observation.input` and `.output`,
`gen_ai.input.messages`, `gen_ai.output.messages`,
`gen_ai.system_instructions`, and the legacy `gen_ai.prompt` and
`gen_ai.completion` keys, both bare and indexed (`gen_ai.prompt.0.content`).
Keep `gen_ai.prompt.name` and `.version`: they name the prompt and hold no
text. The guide's
"Keep prompts and responses in the application" section has the wrapper.
Calls still land with model, usage, cost, timing and attribution. The
resource attribute `metergraph.content_opted_in: false` only stops
MeterGraph from storing content it has already received; it does not stop
the content from being sent, so never offer it as the way to keep content
in the application.

## 4. Verify

Use the parent skill's verification steps, with these expectations:

- **Route** is the Langfuse trace name (else the observation name). A route
  per generation name means the traces are unnamed.
- **Provider** is the real provider (`openai`, `anthropic`, `bedrock`...),
  never `langfuse`.
- Cost, tokens, latency and time to first token are present. A model the
  catalog cannot price shows Langfuse's cost marked as reported.
- Langfuse tags, release, version, prompt and metadata are metadata pairs:
  `langfuse.tag.<tag>` = `true`, `langfuse.release`, `langfuse.version`,
  `langfuse.prompt.name`, `langfuse.prompt.version`,
  `langfuse.metadata.<key>`. Filter with them on **Traces** (**Metadata**
  filter), or group usage by one, for example
  `group_by: ["route", "metadata.langfuse.release"]` on
  `metergraph_get_usage_aggregates`.
- Hosted connector: the connection row shows the Langfuse project, the
  selection, **Imported through** and **Run history**.
  **Compare totals with Langfuse** explains any gap in cost or call counts.

## 5. Recovery

| State | Next action |
| --- | --- |
| "Langfuse rejected these keys at the EU cloud" (or the US cloud), or HTTP 401 | Wrong region, or keys from two projects. Set the other region's base URL; check both keys come from one project |
| "Langfuse accepted these keys but they cannot read this project's observations" | Use a project key pair with read access |
| Hosted runs succeed but import 0 calls | A filter matches nothing in the window. Compare environment, trace names and tags with Langfuse; every tag must be present. Changing trace names or tags means a new connection under a new label |
| Self-hosted refused with a version or legacy-mode message | Upgrade to v4+ and leave legacy mode, or use dual export |
| Self-hosted endpoint refused as unreachable or private | Use the relay |
| Relay `pull` returns 0 rows right after a run | Langfuse Cloud takes about half a minute to make observations readable. Wait and rerun |
| JS dual export lands calls without user, tags or environment | The exporter is on a different provider from `LangfuseSpanProcessor` |
| No prompt or response text on calls | Content was not opted in. That is the safe default; change it only with the owner's decision |
| JS dual export must not send prompts or responses | Wrap the exporter to strip content attributes and events before sending. The `metergraph.content_opted_in` attribute alone still sends them |
| Calls counted twice | Two paths read the same project. Keep one |
