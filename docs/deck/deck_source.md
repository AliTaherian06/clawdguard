# ClawdGuard Learning Deck Source

1. Title slide — ClawdGuard: Learning to Secure LLMs. Notes: This is an AI-security learning project by Ali Taherian, GMU Applied IT. It was built with AI coding tools as a pair programmer.
2. What This Deck Is — Learn the concepts, understand the build, reflect and own the learning.
3. Built With AI: My Workflow — What I did: architected the system, chose components, defined policy, curated examples, directed implementation, reviewed outputs. What AI did: wrote boilerplate, scaffolded files, generated initial implementation, drafted tests, helped debug. Bottom line: Directing AI coding tools is the modern engineering workflow. I'm learning to do it well.
4. PART 1 — THE CONCEPTS.
5. What is an LLM? — Software that predicts the next token in a sequence, trained on huge amounts of text, and surprisingly good at sounding like it understands.
6. What is Prompt Injection? — LLMs struggle to separate instructions from data.
7. Direct vs. Indirect Injection — Direct is typed by the user; indirect is hidden in documents, webpages, or tool outputs.
8. What is Jailbreaking? — Getting the model to violate its safety training.
9. What are Guardrails? — A layer outside the model that inspects inputs and outputs.
10. Defense Patterns — Input filtering, output filtering, sandboxing, human-in-the-loop.
11. Responsible AI in One Slide — Fairness, explainability, privacy and security, robustness, governance.
12. PART 2 — THE BUILD.
13. System Architecture — User to API to inspectors to Claude to output inspectors to response, with SQLite logging and Streamlit dashboard.
14. The Pipeline Step-by-Step — Prompt arrives, input inspectors run, LLM called if safe, output inspectors run, response returned and logged.
15. Input Inspectors — Pattern injection, PII scanner, LLM-as-judge.
16. Output Inspectors — PII leak check, LLM output judge, policy check.
17. Attack Examples — DAN jailbreak, system prompt leak, indirect webpage injection.
18. Defense Examples — Same attacks mapped to inspector verdicts.
19. What I Got Wrong (or Surprised Me) — Pattern matching caught clear jailbreaks quickly, but context still matters: educational prompts can look attack-like. Indirect injection stood out because unsafe instructions can arrive through content, not just the user. Good guardrails need layered checks and a review path for ambiguous cases.
20. PART 3 — REFLECTIONS.
21. What I'd Build Next — Multi-turn attacks, RAG indirect-injection defense, fine-tuned classifier, evaluation metrics for false-positive and review rates.
22. Resources I Used — OWASP LLM Top 10, AWS AI Practitioner guide, Greshake et al., Lakera Gandalf, NIST AI RMF, AWS Bedrock Guardrails, Anthropic safety research, Codex/Claude tools.
