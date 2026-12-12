# PLAN 9.0.0 — Maker entschlacken (Fassung v2)

Datum: 2026-12-06 · Bezugsstand: Commit `f04eca4` (Produkt- und Werkstattbaum unverändert) ·
Entwurf: `docs/PLAN_9.0.0_Maker-Entschlackung_v1.md`, SHA-256 `bd0482cf9216e2a40e86fe0dab1fad975dce7672445ca5c67c07e0bb38a8b3c1` ·
Status: Entwurf, nicht freigegeben

> Chain: v2 ist v1 plus die Befunde des Reviews `REVIEW_9.0.0_Maker-Entschlackung_v1.md`
> (SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`), Urteil
> `CHANGES_REQUESTED`. Das Urteil gilt für v1, nicht für diese Fassung.

## 1. Ziel

Wörtlich vom Auftraggeber, 2026-12-06:

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Die Dreiteilung `docs/`, `dev/`, `skill/` (8.0.0) ist erledigter Schritt, nicht Gegenstand dieses Plans.

## 2. Was das Ziel prüfbar verlangt — und wer den Teil trägt

Der Reviewer hat in v1 zu Recht beanstandet, dass der Plan „Installieren" mit Baseline-Erfassung
verwechselt hat. Die Rollen sind getrennt:

- **Hermes** legt Profile an und führt sie im nativen Register.
- **Der Agent** folgt dem geführten Rezept in `skill/references/setup.md` und liefert Dateien, Settings
  und Freigaben aus.
- **Der Maker** (der Code) prüft die Bindung, berechnet die Soll-Ausgabe, prüft den Readback, erfasst die
  Baseline, plant und wendet Updates an und legt Zusatzentscheidungen vor.

**I1 — 3 Profile anlegen.** Maker-Anteil, ausführbar geprüft: Bindungsvalidierung über drei
verschiedene, eigene, nicht überlappende Homes mit Abbruch bei fehlender oder fremder Rolle
(`update_team.py:291-325`; Tests `test_update_team.py:1158,1202,1245,1268,1309`). Beweisgrenze: das
Anlegen selbst ist Hermes' Handlung; der Maker baut dafür keinen Ersatz-Installer.

**I2 — Skills installieren.** Maker-Anteil: Manifestzuordnung, Soll-Baum je Rolle, Dateimenge und Bytes
eigener Bäume sowie die Inventar-, Pin- und Identitätsprüfungen der übrigen Module. Beweisgrenze: die
Kopie der Upstream-Assets führt der Agent nach Rezept; der Maker prüft Zuordnung und Pin, nicht den
Kopiervorgang.

**I3 — Settings machen.** Maker-Anteil: Renderwerte (Feldmengen, fehlende oder ungültige Werte, absolute
Pfade, Substitution ohne fremde Byteänderung) und das Freigabe-Rezept gegen eine Fake-CLI (Rollenwahl,
Merge, Abbruch, Readback). Beweisgrenze: Provider, Modelle und Reasoning setzt der Agent nativ nach
Rezept; das ist nicht Teil der Suite.

**U1 — Update gleicht Templates und Upstream-Skills ab.** Maker-Anteil: Datei-Helper mit Vorschau,
Verlust- und Zusatzausweis, Anwendung nur genehmigter IDs, Drift nach Freigabe blockiert. Beweisgrenze:
der Companion-Abgleich bei gleichem Maker-Stand ist ein Rezept (`update.md:138-166`), kein Code, und
**nicht durch Tests gedeckt** (Risiko §10).

**U2 — Eigen hinzugefügtes prüfen.** Maker-Anteil: der Zusatz wird mit beiden Texten ausgewiesen und
nicht still überschrieben; erst die Entscheidung ersetzt oder bewahrt ihn. Beweisgrenze: lokale Zusätze
in gepinnten Upstream-Bäumen folgen demselben Rezept wie U1.

## 3. Ist-Stand

Statisch gezählt am Bezugsstand: **106 `def test_`-Methoden in 14 Modulen** unter `dev/references/`.
Ein Lauf auf `f04eca4` meldete „106 Tests, 350,615 s, OK (skipped=1)"; das ist eine **Autorenangabe** aus
`/tmp/suite5.log`, hier nicht erneut gemessen.

Verteilung: `test_update_team.py` 42, `test_render_reasoning.py` 21, `test_triage_recovery.py` 8,
`test_build_evidence.py` 7, `test_team_engine.py` 6, `test_dev_environment.py` 4, `test_retro.py` 3,
`test_diagnosing_bugs.py` 3, `test_brownfield_planning.py` 3, `test_prototype.py` 2,
`test_devteam_cleanup.py` 2, `test_delivery_residue.py` 2, `test_bound_recovery.py` 2,
`test_review_investigation.py` 1.

## 4. Grenze

Umfasst: Bindung der drei Profile, Zuordnung und Auslieferungsinventar der Skills, Render- und native
Settings, Update-Abgleich und Zusatzentscheidung.

Nicht umfasst, deshalb entfernbar: Verhalten **nach** der Installation im laufenden Team
(Kanban-Recovery-Betrieb) und **Autorenvorgaben** für Texte, die niemand installiert.

**Korrektur gegenüber v1:** v1 hat 53 Methoden als „Skill-Inhaltsprüfungen" gestrichen. Das war falsch.
Die Module prüfen überwiegend Maker-eigene Entscheidungen: Lieferinventar, Rollenzuordnung, Pins,
Identität, Binder, Companion und Freigaben (Review B2, B3, B5). Sie bleiben.

## 5. Zuordnung nach Prüfgegenstand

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
| Skill-Inventare der eigenen Skills | `test_dev_environment.py` (4), `test_retro.py` (3), `test_diagnosing_bugs.py` (3), `test_prototype.py` (2), `test_devteam_cleanup.py` (2), `test_review_investigation.py` (1) | bleibt — Paketbestand, Identität, Zuordnung, Referenzen |
| Autorenvorgabe Obergrenze | `test_brownfield_planning.py::test_proposal_chain_budgets` | **entfällt** |
| Autorenschaft des Werkstatt-Textes | `test_render_reasoning.py::test_authoring_contract_is_project_owned` | **entfällt** |
| Kanban-Recovery im laufenden Betrieb | `test_triage_recovery.py` (8) | **entfällt** |

## 6. Was entfällt — 10 Methoden

| Modul/Methode | Grund |
|---|---|
| `test_triage_recovery.py`: `test_missing_nontriage_and_active_run_refuse_without_mutation`, `test_wrong_path_does_not_create_database`, `test_native_denial_propagates_without_sql_fallback`, `test_delegation_guard_denial_leaves_synthetic_board_unchanged`, `test_signature_drift_refuses_before_transition`, `test_cli_uses_explicit_db_despite_inherited_board_override`, `test_request_changes_reapplies_parent_gate_and_rejects_stale_owner`, `test_active_claim_and_done_are_not_recovered_again` | Recovery-Betrieb nach der Installation, teils mit nativen Kanban-Transitionen — nicht Install/Update |
| `test_brownfield_planning.py::test_proposal_chain_budgets` | Autorenvorgabe für Textlänge, kein Installationsnachweis |
| `test_render_reasoning.py::test_authoring_contract_is_project_owned` | prüft Autorenschaft der Werkstattdokumente (`AGENTS.md`, `dev/…` auf `cac-authoring.md`), nicht Auslieferung; der Lieferanteil bleibt in `test_manifest_export_contains_authoring_and_codex_texts` |

Ergebnis: 106 − 10 = **96 Methoden in 13 Modulen**. Keine neue Methode; es wird nichts hinzugebaut.

## 7. Aktive Verweisstellen — Disposition

| Stelle | Heute | Disposition |
|---|---|---|
| `dev/references/development-verification.md:21` | nennt `test_bound_recovery.py` und `test_triage_recovery.py` | nur den Triage-Verweis entfernen |
| `dev/AGENTS.md:16` | führt `test_brownfield_planning` als Quelle der verpflichtenden Obergrenze | Obergrenze als Autorenregel ohne Testquelle formulieren |
| `dev/AGENTS.md:19` | verlangt Wiederholungslauf nach Löschungen | unverändert |
| `dev/references/development-verification.md:22,29,119` | nennen `test_diagnosing_bugs`, `test_prototype`, `test_dev_environment`, `test_team_engine`, `test_review_investigation` | unverändert — diese Module bleiben |
| `skill/skills/retro/README.md:37-41` | verweist auf `test_retro.py` | unverändert — Modul bleibt |
| `skill/README.md:187-190`, `dev/HERMES.md:16,21` | Recovery-Regressionen in der Werkstatt; frühere Entscheidung, Tests im Repo zu behalten | unverändert; der neue Schnitt widerspricht ihnen nicht |
| Importe `test_build_evidence.py:10`, `test_prototype.py:6` (`test_brownfield_planning`), `test_diagnosing_bugs.py:12` (`test_retro`) | bleiben gültig, weil beide Zielmodule bleiben | unverändert |

## 8. Abnahmekriterien

Jede Zeile ist falsifizierbar; der Zustand wird beobachtet, nicht behauptet.

| Kriterium | Nachweis | Falsch, wenn |
|---|---|---|
| Nur die zehn genannten Methoden fehlen | `git diff f04eca4 -- dev/references` enthält ausschließlich: Löschung der Datei `test_triage_recovery.py`, Löschung der zwei genannten Methoden, Anpassung der zwei Verweisstellen aus §7 | irgendeine andere Methode, Assertion, Fixture-Zeile oder ein Import sich ändert |
| Behaltene Fälle unverändert | `git diff f04eca4 -- test_update_team.py` leer; für die übrigen Module ausschließlich `-`-Zeilen ohne `+`-Zeilen außer Import-Bereinigung | eine behaltene Assertion geändert oder abgeschwächt ist |
| Ziel I1–I3 belegt | `python3 -B -m unittest discover -s dev/references -p 'test_*.py' -v` führt die in §2 genannten Methoden aus (namentlich in der Ausgabe) | eine dort genannte Methode übersprungen oder nicht entdeckt wird |
| Suite grün, keine Pflichtfälle übersprungen | derselbe Lauf; Ergebniszeile wörtlich übernommen, Ausführung als `Ran … tests` und Exitstatus getrennt berichtet | ein Skip auftritt; die Zahl 96 nur als Erwartung, nicht als Zusage |
| Keine Restverweise | `git grep -n -F -e 'test_triage_recovery' -e 'test_proposal_chain_budgets' -e 'test_authoring_contract_is_project_owned' -- . ':!docs'` liefert Treffer nur an den Stellen aus §7; `git grep` mit Exit 1 (kein Treffer) wird als „keine Treffer" berichtet, nicht als Fehler | ein Treffer an anderer Stelle steht |
| Gelöschte Pfade sind weg | `test ! -e dev/references/test_triage_recovery.py` und `! git grep -q 'def test_proposal_chain_budgets'` | eine der Dateien/Methoden noch existiert |
| Paket unverändert | `git diff f04eca4 -- skill/` leer; `manifest.json` weiterhin 60 Einträge, Version `8.0.0`; sortiert und eindeutig; Pins unverändert | irgendein Paketbyte, Pins oder Versionsfeld sich ändert |

## 9. Reihenfolge

1. Verweisstellen aus §7 anpassen (Doku zuerst, damit nach der Löschung kein toter Verweis steht).
2. `test_triage_recovery.py` löschen, die zwei Methoden in `test_brownfield_planning.py` und
   `test_render_reasoning.py` entfernen.
3. Volle Suite, Verweis- und Paketprüfung aus §8.
4. Kein Commit, kein Push, kein Rollout ohne Freigabe.

## 10. Was danach ungeprüft bleibt (bewusste Grenzen)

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

## 11. Versionierung

Kein Versionswechsel. `dev/` gehört nicht zum Paket (`skill/README.md:9-19`); die zehn Methoden sind
Werkstattprüfungen. `skill/manifest.json` bleibt bei 60 Einträgen und `8.0.0`, `skill/SKILL.md` bei
`8.0.0`. Ein MAJOR-Bump wäre eine unbegründete Zusage an Verbraucher.

## 12. Offene Entscheidungen für die Freigabe

1. Ist die Grenze in §4 so richtig — nur Betriebsverhalten und Autorenvorgaben fallen weg?
2. Soll U1-Companion als bewusste Grenze bleiben (§10) oder soll dafür eigener Code mit Tests entstehen?
3. Soll die Autoren-Obergrenze aus `dev/AGENTS.md:16` als Regel ohne Test fortbestehen?

## Review disposition

| Befund | Zuordnung in v2 |
|---|---|
| B1 | §2 trennt Hermes, Agent und Maker; I1 ist auf Bindungsvalidierung begrenzt; kein Ersatz-Installer, kein Vorbefüllen mit `desired()` (§2, §10) |
| B2 | §2 I2 nennt Auslieferungsinventar je Rolle und die Beweisgrenze Upstream-Kopie; die Inventarmodule bleiben (§5) |
| B3 | §2 I3 trennt Renderwerte und native Settings; die sechs Grant-Methoden bleiben (§5) |
| B4 | U1-Companion ist als Rezept und nicht durch Tests gedeckt benannt, mit den drei verlangten Unterscheidungen (§2, §10) |
| B5 | §5 schneidet nach Prüfgegenstand; 53 Streichungen aus v1 sind zurückgenommen, nur 10 Methoden entfallen (§4, §5, §6) |
| B6 | §7 führt jede aktive Verweisstelle mit Disposition; die Retro-README bleibt gültig, weil das Modul bleibt |
| B7 | §8 nennt je Kriterium die Fehlbedingung, exakte `git grep`-Listen, Pfadprüfung und die Manifestregel mit `manifest.json` außerhalb der eigenen Liste |
| B8 | §11: kein Versionswechsel, kein MAJOR-Bump |
| N1 | §3 kennzeichnet den Lauf als Autorenangabe und die Zahlen als statisch gezählt |
| N2 | Kopf trennt Bezugscommit und Entwurfs-Hash |
