#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <website-url> <ollama-model> [output-json]" >&2
  echo "Example: $0 https://example.com llama3.1:8b results/example.json" >&2
  exit 2
fi

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
url="$1"
model="$2"
output="${3:-}"

cd "$repo_root"
if [[ -n "$output" ]]; then
  exec uv run python scripts/analyze_website_ollama.py "$url" --model "$model" --output "$output"
fi
exec uv run python scripts/analyze_website_ollama.py "$url" --model "$model"
