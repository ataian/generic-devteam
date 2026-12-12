CHANGES_REQUESTED

# Review · Plan 8.0.0 Devenv-Pin v4

- Plandatei: `docs/PLAN_8.0.0_Devenv-Pin_v4.md`
- SHA-256 geprüft: `9d3a92570b95afc6fb9c8560e82fe6e0beb85c8fd19a4e62e7e9bba2d499389a` (stimmt mit dem Auftrag überein)
- Vergleichsgrundlage: `docs/REVIEW_8.0.0_Devenv-Pin_v3.md`, SHA-256 `71b9c9e116117d8fda766db54b9bf1d2c4726380d34afa7a7eb6464f41da1f5e` (geprüft)
- Früherer Auftrag: `docs/AUFTRAG_8.0.0_Devenv-Pin_Planreview_v1.md`, SHA-256 `0c4ceb2dcfa3c493c36c58f757d53814385554d6b4231c1c31177e91ade802a5` (geprüft; durch den heutigen Auftrag ersetzt, nicht mehr Maßstab)
- Quellenstände: Maker `e1ce957ba09bc526acf0641045b9e55d72410481`; `dev-environment` `e3c436b845e092cd28070dff27ae1fa5dad9d1b3` (0.3.1, Pin) und `72dfb4451456a27b8af9ad3d2e7ffbfbb068665e` (0.4.3), nur `git show`; lokaler Hermes-Baum und Codex-Binary `0.171.0` lesend
- Datum: 2026-12-11 · Review-Runde 2, Linse: Ausführung, soweit ohne Lauf möglich — jede Behauptung an der Primärquelle nachgeprüft, kein Lauf

## Urteil für Max

v4 ist in der Sache deutlich weiter. Der Update-Ablauf beschreibt jetzt das bestätigte Bild: bei bestehender Projektinstallation aktualisiert der genehmigte Companion die ausgelieferten Skripte, Projektbefehle, Dienste und lokale Anpassungen bleiben, ein halb angewandtes Update gilt nicht als abgeschlossen; die Ersteinrichtung bleibt beim Planner. Der Codex-Test trennt die TOML-Konfiguration tatsächlich von der Profil-Injektion — B2 und S3 sind geschlossen, und ich habe dafür keinen Ersatzbefund erfunden.

Zwei Punkte aus v3 sind unverändert offen und blockieren: die Projekt-`HERMES.md` hat weiter zwei Schreiber (N1), und der Datenvertrag für den Kontextnamen im `dev.json` fehlt weiter (N3). N3 wiegt jetzt schwerer als in v3, weil der Plan den Kontext über `dev.json` in den Launcher geben will, während der Ziel-Upstream `engine` aus `dev.json` entfernt und die Installation nur noch aus der aufrufenden Docker-Umgebung ableitet.

B1 ist nur zur Hälfte erledigt: die Reihenfolge-Regel steht („erst wirksam, wenn der installierte Launcher sie unterstützt“), aber „unterstützt“ ist nicht definiert, und die Rollen-Voreinstellung in Zeile 17 bleibt unbedingt formuliert, während Zeile 59 beim Pin `0.3.1` bleibt. Damit ist die Kombination „Voreinstellung gesetzt, alter Launcher installiert“ weiter möglich; genau sie bricht den Launcher.

Dazu vier neue Befunde, keiner davon blockierend. Zwei sind für die Umsetzung sicherheitsrelevant: die 0.4.3-Defektliste lässt die Installer-Schnittstelle weg, über die Genehmigung, Vorzustand und lokale Anpassungen geschützt werden (N4), und der Maker-eigene Engine-Helfer weist genau die Variablen ab, die der Plan als Voreinstellung setzt (N5).

## Abgleich mit den Vorgaben aus dem Gespräch

- **Ersteinrichtung beim Planner:** Deckt sich. `plan:37` (Maker legt keine Projektumgebung an) plus `plan:30` (Planner richtet auf Projektauftrag ein) trifft `skill/templates/roles/planner.SOUL.md.template:45`, das den Planner bereits den Installer auf die Projektwurzel anwenden lässt.
- **Bestehende Installation, genehmigter Companion bleibt:** Deckt sich in der Substanz. `plan:36` entspricht `skill/references/integrations.md:177-201` (Vorzustand, Digests, Modi, Backup, gestagte Vorprüfung, Readback, lokale Anpassungen) und `skill/references/update.md:170-175`. Reihenfolge und Fehlerfall sind richtig beschrieben: erst Skill-Auslieferung, dann Skripte über den Installer, bei Staging-Fehler bleibt der alte Stand, Wiederaufnahme desselben Schritts.
- **Codex-Start und -Resume isolieren die TOML:** Ja. Die Entfernung erfolgt an der richtigen Stelle, nämlich aus der Elternumgebung des Codex-Binary nach dem Passthrough (`plan:50`), nicht in der Test-Shell. Das separate Prozess-`HOME` schließt die Login-Shell als Quelle aus, die Maker-TOML bleibt die einzige verbleibende Quelle.
- **Produktqualifikation gehört zur Maker-Entwicklung:** Deckt sich (`plan:43-46`), einschließlich der offenen Einzelbewertung der Pakettests ohne pauschale Streichung.

## Stand der früheren Befunde

| ID | Stand | v4-Fundstelle | Primärquelle |
|---|---|---|---|
| B1 | teilweise erledigt | 17, 18, 36, 44, 59 | `scripts/dev-runner.py@e3c436b:160-162,199`; `scripts/dev.sh@e3c436b:5`; `scripts/dev-runner.py@72dfb44` (kein `Engine`, kein `--context`) |
| B2 | erledigt | 50, 52-53 | `terminal_backends/env_passthrough.py:118,134-140,169-187`; Codex `0.171.0` (`ShellEnvironmentPolicyTomlRaw`) |
| N1 | nicht erledigt | 13 | `skill/references/setup.md:44`; `skill/templates/roles/planner.SOUL.md.template:73`; `skill/references/integrations.md:132` |
| N2 | teilweise erledigt | 30, 36, 37 | `planner.SOUL.md.template:45`; `integrations.md:136,171`; `setup.md:139-145`; `update.md:91` |
| N3 | nicht erledigt | 18, 59 | `scripts/install.py@72dfb44:191,299-300`; `integrations.md:184,197`; `update.md:175`; `skill/templates/setup-record.md:27` |
| S1 | nicht erledigt | 19 | `integrations.md:84`; Codex `0.171.0` kennt `inherit`, `exclude`, `include_only` |
| S2 | teilweise erledigt | 50, 52 | — |
| S3 | erledigt | 13, 17, 19 | `coder.SOUL.md.template:26-37` |

### B1 — Launcher-Aufruf und Rollen-Voreinstellung: teilweise erledigt

v4 nennt die Abhängigkeit jetzt ausdrücklich (`plan:36`, letzter Satz) und verlangt den passenden Regressionstest: den installierten Launcher unter den neuen Rollen-Voreinstellungen aufrufen, Projektbefehl muss weiter funktionieren und auf der Team-Engine laufen (`plan:44`). Das ist der richtige Ort, und dieser Test würde die Kombination aus v3 auch tatsächlich rot machen.

Offen bleibt die Eigenschaft selbst. Der gepinnte Runner bricht vor jeder Kontextauflösung ab, sobald `DOCKER_HOST`, `DOCKER_CONTEXT` oder `DOCKER_CONFIG` in der Umgebung steht (`check_overrides()`, `scripts/dev-runner.py@e3c436b:160-162`, erste Anweisung in `Engine.__init__`, `:199`); `dev.sh` reicht die Umgebung unverändert weiter (`:5`). „Unterstützt“ ist damit nicht definiert: der Plan sagt nirgends, dass die anzupassende Upstream-Fassung diese Abweisung fallen lässt und den Kontext aus `dev.json` mit `--context` wählt. Zeile 18 fordert nur die ausdrückliche Kontextwahl; sie allein hilft nicht, weil die Abweisung davor greift. Gleichzeitig bleibt Zeile 17 unbedingt („Der Maker setzt … “), während Zeile 59 beim Pin `0.3.1` bleibt — ein Umsetzer kann die Voreinstellung also schreiben, bevor irgendein installierter Launcher sie verträgt, und macht damit bestehende Launcher unbrauchbar. Auswirkung: blockiert die Umsetzung, nicht Max' Entscheidung; der Update-Test fängt den Fehler erst nach der Implementierung. Kleinste Korrektur: in Zeile 59 eine Eigenschaft statt eines Namens nennen („weist ambiente `DOCKER_*`-Overrides nicht mehr ab und wählt den Kontext aus `dev.json` mit `--context`“) und in Zeile 17 einen Halbsatz, dass die Voreinstellung je Team erst mit einem solchen Launcher geschrieben wird.

### B2 — Abnahmetest gegen Profil-Injektion: erledigt

Die Injektion läuft über den deklarierten Namen im Profil-Secret-Scope: `is_env_passthrough` (`env_passthrough.py:134-140`) zusammen mit `scoped_passthrough_additions` (`:169-187`) ergänzt den Namen im Kindprozess, auch wenn die aufrufende Shell ihn nicht führt; die Konfigurationsliste kommt aus `cfg_get(..., "terminal", "env_passthrough")` (`:118`). Genau diese Quelle schneidet v4 mit der Entfernung aus der Elternumgebung des Codex-Binary ab (`plan:50`), nicht mit einem „unset“ in der Test-Shell. Das separate Prozess-`HOME` und `CODEX_HOME` (`coder.SOUL.md.template:26-37`) tragen die Maker-TOML, und Codex `0.171.0` kennt `shell_environment_policy.set` (fünf Treffer im Binary, `ShellEnvironmentPolicyTomlRaw`). Der Test kann damit nicht mehr durch die fehlende Konfiguration grün werden. Bestätigt, kein Ersatzbefund.

### N1 — Zwei Schreiber in der Projekt-`HERMES.md`: nicht erledigt

Der Satz ist wortgleich aus v1/v2/v3 übernommen (`plan:13`, „bei den Team-Infos neben den Mattermost-Kanälen“). Die aktive Anweisung weist die Datei dem Planner zu (`setup.md:44`, `planner.SOUL.md.template:73`: „It is yours … rewrite it whenever they differ“), und der Maker liefert `HERMES.md` ausdrücklich nicht aus (`integrations.md:132`). Die genannte Struktur hat in den Maker-Vorlagen weiter keine Quelle; Team- und Kanalangaben liegen im privaten Setup-Record (`setup.md:32`). Auswirkung: Der Planner schreibt die Datei bei jedem Binding-Abgleich neu und kann die Kontextzeile verlieren; umgekehrt überschreibt der Maker eine Planner-Datei. Kleinste Korrektur: einen Schreiber festlegen — naheliegend: der Maker hält den Namen im verifizierten `confirmed_bindings.team_engine.context`, der Planner schreibt ihn in die `HERMES.md`, wie er es heute schon tut — und Form und Stelle der Zeile benennen.

### N2 — Launcher-Betreuung und Rollen-Grants: teilweise erledigt

Die Update-Seite ist jetzt geklärt und deckt sich mit `integrations.md:136` (der gemeinsame Maker-Grant-Vorgang ersetzt die Grant-Anweisungen des gepinnten Installers) und `update.md:91,313` (bei jedem Update, eine Rolle erweitert ihre eigene Liste nicht). Offen bleiben zwei Dinge aus Prüffrage 1.

Erstens ist keine der widersprechenden Stellen als abzulösen benannt. `integrations.md:171` spricht weiter von einer „Maker first installation, once separately requested as project work“, während der Planner laut `planner.SOUL.md.template:45` und `plan:37` selbst installiert. Zweitens fehlt der Grant-Zeitpunkt nach einer Planner-Erstinstallation: `setup.md:139-145` setzt die Launcher-Einträge nur bei bestätigtem `DEV_PROJECT_STATE=installed` und überspringt sie bei fehlender Installation. Installiert der Planner später, hat keine Rolle den Eintrag, bis ein Maker-Update ihn nachzieht — die Funktionsprüfung des Installers (`references/install.md@72dfb44`, „Functional check“: `dev.sh preflight`, `build`, `check`, `test`) läuft dann in eine Freigabe oder ins Nichts. Auswirkung: Der bestätigte Planner-Weg ist so nicht ausführbar. Kleinste Korrektur: `integrations.md:171` umschreiben und im Plan festlegen, wer die Launcher-Grants nach einer Planner-Installation setzt (Maker beim nächsten Update oder ein benannter Grant-Schritt danach).

### N3 — Datenvertrag für den Kontextnamen im `dev.json`: nicht erledigt

`plan:18` verlangt, dass der Planner den Namen „einmal in `dev/dev.json`“ übernimmt, und der Runner ihn mit `--context` verwendet. Feldname, Form, Schreibweg und Readback fehlen weiterhin. Der Ziel-Upstream entfernt genau dieses Feld: `install.py@72dfb44:191` wirft `engine`, `package_test` und `test_services` aus `dev.json`, und der Parser kennt nur noch `--project` und `--rendered` (`:299-300`). Gleichzeitig hängen vier Maker-Zusagen an der heutigen Form: der Launcher-Snapshot erfasst „the exact prior `engine`“ (`integrations.md:184`), der Readback vergleicht `c["engine"] == b` (`:197`), der Update-Schritt verlangt „the installed `dev.json` binding“ (`update.md:175`), und nur die fünf Bindungsfelder gehen an den Installer (`setup-record.md:27`). Auswirkung: Die Schnittstelle zwischen Planner, Maker und Upstream ist offen; bei einer Umsetzung nach dem heutigen Text bricht der Readback, und niemand weiß, welchen Schlüssel der Planner schreiben soll. Kleinste Korrektur: Feld und Form benennen (z. B. `context: <Name>`), den Schreibweg (Render-Schritt `dev/dev.json`, `references/install.md@72dfb44`, „Render“ 1) und die Readback-Regel; dabei entscheiden, ob `engine` als Fünffeldbindung bleibt oder durch `context` ersetzt wird, und die vier Maker-Stellen mitziehen. Technisch tragfähig ist beides: der Installer übernimmt ein vorhandenes `dev.json` als Basis und entfernt nur die drei Altkeys (`:188-191`), ein `context`-Feld überlebt also den Merge.

### S1 — `[shell_environment_policy.set]` ergänzen, nicht ersetzen: nicht erledigt

`plan:19` sagt „setzt … unter `[shell_environment_policy.set]` zwei Werte“, nicht, dass eine vorhandene Tabelle mit `inherit`, `exclude` oder `include_only` erhalten bleibt. Die Maker-Regel „Preserve unrelated `CODEX_HOME/config.toml` entries“ (`integrations.md:84`) verlangt das, und Codex `0.171.0` führt diese Schlüssel tatsächlich. Auswirkung: Ein Überschreiben würde die Umgebungsfilterung des Teams stillschweigend verändern. Kleinste Korrektur: ein Halbsatz „ergänzt die zwei Schlüssel; vorhandene `inherit`/`exclude`/`include_only` bleiben“.

### S2 — Soll-ID-Bestimmung: teilweise erledigt

`plan:50` verlangt weiter nur „unabhängig über den bekannten Socket dieser Engine“; der Aufruf fehlt. Das Format `--format '{{.ID}}'` steht inzwischen am Testaufruf (`plan:52`), nicht an der Sollwert-Ermittlung. Kleinste Korrektur: `docker --host unix://<Socket> info --format '{{.ID}}'` an Zeile 50 ergänzen.

### S3 — „Startkontext der Rollen“: erledigt

Der Mechanismus ist jetzt benannt: Rollen über `.env` plus `terminal.env_passthrough` (`plan:17`), Team-Codex über die team-eigene `config.toml` (`plan:19`). Zeile 13 ist damit keine offene Forderung mehr. Bestätigt.

## Neue Befunde

### N4 — Die Installer-Schnittstelle fehlt in der Defektliste und als Zielanforderung

- Stelle: `plan:59` (Defekte von `0.4.3`), `plan:36` (Update über „dessen Installer“).
- Beobachtet: `0.4.3` entfernt nicht nur `engine` aus `dev.json`, sondern die gesamte Aufrufschnittstelle: der Parser akzeptiert nur `--project` und `--rendered` (`scripts/install.py@72dfb44:299-300`), während `0.3.1` `--engine`, `--context`, `--builder` und `--before` kennt (`:338-342`) und der Maker beide Formen benutzt (`integrations.md:174,187`; `update.md:175`).
- Auswirkung: Ohne `--engine`/`--before` verliert der genehmigte Companion genau die Prüfungen, die `integrations.md:184-201` und `update.md:175` verlangen: genehmigter Vorzustand, Digests und Modi, Schutz lokaler Anpassungen, Readback der Bindung. `plan:36` beschreibt das Ziel („vor dem Ersetzen abgeglichen“), nennt aber nicht, dass die Schnittstelle dafür wiederhergestellt werden muss; `plan:59` listet den Punkt nicht.
- Kleinste Korrektur: einen Satz in Zeile 59, dass die angepasste Fassung die Installer-Schnittstelle für bestehende Installationen (Bindung plus genehmigter Vorzustand) behalten muss; `integrations.md:171` („A pin without this interface leaves the launcher step pending“) bleibt sonst die einzige Stelle, die das sagt.

### N5 — Der Maker-eigene Engine-Helfer weist die neuen Voreinstellungen ab

- Stelle: `plan:17` gegen `skill/references/team_engine.py:134-135`.
- Beobachtet: Der Helfer bricht ab, sobald eine der Variablen `DOCKER_HOST`, `DOCKER_CONTEXT`, `DOCKER_CONFIG` und weitere in `os.environ` stehen („unset Docker target overrides“). Die Sperre ist tragend, weil jeder Helferaufruf die ambienten Variablen durchreicht (`:165`, `env=os.environ | …`) und darunter `docker context create` (`:514`) sowie die Builder-Prüfung (`:229`) laufen.
- Auswirkung: Läuft der Engine-Schritt aus einer Umgebung, die die neue Voreinstellung trägt — etwa eine Nachprüfung aus einem Rollenprofil —, endet er vor jedem Readback. `update.md:175` verlangt den Live-Readback bei jedem Update. Bedingt: trifft nur zu, wenn der Schritt aus einer solchen Umgebung gestartet wird.
- Kleinste Korrektur: ein Satz im Plan, dass der Engine-Schritt ohne die Voreinstellung läuft oder die Sperre im selben Changeset auf den Aufrufpfad begrenzt wird; `team_engine.py` in die Einstiegsliste (`plan:61`) aufnehmen.

### N6 — „laut Startrezept“ trifft für den Codex-Fallback nicht zu

- Stelle: `plan:19`, letzter Satz.
- Beobachtet: Start und Resume übergeben nur `HOME`, `CODEX_HOME` und `PONYTAIL_DEFAULT_MODE` (`coder.SOUL.md.template:26-37`); `DOCKER_CONTEXT` und `DOCKER_CONFIG` kommen dort nicht vor, und im gesamten Maker-Baum existiert außer der Sperre in `team_engine.py` kein `DOCKER_*`-Bezug.
- Auswirkung: Der beschriebene Fallback ist so nicht ausführbar; die notwendige Änderung an der Rollenvorlage ist nicht beauftragt und fehlt in der Einstiegsliste.
- Kleinste Korrektur: „der Coder ergänzt beide Werte im Start- und Resume-Aufruf; die Rollenvorlage wird entsprechend geändert“.

### S4 — Den Testaufruf ausführbar hinstellen (kein Wiederaufschlag von B2)

Die Regel in `plan:50` ist richtig, aber `plan:52` sagt „über das Startrezept des Coders … starten“, und dieses Rezept enthält die Entfernung nicht (`coder.SOUL.md.template:26`). Ein wörtlicher Testlauf nach Zeile 52 wäre wieder injektionsanfällig — genau der Zustand, den B2 beschreibt. Kleinste Korrektur: den konkreten Aufruf zeigen (`env -u DOCKER_CONTEXT -u DOCKER_CONFIG HOME=… CODEX_HOME=… <codex> exec …` und dasselbe für `exec resume`) und in der von Codex gestarteten Shell die Abwesenheit belegen (`env | grep '^DOCKER_'`). Das ist eine Ausführbarkeitslücke, kein offener Befund gegen die Regel.

## Was gut ist

- Der Update-Abschnitt ist jetzt eine belastbare Beschreibung: zwei Fälle, Reihenfolge, Erhalt von Projektbefehlen, Diensten und lokalen Anpassungen, kein Abschluss bei halb angewandtem Update, und die ausdrückliche Abhängigkeit der neuen Voreinstellungen vom installierten Launcher.
- Der Update-Test (`plan:44`) prüft genau die Kombination, die v3 als B1 offen hatte — installierter Launcher unter neuen Rollen-Voreinstellungen —, und trennt die beiden Testprojekte sauber (mit/ohne Dev-Umgebung).
- Die Trennung „Engine-Auswahl ist keine Werkzeugwahl“ (`plan:24`) bleibt korrekt: der Compose-Dienst heißt `tools` (`scripts/install.py@72dfb44:59`), und `DOCKER_CONTEXT` wählt nur den Daemon.
- Die Zuständigkeiten für Tests (`plan:43-46`) decken sich mit dem Handoff und lassen die Paketprüfungen einzeln bewerten, statt sie pauschal zu streichen.
- Der Pin-Abschnitt nennt die richtigen Fakten: `manifest.json:438-459` pinnt `e3c436b`; `0.4.3` entfernt `engine` (`install.py@72dfb44:191`), wählt keinen Kontext und behält verbindliche Funktionschecks (`SKILL.md@72dfb44:16`, `references/install.md@72dfb44`, „Functional check“).

## Grenzen

- Kein Lauf: kein Codex-Start oder -Resume, kein Docker, kein Installer, keine Teams, Profile oder Installationen berührt. Gelesen wurden Plan, Review v3, früherer Auftrag, Handoff, Maker-Baum bei `e1ce957` und die Upstream-Objekte bei `e3c436b` und `72dfb44` über `git show`.
- Die Unterstützung von `[shell_environment_policy.set]` ist am Binary `0.171.0` über Zeichenketten (`ShellEnvironmentPolicyTomlRaw`, `set`) belegt, nicht durch einen Lauf; die Wirkung auf die von Codex gestartete Shell bleibt bis zum Test in `plan:52` unbelegt.
- Der Docker-Vorversuch (`plan:26`) ist berichtete Evidenz; ein Protokoll dazu liegt in `docs/` nicht vor und wurde nicht nachgestellt.
- Die Aussage „der Runner weist Overrides ab“ ist am Quelltext von `0.3.1` belegt, nicht erneut ausgeführt; v3 hatte sie ausgeführt, das Ergebnis deckt sich mit `check_overrides()`.
- Nicht bewertet und laut Auftrag nicht Vorbedingung: der Ziel-Commit, die Einzelbewertung der Pakettests, Renovierungsbedarf an `dev/references/test_update_team.py`, `test_dev_environment.py`, `test_team_engine.py`.
