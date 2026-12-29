# PLAN 9.0.0 — Maker entschlacken (Fassung v3)

Datum: 2026-12-06 · Bezugsstand: Commit `f04eca4` (Produkt- und Werkstattbaum unverändert) ·
Vorgänger: `docs/PLAN_9.0.0_Maker-Entschlackung_v2.md`, SHA-256 `1ab9882e004f2018ce58c2c6bf3336349bd4d07a5b0c91dee18481180b76d41a` ·
Status: Entwurf, nicht freigegeben

> Chain: v3 ist v2 plus die Befunde des Reviews `REVIEW_9.0.0_Maker-Entschlackung_v2.md`
> (SHA-256 `6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`), Urteil `CHANGES_REQUESTED`. v2 war v1 plus die Befunde des Reviews
> `REVIEW_9.0.0_Maker-Entschlackung_v1.md` (`c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`).
> Beide Urteile gelten für v1 bzw. v2, nicht für diese Fassung.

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
- **Der Agent** folgt dem geführten Rezept in `skill/references/setup.md` und liefert Dateien, Settings
  und Freigaben aus.
- **Der Maker** (der Code) prüft die Bindung, berechnet die Soll-Ausgabe, prüft den Readback, erfasst die
  Baseline, plant und wendet Updates an und legt Zusatzentscheidungen vor.

**I1 — 3 Profile anlegen.** Ausführbar geprüft ist genau das, was der Helper über übergebene Bindungen
entscheidet: ID-Drift gegen den Setup-Datensatz, doppelte oder überlappende Homes, Pfad- und Rechtefehler
sowie die Verarbeitung gelieferter Homes (`update_team.py:291-325,442-489,531-552`; Tests
`test_update_team.py:1158,1202,1245,1268,1309`). Nicht geprüft und nicht prüfbar: ob ein Home zu einem
nativen Fremdprofil gehört — gleiche UID beweist keine Teamzugehörigkeit. Diesen Readback trägt der Agent
(`setup.md:48-51,82-105,428-434`). Die Umsetzung beginnt erst nach Freigabe (§10, Schritt 0).

**I2 — Skills installieren.** Ausführbar geprüft: Rollenmatrix und Soll-Baum je Rolle, Dateimenge und
Bytes der eigenen Bäume (`test_update_team.py:582`), die Inventare der eigenen Skills samt Planner-Ziel
und erreichbaren Referenzen (`test_brownfield_planning.py:32,40`) sowie Pins und Aufrufverträge
(`test_render_reasoning.py:268,291,308,338,345,364`). Nicht geprüft und nicht prüfbar: ob die
installierten Upstream-Bytes dem Pin entsprechen und ob Hermes sie nativ auflöst — das sind Readbacks des
ausführenden Agenten (`setup.md:307,318-321,349-353,374-381`; `verification.md:19-25`). Die
Upstream-Zuordnung enthält zwei zulässige Analysezweige; geliefert wird der bestätigte.

**I3 — Settings machen.** Maker-Anteil: Renderwerte (Feldmengen, fehlende oder ungültige Werte, absolute
Pfade, Substitution ohne fremde Byteänderung) und das Freigabe-Rezept gegen eine Fake-CLI (Rollenwahl,
Merge, Abbruch, Readback). Beweisgrenze: Provider, Modelle und Reasoning setzt der Agent nativ nach
Rezept; das ist nicht Teil der Suite.

**U1 — Update gleicht Templates und Upstream-Skills ab.** Der Helper erzeugt die Vorschau, weist
Abweichungen aus, prüft Drift und übernimmt die ihm übergebenen `--absorb`-IDs; er beurteilt weder den
Inhalt noch die Frage, ob der Bediener diese IDs tatsächlich freigegeben hat (`update_team.py:852-862,
979-997,1021-1048`). Geprüft sind Vorschau, Drift und Übernahme (`test_update_team.py:870,
1123,1135`). Der Companion-Abgleich bei gleichem Maker-Stand bleibt Agentenarbeit nach Rezept
(`update.md:138-166`) und ist **nicht durch Tests gedeckt** (§11).

**U2 — Eigen hinzugefügtes prüfen.** Der Helper liefert je lokalem Zusatz ID, Text und Einfügeposition
und bei ersetzten Absätzen beide Texte (`update_team.py:852-862`; `update.md:112,121`). Der Agent legt
Verluste und Zusatzkandidaten dem Bediener vor, der Bediener entscheidet, der Helper validiert und
übernimmt. Geprüft sind Ausweis und Übernahme (`test_update_team.py:258,277,294,807,1123`). Lokale
Zusätze in gepinnten Upstream-Bäumen folgen demselben Rezept wie U1.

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

Umfasst: Bindung der drei Profile, Zuordnung und Auslieferungsinventar der Skills, Render- und native
Settings, Update-Abgleich und Zusatzentscheidung.

Nicht umfasst, deshalb entfernbar: Verhalten **nach** der Installation im laufenden Team
(Kanban-Recovery-Betrieb) und **Autorenvorgaben** für Texte, die niemand installiert.

Die **Autorenregel** (Textobergrenze) wird nicht ausgeliefert; der Baum, dessen Textgröße sie begrenzt,
bleibt ausgeliefert und bleibt Prüfgegenstand (§6).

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
| Rollenziele, Retro-/Domänen-/Fragebogen-Inventar, Upstream-Pins, Plugin-Readback | `test_render_reasoning.py`: `new_role_templates_carry_no_demonstration_password_field`, `historical_demo_password_render_keeps_literal_semantics`, `rendered_codex_resume_uses_recorded_session_and_followup_prompt`, `voltagent_source_contract_is_pinned_and_unchanged`, `default_equipment_retains_other_roles_and_sdlc`, `owned_retro_delivery_and_source_anchor`, `original_domain_tree_is_planner_only_in_existing_component`, `original_questionnaire_is_planner_only`, `independent_assets_have_commit_targets_not_hermes_pins`, `plugin_resolution_recipe_keeps_the_native_readback` (10) | bleibt — Inventar, Pin und Aufrufvertrag sind Installationsnachweise |
| Freigabe-Rezept (Grants) | `test_build_evidence.py`: die sechs `test_bound_dev_grants_*`, `test_docker_grants_*`, `test_project_grant_*` (6) | bleibt — Maker-eigene Settings-Reconciliation |
| Build-Evidence-Inventar (eigener Baum, Zuordnung, Export, Links) | `test_build_evidence.py::test_complete_role_skill_tree_and_targets` (1) | bleibt — Auslieferungsinventar |
| Companion (Create/Reuse/Stopp/Resume/Launcher-Snapshot) | `test_team_engine.py` (6) | bleibt — zugesagter Setup-/Update-Schritt |
| Setup-Binder | `test_bound_recovery.py` (2) | bleibt — führt den echten Binder samt Refusals aus |
| Skill-Inventare der eigenen Skills | `test_dev_environment.py` (4), `test_retro.py` (3), `test_diagnosing_bugs.py` (3), `test_brownfield_planning.py`: `test_complete_skill_tree_is_in_manifest`, `test_references_are_reachable_and_links_resolve` (2), `test_prototype.py` (2), `test_devteam_cleanup.py` (2), `test_review_investigation.py` (1) | bleibt — Paketbestand, Identität, Zuordnung, Referenzen |
| Autorenvorgabe Obergrenze | `test_brownfield_planning.py::test_proposal_chain_budgets` | **entfällt** |
| Autorenschaft des Werkstatt-Textes | `test_render_reasoning.py::test_authoring_contract_is_project_owned` | **entfällt** |
| Kanban-Recovery im laufenden Betrieb | `test_triage_recovery.py` (8) | **entfällt** |

## 7. Was entfällt — 10 Methoden

| Modul/Methode | Grund |
|---|---|
| `test_triage_recovery.py`: `test_missing_nontriage_and_active_run_refuse_without_mutation`, `test_wrong_path_does_not_create_database`, `test_native_denial_propagates_without_sql_fallback`, `test_delegation_guard_denial_leaves_synthetic_board_unchanged`, `test_signature_drift_refuses_before_transition`, `test_cli_uses_explicit_db_despite_inherited_board_override`, `test_request_changes_reapplies_parent_gate_and_rejects_stale_owner`, `test_active_claim_and_done_are_not_recovered_again` | Recovery-Betrieb nach der Installation, teils mit nativen Kanban-Transitionen — nicht Install/Update |
| `test_brownfield_planning.py::test_proposal_chain_budgets` | Autorenvorgabe für Textlänge, kein Installationsnachweis |
| `test_render_reasoning.py::test_authoring_contract_is_project_owned` | prüft Autorenschaft der Werkstattdokumente (`AGENTS.md`, `dev/…` auf `cac-authoring.md`), nicht Auslieferung; der Lieferanteil bleibt in `test_manifest_export_contains_authoring_and_codex_texts` |

Ergebnis: 106 − 10 = **96 Methoden in 13 Modulen**. Keine neue Methode; es wird nichts hinzugebaut.

## 8. Aktive Verweisstellen — Disposition

| Stelle | Heute | Disposition |
|---|---|---|
| `dev/references/development-verification.md:21` | nennt `test_bound_recovery.py` und `test_triage_recovery.py` samt der Verhaltenspflicht, die an letzterem hängt | Binder-Satz behalten; den Triage-Teil **einschließlich der Verhaltensnachweise** aus der verpflichtenden Regression entfernen |
| `dev/AGENTS.md:16` | führt `test_brownfield_planning` als Quelle der verpflichtenden Obergrenze | Obergrenze als Autorenregel mit den konkreten Grenzwerten ohne Testverweis formulieren; die Werte stehen heute nur in `test_brownfield_planning.py:52-65` |
| `dev/AGENTS.md:19` | verlangt Wiederholungslauf nach Löschungen | unverändert |
| `dev/references/development-verification.md:22,29,119` | nennen `test_diagnosing_bugs`, `test_prototype`, `test_dev_environment`, `test_team_engine`, `test_review_investigation` | unverändert — diese Module bleiben |
| `skill/skills/retro/README.md:37-41` | verweist auf `test_retro.py` | unverändert — Modul bleibt |
| `skill/README.md:187-190`, `dev/HERMES.md:16,21` | Recovery-Regressionen in der Werkstatt; frühere Entscheidung, Tests im Repo zu behalten | unverändert; der neue Schnitt widerspricht ihnen nicht |
| Importe `test_build_evidence.py:10`, `test_prototype.py:6` (`test_brownfield_planning`), `test_diagnosing_bugs.py:12` (`test_retro`) | bleiben gültig, weil beide Zielmodule bleiben | unverändert |

## 9. Abnahmekriterien

Jede Zeile ist falsifizierbar; der Zustand wird beobachtet, nicht behauptet.

| Kriterium | Nachweis | Falsch, wenn |
|---|---|---|
| Nur freigegebene Pfade ändern sich | `git diff --name-status f04eca4` und `git status --porcelain --untracked-files=all` ergeben zusammen genau diese Menge: `dev/references/test_triage_recovery.py` (gelöscht), je eine Methodenlöschung in `dev/references/test_brownfield_planning.py` und `dev/references/test_render_reasoning.py`, die zwei Doku-Zeilen aus §8 und `dev/AGENTS.md`. Die untracked Auftrags- und Reviewdateien unter `docs/` sind Artefakte dieses Verfahrens und zählen nicht | ein weiterer Pfad erscheint, ein genannter Pfad fehlt, oder eine neue ungetrackte Werkstattdatei auftaucht |
| Behaltene Fälle unverändert | `git diff f04eca4 -- dev/references/test_update_team.py` ist leer. Für die zwei berührten Module enthält der Diff ausschließlich die Zeilen der zwei gelöschten Methoden und keine `+`-Zeile; Fixtures, Aufrufe und Importe der bleibenden Module sind unverändert | eine Assertion, ein Aufruf, eine Fixture-Zeile oder ein Import sich ändert |
| I1–I3 ausgeführt und belegt | derselbe Lauf mit `-v`: I1 `dev/references/test_update_team.py:1158,1202,1245,1268,1309`; I2 Rollenmatrix `test_update_team.py:582`, Inventar `test_brownfield_planning.py:32,40`, Pins `test_render_reasoning.py:268,291,308,338,345,364`; I3 die neun Renderer-Methoden aus §6 und die sechs Grants `test_build_evidence.py:105,131,145,157,191,200` | eine dieser Methoden nicht ausgeführt oder übersprungen wird |
| U1/U2 belegt, soweit der Helper sie trägt | im selben Lauf: U1 Pin und Abhängigkeitssperre `test_update_team.py:870`, Drift `:1123`; U2 Ausweis und Übernahme `:258,277,294,807` | eine dieser Methoden fehlt, oder ein Agenten-Readback wird als „durch Tests belegt" ausgegeben |
| Suite grün, kein Skip | derselbe Lauf endet mit Exitstatus `0` und der Ergebniszeile `OK`, `skipped=0`; die ausgeführte Menge aus `Ran … tests` wird übernommen und gegen 96 als statische Kontrollzahl gehalten | Exit ungleich 0, ein Skip, oder eine Abweichung von 96 ohne benannte Ursache |
| Keine Restverweise | `git grep -n -F -e 'test_triage_recovery' -e 'test_proposal_chain_budgets' -e 'test_authoring_contract_is_project_owned' -- . ':!docs'` liefert null Treffer; Exit 1 heißt „keine Treffer", jeder andere Exit ist ein Suchfehler | ein Treffer bleibt — auch der indirekte Verweis in `dev/AGENTS.md:16` oder die Verhaltenspflicht in `dev/references/development-verification.md:21` |
| Gelöschte Pfade sind weg | `test ! -e dev/references/test_triage_recovery.py` und `test ! -L dev/references/test_triage_recovery.py`; die zwei Methoden sind über den Diff der ersten Zeile abwesend | Datei, Symlink oder eine der Methoden noch vorhanden |
| Paket unverändert | Pfadmenge der regulären, paketrelativen Lieferpfade unter `skill/` (ohne ignorierte Artefakte) gleich `manifest.files` plus `manifest.json`; `git diff f04eca4 -- skill/` leer; `manifest.files` 60 Einträge, sortiert und eindeutig; beide Versionsfelder `8.0.0`; Pins unverändert | ein Paketbyte, Modus, Pin oder Versionsfeld sich ändert, oder die Pfadmenge von der Manifestliste abweicht |

## 10. Reihenfolge

0. Freigabe durch Fujiko und Entscheidung des Auftraggebers zu §13 abwarten. Vorher keine Änderung.
1. Verweisstellen aus §8 anpassen (Doku zuerst, damit nach der Löschung kein toter Verweis steht).
2. `dev/references/test_triage_recovery.py` löschen, je eine Methode in
   `test_brownfield_planning.py` und `test_render_reasoning.py` entfernen.
3. Volle Suite, Pfad-, Verweis- und Paketprüfung aus §9.
4. Kein Commit, kein Push, kein Rollout ohne eigene Freigabe.

## 11. Was danach ungeprüft bleibt (bewusste Grenzen)

- **U1-Companion:** Der Abgleich installierter Upstream-Bytes bei gleichem Maker-Stand ist ein Rezept
  (`update.md:138-166`), kein Code. Die drei dort verlangten Unterscheidungen — gleicher Pin bei
  abweichenden Bytes ⇒ `pending`, lokaler Zusatz ⇒ Erhalt bis zur Freigabe, fehlender Readback ⇒
  abhängige Schritte bleiben `pending` — prüft kein Test. Wer sie prüfen will, braucht dafür eigenen
  Code; das ist nicht Teil dieses Plans.
- **I1-Erzeugung:** Das Anlegen der drei Profile bleibt Hermes' Handlung.
- **Native Settings:** Provider, Modelle und Reasoning setzt der Agent nach Rezept; geprüft sind
  Renderwerte und das Freigabe-Rezept.
- **Kanban-Recovery:** Mit dem Modul entfällt die Regression dieses Betriebsverhaltens; das Skript bleibt
  ausgeliefert und unverändert.

## 12. Versionierung

Kein Versionswechsel. `dev/` gehört nicht zum Paket (`skill/README.md:9-19`); die zehn Methoden sind
Werkstattprüfungen. `skill/manifest.json` bleibt bei 60 Einträgen und `8.0.0`, `skill/SKILL.md` bei
`8.0.0`. Ein MAJOR-Bump wäre eine unbegründete Zusage an Verbraucher.

## 13. Offene Entscheidungen für die Freigabe

1. Ist die Grenze in §5 so richtig — nur Betriebsverhalten und Autorenvorgaben fallen weg?
2. Soll U1-Companion als bewusste Grenze bleiben (§11) oder soll dafür eigener Code mit Tests entstehen?
3. Soll die Autoren-Obergrenze aus `dev/AGENTS.md:16` als Regel ohne Test fortbestehen? Dann müssen die
   konkreten Grenzwerte dort stehen, weil sie heute nur in `test_brownfield_planning.py:52-65` liegen.
4. Bleibt es bei zehn gestrichenen Methoden — also bei 96 verbleibenden — oder soll der Schnitt später
   über weitere Betriebsprüfungen ausgedehnt werden?

## Review disposition

| Befund | Zuordnung in v3 |
|---|---|
| B1 | §3 I1 begrenzt den Nachweis auf ID-Drift, doppelte/überlappende Homes, Pfad- und Rechtefehler; native Fremdidentität ist ausdrücklich Agenten-Readback (`setup.md:48-51,82-105,428-434`). Die Freigabe steht als Schritt 0 vor jeder Änderung (§10) |
| B2 | §3 I2 trennt Helper-Nachweis (Rollenmatrix, eigene Bäume, Inventare, Pins) von Agenten-Readback (installierte Upstream-Bytes, native Auflösung), mit Stellen (`setup.md:307,318-321,349-353,374-381`; `verification.md:19-25`) |
| B3 | §3 I3 und §11 trennen Renderwerte, Grant-Rezept und natives Setzen; die sechs Grant-Methoden bleiben (§6) |
| B4 | U1/U2 in §3 nennen Helper-Anteil und Rezeptgrenze; die fehlende Abdeckung des Companion-Abgleichs steht als Grenze in §11 |
| B5 | §6 schneidet nach Prüfgegenstand; die 53 Streichungen aus v1 sind zurückgenommen (§5, §6, §7) |
| B6 | §8 nimmt beide Doku-Stellen inhaltlich ab: Binder-Satz bleibt, Triage-Teil samt Verhaltenspflicht fällt; die Obergrenze bekommt ihre Grenzwerte ohne Testverweis, sonst entscheidet §13 Punkt 3 |
| B7 | §9 nennt je Kriterium die Fehlbedingung, den vollständigen Pfaddiff, Exit/`OK`/`skipped=0`, die bereichsgebundene Suche und die Manifestmengenregel |
| B8 | §12: kein Versionswechsel, kein MAJOR-Bump |
| B9 | §6 führt die zwei Brownfield-Inventarmethoden als bleibend; §5 stellt klar, dass die Autorenregel nicht ausgeliefert wird, der begrenzte Baum aber schon |
| B10 | §9 nutzt die Pfade ab Repository-Root, prüft die Pfadmenge inklusive untracked Dateien, ordnet I1–I3 und U1/U2 einzelnen Methoden zu, verlangt Exit 0, `OK` und `skipped=0`, null Treffer und die Manifestmenge mit `manifest.json` |
| B11 | §3 U1/U2 sagen, was der Helper wirklich tut: er validiert und übernimmt übergebene IDs, beurteilt weder Inhalt noch Freigabe; Agent legt vor, Bediener entscheidet |
| N1 | §4 kennzeichnet den Lauf als Autorenangabe, die Zahlen als statisch gezählt |
| N2 | Kopf trennt Bezugscommit, Vorgängerfassung und deren Urteil |
