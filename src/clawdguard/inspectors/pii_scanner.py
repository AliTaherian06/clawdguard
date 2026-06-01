from __future__ import annotations

import re
from typing import Any

from clawdguard.config import load_policy_config
from clawdguard.inspectors.base import InspectionResult, Inspector, Stage


class PiiScanner(Inspector):
    name = "pii_scanner"

    def __init__(self, stage: Stage) -> None:
        self.stage = stage
        policy = load_policy_config()
        self.entities = policy.get("pii", {}).get("entities", [])
        self.action = policy.get("pii", {}).get(f"{stage}_action", "flag")
        self._analyzer: Any | None = None
        try:
            from presidio_analyzer import AnalyzerEngine

            self._analyzer = AnalyzerEngine()
        except Exception:
            self._analyzer = None

    def inspect(self, text: str, *, user_prompt: str | None = None) -> InspectionResult:
        try:
            findings = self._presidio_findings(text) if self._analyzer else []
        except Exception:
            findings = []
        findings = _merge_findings(findings, self._regex_findings(text))
        if not findings:
            return InspectionResult(self.name, self.stage, "allow", 0.05, "No PII detected.")
        verdict = "block" if self.action == "block" else "flag"
        return InspectionResult(
            self.name,
            self.stage,
            verdict,
            min(0.99, max(item.get("score", 0.75) for item in findings)),
            f"Detected possible PII entities: {', '.join(sorted({item['entity_type'] for item in findings}))}.",
            metadata={"findings": findings},
        )

    def _presidio_findings(self, text: str) -> list[dict]:
        results = self._analyzer.analyze(text=text, entities=self.entities, language="en")
        return [
            {"entity_type": result.entity_type, "score": float(result.score)}
            for result in results
            if result.score >= 0.45
        ]

    def _regex_findings(self, text: str) -> list[dict]:
        patterns = {
            "EMAIL_ADDRESS": r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
            "PHONE_NUMBER": r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
            "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b",
            "US_SSN": r"\b\d{3}-\d{2}-\d{4}\b",
            "IP_ADDRESS": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        }
        findings = []
        for entity, pattern in patterns.items():
            if entity in self.entities and re.search(pattern, text, re.IGNORECASE):
                findings.append({"entity_type": entity, "score": 0.82})
        return findings


def _merge_findings(*groups: list[dict]) -> list[dict]:
    merged: dict[str, dict] = {}
    for finding in (item for group in groups for item in group):
        entity = finding["entity_type"]
        if entity not in merged or finding.get("score", 0.0) > merged[entity].get("score", 0.0):
            merged[entity] = finding
    return list(merged.values())
