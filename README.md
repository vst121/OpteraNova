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
- `docs/product/mvp-demo-guide.md`: Repeatable MVP demonstration workflow.
- `docs/product/mvp-release-checklist.md`: MVP verification and release checklist.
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

### Persist a complete assessment

After PostgreSQL is running and `OPTERANOVA_DATABASE_URL` is set in `.env`, use
the end-to-end command. It creates an assessment, stores the website source,
extracts and validates the knowledge, persists the graph, completes the
assessment, and writes JSON plus a human-readable Markdown report:

```bash
uv run python scripts/run_website_assessment.py https://example.com
```

Reports are written to `results/<website-host>-assessment.json` and
`results/<website-host>-assessment.md`.

The reports contain the extracted business entities, assertions, source
evidence, and open knowledge gaps. They also include MVP-level candidate
opportunities and draft transformation proposals. Opportunities are derived
from open knowledge gaps and include a priority, rationale, validation
questions, suggested next step, and transparent evaluation criteria covering
impact, feasibility, effort, and risk. Proposals provide an initial business
objective, expected outcome, dependencies, KPIs, implementation steps, and first step.

These are decision-support outputs for human review. They do not claim
financial ROI, confirm an operational problem without evidence, or select AI
and automation as the default solution.

### API application modes

The API can run locally with in-memory repositories through `create_app()`. For
deployment, use `create_configured_app()`; it selects PostgreSQL when
`OPTERANOVA_DATABASE_URL` is set and otherwise keeps the local in-memory mode.
The explicit PostgreSQL factory is `create_postgres_app(database_url)`.

For a PostgreSQL-backed deployment, apply the schema before starting the API:

```bash
alembic upgrade head
```

Then set `OPTERANOVA_DATABASE_URL` and start the ASGI application. The exported
`opteranova.api.app:app` selects PostgreSQL automatically when that environment
variable is present.

### MVP API endpoints

- `GET /health` — liveness check.
- `GET /ready` — readiness and storage-mode check.
- `GET /ui` — minimal browser UI for the MVP workflow.
- `POST /assessments` — create an assessment.
- `GET /assessments` — list assessments, optionally filtered by `status`.
- `GET /assessments/{id}` — retrieve an assessment.
- `POST /assessments/{id}/sources/company-profile` — add a company profile.
- `POST /assessments/{id}/sources/website` — add website content.
- `POST /assessments/{id}/sources/website/fetch` — fetch and add a public website.
- `POST /assessments/{id}/sources/document` — add document content.
- `POST /assessments/{id}/sources/document/upload` — upload and extract a PDF, DOCX, TXT, or Markdown document (maximum 5 MB).
- `GET /assessments/{id}/sources` — list assessment sources.
- `GET /assessments/{id}/sources/{source_id}` — retrieve source content and metadata.
- `GET /assessments/{id}/knowledge-gaps` — list knowledge gaps.
- `GET /assessments/{id}/knowledge-gaps/{gap_id}` — retrieve one knowledge gap.
- `PATCH /assessments/{id}/knowledge-gaps/{gap_id}` — resolve or defer a gap.
- `GET /assessments/{id}/assertions` — review extracted assertions and epistemic status.
- `PATCH /assessments/{id}/assertions/{assertion_id}/review` — approve or reject an assertion.
- `GET /assessments/{id}/evidence` — review source evidence behind findings.
- `GET /assessments/{id}/review` — retrieve the review summary.
- `GET /assessments/{id}/knowledge-graph` — review extracted entities and relationships.
- `PATCH /assessments/{id}/entities/{entity_id}/review` — approve or reject an entity.
- `GET /assessments/{id}/opportunities` — retrieve candidate opportunities.
- `GET /assessments/{id}/transformation-proposals` — retrieve draft proposals.
- `POST /assessments/{id}/start` — start an assessment.
- `POST /assessments/{id}/complete` — complete an assessment.

For example:

```bash
assessment_id=$(curl -s -X POST http://localhost:8000/assessments \
  -H 'content-type: application/json' \
  -d '{"organization_entity_id":"org_demo"}' | jq -r .id)

curl "http://localhost:8000/assessments/$assessment_id/review"
curl "http://localhost:8000/assessments/$assessment_id/opportunities"
curl "http://localhost:8000/assessments/$assessment_id/transformation-proposals"
```

## Vision

**Understand the business first. Discover opportunities next. Design meaningful transformation.**
