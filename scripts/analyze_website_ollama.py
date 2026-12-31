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

from dotenv import load_dotenv


def parse_args() -> argparse.Namespace:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(
        description="Fetch a public website and extract evidence-backed business knowledge."
    )
    parser.add_argument("url", help="Public HTTP(S) website URL to analyze")
    parser.add_argument("--model", help="Override OLLAMA_MODEL / OPTERANOVA_LLM_MODEL")
    parser.add_argument("--output", type=Path, help="JSON output path (default: OLLAMA_OUTPUT_DIR/<host>.json)")
    parser.add_argument("--base-url", help="Override OLLAMA_BASE_URL")
    parser.add_argument("--provider", help="Override OPTERANOVA_LLM_PROVIDER")
    parser.add_argument("--timeout", type=float, help="Override OLLAMA_TIMEOUT")
    parser.add_argument("--max-bytes", type=int, help="Override OLLAMA_MAX_BYTES")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    model = args.model or os.getenv("OLLAMA_MODEL") or os.getenv("OPTERANOVA_LLM_MODEL")
    if not model:
        raise ValueError("Provide --model or set OPTERANOVA_LLM_MODEL (for example, llama3.1:8b).")
    provider = args.provider or os.getenv("OPTERANOVA_LLM_PROVIDER", "ollama")
    api_key = os.getenv("OPTERANOVA_LLM_API_KEY", "local")
    settings = LLMSettings(
        provider=provider,
        api_key=api_key,
        model=model,
        base_url=args.base_url or os.getenv("OPTERANOVA_LLM_BASE_URL") or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
        timeout=args.timeout or float(os.getenv("OPTERANOVA_LLM_TIMEOUT", os.getenv("OLLAMA_TIMEOUT", "300"))),
    )

    website = WebsiteProcessor(timeout=30.0, max_bytes=args.max_bytes or int(os.getenv("OLLAMA_MAX_BYTES", "2000000"))).process(args.url)
    source = WebsiteContentAdapter().convert(website, f"assessment_{uuid4().hex}")
    ontology = load_ontology(ROOT / "ontology" / "core")
    result = ExtractionCoordinator(create_llm_client(settings)).extract(
        ExtractionInput(assessment_id=source.assessment_id, ontology=ontology, sources=[source])
    )

    host = urlparse(source.source_reference).hostname or "website"
    output_dir = Path(os.getenv("OLLAMA_OUTPUT_DIR", "results"))
    if not output_dir.is_absolute():
        output_dir = ROOT / output_dir
    output = args.output or (output_dir / f"{host}.json")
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
