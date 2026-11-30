# Übergabe: CBM pro Devteam isolieren

| Stand | Befund |
|---|---|
| Messung | `2026-11-30T05:45:02+01:00`, `dockerdev3` |
| Maker | `develop`, `a621cd01cc967876794317141d903c28e0ea3cc4` |
| CBM | `0.12.1`, Upstream-Commit `a7158ac2f48ca646b4527341b76f930f2aeff87e` |
| Zustand | Befund nachgestellt; Firefly separat angebunden. Kein Maker-Code geändert, kein Index aufgebaut, kein bestehender Daemon neu gestartet. |

## 1. Symptom

Der Maker bindet neue Devteams an den kontoweiten CBM-Index. Ein eigenes `HOME` oder `CODEX_HOME` trennt die Daemon-Verbindung nicht. Setzt man nur einen eigenen Cache, wird der Start abgewiesen: `CBM could not start because the active account daemon uses a different cache directory` (Exit 1). Erwartung: Ein neues Devteam erhält standardmäßig einen eigenen Index-Cache und einen eigenen CBM-Endpunkt.

## 2. Ursache

- `references/code-analysis.md:52–79`: Das Rezept verlangt einen gemeinsamen Cache und sieht keinen separaten Daemon-Endpunkt vor.
- `src/daemon/bootstrap.c:235–245,272–291` im gepinnten CBM-Quellstand: `CBM_CACHE_DIR` verschiebt nur den Cache; `CBM_RUNTIME_DIR` legt den Parent des Daemon-Endpunkts fest. Die Auswahl gilt zentral für Daemon, MCP, CLI, Index-Worker und Aktivierung. Die üblichen Verzeichnisprüfungen bleiben aktiv.

## 3. Belege

| Probe | Ergebnis |
|---|---|
| Neuer leerer Cache, Standard-Endpunkt | Exit 1, Cachekonflikt mit dem bestehenden Daemon. |
| Derselbe Cache, eigener Endpunkt | `list_projects`: `total: 0`, `isError: false`. |
| Gespeicherte Firefly-MCP-Konfigurationen von Mal, Zoe und Team-Codex | Drei STDIO-Handshakes: Serverversion `0.12.1`, jeweils `list_projects` mit `total: 0`. |
| Bestehender Standard-Daemon | PID `2201336` vor und nach der Probe. |

## 4. Zweiter Integrationsfehler

Die mitgelieferten Hooks starten CBM als eigene Prozesse. Literal gesetzte MCP-Variablen werden nicht an diese Hook-Prozesse weitergereicht. Der native Installer lieferte in Hermes und Codex Hook-Befehle ohne Firefly-Pfade. Die Firefly-Konfiguration bindet deshalb in den Linux-Hooks beide Variablen ausdrücklich. Die Hooks wurden konfiguriert, aber weder freigegeben noch ausgeführt.

## 5. Fix-Empfehlung

1. Bei neuen Teams zwei eigene private Verzeichnisse bereitstellen: Index-Cache und Daemon-Runtime. Das vorhandene kompatible Binary weiterverwenden.
2. `CBM_CACHE_DIR` und `CBM_RUNTIME_DIR` für alle vorgesehenen MCP-Clients literal setzen. Dieselben Werte an separat gestartete Hooks weitergeben. Die endgültigen Bindungen vor der Hook-Freigabe prüfen.
3. Falls der installierte CBM-Stand getrennte Endpunkte nicht unterstützt, den Integrationsschritt mit konkretem Grund offenlassen; nicht unbemerkt auf den Standard-Cache zurückfallen.

## 6. Abnahme

- A: Beide Pfade aus den tatsächlich gespeicherten Client-Konfigurationen lesen; frischer MCP-Handshake und leeres `list_projects` für jedes vorgesehene Teamprofil.
- B: Nur Cache wechseln, Standard-Endpunkt beibehalten → dokumentierter Startfehler, kein Fallback.
- C: Hook-Definitionen prüfen und nach eigener Freigabe einen Hook-Lauf mit getrenntem Endpunkt verifizieren.
- D: Standard-Daemon bleibt erreichbar und behält seine PID; keine bestehenden Indexdaten migrieren. Für weitergehende Isolation zwei separate Test-Teams mit synthetischen Indizes verwenden.

## 7. Offene Entscheidungen

Empfehlung: Trennung als Standard für Neuinstallationen. Migration bestehender Teams und plattformspezifische Hook-Umsetzung getrennt entscheiden. Der Firefly-Nachweis gilt für Linux und prüft keine OS-Sicherheitsgrenze zwischen Prozessen desselben Benutzers.

## 8. Nicht Teil des Auftrags

Keine Änderung an Maker-Logik, bestehenden Teams, globalen Defaults oder Indexdaten. Kein Commit oder Push.

## 9. Reproduktion

Auf einem Testhost mit aktivem CBM-Standard-Daemon und demselben Binary: Zwei frische private Verzeichnisse im zulässigen Scratch-Bereich anlegen. Erst `CBM_CACHE_DIR` auf das erste Verzeichnis setzen und `codebase-memory-mcp cli --json list_projects` ausführen; danach denselben Aufruf mit `CBM_RUNTIME_DIR` auf das zweite Verzeichnis wiederholen. Nur bei der zweiten Probe ist der eigene Endpunkt aktiv. `codebase-memory-mcp daemon status` im unveränderten Standardkontext vor und nach der Probe vergleichen. Keine Indexierung auslösen.
