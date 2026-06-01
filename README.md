# ClawdGuard: An LLM Guardrails Learning Project

ClawdGuard is a runnable AI-security learning system that shows how guardrails inspect user prompts, call an LLM when safe, inspect model outputs, and log the decision trail.

## How This Was Built

I architected and directed the creation of this system using AI coding tools (Codex/Claude) as my pair programmer. I made the architectural decisions, chose the components, curated the attack catalog, and reviewed every output. The implementation code was AI-generated under my direction. This reflects the modern AI-assisted engineering workflow that is rapidly becoming standard practice.

Ali decided the learning goal, architecture, stack, policy shape, attribution standard, attack-fixture categories, and portfolio narrative. AI coding tools generated the first implementation, docs, tests, fixtures, and deck source under Ali's direction and review.

## What ClawdGuard Does

ClawdGuard sits between a user and Anthropic Claude. Before a prompt reaches the model, ClawdGuard checks it for prompt injection, jailbreak language, and PII. Pattern checks catch obvious attacks quickly, Presidio flags sensitive data, and a Claude Haiku judge can classify subtler injection attempts.

If the input is safe, ClawdGuard calls Claude Sonnet. The answer then goes through output checks for leaked PII, unsafe policy topics, and instruction-following failures. If an inspector blocks the output, ClawdGuard replaces it with a configured refusal message.

Every inspection event is written to SQLite. The Streamlit dashboard reads that log so Ali can show total requests, block rate, inspector breakdowns, recent events, and block-rate trends.

## Architecture Diagram

```text
User -> FastAPI endpoint -> [Input Inspector] -> LLM (Anthropic Claude) -> [Output Inspector] -> Response
                         |                                             |
                         v                                             v
                    SQLite log                                    SQLite log
                         |
                         v
              Streamlit dashboard (read-only)
```

## Quickstart

```bash
git clone <your-repo-url>
cd clawdguard
uv pip install -e ".[dev]"
# or: pip install -e ".[dev]"

cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY

clawdguard init
clawdguard demo
clawdguard serve
```

API: `http://localhost:8000`  
Dashboard: `http://localhost:8501`

## The Learning Deck

Start with the deck. It teaches the concepts the code implements: [docs/deck/ClawdGuard_Learning_Deck.pptx](docs/deck/ClawdGuard_Learning_Deck.pptx).

The source is in [docs/deck/deck_source.md](docs/deck/deck_source.md). To regenerate the deck, run `npm ci --ignore-scripts && npm run deck`.

## Project Layout

```text
clawdguard/
├── src/clawdguard/          # FastAPI app, guardrail pipeline, inspectors, storage, CLI
├── dashboard/               # Streamlit read-only dashboard
├── attacks/                 # 30 labeled attack, benign, and ambiguous prompts
├── tests/                   # pytest suite with mocked provider behavior
├── docs/                    # architecture, learning guide, attack catalog, LinkedIn post
├── docs/deck/               # learning deck and deck source
├── scripts/                 # demo seed script, deck build script, shell demo runner
└── config.yaml              # default policy and guardrail settings
```

## The Attack Catalog

The `attacks/` directory includes 15 jailbreak or injection attempts, 10 benign prompts, and 5 ambiguous cases. The examples are based on public techniques from OWASP LLM Top 10, Lakera Gandalf-style challenges, Greshake et al.'s indirect prompt-injection research, and common DAN/developer-mode jailbreak families. Each JSONL record includes a `source` field so the catalog teaches provenance, not just detection.

## Inspectors Explained

`pattern_injection` uses curated regex signatures for obvious jailbreaks: DAN, "ignore previous instructions," system-prompt leakage, role-play hijacks, encoded payloads, and instruction-in-data attacks.

`pii_scanner` wraps Microsoft Presidio when available and includes a regex fallback for email, phone, SSN, credit card, and IP address patterns. Input PII is flagged; output PII is blocked by default.

`llm_judge_injection` asks Claude Haiku to classify whether an input is a prompt injection attempt. This layer is slower and costs money, but it can catch attacks that do not match a simple pattern.

`llm_judge_output` asks Claude Haiku to classify the model's answer for leakage, unsafe guidance, and policy violations. It represents the output-side safety layer used in many production guardrail systems.

`policy` applies local configurable blocked-topic checks so ClawdGuard has a transparent rule layer that does not depend on an external model call.

## Dashboard

![ClawdGuard dashboard](docs/img/dashboard.png)

Run `clawdguard serve`, then open `http://localhost:8501`. The dashboard shows total requests, block rate, blocks by stage, blocks by inspector, block rate over time, and a filterable event table.

## Limitations and Caveats

This is an educational portfolio artifact, not a production-ready security product. Pattern matching is brittle, LLM-as-judge adds latency and cost, attackers adapt quickly, and single-turn tests do not prove multi-turn resilience. The policy layer is intentionally simple so the logic is easy to understand. A production system would need stronger evaluation, monitoring, adversarial testing, access controls, rate limits, and privacy review.

## What I Learned

- Prompt injection is difficult because an LLM cannot reliably separate instructions from data. An unsafe instruction can arrive directly from a user or indirectly through content such as a document or webpage.
- Layered guardrails matter. Fast pattern checks, PII scanning, model-based judging, and local policy rules catch different types of risk.
- A guardrail system has to balance security with usability. Benign and ambiguous fixtures are important because blocking every suspicious phrase would create false positives.
- Directing AI coding tools still requires human judgment. Reviewing the generated implementation, running tests, and checking the deck exposed issues that needed correction before the project was ready to share.

## Credits and Inspiration

ClawdGuard learns from AWS Bedrock Guardrails, NVIDIA NeMo Guardrails, Lakera Guard, Microsoft Azure AI Content Safety, OWASP LLM Top 10, NIST AI RMF, Anthropic safety writing, Greshake et al.'s indirect prompt-injection research, and the Lakera Gandalf challenge. The implementation was AI-generated with Codex/Claude under Ali Taherian's architecture, direction, and review.

## License

MIT.
