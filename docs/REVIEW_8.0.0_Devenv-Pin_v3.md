CHANGES_REQUESTED

# Review · Plan 8.0.0 Devenv-Pin v3

- Plandatei: `docs/PLAN_8.0.0_Devenv-Pin_v3.md`
- SHA-256 geprüft: `b5430abc6a81f82710891dbff830ed67de294b535497a366337259f8e8c86fca` (stimmt mit dem Auftrag überein)
- Auftrag: `docs/AUFTRAG_8.0.0_Devenv-Pin_Planreview_v1.md`
- Ausgangslage: `docs/handoffs/dev-environment-pin/HANDOFF_8.0.0_Devenv-Pin_v1.md`, SHA-256 `9a567533a8fc3c86868cb1a012b96e1bed806ce6ee7ebb8a247760ad02e090f0` (geprüft)
- Quellenstände: Maker `e1ce957`, `dev-environment` `e3c436b` (0.3.1, Pin) und `72dfb44` (0.4.3) — nur `git show`, kein Checkoutwechsel
- Datum: 2026-12-11 · Review-Runde 1, Linse: Artefakt (Plan zuerst kalt gelesen, dann gegen die Quellen)

## Abdeckung und geprüfte Stellen

Der Plan deckt die vier Prüffragen ab: Trennung der Zuständigkeiten (Abschnitt „Was der Planner einrichtet“), Weg vom Teamnamen zu den drei Verbrauchern (Verbrauchertabelle), Engine-Auswahl getrennt von den Buildwerkzeugen (Zeile 22), Testzuständigkeiten und Abnahme (Zeilen 32–45) sowie der Pin-Stand (Zeilen 47–51). Jede Tatsachenbehauptung wurde an der genannten Quelle geprüft; die Zeilenangaben unten sind die tatsächlichen Fundstellen.

Bestätigt:

- `terminal.env_passthrough` ist der wirksame Konfigurationsschlüssel, nicht `terminal_backends.env_passthrough` — `cfg_get(load_user_config_effective(), "terminal", "env_passthrough")` in `terminal_backends/env_passthrough.py:118`, Vorgabe in `hermes_cli/config_defaults.py:314`. Der Plan nennt den richtigen Ort (Zeile 15).
- Das Profil-`.env` ist als Ablage tragfähig: `build_profile_secret_scope` liest `<home>/.env` (`agent/secret_scope.py:469`).
- `[shell_environment_policy.set]` (Zeile 17) kennt die installierte CLI 0.171.0 (Schlüssel fünfmal im Binary vorhanden). Der Fallback-Satz bleibt nötig: die im Plan zitierte Doku-Seite führt den Schlüssel nicht mehr.
- Die Aussagen zum Pin stimmen: `skill/manifest.json:438-460` pinnt `source_revision e3c436b`; `0.4.3` entfernt `engine`, `package_test`, `test_services` (`scripts/install.py@72dfb44:191`) und wählt keinen Kontext mehr; `SKILL.md` Schritt 4 und `references/install.md#functional-check` sind weiterhin verbindliche Funktionschecks.
- Start und Resume tragen bereits `HOME`/`CODEX_HOME` (`skill/templates/roles/coder.SOUL.md.template:26-35`); Zeile 17 passt dazu.
- Zeile 20 („Voreinstellung ist keine Befehlsbeschränkung“) ist durch die bestehenden Grants gedeckt: `docker`/`docker *` sind in allen drei Profilen offen und ausdrücklich nicht projektgebunden (`skill/references/setup.md:145`).

## Befunde

### B1 — Launcher-Aufruf und Rollen-Voreinstellung schließen sich im gepinnten Stand aus

- Stelle: Plan Zeile 15 gegen Zeile 16.
- Beobachtet: Der gepinnte Runner `0.3.1` verweigert jeden Befehl, sobald `DOCKER_CONTEXT` oder `DOCKER_CONFIG` in der Umgebung steht — `check_overrides()` (`scripts/dev-runner.py@e3c436b:160-162`) läuft als erste Anweisung in `Engine.__init__` (`:199`), und `Engine` wird auf dem normalen Befehlspfad gebaut (`:834`). `dev.sh` reicht die Umgebung unverändert weiter (`scripts/dev.sh@e3c436b:5`). Nachweis: das gepinnte Runner-Objekt in einem temporären Verzeichnis geladen und mit einem gültigen Fünffeld-Binding aufgerufen; mit `DOCKER_CONTEXT` → `Invalid: unset Docker target overrides: DOCKER_CONTEXT`, mit `DOCKER_CONFIG` → dieselbe Meldung für `DOCKER_CONFIG`, ohne beide erreicht der Aufruf erst die Kontextauflösung.
- Auswirkung: Sobald der Maker den Wert wie in Zeile 15 beschrieben in die Rollenprofile schreibt, können Planner, Coder und Reviewer den Launcher nicht mehr ausführen. Die Zusage in Zeile 16, die ausgelieferten Skripte blieben unverändert für alle Teams gültig, trägt dann nicht mehr. Prüffrage 2 ist damit für den Launcherpfad offen.
- Kleinste Korrektur: In der Launcher-Zeile festlegen, dass der Launcher-Aufruf ohne die beiden Variablen startet (z. B. `env -u DOCKER_CONTEXT -u DOCKER_CONFIG ./dev/dev.sh …`) und die Rollen-Voreinstellung nur für direkte Docker-Aufrufe gilt, oder den Planner von der Voreinstellung ausnehmen; dazu einen Satz, was die künftige Upstream-Fassung ohne diese Prüfung tut.

### B2 — Der Abnahmetest kann die ausgelieferte Konfiguration nicht von der Profil-Injektion unterscheiden

- Stelle: Plan Zeile 40 gegen Zeile 15.
- Beobachtet: Ein in `terminal.env_passthrough` gelisteter Name wird über den Profil-Secret-Scope aufgelöst (`terminal_backends/env_passthrough.py:118,169-176`, Quelle `<home>/.env`) und im Kindprozess ergänzt, auch wenn die aufrufende Shell ihn nicht enthält (`terminal_backends/local.py:376` mit `scoped_passthrough_additions`, `env_passthrough.py:169`). In einer gebundenen Profil-Umgebung — dem Gateway-/Worker-Betrieb, in dem die Rollen laufen — startet der Coder Codex dadurch bereits mit `DOCKER_CONTEXT` aus seinem `.env`; Codex gibt seine Umgebung an die Shellprozesse weiter. Ein „ungesetzt lassen“ in der Test-Shell entfernt diese Injektion nicht.
- Auswirkung: Der in Zeile 42/43 geforderte Nachweis kann auch bei leerem oder falschem `[shell_environment_policy.set]` grün werden — genau der Fall, den Prüffrage 3 ausschließen soll. Der Test ersetzt dann selbst die fehlende Konfiguration.
- Kleinste Korrektur: Den Codex-Start außerhalb des gebundenen Profil-Scopes ausführen (Login-Shell des Kontos) oder mit einem Test-Team ohne Passthrough-Eintrag, und vor dem Start die Abwesenheit in der Elternumgebung belegen statt nur zu unsetzen.

### N1 — Die Projekt-`HERMES.md` bekommt zwei Schreiber

- Stelle: Plan Zeile 11 gegen `skill/references/setup.md:44` („Planner write authority includes the project's `HERMES.md`“) und `skill/templates/roles/planner.SOUL.md.template:73`.
- Beobachtet: Die im Plan genannte Struktur „Team-Infos neben den Mattermost-Kanälen“ hat in den Maker-Vorlagen keine Quelle (`skill/templates/` enthält keine `HERMES.md`; `integrations.md:132` schließt `HERMES.md` ausdrücklich aus der Auslieferung aus).
- Auswirkung: Der Maker schriebe in eine Datei, die die aktive Anweisung dem Planner zuweist und die laut Rollentext nur die lokale Installation beschreibt. Zwei Schreiber erzeugen ein Lost Update gegen die Planner-Abgleiche.
- Kleinste Korrektur: Einen Schreiber festlegen — entweder Maker schreibt, Planner gleicht ab, oder der Maker hält den Namen in `confirmed_bindings.team_engine.context` und der Planner schreibt ihn — und die erwartete Stelle und Form der Zeile benennen.

### N2 — Launcher-Betreuung und Rollen-Grants sind nicht als abzulösen benannt (Prüffrage 1)

- Stelle: Plan Zeile 30 gegen `skill/references/integrations.md:169-187` (Maker wendet `install.py --engine "$BINDING"` auf den Launcher an), `skill/references/update.md:170-175` (Team engine and launcher: prüfen, anwenden, Readback bei jedem Update), `update.md:313` und `:91` (`dev_grants apply` bei jedem Update), `skill/references/setup.md:139-145` (Launcher-Grants `P` und `P *` für alle drei Rollen).
- Auswirkung: Prüffrage 1 fragt ausdrücklich, welche aktiven Anweisungen dem Ziel noch widersprechen; der Plan nennt keine. Bleiben sie stehen, installiert der Maker den Launcher weiter bei jedem Update, obwohl ihn der Planner besitzt. Ungeklärt bleibt außerdem, wer die Launcher-Grants setzt, wenn der Planner installiert: eine Rolle erweitert ihre eigene Liste nicht (`update.md:91`), und der Planner ist eine Rolle.
- Kleinste Korrektur: Die vier Stellen namentlich als zu entfernen oder umzuschreiben aufnehmen und den Grant-Verantwortlichen festlegen — entweder bleibt der Grant-Schritt Teamausstattung oder die Launcher-Grants entfallen.

### N3 — Der Datenvertrag für den Kontextnamen im `dev.json` fehlt (Prüffrage 4)

- Stelle: Plan Zeile 16 gegen den Upstream-Stand `0.4.3`.
- Beobachtet: `install.py@72dfb44:191` entfernt `engine`, `package_test` und `test_services`; der Runner liest nur `checkouts`, `cache_dir`, `services`, `commands` und wählt keinen Kontext. Ein zusätzliches Feld überlebt eine Neuinstallation zwar, weil der Installer das ganze config-Objekt zurückschreibt, ist ohne Runner-Unterstützung aber wirkungslos.
- Auswirkung: Die Upstream-Änderung ist als Ziel benannt, nicht als Schnittstelle. Feldname, Form und Schreibweg fehlen, obwohl `dev.json` die Grenze zwischen Maker, Planner und Upstream ist.
- Kleinste Korrektur: Feld und Form benennen (z. B. `context: <Name>`), dazu die Runner-Regel `docker --context <Name>` und die Readback-Prüfung im Installer.

### S1 — `[shell_environment_policy.set]` ergänzen, nicht ersetzen

Die teameigene `config.toml` kann `inherit`, `exclude` oder `include_only` bereits führen; die Maker-Regel „Preserve unrelated `CODEX_HOME/config.toml` entries“ (`integrations.md:84`) verlangt deren Erhalt. Ein Satz in Zeile 17 genügt: nur die zwei Schlüssel ergänzen.

### S2 — Soll-ID-Bestimmung präzisieren

Zeile 40 verlangt die Soll-ID „unabhängig über den bekannten Socket“, nennt den Aufruf aber nicht. Ergänzen: `docker --host unix://<Socket> info --format '{{.ID}}'`.

### S3 — „Startkontext der Rollen“ ohne Mechanismus

Zeile 11 verlangt den Namen im Startkontext der Rollen; Zeile 15 regelt nur `.env` und `terminal.env_passthrough`. Entweder den Platzhalter in der Rollenvorlage nennen oder den Satz auf Zeile 15 beschränken.

## Grenzen

- Keine Umsetzung, kein Codex-Lauf, keine Pakettests, keine Commits, keine Team-, Profil- oder Installationsänderung. Gelesen wurden Plan, Auftrag, Handoff, Maker-Baum bei `e1ce957` und die genannten Upstream-Objekte über `git show`; der einzige ausgeführte Schritt war ein lesender Aufruf des gepinnten Runner-Objekts in einem temporären Verzeichnis.
- B2 stützt sich auf den Codepfad des gebundenen Profil-Scopes, nicht auf einen Lauf in einem gebundenen Profil; ein solcher Lauf hätte Testprofile und Gateway-Zustand berührt und war hier nicht zulässig.
- Nicht geprüft und laut Auftrag nicht Vorbedingung: echter Codex-Start und -Resume nach der Umsetzung, Einzelbewertung der Pakettests und der daraus folgende Upstream-Commit.
- Historische Planstände v1 und v2 wurden nicht als Anforderungen gelesen; der Diff diente nur dem Verständnis, was v3 geändert hat.
