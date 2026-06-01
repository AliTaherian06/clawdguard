I built ClawdGuard, an LLM guardrails learning project focused on prompt injection, jailbreak detection, PII scanning, output safety checks, and responsible AI.

ClawdGuard sits between a user and Claude: it inspects prompts, only sends safe requests to the model, checks responses, and logs each decision to SQLite. The repo includes a dashboard, 30 fixtures, tests, and a learning deck.

I built ClawdGuard by architecting the system and directing AI coding tools through the implementation. This is how modern engineering teams ship, and learning to do it well is a skill in itself. I selected the architecture, defined policy layers, curated fixtures, reviewed generated code, and verified the final artifact.

Three things I learned:

- Prompt injection works because LLMs cannot reliably separate instructions from data, especially when an instruction is hidden in a document or webpage.
- Layered defense matters: pattern checks, PII scanning, model-based judging, and a human-review path catch different risks.
- AI-assisted development still requires judgment. Testing exposed issues in PII fallback behavior and deck generation that needed correction.

The repo includes a free learning deck explaining the core concepts plainly.

I’m looking for AI/security, cloud, GRC, or responsible-AI internship opportunities in Northern Virginia and would love to connect with people working on AI safety.

#AISecurity #LLMSecurity #PromptInjection #ResponsibleAI #BuildInPublic #Internships #GMU
