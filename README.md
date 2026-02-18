# LLMRobot

LLMRobot ist ein Python-Projekt zur agentischen Robotersteuerung mit `smolagents`.
Ein LLM wird wiederholt aufgerufen, bewertet den aktuellen Zustand und entscheidet den naechsten Tool-Call zur Robotersteuerung.

## Projektziel

- Roboter ueber definierte Python-Tools steuern (statt direkter Freitext-Commands).
- Zyklischer Agenten-Loop: beobachten -> entscheiden -> handeln -> neu bewerten.
- Sicherheitsregeln und Fallbacks (insbesondere `stop`) als feste Systemkomponente.

## Roboterintegration

Die konkrete Schnittstelle ist in `API.md` dokumentiert.

- WebSocket-Steuerung: `ws://<device-ip>/ws`
- HTTP-Konfiguration: `http://<device-ip>/...`
- Typische Befehle: `x/y` Drive, `motorA..D`, `servo0..2`, `led_set`, `swap`
- Typischer Status: Batterie, Servos, Motor-PWM, Motorstroeme, LED-Status

## Zielarchitektur

Die detaillierte Agentenplanung steht in `AGENTS.md`.

Kurzfassung:

1. `MissionAgent` orchestriert den Loop.
2. Robot-Clients liefern Telemetrie und fuehren Befehle aus.
3. Tools kapseln alle erlaubten Robot-Aktionen.
4. `SafetyAgent` validiert Grenzen und erzwingt Safe Stops.
5. Logging erfasst Entscheidungen und Tool-Calls pro Run.

## Tech-Stack

- Python 3.12+
- `smolagents` fuer den Agenten-Loop
- `websockets` fuer WS-Kommunikation
- `httpx` fuer HTTP-Endpunkte
- `pydantic` fuer Konfiguration/Validierung
- `uv` fuer Environment, Dependency- und Task-Management
- `pytest` fuer Tests

## Verzeichnisstruktur

```text
.
├─ API.md
├─ AGENTS.md
├─ README.md
├─ uv.lock
├─ pyproject.toml
├─ src/llmrobot/
│  ├─ main.py
│  ├─ agent/
│  ├─ robot/
│  ├─ tools/
│  └─ runtime/
└─ tests/
```

## Setup mit uv

```bash
uv sync
```

LLM-Konfiguration in `.env`:

```bash
OPENAI_API_KEY=...
OPENAI_BASE_URL=...
OPENAI_MODEL=...
```

## Ausfuehrung

```bash
uv run llmrobot --mission "safe-idle"
```

Hinweis: Ohne aktive Roboter-Verbindung wird der WebSocket-Client reconnecten.

## Entwicklung

Tests:

```bash
uv run pytest
```

Lint:

```bash
uv run ruff check .
```

## Arbeitsweise

- Abgeschlossene Entwicklungsschritte werden als eigene Git-Commits eingecheckt.
- `README.md` wird bei jedem abgeschlossenen Schritt auf aktuellen Stand gebracht.
- Architektur- und Umsetzungsplanung bleibt in `AGENTS.md` dokumentiert.

## Aenderungslog

### 2026-02-18

- Projekt mit `uv` initialisiert (`pyproject.toml`, `.python-version`, `uv.lock`).
- Laufzeitgeruest erstellt (`main`, Config, Logging, Robot-Clients, Tool-Schicht, Safety/Orchestrator-Skeleton).
- Erste Safety-Tests unter `tests/test_safety.py` hinzugefuegt.
- `.env` fuer LLM-Anbindung eingefuehrt (`OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`).
