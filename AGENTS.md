# LLMRobot Agent Planning

Dieses Dokument definiert die Zielarchitektur fuer einen agentischen Steuerungs-Loop mit `smolagents`, der den Roboter ueber Python-Tools (WebSocket + HTTP) kontrolliert.

## Ziel

Ein LLM wird zyklisch aufgerufen und entscheidet bei jedem Schritt anhand des aktuellen Kontexts:

1. Welche Aktion als naechstes ausgefuehrt wird.
2. Welche Robot-Tools dafuer aufgerufen werden.
3. Wann angehalten, weitergeplant oder in einen sicheren Zustand gewechselt wird.

## Kernprinzipien

- Tool-first: Das LLM steuert den Roboter ausschliesslich ueber definierte Tools.
- Beobachtung statt Blindflug: Statusdaten werden kontinuierlich eingelesen und in den Kontext gegeben.
- Safety by default: Bei Fehlern/Timeouts wird auf sichere Zustandsaktion (`stop`) gefallen.
- Reproduzierbarkeit: Jede Agenten-Entscheidung und jeder Tool-Call wird protokolliert.

## Entwicklungsprozess

- Paket- und Abhaengigkeitsmanagement mit `uv`.
- Jeder abgeschlossene Arbeitsschritt wird als separater Git-Commit eingecheckt.
- `README.md` wird bei jedem Commit auf den aktuellen Umsetzungsstand aktualisiert.

## Agentenrollen (geplant)

### 1) `MissionAgent` (Orchestrator)

- Nimmt High-Level-Ziele entgegen (z. B. "fahre 2m vorwaerts").
- Fuehrt den Denk-/Aktionsloop aus.
- Ruft weitere Agenten oder Tools auf.
- Bricht bei Safety-Triggern ab.

### 2) `RobotStateAgent` (State/Perception)

- Aggregiert Telemetrie vom WebSocket (`batteryVoltage`, `servos`, `motorPWMs`, ...).
- Liefert normalisierte Beobachtung fuer den Orchestrator.
- Validiert Plausibilitaet (z. B. fehlende/alte Daten).

### 3) `SafetyAgent` (Guard)

- Erzwingt harte Limits:
  - Batteriewarnung / Low-Battery Stop
  - Aktions-Timeout
  - Maximaldauer fuer Bewegung ohne frische Rueckmeldung
- Kann `emergency_stop` priorisiert ausloesen.

## Tool-Katalog (Python, fuer smolagents)

### WebSocket-Steuerung

- `drive_xy(x: float, y: float)`
- `set_motor(name: str, value: str|int)` fuer `motorA..motorD`
- `set_motor_raw(motor: int, pwm: int)`
- `set_servo(index: int, angle: int)`
- `set_led_range(start: int, count: int, color: str)`
- `set_swap(enabled: bool)`

### Zustand/Config (HTTP + WS)

- `get_config()`
- `update_config(form_fields: dict)`
- `get_bindings()`
- `set_bindings(bindings: list[dict])`
- `reboot()`
- `reset_config()`
- `wifi_disable()`
- `get_latest_status()` (aus WS-Cache)

### Safety/Control

- `stop_all_motors()`
- `neutral_drive()`
- `emergency_stop(reason: str)`

## Entscheidungsloop (geplant)

1. Ziel + Kontext laden.
2. Frischen Status holen (`get_latest_status`), Validierung durch `SafetyAgent`.
3. LLM-Entscheidung ueber naechste Aktion (Tool-Call oder Abschluss).
4. Tool ausfuehren, Ergebnis/Fehler speichern.
5. Re-evaluieren:
   - Ziel erreicht -> `done`
   - Unsicherheit/Fehler -> korrigierende Aktion oder `safe_stop`
   - Sonst naechster Loop

Frequenz initial: 2-5 Hz fuer Entscheidungsloop, separate WS-Statusaufnahme asynchron.

## Fehlerstrategie

- WS-Verbindung weg: Reconnect mit Backoff, waehrenddessen Bewegungsbefehle blockieren.
- Tool-Exception: Fehler in Kontext, ein Recovery-Versuch, danach Safe Stop.
- Unbekannter LLM-Output: strikt validieren, ungueltige Aktionen verwerfen.

## Logging/Tracing

- JSONL-Log pro Run:
  - timestamp
  - prompt snapshot (kurz)
  - agent decision
  - tool call input/output
  - safety flags
- Optional spaeter: Live-Trace in Terminal/UI.

## Geplante Projektstruktur

```text
.
├─ API.md
├─ AGENTS.md
├─ README.md
├─ pyproject.toml
├─ src/
│  └─ llmrobot/
│     ├─ main.py
│     ├─ agent/
│     │  ├─ orchestrator.py
│     │  ├─ safety.py
│     │  └─ prompts.py
│     ├─ robot/
│     │  ├─ ws_client.py
│     │  ├─ http_client.py
│     │  └─ state_store.py
│     ├─ tools/
│     │  ├─ robot_motion.py
│     │  ├─ robot_config.py
│     │  └─ safety_tools.py
│     └─ runtime/
│        ├─ config.py
│        └─ logging.py
└─ tests/
```

## Implementierungsreihenfolge

1. Grundgeruest + Konfiguration (`pyproject`, Package, Settings).
2. Roboter-Clients (WS/HTTP) inkl. reconnect + status cache.
3. Tools auf Clients aufsetzen, Input-Validierung.
4. `smolagents` Orchestrator mit einfachem Loop.
5. Safety-Guards + Stop-Strategien.
6. Logging + erste Integrationstests gegen echten Roboter.
