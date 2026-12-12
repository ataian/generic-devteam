# Fujiko · unabhängiges Planreview · Devenv-Pin v3

Prüfe den gesamten Plan als Entwurf für die Umsetzungsentscheidung von Max. Kein Code- oder Betriebsauftrag.

- Prüfgegenstand: `/home/mariko/projects/generic-devteam/docs/PLAN_8.0.0_Devenv-Pin_v3.md`, SHA-256 `b5430abc6a81f82710891dbff830ed67de294b535497a366337259f8e8c86fca`.
- Ausgangslage: `/home/mariko/projects/generic-devteam/docs/handoffs/dev-environment-pin/HANDOFF_8.0.0_Devenv-Pin_v1.md`, SHA-256 `9a567533a8fc3c86868cb1a012b96e1bed806ce6ee7ebb8a247760ad02e090f0`. Historische Vorschläge sind keine zusätzlichen Anforderungen.
- Quellen lesend: Maker `skill/`, `dev/` und `AGENTS.md` in `/home/mariko/projects/generic-devteam` bei `e1ce957ba09bc526acf0641045b9e55d72410481`; Paketquellen und Tests in `/home/mariko/projects/demo_and_dev/dev-environment` bei `e3c436b845e092cd28070dff27ae1fa5dad9d1b3` und `72dfb4451456a27b8af9ad3d2e7ffbfbb068665e` (Git-Objekte, kein Checkoutwechsel). Für Konfigurationssemantik bei Bedarf lokale Hermes-Dokumentation und öffentliche Codex-/Docker-Dokumentation. Keine privaten Profile, Zugangsdaten, früheren Reviews oder Sitzungen lesen.

## Maßstab von Max

> der maker richtet teams ein, das wars. die einrichtung einer dev-env ist aufgabe des planners selbst, damit er auch davon weiss.

> im linux user liegt der context komplett falsch. ALLE profile nutzen denselben linux user, wir wollen PRO TEAM einen eigenen context

> gut das muss in den plan, und dann auch testen ob das auch wirklich funktoiniert (das ist sache der entwicklung des makers dessen plan wir ja jetzt schreiben)

## Prüffragen

1. Sind Teamausstattung, Teamwissen in der Projekt-`HERMES.md`, selbständige Projektinstallation durch den Planner sowie Update und Erhalt lokaler Anpassungen eindeutig getrennt? Welche aktiven alten Anweisungen oder Aufrufe würden dem Ziel nach der beschriebenen Änderung noch widersprechen?
2. Funktioniert der geplante Weg vom konkreten Teamnamen bis zum Verbraucher: Launcher mit `dev.json`, direkte Docker-Aufrufe der Rollen, separat gestartete Worker, Team-Codex mit eigenem Prozess-HOME bei Start und Resume? Trennt der Plan die Auswahl der Engine von der Nutzung der Projekt-Buildwerkzeuge? Direkte Docker-Kommandos sind ausdrücklich erlaubt: keine erzwungene Launcher-Nutzung oder Sicherheitsgrenze gegen absichtliche Kontextwahl fordern.
3. Kann der geplante Entwicklungstest die falsche Engine tatsächlich erkennen, ohne dass der Test selbst die fehlende Konfiguration ersetzt? Die Docker-Vorprobe ist berichtete Evidenz, kein Codex-Nachweis. Nicht testen: Der echte Codex-Lauf nach Umsetzung, die Bewertung der einzelnen Pakettests und der daraus folgende Upstream-Commit sind Entwicklungsarbeit, keine Vorbedingungen für dieses Planreview und keine Installationspflichten fürs Team.
4. Sind Upstream-Änderung, Maker-Integration, Pin-Reihenfolge und Testzuständigkeiten für eine spätere Umsetzung hinreichend bestimmt? Unterscheide blockierende Lücken mit konkreter Auswirkung von zulässigen Implementierungsentscheidungen. Sage ausdrücklich, wenn nichts blockiert.

Genau eine Datei: `/home/mariko/projects/generic-devteam/docs/REVIEW_8.0.0_Devenv-Pin_v3.md`

Erste Zeile `APPROVED` oder `CHANGES_REQUESTED`; Plandatei und deren SHA-256 im Kopf. Knapp auf Deutsch: Abdeckung und überprüfte Fundstellen, Befunde `B1`, `N1`, `S1` usw. mit Datei:Zeile, Auswirkung und kleinstem Korrekturvorschlag, zuletzt Grenzen. Auf der zugewiesenen Reviewkarte Berichtspfad und tatsächliches Urteil getrennt vom Lieferstatus zurückgeben. Nur den Bericht neu schreiben; weder Plan noch Code ändern, keine Tests, Commits, Folgeaufträge, Installation oder Teamänderungen.
