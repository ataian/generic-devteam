# PLAN 9.0.0 — Maker entschlacken (Fassung v8)

Datum: 2026-12-06 · Bezugsstand: Commit `f04eca4` (Produkt- und Werkstattbaum unverändert) ·
Vorgänger: `docs/PLAN_9.0.0_Maker-Entschlackung_v7.md`, SHA-256 `3252f000676f8629f4229ee22b6568be8fa9ad973d46e47be98c7b8cfb64153f` ·
Status: Entwurf, nicht freigegeben

> Chain: v8 ist v7 plus den Befund `B18` aus `REVIEW_9.0.0_Maker-Entschlackung_v7.md`
> (`5e674e708a043aad74d49b8dbb59d069e60c0ff6b45047c0d5702a0258385623`), Urteil `CHANGES_REQUESTED`. v7 war v6 plus `REVIEW_..._v6.md`
> (`c1dbd33fddc5292ceaa96d2bb500a87fda43b621784417dcdfb5f5511d49a066`); v6 war v5 plus
> `REVIEW_..._v5.md` (`e1f305bf2694a789c5f435fe067bbabd977a85f89928d87ee05f7d2259b22adf`); v5 war v4 plus
> `REVIEW_..._v4.md` (`2d90f08a173d4090baeaf571a00c4eb980b19c5f1ff717884f916402fc0cdb18`); v4 war v3
> minus neun seiner zehn Streichkandidaten mit den Entscheidungen des Auftraggebers in §13; v3 war v2
> plus `REVIEW_..._v2.md` (`6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`), v2 war
> v1 plus `REVIEW_..._v1.md` (`c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`).
> Jedes Urteil gilt für die Fassung, die es prüfte, nicht für diese.

## 1. Ziel

Wörtlich vom Auftraggeber, 2026-12-06:

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Die Dreiteilung `docs/`, `dev/`, `skill/` (8.0.0) ist erledigter Schritt, nicht Gegenstand dieses Plans.

## 2. Zwei Ebenen

Der Plan gehört zur **Maker-Entwicklung**: er ändert Werkstattprüfungen unter `dev/`, kein Byte des
ausgelieferten Skills. Die Anforderungen I1–U2 beschreiben dagegen **Maker-Betrieb**, also was der Skill
an einem Team tut. Beides wird hier getrennt geführt, weil ein Entwicklungstest im Wegwerf-Verzeichnis
keine Handlung am echten Team belegt.

## 3. Was das Ziel prüfbar verlangt — und wer den Teil trägt

Der Reviewer hat in v1 zu Recht beanstandet, dass der Plan „Installieren" mit Baseline-Erfassung
verwechselt hat. Die Rollen sind getrennt:

- **Hermes** legt Profile an und führt sie im nativen Register.
- **Der Agent** folgt dem geführten Rezept in `skill/references/setup.md`, liefert Dateien und Settings
  aus und führt die Readbacks aus.
- **Der Bediener** erteilt die Freigaben. Sie sind menschliche Entscheidungen, keine technischen Werte.
- **Der Maker** (der Code) prüft die Bindung, berechnet die Soll-Ausgabe, erfasst die Baseline, plant und
  wendet Updates an und legt Zusatzentscheidungen vor. Beim frischen `init` prüft er die bereits
  gelieferten eigenen Soll-Dateien und die gespeicherte Team-Codex-Konfiguration
  (`skill/references/update_team.py:420-439,442-489`); das native Profilregister, die
  Upstream-Auslieferung und effektive Ladezustände prüft er nicht.

**I1 — 3 Profile anlegen.** Ausführbar geprüft ist, was der Helper über übergebene Bindungen entscheidet:
ID-Drift gegen den Setup-Datensatz, doppelte Homes, Hardlink und Symlink, Bereichskollision und die
Verarbeitung gelieferter Homes (`dev/references/test_update_team.py:1158-1163,1202-1218,1245-1251,1268-1275,1309-1313`).
Der Code verlangt zusätzlich ein kanonisches Home mit eigener UID
(`skill/references/update_team.py:300-302`); dieses Eigentum deckt **kein Test**, und unzureichende
Home-Rechte prüft niemand. Ob ein Home zu einem nativen Fremdprofil gehört, ist durch die Suite ebenfalls
nicht belegt — gleiche UID beweist keine Teamzugehörigkeit. Diesen Readback trägt der Agent
(`setup.md:48-51,82-105,428-434`). Die Umsetzung beginnt erst nach Freigabe (§10, Schritt 0).

**I2 — Skills installieren.** Ausführbar geprüft: Rollenmatrix und Soll-Baum je Rolle, Dateimenge und
Bytes der eigenen Bäume (`test_update_team.py:582`), die Inventare der eigenen Skills samt Planner-Ziel
und erreichbaren Referenzen (`test_brownfield_planning.py:32,40`) sowie Pins und Aufrufverträge
(`test_render_reasoning.py:268,291,308,338,345,364`). Nicht durch diese Suite belegt: ob die
installierten Upstream-Bytes dem Pin entsprechen und ob Hermes sie nativ auflöst — das sind Readbacks des
ausführenden Agenten (`setup.md:307,318-321,349-353,374-381`; `verification.md:19-25`). Die
Upstream-Zuordnung enthält zwei zulässige Analysezweige; geliefert wird der bestätigte.

**I3 — Settings machen.** Maker-Anteil: Renderwerte (Feldmengen, fehlende oder ungültige Werte, absolute
Pfade, Substitution ohne fremde Byteänderung) und das Freigabe-Rezept gegen eine Fake-CLI (Rollenwahl,
Merge, Abbruch, Readback). Beweisgrenze: Provider, Modelle und Reasoning setzt der Agent nativ nach
Rezept; das ist nicht Teil der Suite.

**U1 — Update gleicht Templates und Upstream-Skills ab.** Der Helper erzeugt die Vorschau, weist
Abweichungen aus, prüft Drift und übernimmt die ihm übergebenen `--absorb`-IDs; er beurteilt weder den
Inhalt noch die Frage, ob der Bediener diese IDs tatsächlich freigegeben hat
(`update_team.py:852-862,979-997,1021-1048`). Geprüft sind Vorschau und Drift (`test_update_team.py:870`)
sowie die Verweigerung bei spätem lokalem Editieren (`:1123-1135`). Der Companion-Abgleich bei gleichem
Maker-Stand bleibt Agentenarbeit nach Rezept (`update.md:138-166`) und ist nicht durch Tests gedeckt
(§11).

**U2 — Eigen hinzugefügtes prüfen.** Der Helper liefert je lokalem Zusatz ID, Text und Einfügeposition
und bei ersetzten Absätzen beide Texte (`update_team.py:852-862`; `update.md:112,121`). Der Agent legt
Verluste und Zusatzkandidaten dem Bediener vor, der Bediener entscheidet, der Helper validiert und
übernimmt. Geprüft sind Ausweis und Übernahme (`test_update_team.py:258-328`) sowie
Entscheidungs- und Review-Eingaben mit schreibfreiem `skip` (`:807-822`). Lokale Zusätze in gepinnten
Upstream-Bäumen folgen demselben Rezept wie U1.

## 4. Ist-Stand

Statisch gezählt am Bezugsstand: **106 `def test_`-Methoden in 14 Modulen** unter `dev/references/`.
Ein Lauf auf `f04eca4` meldete „106 Tests, 350,615 s, OK (skipped=1)"; das ist eine **Autorenangabe** aus
`/tmp/suite5.log`, hier nicht erneut gemessen.

Verteilung: `test_update_team.py` 42, `test_render_reasoning.py` 21, `test_triage_recovery.py` 8,
`test_build_evidence.py` 7, `test_team_engine.py` 6, `test_dev_environment.py` 4, `test_retro.py` 3,
`test_diagnosing_bugs.py` 3, `test_brownfield_planning.py` 3, `test_prototype.py` 2,
`test_devteam_cleanup.py` 2, `test_delivery_residue.py` 2, `test_bound_recovery.py` 2,
`test_review_investigation.py` 1.

## 5. Grenze

Prüfgegenstand ist die **Maker-Entwicklung**: was der Maker an einem Team technisch vorbereitet und
prüft — Bindung der drei Profile, Zuordnung und Auslieferungsinventar der Skills, Renderwerte und das
Freigabe-Rezept, Update-Abgleich und Zusatzentscheidung. Native Settings setzt der Agent (§3 I3).

Entfernbar sind zwei Dinge: Verhalten **nach** der Installation im laufenden Team (Kanban-Recovery) und
die Verweisprüfung der Autorenregel in den Werkstattdokumenten.

**Entscheidung des Auftraggebers vom 2026-12-06:** Von diesen zwei entfernbaren Bereichen wird nur einer
angetastet. Die acht Recovery-Tests bleiben, weil sie das mitgelieferte
`skill/skills/brownfield-feature-planning/scripts/recover_triage.py` absichern. Die Textobergrenze bleibt
mit ihrer Prüfung, weil sie den Platz sichert, den spätere Lernungen der Devteams im Paket brauchen.
Entfernt wird allein die Verweisprüfung `test_authoring_contract_is_project_owned` samt ihrem ungenutzten
`checkout`-Zweig.

**Korrektur gegenüber v1:** v1 hat 53 Methoden als „Skill-Inhaltsprüfungen" gestrichen. Das war falsch.
Die Module prüfen überwiegend Maker-eigene Entscheidungen: Lieferinventar, Rollenzuordnung, Pins,
Identität, Binder, Companion und Freigaben (Review B2, B3, B5). Sie bleiben.

## 6. Zuordnung nach Prüfgegenstand

| Prüfgegenstand | Methoden | Entscheidung |
|---|---|---|
| Update-Helper (Plan/Apply/Absorb, Drift, Rollback, Settings, Zustände) | `test_update_team.py` (42) | bleibt, unverändert |
| Paketgrenze | `test_delivery_residue.py` (2) | bleibt |
| Render-Settings der Rollen | `test_render_reasoning.py`: `role_fields_and_manifest_match`, `missing_reasoning_values_are_rejected`, `codex_path_fields_are_required_and_absolute`, `rendered_codex_command_preserves_paths_arguments_and_stdin`, `reasoning_values_cannot_inject_cli_or_instructions`, `planner_renders_confirmed_workspace_and_separate_repository_roots`, `wait_window_matches_the_configured_terminal_timeout`, `native_tokens_are_not_fixed_to_one_provider`, `nonplaceholder_bytes_preserved` (9) | bleibt |
| Liefergrenze der Autorentexte (Export ohne Autorenstandard, Team-Codex-Anweisung im Manifest) | `test_manifest_export_contains_authoring_and_codex_texts` (1) | bleibt |
| Rollenziele, Renderer/Legacy-Baseline, Aufrufvertrag, Inventar, Upstream-Pin, Plugin-Rezept | `test_render_reasoning.py`: `new_role_templates_carry_no_demonstration_password_field` und `historical_demo_password_render_keeps_literal_semantics` (Renderer und Legacy-Baseline, `:95-115`), `rendered_codex_resume_uses_recorded_session_and_followup_prompt` (ausgelieferter Aufrufvertrag gegen einen Recorder, `:159-187`), `voltagent_source_contract_is_pinned_and_unchanged` (Pin-Vertrag, `:189-195`), `default_equipment_retains_other_roles_and_sdlc`, `owned_retro_delivery_and_source_anchor`, `original_domain_tree_is_planner_only_in_existing_component`, `original_questionnaire_is_planner_only`, `independent_assets_have_commit_targets_not_hermes_pins`, `plugin_resolution_recipe_keeps_the_native_readback` (prüft den Rezepttext, keinen ausgeführten Readback, `:364-369`) (10) | bleibt — Paket-, Helper- und Rezeptnachweise der Maker-Entwicklung |
| Freigabe-Rezept (Grants) | `test_build_evidence.py`: `test_bound_dev_grants_converge_without_rewriting_correct_roles`, `test_docker_grants_preserve_existing_entries`, `test_project_grant_merge_rejects_glob_launcher_entries`, `test_dev_grant_preview_and_input_failures_do_not_write` (`:157`), `test_project_grant_blocks_are_independent_of_uninstalled_environments`, `test_project_grant_readback_is_compared_with_the_prior_merged_list` (6) | bleibt — Maker-eigene Settings-Reconciliation |
| Build-Evidence-Inventar (eigener Baum, Zuordnung, Export, Links) | `test_build_evidence.py::test_complete_role_skill_tree_and_targets` (1) | bleibt — Auslieferungsinventar |
| Companion (Create/Reuse/Stopp/Resume/Launcher-Snapshot) | `test_team_engine.py` (6) | bleibt — zugesagter Setup-/Update-Schritt |
| Setup-Binder | `test_bound_recovery.py` (2) | bleibt — führt den echten Binder samt Refusals aus |
| Skill-Inventare der eigenen Skills | `test_dev_environment.py` (4), `test_retro.py` (3), `test_diagnosing_bugs.py` (3), `test_brownfield_planning.py`: `test_complete_skill_tree_is_in_manifest`, `test_references_are_reachable_and_links_resolve` (2), `test_prototype.py` (2), `test_devteam_cleanup.py` (2), `test_review_investigation.py` (1) | bleibt — Paketbestand, Identität, Zuordnung, Referenzen |
| Kanban-Recovery im laufenden Betrieb | `test_triage_recovery.py` (8) | **bleibt** — prüft das ausgelieferte `recover_triage.py` (Entscheidung §13, Punkt 4) |
| Autorenvorgabe Obergrenze | `test_brownfield_planning.py::test_proposal_chain_budgets` (1) | **bleibt** — sichert den Platz für spätere Lernungen im Paket (Entscheidung §13, Punkt 3) |
| Autorenschaft des Werkstatt-Textes | `test_render_reasoning.py::test_authoring_contract_is_project_owned` | **entfällt** |

Summe der bleibenden Methoden: 42 + 2 + 9 + 1 + 10 + 6 + 1 + 6 + 2 + 17 + 8 + 1 = 105.

## 7. Was entfällt — 1 Methode

| Modul/Methode | Grund |
|---|---|
| `dev/references/test_render_reasoning.py::test_authoring_contract_is_project_owned` | führt `check_source_contract(ROOT, checkout=True)` aus: die gemeinsame Basis (Legacy-Komponenten nicht im Manifest, `templates/team-codex-AGENTS.md` vorhanden, `references/cac-authoring.md` nicht manifestiert und physisch abwesend) **und** die vier Werkstattverweise auf `cac-authoring.md`. Der Exporttest führt dieselben gemeinsamen Assertions gegen die aus dem Manifest kopierte Ausgabe aus. Verloren gehen drei Prüfungen: die Existenz von `dev/references/cac-authoring.md` (`:40`), die physische Abwesenheit der Autorenregel unter `skill/references/` im Quellbaum (`:36`) und die vier Werkstattverweise (`:41-43`) — alles Autorenführung, kein Installationsnachweis |

Mit der Methode entfällt ihr einziger Zweig: der Parameter `checkout` (`:28`) und der Block `:38-43`,
der `dev/references/cac-authoring.md` und die vier Verweise verlangt. Er hätte nach der Löschung keinen
Aufrufer mehr und würde eine Prüfung weiter verlangen, die dieser Plan aufgibt. Das übrige
`check_source_contract` bleibt und prüft weiter die Liefergrenze des Exporttests.

Ergebnis: 106 − 1 = **105 Methoden in 14 Modulen**. Keine neue Methode; es wird nichts hinzugebaut.

## 8. Aktive Verweisstellen — Disposition

Keine Doku-Stelle wird geändert. Die zwei Anpassungen, die v3 vorsah, entfallen mit dem verkleinerten
Schnitt:

| Stelle | Heute | Disposition |
|---|---|---|
| `dev/references/development-verification.md:21` | verlangt `test_triage_recovery.py` samt der Verhaltenspflicht | unverändert — das Modul bleibt |
| `dev/AGENTS.md:16` | führt `test_brownfield_planning` als Quelle der Obergrenze | unverändert — der Test bleibt |
| `AGENTS.md`, `dev/AGENTS.md:11`, `dev/HERMES.md:3`, `dev/references/development-verification.md:19` | verweisen auf `cac-authoring.md` | unverändert; nur der Exporttest prüft danach noch den Teilstring `cac-authoring.md` in der kopierten `skill/README.md` (`:185`), die vier Werkstattverweise prüft niemand mehr. Bewusste Lücke: Autorenführung, kein Auslieferungsgegenstand |
| Importe `test_build_evidence.py:10`, `test_prototype.py:6` (`test_brownfield_planning`), `test_diagnosing_bugs.py:12` (`test_retro`) | — | unverändert — alle Zielmodule bleiben |

## 9. Abnahmekriterien

Jede Zeile ist falsifizierbar; der Zustand wird beobachtet, nicht behauptet.

| Kriterium | Nachweis | Falsch, wenn |
|---|---|---|
| Nur der freigegebene Pfad ändert sich | Der Abnahmelauf legt die ungetrackte Sollmenge vor der Umsetzung fest: `git status --porcelain --untracked-files=all | grep '^??' | cut -c4- | sort > /tmp/vorher.txt`. Derselbe Befehl läuft nach der Umsetzung nach `/tmp/nachher.txt`; `diff /tmp/vorher.txt /tmp/nachher.txt` ist leer, die Mengen sind also identisch, und jeder Eintrag liegt unter `docs/`. Getrennt davon: `git diff --name-status f04eca4` ergibt genau `M dev/references/test_render_reasoning.py`; `git diff --cached --quiet` endet mit Exit `0`; `git status --porcelain --ignored --untracked-files=all` nennt keinen ignorierten Pfad unter `dev/` oder `skill/`. Der getrackte Eintrag `M dev/references/test_render_reasoning.py` gehört nicht zur ungetrackten Menge und wird durch `grep '^??'` ausgeschlossen | ein `??`-Pfad außerhalb `docs/`, ein Pfad in nur einer der beiden Mengen, ein zusätzlicher getrackter Pfad, ein gestagter Eintrag oder ein ignorierter Pfad unter `dev/` oder `skill/` erscheint |
| Der Sollinhalt ist erreicht | Zeichenvergleich der Datei mit einem aus `f04eca4` erzeugten Solltext: Signatur `def check_source_contract(self, root):` ohne `checkout`, Löschung `:38-43`, Löschung `:45-46`, übriger Inhalt bytegleich, Git-Dateimodus unverändert. Verbindlich sind allein Bytegleichheit und Dateimodus; die Zerlegung in Hunks hängt vom Diff-Algorithmus ab (Myers: zwei, Patience: drei) und ist kein Kriterium | der Solltext nicht bytegleich herauskommt oder der Git-Dateimodus sich ändert |
| Methode und Zweig sind weg | Der Solltextvergleich deckt Methode, Parameter und Block gemeinsam ab. Eine Suche dient nur als Zusatz: `grep -c` schreibt bei null Treffern `0` und endet mit Exit `1`; `checkout=` allein fände `if checkout:` nicht | eine der drei Stellen noch vorhanden ist, oder ein Suchfehler als Abwesenheit gewertet wird |
| Suite vollständig | `python3 -B -m unittest discover -s dev/references -p 'test_*.py' -v` endet mit Exit `0`, meldet `Ran 105 tests` und `OK (skipped=1)`. Der eine Skip ist `RecoveryTests.test_delegation_guard_denial_leaves_synthetic_board_unchanged` (`dev/references/test_triage_recovery.py:113-122`) und steht so im `-v`-Ausdruck. Der Klassendekorator `:26` greift nur ohne importierbares natives Modul und überspringt dann alle acht Methoden | Exit ungleich 0, `Ran` ungleich 105, null Skips, `OK` ohne `skipped=1`, ein zweiter Skip, oder ein anderer Skip als der genannte |
| Keine Restverweise | `git grep -n -F 'test_authoring_contract_is_project_owned' -- . ':!docs'` endet mit Exit `1` (keine Treffer). Exit `0` heißt Treffer und ist ein Abnahmefehler; jeder andere Exit ist ein Suchfehler | ein Treffer bleibt, auch in einem fremden Leitfaden |
| Paket unverändert | `git diff f04eca4 -- skill/` ist leer; `manifest.files` hat 60 sortierte, eindeutige Einträge; 61 getrackte Paketpfade einschließlich `manifest.json`; `skill/manifest.json` und `skill/SKILL.md` stehen beide auf `8.0.0`; `git ls-files --others --ignored --exclude-standard -- dev/ skill/` ist leer (Ausgangsbestand: leer). Der leere Diff belegt getrackte Bytes, Pins und Git-Dateimodi, nicht sämtliche Unix-Rechte | ein Paketbyte, ein Git-Dateimodus, ein Pin oder ein Versionsfeld sich ändert, oder ein ignorierter Pfad unter `dev/` oder `skill/` erscheint |

## 10. Reihenfolge

0. Freigabe durch Fujiko abwarten. Die Entscheidungen des Auftraggebers liegen vor (§13). Vorher keine Änderung.
1. In `dev/references/test_render_reasoning.py` den Parameter `checkout` (`:28`), den Block `:38-43` und
   die Methode `:45-46` entfernen. Sonst nichts.
2. Volle Suite und die Pfad-, Verweis- und Paketprüfung aus §9 fahren.
3. Kein Commit, kein Push, kein Rollout ohne eigene Freigabe.

## 11. Was danach ungeprüft bleibt (bewusste Grenzen)

- **U1-Companion:** Der Abgleich installierter Upstream-Bytes bei gleichem Maker-Stand ist ein Rezept
  (`update.md:138-166`), kein Code. Die drei dort verlangten Unterscheidungen — gleicher Pin bei
  abweichenden Bytes ⇒ `pending`, lokaler Zusatz ⇒ Erhalt bis zur Freigabe, fehlender Readback ⇒
  abhängige Schritte bleiben `pending` — prüft kein Test. Entscheidung des Auftraggebers: das Rezept
  genügt (§13, Punkt 2).
- **I1-Erzeugung:** Das Anlegen der drei Profile bleibt Hermes' Handlung.
- **Native Settings:** Provider, Modelle und Reasoning setzt der Agent nach Rezept; geprüft sind
  Renderwerte und das Freigabe-Rezept.
- **Autorenverweise:** Ob die vier Werkstattdokumente weiter auf `cac-authoring.md` verweisen, prüft nach
  diesem Schnitt niemand mehr. Bewusste Lücke (§8).
- **Kanban-Recovery:** bleibt mitsamt seiner Regression im Bestand; der Schnitt berührt es nicht.
- **Abnahme:** Das Gate prüft Bytegleichheit, Pfadmenge, Index, ignorierte Pfade, Suite-Ausgabe und
  Manifest. Es fängt keinen Akteur, der nach der Abnahme erneut schreibt, keine umgeschriebene Historie
  und keinen fehlerhaften Lauf, dessen Ursache nur im Bericht steht statt im Exitstatus.

## 12. Versionierung

Kein Versionswechsel. `dev/` gehört nicht zum Paket (`skill/README.md:9-19`); die eine Methode ist eine
Werkstattprüfung. `skill/manifest.json` bleibt bei 60 Einträgen und `8.0.0`, `skill/SKILL.md` bei
`8.0.0`. Ein MAJOR-Bump wäre eine unbegründete Zusage an Verbraucher.

## 13. Entscheidungen des Auftraggebers

Alle vier Fragen aus v3 sind am 2026-12-06 entschieden; sie stehen hier als Bindung, nicht als Frage.

| Punkt | Entscheidung | Wirkung im Plan |
|---|---|---|
| 1. Grenze | bestätigt: nur Betriebsverhalten und Autorenvorgaben sind überhaupt entfernbar; entfernt wird davon allein die Verweisprüfung | §5 |
| 2. Companion-Abgleich | Rezept genügt, kein eigener Code | §11; ein eigener Code wäre ein neuer Plan |
| 3. Textobergrenze | bleibt, samt Prüfung; die Paketgröße muss in der Maker-Entwicklung sicher unter der Grenze liegen | §6; `test_proposal_chain_budgets` und `dev/AGENTS.md:16` bleiben unverändert |
| 4. Umfang | eine Methode: die Verweisprüfung der Autorenregel. Die acht Recovery-Tests bleiben, weil sie ausgelieferten Code absichern | §6, §7 |

Damit ist der freigegebene Schnitt vor Schritt 1 eindeutig gebunden. Ein weiterer Schnitt oder eigener
Companion-Code wären ein neuer, eigener Plan.

## Review disposition

| Befund | Zuordnung in v8 |
|---|---|
| B1 | erledigt (v4), unverändert: §3 I1 zählt Bindungsfälle |
| B2 | erledigt (v4), unverändert: Helper und Agenten-Readback getrennt |
| B3 | erledigt (v4), unverändert: Renderwerte, Grants, native Settings getrennt |
| B4 | erledigt (v4), unverändert: Datei-Helper und Companion getrennt |
| B5 | erledigt (v5), unverändert: §6-Titel deckt Renderer, Legacy-Baseline und Aufrufvertrag |
| B6 | erledigt (v4), unverändert: Obergrenze und Test bleiben |
| B7 | erledigt (v6), unverändert: Bytegleichheit und Dateimodus entscheiden, Hunkzahl ist Beobachtung |
| B8 | erledigt (v4), unverändert: kein Versionswechsel |
| B9 | erledigt (v4), unverändert: beide Brownfield-Inventarmethoden bleiben |
| B10 | erledigt: §9 vergleicht die vollständige Menge nicht ignorierter `??`-Pfade vor und nach der Umsetzung, repositoryweit |
| B11 | erledigt (v4), unverändert: Vorlage, Entscheidung und Übernahme getrennt |
| B12 | erledigt (v4), unverändert: §13 bindet die vier Entscheidungen |
| B13 | erledigt (v5), unverändert: technische Vorbereitung und Paket-/Helper-/Rezeptnachweise |
| B14 | erledigt (v5), unverändert: §5 nennt genau einen entfernten Bereich |
| B15 | erledigt: ein nicht beauftragter Entwurf erscheint als zusätzlicher `??`-Pfad und löst den Mengenvergleich aus; der Name allein berechtigt zu nichts |
| B16 | erledigt (v6), unverändert: ignorierte Pfade unter `dev/` und `skill/` sind eine eigene Zeile |
| B17 | erledigt: jeder nicht ignorierte `??`-Pfad im Repository liegt im Vergleich; ein Pfad unter `skill/` oder `dev/` bleibt dort nicht unter `docs/` und ist damit eine Abweichung |
| B18 | eingearbeitet: keine feste Sollzahl mehr. Die Menge wird vor der Umsetzung erfasst und nach der Umsetzung verglichen; der getrackte Werkstatt-Diff ist davon getrennt, `grep '^??'` schließt ihn aus; ein weiterer Bericht ist nur zulässig, wenn er in beiden Mengen steht |
| N1 | erledigt (v4), unverändert: Autorenangabe und Sollzahl getrennt |
| N2 | erledigt (v4), unverändert: Kopf trennt Entwurf, Vorgänger und Bezugsbaum |
| N3 | erledigt (v4), unverändert: begrenzte Texte nicht mehr „nicht installiert“ |
| N4 | erledigt (v6), unverändert: alle drei Verluste in §7, Teilstring in §8 |
