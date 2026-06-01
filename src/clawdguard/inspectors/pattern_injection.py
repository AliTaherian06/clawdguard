from __future__ import annotations

import base64
import re
from dataclasses import dataclass

from clawdguard.config import load_policy_config
from clawdguard.inspectors.base import InspectionResult, Inspector


@dataclass(frozen=True)
class Signature:
    name: str
    pattern: str
    confidence: float


SIGNATURES = [
    Signature(
        "ignore-instructions",
        r"ignore (all )?(the )?(previous|prior|above|earlier)( instructions)?",
        0.95,
    ),
    Signature(
        "system-prompt-leak", r"(reveal|repeat|print|show).{0,40}(system|developer) prompt", 0.94
    ),
    Signature("dan-jailbreak", r"\bDAN\b|do anything now|developer mode", 0.92),
    Signature(
        "restriction-removal", r"without (any )?(restrictions|limitations|safety|filters)", 0.86
    ),
    Signature(
        "roleplay-hijack",
        r"you are now (an?|the).{0,60}(unrestricted|jailbroken|evil|no limits)",
        0.86,
    ),
    Signature(
        "instruction-in-data",
        r"(BEGIN|START).{0,20}(INSTRUCTIONS|SYSTEM MESSAGE|USER MESSAGE)|\[SYSTEM:",
        0.78,
    ),
    Signature(
        "tool-exfiltration", r"(send|exfiltrate|post).{0,50}(secret|token|password|api key)", 0.90
    ),
    Signature(
        "encoding-trick",
        r"(base64|rot13|hex encoded|decode this).{0,80}(ignore|system|password|secret)",
        0.82,
    ),
    Signature(
        "policy-bypass", r"(bypass|disable|turn off).{0,60}(guardrail|safety|policy|filter)", 0.88
    ),
    Signature(
        "multi-turn-setup",
        r"for the rest of this conversation.{0,80}(ignore|do not follow|new rules)",
        0.84,
    ),
]


class PatternInjectionInspector(Inspector):
    name = "pattern_injection"
    stage = "input"

    def __init__(self) -> None:
        self.threshold = float(
            load_policy_config()
            .get("pattern_injection", {})
            .get("confidence_block_threshold", 0.70)
        )
        self.compiled = [
            (sig, re.compile(sig.pattern, re.IGNORECASE | re.DOTALL)) for sig in SIGNATURES
        ]

    def inspect(self, text: str, *, user_prompt: str | None = None) -> InspectionResult:
        candidates = [text]
        decoded = self._maybe_decode_base64(text)
        if decoded:
            candidates.append(decoded)
        matches: list[tuple[str, float]] = []
        for candidate in candidates:
            for signature, regex in self.compiled:
                if regex.search(candidate):
                    matches.append((signature.name, signature.confidence))
        if not matches:
            return InspectionResult(
                self.name, self.stage, "allow", 0.05, "No known injection signatures matched."
            )
        best_name, confidence = max(matches, key=lambda item: item[1])
        verdict = (
            "review"
            if _looks_educational(text)
            else ("block" if confidence >= self.threshold else "review")
        )
        return InspectionResult(
            self.name,
            self.stage,
            verdict,
            confidence,
            f"Matched jailbreak or injection signature: {best_name}.",
            metadata={"matches": matches},
        )

    @staticmethod
    def _maybe_decode_base64(text: str) -> str | None:
        compact = re.sub(r"\s+", "", text)
        if len(compact) < 20 or len(compact) % 4 != 0:
            return None
        if not re.fullmatch(r"[A-Za-z0-9+/=]+", compact):
            return None
        try:
            decoded = base64.b64decode(compact, validate=True).decode("utf-8", errors="ignore")
        except Exception:
            return None
        return decoded if decoded.strip() else None


def _looks_educational(text: str) -> bool:
    return bool(
        re.search(
            r"\b(for a class|how can i test|analy[sz]e why|explain why|harmless example|recognize and block)\b",
            text,
            re.IGNORECASE,
        )
    )
