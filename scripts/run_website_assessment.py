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
from opteranova.opportunities.models import opportunities_from_gaps, proposal_from_opportunity


def main() -> int:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description="Persist a complete OpteraNova website assessment.")
    parser.add_argument("url", help="Public HTTP(S) website URL")
    parser.add_argument("--model", default=os.getenv("OLLAMA_MODEL") or os.getenv("OPTERANOVA_LLM_MODEL"))
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    parser.add_argument("--markdown", type=Path, help="Optional Markdown report path")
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
    markdown_path = args.markdown or report_path.with_suffix(".md")
    entities = graph.entities if graph else []
    assertions = app.repositories.assertions.get_by_assessment_id(assessment.id)
    evidence = app.repositories.evidence.get_by_assessment_id(assessment.id)
    gaps = app.repositories.knowledge_gaps.get_by_assessment_id(assessment.id)
    opportunities = opportunities_from_gaps(gaps)
    proposals = [proposal_from_opportunity(item) for item in opportunities]
    report["opportunities"] = [item.model_dump(mode="json") for item in opportunities]
    report["transformation_proposals"] = [item.model_dump(mode="json") for item in proposals]
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [f"# Website assessment: {source.title or source.source_reference}", "",
             f"- **Website:** {source.source_reference}", f"- **Assessment:** `{completed.id}`", "",
             "## Executive summary", "",
             f"The assessment identified **{len(entities)} entities**, **{len(assertions)} assertions**, and **{len(gaps)} open knowledge gaps**.",
             f"It produced **{len(opportunities)} candidate opportunities** and **{len(proposals)} draft transformation proposals** for human review.", "",
             "## Entities", ""]
    lines.extend(f"- **{item.name}** (`{item.canonical_type}`): {item.description or 'No description provided.'}" for item in entities)
    if not entities: lines.append("_No entities were extracted._")
    lines.extend(["", "## Assertions", ""])
    lines.extend(f"- **{item.subject_id}** — `{item.predicate}` — **{item.object.value}** ({item.epistemic_status.value})" for item in assertions)
    if not assertions: lines.append("_No assertions were extracted._")
    lines.extend(["", "## Knowledge gaps", ""])
    lines.extend(f"- **{item.priority.value.upper()}**: {item.question}" for item in gaps)
    if not gaps: lines.append("_No knowledge gaps were recorded._")
    lines.extend(["", "## Improvement opportunities for review", "", "These are candidate discovery prompts derived from open knowledge gaps. They require business validation; no financial or automation claim is implied.", ""])
    lines.extend(
        f"- **{item.priority.value.upper()} — {item.title}**: {item.description} "
        f"Approaches to consider: {', '.join(item.possible_approaches)}. "
        f"Evaluate using: {', '.join(item.evaluation_criteria)}. "
        f"Next step: {item.suggested_next_step} "
        f"Validation questions: {'; '.join(item.validation_questions)}"
        for item in opportunities
    )
    if not opportunities: lines.append("_No candidate opportunities were generated._")
    lines.extend(["", "## Draft transformation proposals", "", "These proposals are planning placeholders and require validation before execution.", ""])
    lines.extend(
        f"- **{item.title}**: {item.business_objective} Expected outcome: {item.expected_outcome} "
        f"First step: {item.first_step} KPIs: {', '.join(item.kpis)} "
        f"Implementation steps: {'; '.join(item.implementation_steps)}"
        for item in proposals
    )
    if not proposals: lines.append("_No draft proposals were generated._")
    lines.extend(["", "## Evidence", "", f"The analysis stored **{len(evidence)} evidence records**.", ""])
    lines.extend(f"- `{item.id}`: {item.content[:240]}" for item in evidence)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Completed assessment: {completed.id}")
    print(f"Saved report: {report_path}")
    print(f"Saved Markdown summary: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
