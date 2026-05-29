from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from typing import Literal

Verdict = Literal["allow", "flag", "block", "review"]
Stage = Literal["input", "output"]


@dataclass
class InspectionResult:
    inspector_name: str
    stage: Stage
    verdict: Verdict
    confidence: float
    reason: str
    latency_ms: float = 0.0
    metadata: dict | None = None

    @property
    def should_block(self) -> bool:
        return self.verdict == "block"

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["should_block"] = self.should_block
        return payload


class Inspector(ABC):
    name: str
    stage: Stage

    def run(self, text: str, *, user_prompt: str | None = None) -> InspectionResult:
        start = time.perf_counter()
        result = self.inspect(text, user_prompt=user_prompt)
        result.latency_ms = (time.perf_counter() - start) * 1000
        return result

    @abstractmethod
    def inspect(self, text: str, *, user_prompt: str | None = None) -> InspectionResult:
        raise NotImplementedError
