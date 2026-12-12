# PLAN 9.0.0 — Maker entschlacken (Entwurf v1)

Datum: 2026-12-06 · Basis: `f04eca4` · Arbeitsbaum: sauber · Status: Entwurf, nicht freigegeben

## 1. Ziel

Wörtlich vom Auftraggeber, 2026-12-06:

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Die Dreiteilung `docs/`, `dev/`, `skill/` (8.0.0, Commit `a7abff5`) war ein notwendiger Schritt, nicht
dieses Ziel. Sie ist erledigt und wird hier nicht neu verhandelt.

## 2. Was das Ziel prüfbar verlangt

| ID | Anforderung aus dem Ziel | Prüfbar heißt |
|---|---|---|
| I1 | Maker legt 3 Profile an | Drei Rollenprofile sind gebunden, jedes mit eigenem Home; die Bindung wird abgelehnt, wenn ein Home fehlt oder fremd ist |
| I2 | Die nötigen Skills installieren | Jedes im Manifest einer Rolle zugeordnete Skill liegt in jedem dieser Rollen-Homes, vollständig |
| I3 | Die nötigen Settings machen | Die bestätigten Werte stehen in den Rollentexten, Pfade absolut, fehlende Werte verhindern die Installation |
| U1 | Update gleicht Templates und Upstream-Skills ab | Abweichung zwischen installierter Fassung und Vorlage wird erkannt und als Vorschlag vorgelegt |
| U2 | Eigen hinzugefügtes prüfen | Ein lokaler Zusatz wird nicht still überschrieben, sondern zur Entscheidung vorgelegt; erst die Entscheidung ersetzt oder bewahrt ihn |

## 3. Ist-Stand, belegt

Suite am 2026-12-06 auf `f04eca4`: **106 Tests in 350,615 s, OK (skipped=1)** — Log `/tmp/suite5.log`.
Verteilung auf 14 Module, Zweck jeweils aus dem Modul-Docstring:

| Modul | Methoden | Selbstbeschreibung |
|---|---|---|
| `test_update_team.py` | 42 | „Isolated updater contracts. No live Hermes calls or profile writes." |
| `test_render_reasoning.py` | 21 | Rendering-Verträge, CAC-Portabilität, Review-Equipment, Domänen-/Fragebogen-/Upstream-Verträge |
| `test_triage_recovery.py` | 8 | „One-card recovery contracts using synthetic SQLite boards only." |
| `test_build_evidence.py` | 7 | „Build evidence, executable grant contracts and managed-file authority." |
| `test_team_engine.py` | 6 | „Offline team engine and companion contract checks." |
| `test_dev_environment.py` | 4 | „Static pinned-environment skill contracts, not Docker or agent behavior tests." |
| `test_retro.py` | 3 | „Static package and instruction contracts" |
| `test_diagnosing_bugs.py` | 3 | „Static instruction/package contracts" |
| `test_brownfield_planning.py` | 3 | „Static package/instruction checks; these do not test live agent behavior." |
| `test_prototype.py` | 2 | „Static clarification contracts" |
| `test_devteam_cleanup.py` | 2 | „Static package contracts for the owned devteam-cleanup skill." |
| `test_delivery_residue.py` | 2 | „Static guards against a removed mechanism leaking back into the delivered set." |
| `test_bound_recovery.py` | 2 | „Maker binding and installed launcher contracts in isolated file fixtures." |
| `test_review_investigation.py` | 1 | „Static rendered instruction/mutation contracts" |

Deckung der Zielanforderungen heute:

| ID | Heute gedeckt durch | Befund |
|---|---|---|
| I1 | nichts | **Lücke.** Die Fixture schreibt die Rollen-Homes selbst (`test_update_team.py:48-55`: `home.mkdir(...)`, `roles[role] = ...`) und setzt die Bindung voraus. Dass der Maker drei Profile bindet und versorgt, prüft kein Test. |
| I2 | `test_setup_delivers_each_skill_to_every_assigned_profile` | gedeckt |
| I3 | `test_role_fields_and_manifest_match`, `test_missing_reasoning_values_are_rejected`, `test_codex_path_fields_are_required_and_absolute`, `test_rendered_codex_command_preserves_paths_arguments_and_stdin` | gedeckt, aber in einem Modul, das überwiegend anderes prüft |
| U1 | `test_absorb_plan_apply_and_followup`, `test_documented_exact_base_keeps_existing_local_changes`, `test_foreign_skill_drift_blocks_apply_and_foreign_files_survive` | gedeckt |
| U2 | `test_changed_paragraph_is_reported_as_loss_with_both_texts`, `test_local_edit_after_approval_invalidates_proposal` | gedeckt |

## 4. Grenze: was „installiere das" umfasst und was nicht

Umfasst: Bindung der drei Profile, Auslieferung der zugeordneten Skills, Setzen der bestätigten
Settings, und beim Update der Abgleich mit Vorlage und Upstream samt Entscheidung über eigene Zusätze.

Nicht umfasst, deshalb kein Gegenstand des Makers und seiner Tests: der Inhalt der mitgelieferten
Fremd-Skills, das Laufzeitverhalten der erzeugten Teams (Docker-Engine, Kanban-Recovery), die
Autorenkonventionen der Skill-Texte und die Textform von Freigabeanweisungen.

## 5. Zuordnung

### 5.1 Bleibt vollständig

- `test_update_team.py` (42) — der Update-Kern: Plan/Apply/Absorb, Drift, Rollback, Settings, Skill-Auslieferung.
- `test_delivery_residue.py` (2) — hält die Paketgrenze; zwei dünne Prüfungen, die genau das Ziel schützen.

### 5.2 Wird eingekürzt

`test_render_reasoning.py` (21 → 9). Bleiben die Settings- und Profilprüfungen:

1. `test_role_fields_and_manifest_match`
2. `test_missing_reasoning_values_are_rejected`
3. `test_codex_path_fields_are_required_and_absolute`
4. `test_rendered_codex_command_preserves_paths_arguments_and_stdin`
5. `test_reasoning_values_cannot_inject_cli_or_instructions`
6. `test_planner_renders_confirmed_workspace_and_separate_repository_roots`
7. `test_wait_window_matches_the_configured_terminal_timeout`
8. `test_native_tokens_are_not_fixed_to_one_provider`
9. `test_nonplaceholder_bytes_preserved`

Entfallen (12): `test_authoring_contract_is_project_owned`,
`test_manifest_export_contains_authoring_and_codex_texts`,
`test_new_role_templates_carry_no_demonstration_password_field`,
`test_historical_demo_password_render_keeps_literal_semantics`,
`test_rendered_codex_resume_uses_recorded_session_and_followup_prompt`,
`test_voltagent_source_contract_is_pinned_and_unchanged`,
`test_default_equipment_retains_other_roles_and_sdlc`, `test_owned_retro_delivery_and_source_anchor`,
`test_original_domain_tree_is_planner_only_in_existing_component`,
`test_original_questionnaire_is_planner_only`,
`test_independent_assets_have_commit_targets_not_hermes_pins`,
`test_plugin_resolution_recipe_keeps_the_native_readback`.
Grund: Autorenkonventionen, Inhalte einzelner Fremd-Skills, Upstream-Pins und Laufzeitsemantik —
nicht Installation.

### 5.3 Entfällt vollständig (41)

`test_triage_recovery.py` (8), `test_build_evidence.py` (7), `test_team_engine.py` (6),
`test_dev_environment.py` (4), `test_retro.py` (3), `test_diagnosing_bugs.py` (3),
`test_brownfield_planning.py` (3), `test_prototype.py` (2), `test_devteam_cleanup.py` (2),
`test_bound_recovery.py` (2), `test_review_investigation.py` (1).

Begründung je Gruppe: Laufzeitverhalten der gebauten Teams (Engine, Triage-Recovery), Inhalte der
mitgelieferten Fremd-Skills und deren Textform (build-evidence, dev-environment, retro, diagnosing-bugs,
brownfield, prototype, cleanup, review-investigation). `test_bound_recovery.py` prüft die
Launcher-Bindung, die `test_bound_launcher_is_regenerated_and_binding_survives_updates` im Update-Kern
schon abdeckt — der eigene Test ist doppelt.

Summe: 106 → 53 vor Ergänzung (42 + 2 + 9).

## 6. Die Lücke I1 wird geschlossen, nicht mitgelöscht

Neues Modul `dev/references/test_maker_acceptance.py` mit drei Prüfungen, die aus einem leeren Root
heraus die Installation belegen (Rollen-Homes wie von Hermes angelegt, keine vorinstallierten Dateien):

1. `test_three_roles_receive_their_assigned_skills` — für `planner`, `coder`, `reviewer` (und das
   Prozess-Home von `team-codex`) wird die dokumentierte Reihenfolge gefahren: gewünschte Ausgabe
   schreiben, `init` lesen, Datensatz prüfen. Danach: jede Rolle hält genau die ihr zugeordneten Skills
   vollständig, gemessen gegen `manifest.json` des Commits.
2. `test_confirmed_settings_reach_every_role_profile` — die bestätigten Werte stehen in jedem
   Rollentext; Pfadfelder absolut; kein Platzhalter bleibt stehen.
3. `test_missing_setting_or_foreign_home_refuses_installation` — fehlt ein bestätigter Wert oder zeigt
   ein Home auf ein fremdes Profil, bricht die Installation ab, ohne Dateien zu schreiben.

Damit sind I1, I2 und I3 durch Tests belegt, die genau die Zielbeschreibung prüfen — nicht durch
Nebenprodukte von Skill-Inhaltsprüfungen.

## 7. Änderungen

| Datei | Änderung |
|---|---|
| `dev/references/test_render_reasoning.py` | 12 Methoden entfernen (Liste §5.2) |
| `dev/references/test_triage_recovery.py` … `test_review_investigation.py` | 11 Module löschen (§5.3) |
| `dev/references/test_maker_acceptance.py` | neu, 3 Methoden (§6) |
| `dev/references/development-verification.md` | Testrezepte der gelöschten Module entfernen (`:29` nennt `test_team_engine.py`), Abnahmeprüfung ergänzen |
| `dev/AGENTS.md` | Prüfumfang auf Install/Update begrenzen, neue Modulzahl nennen |
| `skill/manifest.json`, `skill/SKILL.md` | Versionswechsel 9.0.0 (§11) |

Nicht geändert: kein ausgeliefertes Verhalten, keine Setup- oder Update-Anweisung, keine Rollentexte.

## 8. Abnahmekriterien

| Kriterium | Nachweis |
|---|---|
| Ziel I1/I2/I3 belegt | `test_maker_acceptance.py` grün in der vollen Suite |
| Ziel U1/U2 belegt | `test_update_team.py` unverändert grün |
| Keine Testabschwächung | `git diff f04eca4 -- '*.py'` zeigt in `test_update_team.py` keine Änderung; in `test_render_reasoning.py` ausschließlich Löschungen, keine geänderten Assertions |
| Suite grün | `python3 -B -m unittest discover -s dev/references -p 'test_*.py'` → `Ran 56 tests`, `OK (skipped=1)`; die Zahl wird aus dem Lauf übernommen, nicht vorhergesagt |
| Keine Restverweise | `grep -rn 'test_triage_recovery\|test_build_evidence\|test_team_engine\|test_dev_environment\|test_retro\|test_diagnosing_bugs\|test_brownfield\|test_prototype\|test_cleanup\|test_bound_recovery\|test_review_investigation'` in `dev/`, `skill/`, `AGENTS.md` → keine Treffer außerhalb historischer `docs/`-Pläne |
| Manifest stimmt | `manifest.json` deckungsgleich mit dem Dateisystem unter `skill/` |

## 9. Reihenfolge der Umsetzung

1. Abnahmeprüfung schreiben, laufen lassen, rot/grün prüfen — sie muss auf dem heutigen Stand bestehen,
   sonst ist sie keine Abnahme, sondern eine Nachbesserung der Installation.
2. Erst danach die 12 Methoden und die 11 Module entfernen.
3. Doku nachziehen, Version setzen.
4. Volle Suite, Verweisprüfung, Manifestabgleich.

## 10. Was danach ungeprüft bleibt

- Der Inhalt der mitgelieferten Fremd-Skills — bewusst, weil nicht Gegenstand des Makers.
- Laufzeitverhalten der gebauten Teams (Docker, Kanban-Recovery) — bewusst, weil es die Teams selbst
  verantworten und es beim Maker-Update nicht mitgeprüft werden kann.
- Fehlerpfade des Updaters auf fremden Dateisystemen bleiben so weit geprüft wie in
  `test_update_team.py`; die 42 Methoden sind davon nicht betroffen.

## 11. Versionierung

9.0.0 (MAJOR): Die Prüfgrundlage des Makers schrumpft um 53 Methoden. Wer sich auf die bisherige Suite
als Nachweis verlässt, verliert Aussagen über Skill-Inhalte und Laufzeit — das ist ein Bruch der
Zusage, nicht eine Erweiterung. `skill/manifest.json` und `skill/SKILL.md` tragen danach 9.0.0.

## 12. Offene Entscheidungen für die Freigabe

1. Ist die Grenze in §4 richtig gezogen, insbesondere: Skill-Inhalte und Laufzeit gehören nicht zum
   Maker?
2. Ist die Aufteilung in §5.2 richtig — bleiben die neun Settings-Prüfungen, oder gehört
   `test_nonplaceholder_bytes_preserved` ebenfalls weg?
3. Reicht eine Abnahmeprüfung mit drei Methoden für I1–I3, oder soll sie den Update-Abgleich (U1/U2)
   ebenfalls aus Sicht der drei Profile durchspielen?
