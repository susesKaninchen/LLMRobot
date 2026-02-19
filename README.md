# LLMRobot

LLMRobot ist ein Python-Projekt zur agentischen Robotersteuerung mit `smolagents`.
Die Laufzeit nutzt eine mehrstufige Agentenarchitektur mit Planner, Coder und Robot-Tool-Agent.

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

1. `planner_agent` entscheidet den naechsten Schritt und delegiert.
2. `coder_agent` loest Berechnungs-/Python-Aufgaben.
3. `robot_tool_agent` steuert den Roboter direkt ueber WS/HTTP-Tools.
4. `SafetyAgent` validiert Grenzen und erzwingt Safe Stops.
5. Bei `COMPLETED` wird auf neue Nutzereingabe gewartet.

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

Optionale Runtime-Parameter:

```bash
LLMROBOT_ROBOT_BASE_URL=http://192.168.4.1
LLMROBOT_ROBOT_WS_URL=ws://192.168.4.1/ws
LLMROBOT_STATUS_STALE_AFTER_S=1.0
LLMROBOT_LOW_BATTERY_THRESHOLD=6.8
LLMROBOT_PLANNER_MAX_STEPS=12
LLMROBOT_MAX_CYCLES_PER_MISSION=12
LLMROBOT_LOOP_SLEEP_SECONDS=1.0
```

## Ausfuehrung

```bash
uv run llmrobot --mission "safe-idle"
```

Danach laeuft der Planner-Zyklus. Wenn eine Mission als abgeschlossen bewertet wird, fragt das Programm nach der naechsten Aufgabe.

## Entwicklung

Tests:

```bash
uv run pytest
```

Lint:

```bash
uv run ruff check .
```

Schnelles Neuaufsetzen der Umgebung (Windows PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\reset_uv_env.ps1
```

Optional mit Python-Version:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\reset_uv_env.ps1 -PythonVersion 3.12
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
- Mehrstufige `smolagents`-Instanz implementiert (`planner_agent` + `coder_agent` + `robot_tool_agent`).
- WebSocket-Client auf synchronen Hintergrund-Listener umgestellt, damit Robot-Tools direkt in `ToolCallingAgent` genutzt werden koennen.
- Planner-Entscheidungsparser und Tests hinzugefuegt.
- Startup-Race beim Safety-Stop behoben: `emergency_stop` ist jetzt nicht-fatal, wenn WS noch nicht verbunden ist.
- OpenAI-Python-SDK als direkte Abhaengigkeit hinzugefuegt (`openai`), da `smolagents` es fuer `OpenAIServerModel` benoetigt.
- Planner-Parsing gehaertet: akzeptiert jetzt auch Python-Dict-Ausgaben (single quotes) und direkte Dict-Objekte statt nur strikt JSON.
- Windows-Hilfsskript `scripts/reset_uv_env.ps1` hinzugefuegt, um `.venv` zu loeschen und `uv sync` schnell neu auszufuehren.
- WebSocket-Listener stabilisiert: `recv`-Timeout fuehrt nicht mehr zu Disconnect/Reconnect-Loop waehrend auf neue Aufgabe gewartet wird.
- `.gitignore` erweitert, damit `git add -A` keine lokalen Entwicklungsartefakte (`.env`, Caches, IDE-Dateien, Coverage, Logs) miterfasst.
