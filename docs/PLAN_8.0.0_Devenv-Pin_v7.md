# Team-Kontext und Dev-Umgebung

**Finaler Plan v7 · Ausgangspunkt: Maker 8.0.0.** Die Zuständigkeiten und das Zielverhalten sind mit Max vereinbart. Dieser Planstand dokumentiert die Entscheidungen; er gibt weder die Umsetzung noch ein Update installierter Teams frei.

> „der maker richtet teams ein, das wars. die einrichtung einer dev-env ist aufgabe des planners selbst, damit er auch davon weiss.“

Diese Endfassung ergänzt den Installer-Vertrag und die Abnahme der Ersteinrichtung aus [Fujikos Review zu v6, B3](REVIEW_8.0.0_Devenv-Pin_v6.md).

## Was der Maker dem Team mitgibt

Alle Profile laufen unter demselben Linux-Benutzer. Jedes **Team** erhält eine eigene Rootless-Docker-Engine mit einem nach dem Team benannten Docker-Kontext. Planner, Coder und Reviewer desselben Teams verwenden denselben Namen. Der gemeinsame Docker-Standard bleibt unverändert: Kein Team schaltet ihn mit `docker context use` für die anderen um.

**Der Maker veröffentlicht den Kontext.** Nach bestätigter Engine-Einrichtung schreibt der Maker bei Setup und Update im Projektstamm in `HERMES.md` unter `## Team-Infos` die Zeile `Docker-Kontext: <Name>`. Quelle ist `confirmed_bindings.team_engine.context` im Setup-Record. Nur der Maker pflegt diese Angabe. Der Planner liest sie bei der Ersteinrichtung; er pflegt weiterhin seine Board- und Workspace-Einträge, ohne die gesamte Datei neu zu schreiben. Maker und Planner erhalten die jeweils anderen Einträge. Dafür die Schreibanweisungen in `skill/references/setup.md` und `skill/templates/roles/planner.SOUL.md.template` entsprechend begrenzen. Die Datei entsteht im Teamprojekt; sie wird nicht aus dem Upstream-Skill kopiert.

**Übergabe an den Installer.** Der Maker stellt den bereits vorgesehenen Export `$BINDING` mit den fünf verifizierten Feldern `context`, `endpoint`, `daemon_id`, `rootless`, `builder` dauerhaft für den Planner bereit. Den absoluten Pfad nennt er im selben Abschnitt als `Engine-Bindung: <Pfad>`. So braucht der Planner weder den privaten Setup-Record noch muss er den Namen oder weitere Felder rekonstruieren. Kontextzeile und Export stammen aus derselben bestätigten Bindung.

| Verbraucher | Woher der Kontext kommt |
|---|---|
| Direkter Docker-Aufruf aus einer Hermes-Rolle | Der Maker setzt in `~/.hermes/profiles/<rolle>/.env` den Wert `DOCKER_CONTEXT=<Team-Kontext>`. In der `config.yaml` desselben Profils ergänzt er `DOCKER_CONTEXT` in der bestehenden Liste `terminal.env_passthrough`. Bei vorhandenem Projekt-Launcher aktiviert der Maker die Voreinstellung erst nach dessen erfolgreicher Aktualisierung und Rückprüfung; ohne Projektinstallation genügt die bestätigte Team-Engine und der ausgelieferte kompatible Skill. So wird der Team-Kontext zur Voreinstellung für ein schlichtes `docker ps`, auch außerhalb des Runners. |
| Projekt-Launcher | Der Planner übergibt bei der Ersteinrichtung die in `HERMES.md` genannte Bindungsdatei an `scripts/install.py --project "$PROJECT" --engine "$BINDING"`. Der Installer akzeptiert bei `--engine` ein gesetztes `DOCKER_CONTEXT` sowie ein gegebenenfalls gesetztes `DOCKER_CONFIG`. Für die Wahl der Ziel-Engine gilt die explizite Bindung, nicht der voreingestellte Kontext. Ist die Bindung nicht verifizierbar, bricht der Installer vor der Veröffentlichung ab. Der Installer schreibt das Objekt nach `dev/dev.json` unter `engine`; `engine.context` ist der nichtleere, unveränderte Kontextname. `dev/dev.sh` startet `dev/helpers/dev-runner.py`. Dieser liest `engine.context` und ruft Docker ausdrücklich mit `--context` und diesem Namen auf. Er akzeptiert gesetztes `DOCKER_CONTEXT` und `DOCKER_CONFIG`; ein fehlender oder nicht auflösbarer Team-Kontext führt nicht zum Docker-Standard. Die ausgelieferten Skripte bleiben für alle Teams gleich. |
| Team-Codex | Der Maker setzt in der teameigenen `$CODEX_HOME/config.toml` unter `[shell_environment_policy.set]` zwei Werte: `DOCKER_CONTEXT` ist der tatsächliche Team-Kontextname; `DOCKER_CONFIG` ist der absolute Pfad zum Docker-Konfigurationsverzeichnis, in dem der Maker diesen Kontext eingerichtet hat. Der Coder verwendet bei `exec` und `exec resume` dieselben Team-Homes. Unterstützt die eingesetzte CLI den Konfigurationsweg nicht, gibt der Coder laut Startrezept beide Werte an die Codex-Shellprozesse weiter. |
| Andere separat gestartete Worker | Wer den Worker startet, gibt ihm den Team-Kontext mit, sofern er nicht bereits aus seinem Rollenprofil kommt. |

Die Voreinstellung ist keine Befehlsbeschränkung. Direkte Docker-Aufrufe sind zulässig; Rollen und Team-Codex werden weder auf `dev.sh` noch auf eine feste Liste von Unterbefehlen verpflichtet.

**Werkzeugwahl und Engine-Auswahl sind getrennt.** Der Coder übergibt Codex wie bisher den Projekt-Guide für Build, Check und Test. Der vorhandene Launcher führt die konfigurierten Projektbefehle im Compose-Dienst `tools` aus. Direkte Docker-Aufrufe bleiben möglich: Entscheidend ist, dass Projekt-Builds die vom Planner bereitgestellten Werkzeuge verwenden, nicht eine zufällige Host-Toolchain. `DOCKER_CONTEXT` wählt nur den Daemon; es stellt keine Build-Werkzeuge in die Host-Shell.

Der Docker-Vorversuch mit separatem `HOME` hat die Zuordnung bestätigt: `DOCKER_CONTEXT` allein genügte dort nicht; mit dem passenden `DOCKER_CONFIG` erreichte der direkte Docker-Aufruf die Team-Engine. Der Vorversuch lief außerhalb von Codex. Grundlagen: [Coder-Vorlage, Delegation und Session](../skill/templates/roles/coder.SOUL.md.template), [Codex-Konfiguration: `shell_environment_policy.set`](https://developers.openai.com/codex/config-reference#config-toml).

## Hermes-Befehlsfreigabe der Teamrollen

Beim Setup und beim beauftragten Team-Update setzt der Maker für die drei tatsächlichen Profile von Planner, Coder und Reviewer `approvals.mode` auf den String `off` und prüft den wirksamen Wert je Profil. Das ist der profilweite Modus für reguläre Befehlsrückfragen, keine Einzelgenehmigung nur für `dev.sh`. Explizite `approvals.deny`-Regeln und feste Hermes-Sperren bleiben wirksam. Die Einstellung ändert weder Betriebssystemrechte noch Codex-Sandbox, Maker-Operatorprofil oder Freigabeumfang des Team-Updates.

Damit entfällt der nachträgliche Grant-Schritt, wenn der Planner die Projektumgebung installiert. Setup und Update verlangen weder einen neuen Launcher-Eintrag noch einen pauschalen `*`-Eintrag in `command_allowlist`. Vorhandene lokale Listen bleiben erhalten. Die entsprechenden Grant-Pflichten und Blockieranweisungen in `skill/references/setup.md`, `skill/references/update.md`, `skill/references/integrations.md`, `skill/templates/setup-record.md` und den Rollenvorlagen sind bei der Umsetzung abzugleichen: Eine fehlende Einzelgenehmigung allein blockiert die Rolle nicht. Eine tatsächlich wirksame Sperre bleibt ein eigener Befund. Verhindert eine übergeordnete Richtlinie den Zielmodus, meldet der Maker den betroffenen Profilschritt als offen.

## Was der Planner einrichtet

Der Maker liefert den Skill `dev-environment`. Der Planner richtet damit auf Projektauftrag die Dev-Umgebung selbst ein und bestimmt anhand des Projekts dessen Dienste, Werkzeuge und Befehle. Der Skill liefert gute Beispiele und Referenzen. Er bleibt separat nutzbar; bei eigenständiger Nutzung bestimmt der Nutzer seine Umgebung selbst. Innerhalb des Makers bleibt die Qualität der ausgelieferten Skripte Verantwortung der Maker-Entwicklung, unabhängig vom Upstream-Repository.

## Was das Team-Update aktualisiert

Das [bestehende Update-Rezept](../skill/references/update.md#team-engine-and-launcher) unterscheidet zwei Fälle. Diese Unterscheidung bleibt beim Pin-Wechsel erhalten:

- **Dev-Umgebung bereits eingerichtet:** Der Maker liefert den gepinnten Dev-Skill an die Rollen und aktualisiert im selben beauftragten Team-Update über dessen Installer auch die ausgelieferten Skripte im Projekt, insbesondere `dev/dev.sh` und `dev/helpers/dev-runner.py`. Der Installer erhält dieselbe Zielbindung per `--engine` sowie den genehmigten Vorzustand einschließlich Digests und Modi per `--before`. Die bestehende Schnittstelle bleibt beim Pin-Wechsel erhalten: Der Installer bewahrt `dev/dev.json.engine` als Fünffeldobjekt; der Maker liest es nach der Installation zurück und vergleicht das ganze Objekt mit `$BINDING` (siehe `skill/references/integrations.md`, „Project launcher handoff“). Projektbefehle, Dienste und lokale Anpassungen bleiben erhalten. Überschneidet sich eine lokale Änderung mit einer neuen Skriptfassung, wird sie vor dem Ersetzen abgeglichen. Bis zur Klärung bleibt der bisherige nutzbare Stand erhalten; ein teilweise angewandtes Update gilt nicht als abgeschlossen. Die neuen Docker-Voreinstellungen werden erst wirksam, wenn der installierte Launcher sie unterstützt.
- **Dev-Umgebung noch nicht eingerichtet:** Der Maker aktualisiert die Teamausstattung einschließlich des Skills. Er legt keine Projektumgebung an. Die Ersteinrichtung übernimmt der Planner auf Projektauftrag.

Für lokal angepasste Profil-Skills bleibt der vorhandene Maker-Abgleich zuständig.

## Welche Tests wohin gehören

- **Maker-Entwicklung:** Ob ausgelieferte Skripte wie `dev.sh` und `dev-runner.py` funktionieren und den richtigen Kontext verwenden, wird bei ihrer Entwicklung und Integration geprüft. Daraus entstehen keine Funktionstest-Vorgaben für Team-Einrichtung, Team-Update oder die Einrichtung der Dev-Umgebung durch den Planner.
- **Erstinstallation in der Maker-Entwicklung:** In einem frischen Testprojekt den Installer wie der Planner mit gesetztem `DOCKER_CONTEXT` und der bestätigten Bindung per `--engine` aufrufen. Der Lauf muss ohne Entfernen der Rollenvariablen gelingen; das installierte `engine`-Objekt muss vollständig mit der Bindung übereinstimmen, und die erreichte Daemon-ID muss der unabhängig am Team-Socket ermittelten ID entsprechen. In einem zweiten frischen Testprojekt einen anderen gültigen Testkontext voreinstellen und `DOCKER_CONFIG` auf das Verzeichnis beider Testkontexte setzen: Auch dann muss der Installer die explizit gebundene Team-Engine verwenden.
- **Update-Test in der Maker-Entwicklung:** Ein Testprojekt mit installiertem Launcher vom bisherigen Pin und einem eigenen Projektbefehl aktualisieren. Den **installierten** Launcher unter den neuen Rollen-Voreinstellungen aufrufen: Der Projektbefehl muss weiterhin funktionieren und auf der Team-Engine laufen. Bei einem zweiten Testprojekt ohne Dev-Umgebung darf das Team-Update keine Projektinstallation anlegen.
- **Devteam:** Ob die eigene Anwendung oder ihr ausgeliefertes Paket funktioniert, ist Projektarbeit. Das Team entscheidet nach Bedarf; der Skill schreibt dafür keinen pauschalen Testlauf und keinen Bericht pro Befehl vor.
- **Bestehende Pakettests:** Jeden Test einzeln danach bewerten, welchen konkreten Fehler er findet und wem dieser Fehler gehört. Nützliche Abdeckung am richtigen Ort behalten, doppelte oder nutzlose Prüfungen streichen. Die Einzelbewertung steht noch aus; es ist keine pauschale Streichung beschlossen.

### Abnahme in der Maker-Entwicklung: echter Codex-Aufruf

Den vom Maker eingerichteten Stand an einem Testteam mit eigener Engine prüfen, deren ID sich vom Docker-Standard unterscheidet. Die Soll-ID unabhängig über den bekannten Socket dieser Engine bestimmen. Für den Test des TOML-Konfigurationswegs werden `DOCKER_CONTEXT` und `DOCKER_CONFIG` beim Start und beim Resume **nach** dem Hermes-Profil-Passthrough unmittelbar vor dem Aufruf des Codex-Binary aus dessen Elternumgebung entfernt. So kann weder die Login-Shell noch das Coder-Profil die Teamwerte liefern; das separate Prozess-`HOME` und die vom Maker erzeugte Codex-Konfiguration bleiben wirksam.

1. Team-Codex über das Startrezept des Coders mit separatem Prozess-`HOME` starten. **In der von Codex gestarteten Shell** `docker info --format '{{.ID}}'` ohne `--context` oder `--host` ausführen.
2. Dieselbe Codex-Sitzung über das Resume-Rezept fortsetzen und denselben Aufruf ausführen. Beide Befehle müssen erfolgreich sein und dieselbe Soll-ID liefern. Einen ausgelieferten alternativen Startweg nach demselben Kriterium prüfen.

Eine korrekt geschriebene TOML-Datei oder ein erfolgreicher Aufruf außerhalb von Codex ersetzt diesen Nachweis nicht. Der Test gehört zur Entwicklung und Abnahme des Makers, nicht zur Installation oder zum Betrieb eines Teams. **Stand v7:** Docker-Vorversuch erfolgt; Codex-Start und -Resume sind nach der Umsetzung zu testen.

## Stand des Pins

Der Maker bleibt vorerst bei `0.3.1`. In `dev-environment` `0.4.3` entfernt der Installer den Schlüssel `engine` aus `dev.json`; der Runner verwendet den Docker-Client ohne ausdrückliche Kontextwahl. Am bisherigen Pin prüft `scripts/install.py` in `read_engine()` die Umgebungsvariablen, bevor es `--engine` auswertet. Die Zielrevision muss den oben beschriebenen Planner-Aufruf ohne diesen vorzeitigen Abbruch unterstützen. Dafür muss der Upstream-Installer `--engine` und beim Update `--before` verarbeiten und das Objekt `engine` erhalten. Der heutige Skill enthält außerdem noch verbindliche Funktionschecks. Daher ist `0.4.3` nicht unverändert das vereinbarte Ziel. Erst die entsprechend angepasste Upstream-Fassung soll nach Prüfung in der Maker-Entwicklung mit ihrem exakten Commit gepinnt werden. Der Ziel-Commit steht noch nicht fest.

Einstieg für die spätere Bearbeitung: im Maker `skill/manifest.json`, `skill/references/integrations.md`, `skill/references/update.md` und die Rollenvorlagen; im Upstream-Skill `SKILL.md`, `references/install.md`, `scripts/install.py` und `scripts/dev-runner.py`. Der [ursprüngliche Handoff](handoffs/dev-environment-pin/HANDOFF_8.0.0_Devenv-Pin_v1.md) beschreibt den Ausgangszustand, nicht die inzwischen vereinbarten Zuständigkeiten.
