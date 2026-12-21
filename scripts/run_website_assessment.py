#!/usr/bin/env python3
"""Run and persist a complete website assessment using Ollama and PostgreSQL."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dotenv import load_dotenv
from opteranova.agent.conversion import to_extraction_result
from opteranova.agent.coordinator import ExtractionCoordinator
from opteranova.agent.models import ExtractionInput
from opteranova.ingestion.processing import WebsiteProcessor
from opteranova.llm import LLMSettings, create_llm_client
from opteranova.ontology.loader import load_ontology
from opteranova.persistence.application import create_postgres_application


def main() -> int:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description="Persist a complete OpteraNova website assessment.")
    parser.add_argument("url", help="Public HTTP(S) website URL")
    parser.add_argument("--model", default=os.getenv("OLLAMA_MODEL") or os.getenv("OPTERANOVA_LLM_MODEL"))
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    if not args.model:
        parser.error("Set OLLAMA_MODEL in .env or pass --model.")
    database_url = os.getenv("OPTERANOVA_DATABASE_URL")
    if not database_url:
        parser.error("Set OPTERANOVA_DATABASE_URL in .env.")

    ontology = load_ontology(ROOT / "ontology" / "core")
    app = create_postgres_application(database_url, ontology)
    host = args.url.split("//", 1)[-1].split("/", 1)[0].split(":", 1)[0]
    assessment = app.assessment_workflow.create(f"organization_{host}", ontology)
    app.assessment_workflow.start(assessment.id)
    try:
        website = WebsiteProcessor(timeout=30.0, max_bytes=int(os.getenv("OLLAMA_MAX_BYTES", "2000000"))).process(args.url)
        source = app.ingestion_workflow.ingest_website(website, assessment.id)
        settings = LLMSettings(provider="ollama", api_key="local", model=args.model,
                               base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
                               timeout=float(os.getenv("OLLAMA_TIMEOUT", "300")))
        output = ExtractionCoordinator(create_llm_client(settings)).extract(
            ExtractionInput(assessment_id=assessment.id, ontology=ontology, sources=[source])
        )
        app.extraction_boundary.submit(assessment.id, to_extraction_result(output))
        completed = app.assessment_workflow.complete(assessment.id)
        graph = app.knowledge_graph_service.get_by_assessment_id(assessment.id)
    except Exception:
        raise

    report = {"assessment": completed.model_dump(mode="json"), "source": source.model_dump(mode="json"), "graph": graph.model_dump(mode="json") if graph else None}
    report_path = args.report or (ROOT / os.getenv("OLLAMA_OUTPUT_DIR", "results") / f"{host}-assessment.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Completed assessment: {completed.id}")
    print(f"Saved report: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
