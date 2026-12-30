# Home Assistant AI Studio

Ein Home-Assistant-Add-on für einen deutschsprachigen KI-Assistenten, der Smart-Home-Geräte erkennt, Automationen plant, YAML validiert und Änderungen erst nach ausdrücklicher Freigabe installiert.

## Status

Diese Version ist eine funktionsfähige Basis für Phase 1 und Teile von Phase 2: Ingress-Add-on, REST/WebSocket-Synchronisierung, SQLite-Persistenz, KI-Anbieter-Konfiguration, Chat, YAML-Validierung, Backup und Freigabeprozess. Funktionen, die ohne konkrete Zielsystemdaten nicht beweisbar sind, werden als Datenlücke ausgewiesen.

## Installation

1. Repository in GitHub veröffentlichen.
2. In Home Assistant unter Einstellungen → Add-ons → Add-on Store → ⋮ → Repositories die URL eintragen.
3. Add-on installieren, starten und „In der Seitenleiste anzeigen“ aktivieren.
4. Über Ingress öffnen, unter Einstellungen einen KI-Anbieter hinterlegen und synchronisieren.

Das Add-on nutzt den vom Supervisor bereitgestellten Token für Home-Assistant-Core-Zugriffe. Der Standardmodus ist Lesen/Entwurf; Änderungen werden validiert, gesichert und nur nach ausdrücklicher Freigabe installiert. Es führt keine Shell-Befehle aus.

## Entwicklung

```powershell
python -m venv .venv
\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
pytest
```

