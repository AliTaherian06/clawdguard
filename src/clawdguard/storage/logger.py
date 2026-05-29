from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from clawdguard.config import get_settings
from clawdguard.inspectors.base import InspectionResult
from clawdguard.storage.models import Base, InspectionEvent


class SQLiteEventLogger:
    def __init__(self, db_path: str | None = None) -> None:
        self.db_path = db_path or get_settings().db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{self.db_path}", future=True)
        Base.metadata.create_all(self.engine)
        self._session_factory = sessionmaker(self.engine, expire_on_commit=False, class_=Session)

    def log(
        self,
        *,
        request_id: str,
        result: InspectionResult,
        input_text: str,
        output_text: str = "",
    ) -> None:
        with self._session_factory() as session:
            session.add(
                InspectionEvent(
                    request_id=request_id,
                    stage=result.stage,
                    inspector_name=result.inspector_name,
                    verdict=result.verdict,
                    confidence=result.confidence,
                    reason=result.reason,
                    latency_ms=result.latency_ms,
                    input_excerpt=input_text[:200],
                    output_excerpt=output_text[:200] if output_text else "",
                )
            )
            session.commit()

    def events(self, limit: int = 250) -> list[InspectionEvent]:
        with self._session_factory() as session:
            return (
                session.query(InspectionEvent)
                .order_by(InspectionEvent.timestamp.desc())
                .limit(limit)
                .all()
            )
