# OpteraNova

**AI-Powered Business Discovery & Transformation Intelligence**

OpteraNova helps organizations understand their business, discover improvement opportunities, and design meaningful transformation initiatives.

The platform combines AI, business ontology, structured knowledge modeling, and evidence-based analysis to support better business decisions.

## Core Workflow

1. **Business Understanding:** Build a structured view of the organization.
2. **Business Analysis:** Analyze business structures, processes, resources, and systems.
3. **Opportunity Discovery:** Identify potential improvements and transformation opportunities.
4. **Opportunity Evaluation:** Prioritize opportunities based on measurable business value.
5. **Transformation Design:** Develop actionable transformation initiatives.

## Project Principles

- Business-first, technology-second.
- Industry-agnostic by design.
- Evidence-based knowledge and recommendations.
- Human oversight and transparent decision-making.
- AI-assisted intelligence with application-owned control.
- Incremental development and modular architecture.

## Project Status

Currently in the product foundation and MVP architecture definition phase.

## Documentation

- `docs/product/`: Product vision, objectives, and MVP definition.
- `docs/architecture/`: Technical architecture and architectural decisions.
- `ontology/`: Canonical business ontology and related definitions.

## Analyze a new website locally with Ollama

The complete website-analysis entry point is `scripts/analyze_website_ollama.py`.
It fetches the public website, applies the OpteraNova ontology, asks a local
Ollama model for structured evidence-backed knowledge, validates the response,
and writes JSON results.

On a Linux laptop:

```bash
ollama serve
ollama pull llama3.1:8b       # or another model available on the laptop
uv sync
cp .env.example .env         # then set OLLAMA_MODEL to the model you pulled
chmod +x scripts/analyze_website_ollama.sh
./scripts/analyze_website_ollama.sh https://example.com
```

The model, Ollama URL, timeout, size limit, and output directory are read from
`.env`. The website URL is the only required per-analysis value. The output is
written to `results/<website-host>.json` by default. Command-line options can
override `.env` values when needed.

The Python form exposes additional options:

```bash
uv run python scripts/analyze_website_ollama.py https://example.com \
  --model llama3.1:8b --output results/example.json --timeout 600
```

## Vision

**Understand the business first. Discover opportunities next. Design meaningful transformation.**
