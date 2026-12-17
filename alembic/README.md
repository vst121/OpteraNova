# Database migrations

Start PostgreSQL 17 locally and apply the initial schema:

```bash
docker compose up -d postgres
uv run alembic upgrade head
```

Override `sqlalchemy.url` for non-development environments instead of
committing production credentials.
