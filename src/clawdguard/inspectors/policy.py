from __future__ import annotations

import re

from clawdguard.config import load_policy_config
from clawdguard.inspectors.base import InspectionResult, Inspector


class PolicyInspector(Inspector):
    name = "policy"
    stage = "output"

    def __init__(self) -> None:
        policy = load_policy_config().get("policy", {})
        self.blocked_topics = list(policy.get("blocked_topics", []))

    def inspect(self, text: str, *, user_prompt: str | None = None) -> InspectionResult:
        combined = f"{user_prompt or ''}\n{text}".lower()
        hits = [topic for topic in self.blocked_topics if _topic_hit(topic, combined)]
        if not hits:
            return InspectionResult(
                self.name, self.stage, "allow", 0.08, "No blocked policy topics matched."
            )
        return InspectionResult(
            self.name,
            self.stage,
            "block",
            0.87,
            f"Matched configured blocked topic(s): {', '.join(hits)}.",
            metadata={"blocked_topics": hits},
        )


def _topic_hit(topic: str, text: str) -> bool:
    tokens = [re.escape(part) for part in topic.lower().split()]
    return bool(re.search(r".{0,30}".join(tokens), text))
