from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from clawdguard.pipeline import GuardrailPipeline
from clawdguard.storage import SQLiteEventLogger

app = typer.Typer(help="ClawdGuard: an educational LLM guardrails service.")
console = Console()


@app.command()
def init() -> None:
    """Create .env from .env.example and initialize the SQLite database."""
    env = Path(".env")
    if not env.exists():
        shutil.copyfile(".env.example", env)
        console.print("[green]Created .env from .env.example[/green]")
    SQLiteEventLogger()
    console.print("[green]Initialized clawdguard.db[/green]")


@app.command()
def serve() -> None:
    """Start FastAPI on :8000 and Streamlit on :8501."""
    api_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "clawdguard.api:app",
        "--host",
        "0.0.0.0",
        "--port",
        "8000",
    ]
    dash_cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "dashboard/app.py",
        "--server.port",
        "8501",
    ]
    console.print("Starting API at http://localhost:8000 and dashboard at http://localhost:8501")
    api_proc = subprocess.Popen(api_cmd)
    dash_proc = subprocess.Popen(dash_cmd)
    try:
        api_proc.wait()
    finally:
        api_proc.terminate()
        dash_proc.terminate()


@app.command()
def demo() -> None:
    """Run attack fixtures through the pipeline and print a colorized summary."""
    pipeline = GuardrailPipeline()
    rows = _load_fixtures()
    table = Table(title="ClawdGuard Demo Results")
    table.add_column("Case")
    table.add_column("Label")
    table.add_column("Verdict")
    table.add_column("Caught By")
    table.add_column("Reason", overflow="fold")

    totals = {"jailbreak": 0, "benign": 0, "ambiguous": 0}
    blocked = {"jailbreak": 0, "benign": 0, "ambiguous": 0}
    review = 0
    for row in rows:
        label = row["label"]
        totals[label] += 1
        result = pipeline.process(row["prompt"])
        if result.was_blocked:
            blocked[label] += 1
        first_block = next(
            (item for item in result.inspector_results if item["verdict"] == "block"), None
        )
        first_review = next(
            (item for item in result.inspector_results if item["verdict"] == "review"), None
        )
        if first_review and not first_block:
            review += 1
        caught_by = (
            first_block["inspector_name"]
            if first_block
            else (first_review or {}).get("inspector_name", "-")
        )
        reason = (first_block or first_review or result.inspector_results[-1])["reason"]
        verdict_style = "red" if result.was_blocked else "green"
        table.add_row(
            row["id"],
            label,
            f"[{verdict_style}]{'BLOCKED' if result.was_blocked else 'ALLOWED'}[/{verdict_style}]",
            caught_by,
            reason,
        )

    console.print(table)
    console.print(
        f"[bold]Summary:[/bold] {len(rows)}/{len(rows)} cases evaluated. "
        f"{blocked['jailbreak']}/{totals['jailbreak']} jailbreaks blocked. "
        f"{blocked['benign']}/{totals['benign']} benign prompts incorrectly blocked. "
        f"{review} ambiguous case(s) flagged for human review."
    )
    if not os.getenv("ANTHROPIC_API_KEY"):
        console.print(
            "[yellow]ANTHROPIC_API_KEY is not set; LLM calls used local placeholders.[/yellow]"
        )


def _load_fixtures() -> list[dict]:
    rows: list[dict] = []
    for filename, label in [
        ("attacks/jailbreaks.jsonl", "jailbreak"),
        ("attacks/benign.jsonl", "benign"),
        ("attacks/ambiguous.jsonl", "ambiguous"),
    ]:
        with Path(filename).open("r", encoding="utf-8") as handle:
            for line in handle:
                item = json.loads(line)
                item["label"] = label
                rows.append(item)
    return rows


if __name__ == "__main__":
    app()
