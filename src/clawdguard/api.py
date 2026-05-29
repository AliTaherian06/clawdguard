from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from clawdguard.pipeline import GuardrailPipeline

app = FastAPI(title="ClawdGuard", version="0.1.0")


class GuardrailRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=12000)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/guard")
def guard(request: GuardrailRequest) -> dict:
    pipeline = GuardrailPipeline()
    return pipeline.process(request.prompt).to_dict()
