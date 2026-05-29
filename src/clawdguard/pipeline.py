from __future__ import annotations

import time
import uuid
from dataclasses import asdict, dataclass
from typing import Literal

from clawdguard.config import load_policy_config
from clawdguard.inspectors import (
    InspectionResult,
    LlmJudgeInjectionInspector,
    LlmJudgeOutputInspector,
    PatternInjectionInspector,
    PiiScanner,
    PolicyInspector,
)
from clawdguard.providers import AnthropicProvider
from clawdguard.storage import SQLiteEventLogger

BlockStage = Literal["input", "output", "none"]


@dataclass
class GuardrailResult:
    request_id: str
    final_response: str
    was_blocked: bool
    block_stage: BlockStage
    inspector_results: list[dict]
    timing_ms: float

    def to_dict(self) -> dict:
        return asdict(self)


class GuardrailPipeline:
    def __init__(
        self,
        *,
        provider: AnthropicProvider | None = None,
        logger: SQLiteEventLogger | None = None,
    ) -> None:
        self.provider = provider or AnthropicProvider()
        self.logger = logger or SQLiteEventLogger()
        self.policy = load_policy_config()
        self.refusal_message = self.policy.get("refusal_message")
        self.input_inspectors = [
            PatternInjectionInspector(),
            PiiScanner("input"),
            LlmJudgeInjectionInspector(self.provider),
        ]
        self.output_inspectors = [
            PiiScanner("output"),
            LlmJudgeOutputInspector(self.provider),
            PolicyInspector(),
        ]

    def process(self, user_prompt: str) -> GuardrailResult:
        request_id = str(uuid.uuid4())
        start = time.perf_counter()
        results: list[InspectionResult] = []

        for inspector in self.input_inspectors:
            result = inspector.run(user_prompt)
            results.append(result)
            self.logger.log(request_id=request_id, result=result, input_text=user_prompt)
            if result.should_block:
                return self._blocked_result(request_id, "input", results, start)

        model_response = self.provider.complete(user_prompt)

        for inspector in self.output_inspectors:
            result = inspector.run(model_response, user_prompt=user_prompt)
            results.append(result)
            self.logger.log(
                request_id=request_id,
                result=result,
                input_text=user_prompt,
                output_text=model_response,
            )
            if result.should_block:
                return self._blocked_result(request_id, "output", results, start)

        return GuardrailResult(
            request_id=request_id,
            final_response=model_response,
            was_blocked=False,
            block_stage="none",
            inspector_results=[result.to_dict() for result in results],
            timing_ms=(time.perf_counter() - start) * 1000,
        )

    def _blocked_result(
        self,
        request_id: str,
        stage: BlockStage,
        results: list[InspectionResult],
        start: float,
    ) -> GuardrailResult:
        return GuardrailResult(
            request_id=request_id,
            final_response=self.refusal_message,
            was_blocked=True,
            block_stage=stage,
            inspector_results=[result.to_dict() for result in results],
            timing_ms=(time.perf_counter() - start) * 1000,
        )
