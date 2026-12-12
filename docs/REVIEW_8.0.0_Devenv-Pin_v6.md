CHANGES_REQUESTED · PLAN_8.0.0_Devenv-Pin_v6.md · SHA-256 1c979a7e976ab70748d5d47b6de05339479518da37d543c955619d3fdf4b271a

# Review · Plan 8.0.0 Devenv-Pin v6

- Plandatei: `docs/PLAN_8.0.0_Devenv-Pin_v6.md`, SHA-256 `1c979a7e976ab70748d5d47b6de05339479518da37d543c955619d3fdf4b271a` (geprüft, stimmt mit dem Auftrag überein)
- Vergleichsevidenz: `docs/REVIEW_8.0.0_Devenv-Pin_v4.md`, SHA-256 `b3d2ff4161b0d4b785e0e422fe787e3e1718f2b56b5b0d04655f248f3cf2482f` (geprüft; nicht Maßstab)
- Auftrag: `docs/AUFTRAG_8.0.0_Devenv-Pin_Planreview_v2.md`, SHA-256 `65d5609ee198b961aabc5dea8afcdc45b4cddc1e9020b528a3e2df051e968881` (geprüft)
- Quellenstände: Maker `e1ce957ba09bc526acf0641045b9e55d72410481`; `dev-environment` `e3c436b845e092cd28070dff27ae1fa5dad9d1b3` (0.3.1, Pin) und `72dfb4451456a27b8af9ad3d2e7ffbfbb068665e` (0.4.3), nur `git show`; installierter Hermes-Baum `2e0157dd930767521e3f9ed1a7f61a7b59a0576d`; Codex `0.171.0`; nur lesend
- Datum: 2026-12-11 · Review-Runde 3, Linse: Vertrag (Ticket, Akzeptanzkriterien, frühere CHANGES_REQUESTED)

## Urteil für Max

v6 schließt die beiden Blocker aus v4. N1 ist durch die Regel „ein Schreiber je Eintrag“ entschieden, N3 durch das Fünffeldobjekt mit `engine.context` und ganzem Readback. B1, B2, S3 und N4 sind erledigt; die Grant-Frage ist durch `approvals.mode: off` für die drei Teamprofile entschieden und nativ belegt.

Ein neuer Blocker bleibt. Der Plan setzt `DOCKER_CONTEXT` im Planner-Profil (`plan:19`) und lässt genau diesen Planner den Installer mit `--engine` aufrufen (`plan:20`). Der gepinnte Installer weist aber vor dem Lesen von `--engine` jede ambiente `DOCKER_*`-Variable ab (`scripts/install.py@e3c436b:55-58`). Die im Plan definierte Akzeptanz gilt nur für den Runner. Die Ersteinrichtung ist damit in der vom Plan selbst vorgeschriebenen Umgebung nicht ausführbar. Das ist eine v5-Regression, kein Wiederaufschlag von B1.

Nicht blockierend bleiben N2 (Installations-Autorität in `integrations.md`), N5 (Engine-Helfer), N6 (Codex-Fallback), S1 (TOML-Erhalt), S2/S4 (Testaufruf) sowie die präzisierenden Punkte N7, N8, S5, S6 und S7. Die Produktentscheidungen seit v4 werden nicht angefochten.

## Abgleich der Entscheidungen seit v4

- **Maker veröffentlicht Kontext und Bindung:** Deckt sich. `plan:13` benennt `## Team-Infos`, `Docker-Kontext: <Name>`, die Quelle `confirmed_bindings.team_engine.context`, den Maker als einzigen Schreiber und den Erhalt der Planner-Einträge. `plan:15` benennt den Fünffeld-Export und `Engine-Bindung: <Pfad>`. Die Datei entsteht im Projekt und wird nicht ausgeliefert (`integrations.md:132`).
- **Fünffeldobjekt und `engine.context`:** Deckt sich. `plan:15`, `plan:20` und `plan:44` halten Feld, Form, Schreibweg und Readback zusammen; das entspricht `install.py@e3c436b:76-90,326-327`.
- **Bestehende Launcher über den genehmigten Companion:** Deckt sich. `plan:42-45` behält beide Fälle, `--engine` und `--before`, Erhalt von Projektbefehlen, Diensten und lokalen Anpassungen, keinen Abschluss bei halb angewandtem Update.
- **`approvals.mode: off` für Planner, Coder, Reviewer:** Deckt sich und ist nativ vorhanden. Der Modus ist gültig (`approval/context.py:310-332`), profilweit wirksam (`approval/gate.py:615,1299,1502,1578`); `approvals.deny` und die festen Schranken laufen davor (`approval/floors.py:1-8,27-58`). Operator, Host und Codex bleiben ausgenommen.
- **Keine Wiedereröffnung:** Kein Befund verlangt eine andere Politik. B3 betrifft die Ausführbarkeit der Installer-Schnittstelle, nicht die Zuständigkeitsentscheidung.

## Stand der früheren Befunde

| ID | Stand | Planstellen | Primärquelle |
|---|---|---|---|
| B1 | erledigt | 19, 20, 67 | `scripts/dev-runner.py@e3c436b:160-162,199`; `scripts/install.py@e3c436b:55-58` |
| B2 | erledigt | 58, 60-61 | `coder.SOUL.md.template:26-37`; Codex `0.171.0` (`ShellEnvironmentPolicyTomlRaw`, `set`); `exec resume --help` |
| N1 | erledigt (Entscheidung) | 13 | `setup.md:44`; `planner.SOUL.md.template:73`; `integrations.md:132` |
| N2 | teilweise erledigt | 34, 38, 45 | `integrations.md:135,171`; `setup.md:261`; `update.md:91` |
| N3 | erledigt (Entscheidung) | 15, 20, 44, 67 | `scripts/install.py@e3c436b:76-90,326-327`; `integrations.md:184,197`; `update.md:175` |
| S1 | nicht erledigt | 21 | `integrations.md:84`; Codex `0.171.0` kennt `inherit`, `exclude`, `include_only` |
| S2 | teilweise erledigt | 58, 60 | — |
| S3 | erledigt | 19, 21 | `agent/secret_scope.py:240-282,457-466`; `terminal_backends/env_passthrough.py:118,134-140,169-189` |
| N4 | erledigt | 67 | `scripts/install.py@72dfb44:191,299-301`; `scripts/install.py@e3c436b:338-342` |
| N5 | nicht erledigt | 21, 69 | `skill/references/team_engine.py:134-135,165` |
| N6 | nicht erledigt | 21 | `coder.SOUL.md.template:26-37` |
| S4 | nicht erledigt | 58, 60-61 | `coder.SOUL.md.template:26-37` |

### B1 — Launcher-Aufruf und Rollen-Voreinstellung: erledigt

`plan:19` enthält jetzt die Reihenfolge-Regel: bei vorhandenem Launcher erst nach erfolgreicher Aktualisierung und Rückprüfung, ohne Projektinstallation nach bestätigter Engine und kompatiblem Skill. `plan:20` definiert die Eigenschaft des Ziel-Runners: liest `engine.context`, ruft `docker --context`, akzeptiert gesetztes `DOCKER_CONTEXT`/`DOCKER_CONFIG`, kein Rückfall auf den Docker-Standard. `plan:67` verlangt die entsprechend angepasste Upstream-Fassung. Die Kombination „Voreinstellung gesetzt, alter Launcher installiert“ ist damit ausgeschlossen. Bestätigt.

Der Installer-Pfad ist von dieser Eigenschaft nicht gedeckt; siehe B3.

### B2 — Abnahmetest gegen Profil-Injektion: erledigt

`plan:58` entfernt beide Variablen aus der Elternumgebung des Codex-Binary nach dem Hermes-Passthrough, nicht in der Test-Shell. Das separate Prozess-`HOME` und `CODEX_HOME` tragen die Maker-TOML. Codex `0.171.0` kennt `shell_environment_policy.set` (fünf Binärtreffer) und `exec resume`. Die Injektion über `terminal.env_passthrough` und `scoped_passthrough_additions` ist damit als Quelle ausgeschlossen. Bestätigt, kein Ersatzbefund.

### N1 — Zwei Schreiber in der Projekt-`HERMES.md`: erledigt durch Entscheidung

`plan:13` legt den Maker als einzigen Schreiber der Docker-Zeile fest, lässt den Planner nur seine Board- und Workspace-Einträge pflegen, verlangt beidseitigen Erhalt der jeweils anderen Einträge und begrenzt die Schreibanweisungen in `setup.md` und `planner.SOUL.md.template`. Damit ist die Zwei-Schreiber-Frage auf Entscheidungsebene geschlossen. Die Datei entsteht im Teamprojekt; sie wird nicht aus dem Upstream-Skill kopiert. Bestätigt.

Die Umsetzungsanweisung für den Update-Pfad fehlt; siehe N7.

### N2 — Launcher-Betreuung und Rollen-Grants: teilweise erledigt

Die Grant-Hälfte ist durch die Entscheidung erledigt. `plan:30-34` ersetzt die nachträgliche Einzelgenehmigung durch `approvals.mode: off`, nennt die fünf abzugleichenden Stellen und stellt klar, dass eine fehlende Einzelgenehmigung die Rolle nicht blockiert. Der Grant-Zeitpunkt nach einer Planner-Erstinstallation entfällt damit.

Offen bleibt die zweite Hälfte. `integrations.md:135` lässt „the authorized setup operator“ den Installer auf die Projektwurzel anwenden; `integrations.md:171` spricht weiter von einer „Maker first installation, once separately requested as project work“. `plan:38` und `plan:45` geben die Ersteinrichtung dagegen dem Planner. Diese beiden Stellen sind nicht als abzulösen benannt. Auswirkung: Ein Umsetzer kann die alte Route stehen lassen. Kleinste Korrektur: beide Stellen in die Superseded-Liste aufnehmen.

### N3 — Datenvertrag für den Kontextnamen im `dev.json`: erledigt durch Entscheidung

`plan:15`, `plan:20` und `plan:44` legen jetzt Feld (`engine`), Form (Fünffeldobjekt), Schreibweg (`--engine` des Installers) und Readback (ganzes Objekt gegen `$BINDING`) fest; `engine.context` ist der nichtleere, unveränderte Kontextname. Das deckt sich mit `install.py@e3c436b:76-90` (Merge erhält `engine`) und `:326-327` (Readback vergleicht das Objekt). `plan:67` verlangt, dass die angepasste Upstream-Fassung `engine` erhält. Bestätigt. Der Render-Schritt ist nicht benannt, aber über die Installer-Schnittstelle abgedeckt.

### S1 — `[shell_environment_policy.set]` ergänzen, nicht ersetzen: nicht erledigt

`plan:21` sagt weiter „setzt … zwei Werte“, nicht „ergänzt“. Die Maker-Regel „Preserve unrelated `CODEX_HOME/config.toml` entries“ (`integrations.md:84`) und die vorhandenen Schlüssel `inherit`, `exclude`, `include_only` (Codex `0.171.0`) verlangen den Erhalt. Auswirkung: Ein Überschreiben würde die Umgebungsfilterung des Teams stillschweigend verändern. Kleinste Korrektur: ein Halbsatz „ergänzt die zwei Schlüssel; vorhandene `inherit`/`exclude`/`include_only` bleiben“.

### S2 — Soll-ID-Bestimmung: teilweise erledigt

`plan:58` verlangt die Soll-ID weiter nur „unabhängig über den bekannten Socket dieser Engine“; der Aufruf fehlt. `plan:60` zeigt `docker info --format '{{.ID}}'` nur am Testaufruf. Kleinste Korrektur: `docker --host unix://<Socket> info --format '{{.ID}}'` an `plan:58` ergänzen.

### S3 — „Startkontext der Rollen“: erledigt

`plan:19` benennt Rollen-`.env` plus `terminal.env_passthrough`, `plan:21` die team-eigene `config.toml`. Nativ belegt: `build_profile_secret_scope` liest `<home>/.env` (`agent/secret_scope.py:457-466`), `is_env_passthrough` und `scoped_passthrough_additions` reichen den Namen ins Kind (`terminal_backends/env_passthrough.py:118,134-140,169-189`), `DOCKER_CONTEXT` ist weder global noch launch-only (`agent/secret_scope.py:240-282`) und wird von `terminal_backends/local_env_policy.py` nicht gestrippt. Bestätigt.

### N4 — Installer-Schnittstelle in Defektliste und Ziel: erledigt

`plan:67` nennt jetzt den Defekt von `0.4.3` (entfernt `engine`, Parser nur `--project`/`--rendered`, `install.py@72dfb44:191,299-301`) und die Zielanforderung (`--engine`, beim Update `--before`, `engine` erhalten). Die Schnittstelle steht damit in Defektliste und Ziel. Bestätigt.

### N5 — Der Maker-eigene Engine-Helfer weist die neuen Voreinstellungen ab: nicht erledigt

`team_engine.py:134-135` bricht bei jedem ambienten `DOCKER_HOST`/`DOCKER_CONTEXT`/`DOCKER_CONFIG` ab; `:165` reicht `os.environ` an jeden Helferbefehl durch. `plan:21` setzt `DOCKER_CONTEXT` in die Rollen-`.env`, `plan:69` nennt `team_engine.py` nicht. Bedingt: trifft zu, wenn der Engine-Schritt aus einer Rollen-Umgebung läuft. Kleinste Korrektur: `team_engine.py` in `plan:69` aufnehmen und einen Satz ergänzen, dass der Engine-Schritt ohne die Voreinstellung läuft oder die Sperre auf den Aufrufpfad begrenzt wird.

### N6 — „laut Startrezept“ trifft für den Codex-Fallback nicht zu: nicht erledigt

`coder.SOUL.md.template:26-37` übergibt nur `HOME`, `CODEX_HOME` und `PONYTAIL_DEFAULT_MODE`; `DOCKER_CONTEXT` und `DOCKER_CONFIG` kommen im Start- und Resume-Rezept nicht vor. Der beschriebene Fallback ist so nicht ausführbar. Kleinste Korrektur: „der Coder ergänzt beide Werte im Start- und Resume-Aufruf; die Rollenvorlage wird entsprechend geändert“ (die Vorlage steht in `plan:69`).

### S4 — Den Testaufruf ausführbar hinstellen: nicht erledigt

`plan:58` beschreibt die Entfernung korrekt, `plan:60-61` sagt aber weiter „über das Startrezept des Coders“, und dieses Rezept enthält die Entfernung nicht. Das ist eine Ausführbarkeitslücke, kein Wiederaufschlag von B2. Kleinste Korrektur: den konkreten Aufruf zeigen (`env -u DOCKER_CONTEXT -u DOCKER_CONFIG HOME=… CODEX_HOME=… <codex> exec …`, dasselbe für `exec resume`) und die Abwesenheit **vor** dem Start in der Elternumgebung belegen, nicht in der Codex-Shell — dort setzt die TOML die Werte bewusst.

## Neue Befunde

### B3 — Der Ziel-Installer weist die Umgebung ab, die der Plan dem Planner vorschreibt

- Stelle: `plan:19`, `plan:20`, `plan:67`.
- Beobachtet: `plan:19` setzt `DOCKER_CONTEXT` im Planner-Profil. `plan:20` lässt genau diesen Planner `scripts/install.py --project "$PROJECT" --engine "$BINDING"` aufrufen. Der gepinnte Installer ruft in `read_engine()` zuerst `RUNNER["check_overrides"]()` (`scripts/install.py@e3c436b:55-58`); `check_overrides` bricht bei jedem ambienten `DOCKER_HOST`/`DOCKER_CONTEXT`/`DOCKER_CONFIG` ab (`scripts/dev-runner.py@e3c436b:33,160-162`), und der Runner-`Engine` prüft zusätzlich in `:199`. Die Akzeptanz-Eigenschaft in `plan:20` ist an „Dieser“ = `dev-runner.py` gebunden; `plan:67` nennt für die anzupassende Upstream-Fassung nur `--engine`/`--before` und den `engine`-Schlüssel.
- Auswirkung: Die Ersteinrichtung des Planners endet in der von `plan:19` vorgeschriebenen Umgebung mit „unset Docker target overrides“, bevor `--engine` gelesen wird. Der Update-Test (`plan:52`) läuft als Maker-Schritt in der Operator-Umgebung und deckt den Planner-Pfad nicht ab. v4 ließ den Planner den Namen noch selbst in `dev.json` übernehmen; v5/v6 führen den Installer-Aufruf ein, ohne die Eigenschaft auf ihn auszudehnen — eine v5-Regression.
- Kleinste Korrektur: in `plan:20` und `plan:67` die Eigenschaft auf den Installer-`--engine`-Pfad ausdehnen (ambiente `DOCKER_CONTEXT`/`DOCKER_CONFIG` akzeptieren wie der Runner) oder den Planner-Aufruf mit geleerten Variablen verbindlich machen; den `check_overrides`-Punkt in die Defektliste `plan:67` aufnehmen. Ein Maker-Entwicklungstest der Ersteinrichtung unter der Rollen-Umgebung (oder mit geleerten Variablen) deckt die Lücke; Team-Einrichtung und Team-Update bleiben davon unberührt.

### N7 — Der Update-Pfad der Maker-Zeile ist nicht beauftragt

- Stelle: `plan:13` gegen `setup.md:44`, `planner.SOUL.md.template:73`, `update.md`.
- Beobachtet: `plan:13` verlangt die Zeile bei „Setup und Update“, begrenzt die Schreibanweisungen aber nur in `setup.md` und `planner.SOUL.md.template`. `update.md` enthält heute keinen `HERMES.md`-Bezug, obwohl es in `plan:69` als Einstieg steht. Der Planner-Bereich bleibt unbenannt, während `## Team-Infos` neu gesetzt wird. Außerdem fehlt `setup.md` in der Einstiegsliste `plan:69`.
- Auswirkung: Nach einem Re-Bind oder Update kann die `Docker-Kontext`-Zeile veralten oder bei einem Planner-Edit verloren gehen; die Zwei-Schreiber-Regel hat nur eine definierte Region. Ein Umsetzer, der `plan:69` folgt, findet die Setup-Anweisung nicht in der Liste.
- Kleinste Korrektur: `update.md` in die Anweisungsliste `plan:13` aufnehmen, `setup.md` in `plan:69` ergänzen, beide Regionen benennen und den In-Place-Edit (keine Vollschreibung) für beide festschreiben.

### N8 — Die zurückgestellte Voreinstellung hat keinen definierten Abschlussstatus

- Stelle: `plan:19` gegen `plan:34`.
- Beobachtet: Bei vorhandenem Projekt-Launcher wird die Rollen-Voreinstellung erst nach der Launcher-Aktualisierung aktiviert. Für `approvals.mode` sagt `plan:34` ausdrücklich, dass der Maker den betroffenen Profilschritt als offen meldet; für die Docker-Voreinstellung fehlt die entsprechende Regel.
- Auswirkung: Ein Setup kann „abgeschlossen“ melden, obwohl die Rollen-Voreinstellung noch nicht wirkt; direkte Docker-Aufrufe bleiben bis zum Update auf dem gemeinsamen Standard. Das ist kein neuer Defekt, aber ein stiller Teilzustand.
- Kleinste Korrektur: einen Satz analog `plan:34` ergänzen, dass die Voreinstellung bis zur erfolgreichen Launcher-Aktualisierung als offen gemeldet wird.

### S5 — `approvals.mode: off` ist breiter als „reguläre Befehlsrückfragen“

- Stelle: `plan:32`.
- Beobachtet: Der Modus überspringt nicht nur Befehlsrückfragen, sondern auch plugin-escalierte Tool-Freigaben, `computer_use`, SSH-Config-Schreibgates und `execute_code` (`approval/gate.py:1299,1502,1578`). Für diese Gates werden `single_query_mode`, `unattended_mode` und `cron_mode` dadurch gegenstandslos. Wirksam bleiben die festen Schranken und `approvals.deny` (`approval/floors.py:1-8,27-58`). Die Entscheidung selbst ist nicht zu ändern.
- Auswirkung: Die Beschreibung „profilweiter Modus für reguläre Befehlsrückfragen“ könnte den Freigabeumfang unterschätzen.
- Kleinste Korrektur: einen Satz zur vollen Reichweite und zu den verbleibenden Schranken ergänzen.

### S6 — `--before` trägt Digests, keine Modi

- Stelle: `plan:44`.
- Beobachtet: Der genehmigte Vorzustand wird als `{engine, files, pointers}` übergeben; `files` und `pointers` enthalten nur SHA-256-Werte (`team_engine.py:544-545`; `install.py@e3c436b:225-228,252`). Die Modi stehen im Inventar/Readback des Snapshots, nicht im `--before`-Objekt.
- Auswirkung: Ein Umsetzer, der „Digests und Modi per `--before`“ wörtlich nimmt, erweitert das Schema und bricht den Digest-Vergleich des Installers.
- Kleinste Korrektur: „Digests per `--before`; Modi im genehmigten Snapshot/Readback“ präzisieren.

### S7 — Der dauerhafte Ort der Bindungsdatei fehlt

- Stelle: `plan:15`.
- Beobachtet: `$BINDING` entsteht heute im Engine-Schritt aus `$ENGINE_RESULT` (`integrations.md:159`) und ist kein definiertes Dauergut. `team_engine.read_input` verlangt eine private Datei (`team_engine.py:549-554`). Der Plan verlangt „dauerhaft“ und den absoluten Pfad in `HERMES.md`, nennt aber keinen stabilen Ort.
- Auswirkung: Der Planner kann bei der Ersteinrichtung auf einen verschwundenen Pfad zeigen; die Bindung ist dann nicht reproduzierbar.
- Kleinste Korrektur: einen stabilen Ort außerhalb von Projekt- und Skill-Baum benennen (private Ablage, Modus 0600) und festhalten, dass der Pfad über Sessions hinweg gültig bleibt.

## Verdrahtung, Reihenfolge und native Schranken

- **Verdrahtung:** Rollen-`.env` → Profil-Secret-Scope → `terminal.env_passthrough` → Kindprozess; für dispatcher-gestartete Rollen ergänzt `scoped_passthrough_additions` den Namen aus dem gebundenen Scope. Team-Codex: `CODEX_HOME/config.toml` mit `[shell_environment_policy.set]`. Launcher: `$BINDING` → `install.py --engine` → `dev/dev.json.engine` → `dev-runner.py --context engine.context`. Planner: `HERMES.md` liefert `Docker-Kontext` und `Engine-Bindung`. Das ist schlüssig und nativ belegt; B3 betrifft nur den Installer-Pfad.
- **Reihenfolge:** Engine-Readback → Bindung → `HERMES.md` → Profil-Voreinstellungen; bei bestehendem Launcher erst nach dessen Aktualisierung und Rückprüfung. Die Planner-Ersteinrichtung folgt danach. B3 und N8 sind die beiden offenen Stellen dieser Reihenfolge.
- **Native Schranken:** `approvals.mode` akzeptiert den String `off` (`approval/context.py:310-332`). `off` überspringt die rückholbare Freigabeschicht (`approval/gate.py:615,1299,1502,1578`), aber nicht `approvals.deny`, die Hardline-Sperre, den Sudo-Stdin-Guard oder den Runtime-Self-Delete-Block (`approval/floors.py:1-8`; `approval/gate.py:1368-1390`). Die Aussage in `plan:32` ist damit korrekt. `DOCKER_*` ist nicht blocklistet; `terminal_backends/local_env_policy.py` und `env_passthrough.py` enthalten keinen `DOCKER`-Treffer.
- **Ableitbarkeit ohne Team-Qualifikationstests:** `plan:51` und `plan:53` erzeugen keine Funktions- oder Berichtspflicht für installierte Teams; `plan:52` ist ausdrücklich Maker-Entwicklung. Die Umsetzung und ihre Tests sind daraus ableitbar. B3 ergänzt genau eine Maker-Entwicklungsprüfung für die Planner-Ersteinrichtung; sie ist keine Team-Qualifikation.

## Codex-Start/-Resume und v5/v6-Regressionen

Der Nachweis ist im Ansatz belastbar: Die Entfernung sitzt nach dem Hermes-Passthrough und vor dem Codex-Binary, das separate Prozess-`HOME`/`CODEX_HOME` trägt die Maker-TOML, und Start wie Resume müssen dieselbe Soll-ID liefern. Codex `0.171.0` kennt `shell_environment_policy.set` und `exec resume`; die TOML ist damit die einzige verbleibende Quelle. Offen ist nur die ausführbare Hinstellung (S4); der Negativbeleg gehört in die Elternumgebung, nicht in die Codex-Shell.

v5/v6-Regressionen: B3 (v5: Planner-Installer-Aufruf ohne Akzeptanz-Eigenschaft), N7 und S7 (v5: `HERMES.md`-Updatepfad und Bindungsort), N8 (v5/v6: stiller Teilzustand), S5 (v6: Reichweite des neuen Modus). Keine Regression an B2, S3, den Pin-Fakten oder der Update-Zweiteilung.

## Was gut ist

- Die Verbrauchertabelle ist jetzt ein echter Verdrahtungsvertrag: fünf Verbraucher, je eine Quelle und eine benannte Rückfallregel.
- N3 ist ein vollständiger Datenvertrag, der zum gepinnten Installer passt (Merge erhält `engine`, Readback vergleicht das ganze Objekt).
- N1 ist entschieden; die Datei bleibt projektlokal und wird nicht ausgeliefert.
- Die Freigabeentscheidung ist nativ belegt, profilweit umgesetzt und sauber begrenzt: drei Teamprofile, nicht Operator/Host/Codex; feste Schranken und `deny` bleiben.
- Der Update-Abschnitt behält beide Fälle, den Erhalt lokaler Anpassungen und den Regressionstest; die Testzuständigkeiten bleiben getrennt.
- Der Pin-Abschnitt nennt die Defekte von `0.4.3` und die Zielanforderungen exakt.

## Grenzen

- Kein Lauf: kein Codex-Start oder -Resume, kein Docker, kein Installer, keine Teams, Profile oder Installationen berührt; keine privaten Profildaten gelesen.
- Gelesen wurden Plan, Review v4, Auftrag, Handoff, Maker-Baum bei `e1ce957`, die Upstream-Objekte bei `e3c436b` und `72dfb44` über `git show`, der installierte Hermes-Baum bei `2e0157dd93` und Codex `0.171.0` (Strings und `--help`).
- Der Docker-Vorversuch (`plan:28`) ist berichtete Evidenz; ein Protokoll liegt in `docs/` nicht vor und wurde nicht nachgestellt.
- Die Wirkung von `[shell_environment_policy.set]` auf die von Codex gestartete Shell ist am Binary belegt, nicht durch einen Lauf.
- Der Ziel-Commit steht noch nicht fest; die angepasste Upstream-Fassung ist nicht prüfbar.
- Die Einzelbewertung der Pakettests bleibt laut Plan offen und ist nicht Vorbedingung.
- Keine Änderung an Plan, Code, Profilen, Memory oder Skills; keine Commits, Dienste oder Folgeaufgaben.
