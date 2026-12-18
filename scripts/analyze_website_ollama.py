#!/usr/bin/env python3
"""Analyze one public website with a local Ollama model.

Run from the repository root, for example:
    uv run python scripts/analyze_website_ollama.py \
        https://www.caterpillar-energy-solutions.de \
        --model llama3.1:8b --output results/caterpillar.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

# Allow this script to be run directly from a fresh checkout.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from opteranova.agent.coordinator import ExtractionCoordinator
from opteranova.agent.models import ExtractionInput
from opteranova.ingestion.adapters.website import WebsiteContentAdapter
from opteranova.ingestion.processing import WebsiteProcessor
from opteranova.llm import LLMSettings, create_llm_client
from opteranova.ontology.loader import load_ontology


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch a public website and extract evidence-backed business knowledge with Ollama."
    )
    parser.add_argument("url", help="Public HTTP(S) website URL to analyze")
    parser.add_argument("--model", help="Ollama model name; defaults to OPTERANOVA_LLM_MODEL")
    parser.add_argument("--output", type=Path, help="JSON output path (default: results/<host>.json)")
    parser.add_argument("--base-url", default="http://localhost:11434/v1", help="Ollama OpenAI-compatible URL")
    parser.add_argument("--timeout", type=float, default=300.0, help="LLM request timeout in seconds")
    parser.add_argument("--max-bytes", type=int, default=2_000_000, help="Maximum website response size")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    model = args.model or os.getenv("OPTERANOVA_LLM_MODEL")
    if not model:
        raise ValueError("Provide --model or set OPTERANOVA_LLM_MODEL (for example, llama3.1:8b).")
    settings = LLMSettings(
        provider="ollama",
        api_key="local",
        model=model,
        base_url=args.base_url,
        timeout=args.timeout,
    )

    website = WebsiteProcessor(timeout=30.0, max_bytes=args.max_bytes).process(args.url)
    source = WebsiteContentAdapter().convert(website, f"assessment_{uuid4().hex}")
    ontology = load_ontology(ROOT / "ontology" / "core")
    result = ExtractionCoordinator(create_llm_client(settings)).extract(
        ExtractionInput(assessment_id=source.assessment_id, ontology=ontology, sources=[source])
    )

    host = urlparse(source.source_reference).hostname or "website"
    output = args.output or (ROOT / "results" / f"{host}.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result.model_dump(mode="json"), indent=2) + "\n", encoding="utf-8")
    print(f"Analyzed: {source.source_reference}")
    print(f"Model: {settings.model}")
    print(f"Saved: {output}")
    print(f"Entities: {len(result.entities)} | Assertions: {len(result.assertions)} | Evidence: {len(result.evidence)}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
