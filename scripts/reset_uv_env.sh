#!/usr/bin/env bash
set -euo pipefail

PYTHON_VERSION="${1:-3.12}"

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[1/4] Entferne .venv (falls vorhanden)"
rm -rf .venv

echo "[2/4] Stelle Python ${PYTHON_VERSION} über uv bereit"
uv python install "${PYTHON_VERSION}"

echo "[3/4] Synchronisiere Abhängigkeiten"
uv sync --python "${PYTHON_VERSION}"

echo "[4/4] Fertig. Test-Start: uv run llmrobot --mission \"Setze die LED auf Rot\""
