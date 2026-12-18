#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <website-url> [output-json]" >&2
  echo "Example: $0 https://example.com results/example.json" >&2
  exit 2
fi

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
url="$1"
output="${2:-}"

cd "$repo_root"
if [[ -n "$output" ]]; then
  exec uv run python scripts/analyze_website_ollama.py "$url" --output "$output"
fi
exec uv run python scripts/analyze_website_ollama.py "$url"
