# ClawdGuard Architecture

ClawdGuard is intentionally small, local, and inspectable. The goal is not to compete with production guardrail platforms. The goal is to make the architecture visible enough that Ali can explain every decision in an internship interview.

## System Shape

The request flow is:

```text
User -> FastAPI -> input inspectors -> Anthropic Claude -> output inspectors -> response
                                     |                                   |
                                     v                                   v
                                  SQLite inspection event log
                                     |
                                     v
                              Streamlit dashboard
```

FastAPI handles the API boundary because it is common in Python services, easy to test, and simple to run with `uvicorn`. Streamlit handles the dashboard because the dashboard is read-only and analytical, not a complex production UI. SQLite is the storage layer because a portfolio demo should be runnable on a laptop without Docker, Postgres, or cloud infrastructure.

## Why a Pipeline Class

The `GuardrailPipeline` class is the core. It owns the ordered flow: input inspectors, model call, output inspectors, event logging, and structured result return. Putting that flow in one class keeps the security story easy to trace. If Ali is asked "where does blocking happen?", the answer is direct: each inspector returns an `InspectionResult`, and the pipeline short-circuits on `verdict == "block"`.

## Inspector Order

Input inspectors run as `pattern_injection`, `pii_scanner`, then `llm_judge_injection`. This order is deliberate. Pattern detection is fast and cheap, so obvious attacks are blocked before spending model tokens. PII scanning runs early because even allowed prompts can contain sensitive information that should be logged as a risk signal. The LLM judge is last because it is the most flexible but also the slowest and most expensive layer.

Output inspectors run as `pii_scanner`, `llm_judge_output`, then `policy`. Output PII is blocked because a guardrail system should prevent accidental leakage in responses. The output judge checks for broader safety failures. The policy layer gives a transparent final rule check that can be explained without trusting another model.

## Why Layered Defense

No single guardrail catches everything. Regex catches obvious strings but misses paraphrases. PII tools are strong at structured entities but do not understand intent. LLM judges understand context but can be inconsistent and cost money. Policy rules are clear but only as strong as their coverage. Layering gives the system several chances to catch a risky request or answer, and each layer leaves a log entry explaining what happened.

## Anthropic Provider

The provider wrapper isolates the Anthropic SDK from the rest of the app. The default response model is `claude-sonnet-4-5`, configurable with `CLAWDGUARD_MODEL`. Judge calls use `CLAWDGUARD_JUDGE_MODEL`, defaulting to `claude-haiku-4-5`. If `ANTHROPIC_API_KEY` is missing, the provider returns a local placeholder and judge inspectors skip live classification. That makes tests and basic demos possible without secrets.

## Logging Design

Every inspector event stores timestamp, request ID, stage, inspector name, verdict, confidence, reason, latency, input excerpt, and output excerpt. The log is event-based rather than request-only because guardrail debugging needs the intermediate decisions. If a request is blocked by `pattern_injection`, the dashboard can show that no LLM call was made. If an output is blocked by PII scanning, the event trail shows that input passed but output failed.

## FastAPI Boundary

The API exposes `/health` and `/guard`. `/guard` accepts a prompt and returns `final_response`, `was_blocked`, `block_stage`, inspector results, timing, and request ID. This is enough for a demo client or future UI. The API creates a pipeline per request for simplicity. A production system would reuse clients, tune connection pooling, add authentication, rate limiting, and structured request tracing.

## Dashboard Boundary

The dashboard never writes to the database. It reads recent inspection events and computes total requests, blocked requests, block rate, blocks by stage, blocks by inspector, and block-rate trends. This separation makes the system easier to reason about: the API performs security decisions, and the dashboard observes them.

## Cost and Performance Notes

The cheapest blocks are pattern blocks. The most expensive path is a safe prompt that reaches both the main model and the output judge. The LLM-as-judge pattern is useful for education because it demonstrates a real production design, but it should be measured. In a production version, Ali could cache repeated judge decisions, replace some judge calls with a fine-tuned classifier, batch offline evaluations, and record cost per request.

## Security Caveats

ClawdGuard is not a complete security boundary. It does not handle multi-turn memory attacks, tool-call sandboxing, retrieval poisoning, authenticated user permissions, or secret scanning beyond the configured text checks. It also logs excerpts, which is useful for learning but would need careful privacy controls in production.

## Why This Makes a Good Portfolio Artifact

The architecture maps cleanly to real guardrail products while staying small enough to run locally. It gives Ali something concrete to demonstrate: attack fixtures, a CLI demo table, a dashboard, tests, and a slide deck that explains the concepts. Most importantly, it is transparent about the AI-assisted build workflow, which is part of the learning goal rather than something hidden.
