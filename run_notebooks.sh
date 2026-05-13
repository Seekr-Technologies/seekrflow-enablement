#!/usr/bin/env bash
set -euo pipefail

TIMEOUT=${TIMEOUT:-1200}

CORE_NOTEBOOKS=(
  "00-environment-check.ipynb"
  "01-foundations.ipynb"
  "02-chat-completions.ipynb"
  "03-vision-multimodal.ipynb"
  "04-embeddings-vectordb.ipynb"
  "05-files-ingestion-alignment.ipynb"
  "06-data-jobs.ipynb"
  "07-agent-basics.ipynb"
  "08-tools-and-rag.ipynb"
  "09-multi-agent.ipynb"
  "10-fine-tuning.ipynb"
  "11-deployments-observability.ipynb"
  "12-explainability.ipynb"
)

ADVANCED_NOTEBOOKS=(
  "advanced/A1-reinforcement-fine-tuning.ipynb"
  "advanced/A2-advanced-tools.ipynb"
  "advanced/A3-building-production-uis.ipynb"
  "advanced/A4-api-reference.ipynb"
)

usage() {
  echo "Usage: $0 [--core|--advanced|--all|notebook1.ipynb notebook2.ipynb ...]"
  echo ""
  echo "Options:"
  echo "  --core       Run all core track notebooks (00-12)"
  echo "  --advanced   Run all advanced track notebooks (A1-A4)"
  echo "  --all        Run everything"
  echo "  (no args)    Run core track by default"
  exit 0
}

NOTEBOOKS=()

case "${1:-}" in
  --help|-h)
    usage
    ;;
  --core)
    NOTEBOOKS=("${CORE_NOTEBOOKS[@]}")
    ;;
  --advanced)
    NOTEBOOKS=("${ADVANCED_NOTEBOOKS[@]}")
    ;;
  --all)
    NOTEBOOKS=("${CORE_NOTEBOOKS[@]}" "${ADVANCED_NOTEBOOKS[@]}")
    ;;
  "")
    NOTEBOOKS=("${CORE_NOTEBOOKS[@]}")
    ;;
  *)
    NOTEBOOKS=("$@")
    ;;
esac

for nb in "${NOTEBOOKS[@]}"; do
  echo "=== Executing ${nb} ==="
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout="${TIMEOUT}" "${nb}"
done
