# MVP Release Readiness Checklist

## Automated verification

- [ ] Repair or recreate `.venv` with a valid Python 3.12 interpreter.
- [ ] Regenerate `uv.lock` after adding `python-multipart`.
- [ ] Run `uv run pytest -q`.
- [ ] Run `git diff --check`.
- [ ] Run database migrations with `alembic upgrade head` against a test
  PostgreSQL database.

## Functional verification

- [ ] Create and start an assessment.
- [ ] Add company profile, website, and document sources.
- [ ] Upload and extract TXT, Markdown, PDF, and DOCX samples.
- [ ] Review entities, relationships, assertions, and evidence.
- [ ] Resolve and defer knowledge gaps.
- [ ] Review generated opportunities and draft proposals.
- [ ] Open `/ui` and complete the browser workflow.
- [ ] Generate JSON and Markdown reports.

## Demo safety

- [ ] Label confirmed facts, inferences, hypotheses, synthetic data, and
  unknowns.
- [ ] Do not claim internal company problems from public sources alone.
- [ ] Do not present ROI or automation as established without validation.

## Current known blocker

The checked-in local virtual environment points to a missing Python
installation, and `uv` cannot access the configured global cache/lock paths in
the current workstation environment. Tests must be rerun after the environment
is repaired.
