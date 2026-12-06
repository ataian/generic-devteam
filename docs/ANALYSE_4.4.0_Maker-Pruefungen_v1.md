# Maker: Welche Prüfungen sind nötig?

**Gegenstand:** `/home/mariko/projects/generic-devteam`, Maker 4.4.0, Commit `f45161b`.
**Art:** Bestandsaufnahme. Keine Änderung am Maker, keine Freigabe zum Umsetzen.
**Grenze:** Der Maker-Einstiegsskill (`~/.hermes/skills/generic-devteam/`) hat einen eigenen Referenzbaum (Wartungsreferenzen wie `updater-verhalten-zielbild.md`, `skill-delivery-and-removal.md`). Der Checkout enthält diese Dateien nicht. Diese Analyse behandelt den Checkout; Wartungsreferenzen sind nur dort herangezogen, wo das Update-Rezept sie verlangt.

## Zieldefinition (wörtlich)

> Drei Profile anlegen, die nötigen Skills installieren, die nötigen Settings setzen. Installiert heißt: steht in der Liste, dass der Planner Skill X braucht, dann hat der Planner danach Skill X zur Verfügung. Wie er dorthin kommt, ist egal — vorher nicht da, danach da = installiert.
>
> Update braucht nur eine Liste der gewünschten Skills. Skills haben Namen. Steht Skill A nicht in der Liste, muss er benannt werden und entschieden werden, ob er entfernt wird. Dazu Abgleich mit den Rollen-Templates und den Upstream-Skills; eigen Hinzugefügtes prüfen, ob es erhalten werden soll.

## Maßstab

| Sorte | Was geprüft wird | Urteil |
|---|---|---|
| **Ersetzung** | Platzhalter wird Wert: kein `{{FELD}}` im Output, richtiger Name in der richtigen Rolle, Feldmenge = deklarierte Renderfelder | behalten, ausbauen |
| **Identität** | fester Satz steht unverändert im Template oder im gerenderten Text | Streichkandidat |
| **Existenz/Übereinstimmung** | Datei, Profil, Feld, Bytes, Hash, Modus, Config-Wert am Zielort | behalten, das ist die Abnahme |
| **Verhalten** | Programmaufruf, Modell, Build, DM liefert erwartetes Ergebnis | nur behalten, wenn Verhalten das Ziel ist |

## 1. Kennzahlen

| Größe | Wert |
|---|---:|
| Testmethoden in `references/test_*.py` | 347 |
| Wortlaut / Identität | 145 |
| Struktur | 34 |
| Verhalten | 85 |
| Sicherheit | 76 |
| Ersetzung (Einzelurteil) | 7 |
| behalten | 137 |
| teilweise | 84 |
| streichen | 126 |

Nachzählung am Code (AST): **4 Methoden** prüfen eine Wertersetzung im gerenderten Text (`assertIn(<Variable>, rendered[…])`), **3 Methoden** prüfen dort ausschließlich Literale, **16 Methoden** enthalten überhaupt eine `{{`-Prüfung. Die Suite prüft die Ersetzung also kaum — sie prüft überwiegend Wortlaut.

| Pfad | Schritte | Prüfaufrufe | ohne Bezug zum Ziel |
|---|---:|---:|---:|
| Installation | 91 | 51 | 8 |
| Update | 61 | 37 | 16 |

## 2. Entwicklungs-Suite je Datei

| Datei | Methoden | Wortlaut | Struktur | Verhalten | Sicherheit | Ersetzung | streichen |
|---|---:|---:|---:|---:|---:|---:|---:|
| `test_bound_recovery.py` | 2 | 0 | 0 | 1 | 1 | 0 | 0 |
| `test_brownfield_planning.py` | 23 | 20 | 3 | 0 | 0 | 0 | 16 |
| `test_build_evidence.py` | 19 | 11 | 1 | 6 | 1 | 0 | 5 |
| `test_dev_environment.py` | 14 | 10 | 4 | 0 | 0 | 0 | 5 |
| `test_devteam_cleanup.py` | 4 | 2 | 2 | 0 | 0 | 0 | 1 |
| `test_diagnosing_bugs.py` | 9 | 6 | 3 | 0 | 0 | 0 | 3 |
| `test_prototype.py` | 9 | 7 | 2 | 0 | 0 | 0 | 7 |
| `test_render_reasoning.py` | 89 | 69 | 10 | 0 | 3 | 7 | 53 |
| `test_retro.py` | 10 | 7 | 3 | 0 | 0 | 0 | 7 |
| `test_review_investigation.py` | 10 | 9 | 1 | 0 | 0 | 0 | 7 |
| `test_setup_settings.py` | 32 | 0 | 0 | 10 | 22 | 0 | 0 |
| `test_team_engine.py` | 8 | 2 | 1 | 4 | 1 | 0 | 1 |
| `test_triage_recovery.py` | 21 | 0 | 0 | 14 | 7 | 0 | 11 |
| `test_update_team.py` | 97 | 2 | 4 | 50 | 41 | 0 | 10 |

### 2.1 Streichkandidaten (126)

| Datei | Methode | Prüft | Art | Begründung |
|---|---|---|---|---|
| `test_brownfield_planning.py` | `test_compact_core_has_operative_instructions` | SKILL.md enthält fünf Regelsätze, vier Überschriften, Byte- und Zeilenlaengen | prose-pin | Pinnt Formulierungen und 14500-Byte-Grenze; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_core_contract_detects_missing_rule_not_just_heading` | Entfernte Regelzeile muss den Vertrag brechen | prose-pin | Prüft nur die eigene Mutationsmechanik der Wortlautliste. |
| `test_brownfield_planning.py` | `test_project_specific_choices_are_not_generic_defaults` | Sechs alte projektspezifische Formulierungen fehlen | prose-pin | Rein verbale Altlast; Schaden: keiner. |
| `test_brownfield_planning.py` | `test_proposal_chain_budgets` | Byte-Obergrenzen je Referenz und für den ganzen Baum | structure | Größenbudget ohne Verhalten; Schaden: Doku waechst unbemerkt. |
| `test_brownfield_planning.py` | `test_plan_separates_binding_scope_from_coder_discretion` | Skill und Planner-SOUL trennen bindende Vorgaben von Coder-Entscheidung | prose-pin | Zwei Textquellen satzweise verglichen; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_story_decomposition_precedes_phase_and_ticket_mapping` | Story-Zerlegung steht vor Phasen- und Ticketzuordnung | prose-pin | Reihenfolge im Fliesstext; Schaden: keiner. |
| `test_brownfield_planning.py` | `test_phase_release_keeps_story_content_exact_bindings_and_recovery` | Phasenfreigabe behält Storyfelder, Bindungen und Recovery | prose-pin | Wortlautkatalog einer Referenz; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_synthesis_and_domain_rules_have_one_role_source` | Synthese- und Domaenenregeln stehen nur im Rollentext | prose-pin | Ein-Quellen-Politik als Satzvergleich; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_wide_mechanical_changes_load_conditional_method_before_acceptance` | Breite mechanische Änderungen laden EMC vor Annahme | prose-pin | Bedingter Ladepfad als Wortlaut; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_expand_migrate_contract_preserves_green_states_and_native_gates` | EMC-Abschnitt hält grüne Zwischenstaende und Reviewer-Gates | prose-pin | Referenzinhalt Satz für Satz; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_domain_clarification_uses_planner_workflow` | Ein Satz verweist auf den domain-modeling-Workflow | prose-pin | Einzelner Satz ohne Verhalten; Schaden: keiner. |
| `test_brownfield_planning.py` | `test_integrated_acceptance_uses_existing_phase_and_reviewer` | Integrierte Abnahme nutzt bestehende Phase und Reviewer | prose-pin | Rollenabgrenzung als Wortlaut; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_recovery_screens_current_blocker_and_keeps_customer_return_in_execution` | Triage-Recovery prüft Blocker, Kundenrückkehr bleibt in der Ausführung | prose-pin | Ablaufsreferenz als Textkatalog; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_status_inspection_reconciles_run_and_handoff_evidence` | Statusprüfung gleicht Lauf- und Handoff-Evidenz ab | prose-pin | Referenzinhalt ohne Verhalten; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_workflow_migration_orders_old_ownership_before_new_authority` | Migrationsrezept ordnet sieben Schritte fest | prose-pin | Ordnet Rezeptabsätze; Schaden: Doku driftet. |
| `test_brownfield_planning.py` | `test_technical_review_interruption_does_not_require_coder_rework` | Technische Review-Unterbrechung verlangt keine Coder-Nacharbeit | prose-pin | Einzelregel im Referenztext; Schaden: keiner. |
| `test_build_evidence.py` | `test_single_file_mount_evidence_checks_running_target` | Mount-Evidenz wird im laufenden Container geprüft | prose-pin | Eine Verifikationsregel im Skilltext; Schaden: Doku driftet. |
| `test_build_evidence.py` | `test_existing_team_adoption_reconciles_only_verified_launcher_grants` | Update entfernt nur verifizierte veraltete Launcher-Grants | prose-pin | Detailzeile im Update-Rezept; Schaden: Doku driftet. |
| `test_build_evidence.py` | `test_grants_keep_the_docker_paragraph_and_matching_rules` | setup.md behält Docker-Absatz und Deny-Regel-Hinweis | prose-pin | Satzgenaue Rezeptprüfung; Schaden: Doku driftet. |
| `test_build_evidence.py` | `test_demo_handover_build_and_reviewer_contract_without_owned_references` | Demo-Handover-Regeln in drei Rollenvorlagen | prose-pin | Rollentext ohne Installationsbezug; Schaden: Doku driftet. |
| `test_build_evidence.py` | `test_release_and_recovery_guidance_is_maker_owned` | Kanban-Referenzen enthalten Notify-, Reopen- und Handoff-Regeln | prose-pin | Referenzinhalt ohne Maker-Bezug; Schaden: Doku driftet. |
| `test_dev_environment.py` | `test_recipe_preamble_preserves_complete_trees_and_names_the_subpath_exception` | Praeanbel verlangt vollständige Bäume mit Subpfad-Ausnahme | prose-pin | Formulierungsregel im Rezept; Schaden: Doku driftet. |
| `test_dev_environment.py` | `test_readme_keeps_the_environment_creation_offer` | README nennt Umgebungsangebot, Revisionen und Launcher-Verb | prose-pin | README-Inhalt ohne Verhalten; Schaden: Doku driftet. |
| `test_dev_environment.py` | `test_sources_and_notice_record_provenance_and_permission_boundary` | Upstream-Quellen und NOTICE nennen Revision, Lizenzlage und Grenzen | prose-pin | Lizenz- und Provenienzprosa; Schaden: Angaben veralten. |
| `test_dev_environment.py` | `test_planning_binds_build_checks_and_tests_to_the_installed_launcher` | Planner bindet Build, Check und Test an den installierten Launcher | prose-pin | Planungsinhalt; Schaden: Doku driftet. |
| `test_dev_environment.py` | `test_planner_demo_completion_report_uses_project_channel` | Planner-Demoabschluss geht an den Projektkanal | prose-pin | Kanalregel im Rollentext; Schaden: Doku driftet. |
| `test_devteam_cleanup.py` | `test_skill_stays_outside_the_delivery_flow` | Skill sagt, kein Lieferfluss-Schritt verlangt Cleanup | prose-pin | Zwei Sätze ohne Verhalten; Schaden: keiner. |
| `test_diagnosing_bugs.py` | `test_static_proportional_scenarios` | Zwölf Diagnose-Szenarien an Wortlaute im Skill gebunden | prose-pin | Szenariokatalog gegen Skilltext; Schaden: Doku driftet. |
| `test_diagnosing_bugs.py` | `test_full_method_pointer_and_original_symptom_signal` | Methodenverweis und Symptomregeln in SKILL.md und method.md | prose-pin | Satzgenaue Inhaltsprüfung; Schaden: Doku driftet. |
| `test_diagnosing_bugs.py` | `test_source_notice_and_full_mit_license` | NOTICE nennt Quelle und Revision, LICENSE den vollen MIT-Text | prose-pin | Lizenzprosa; Schaden: Angaben veralten. |
| `test_prototype.py` | `test_direct_clarification_scenarios_and_missing_clause_mutations` | Vertragssätze vorhanden, ihre Entfernung bricht den Test | prose-pin | Selbstprüfung der Wortlautliste; Schaden: keiner. |
| `test_prototype.py` | `test_synthetic_offline_copy_preserves_clarification_boundaries` | Synthetische Offline-Kopie hält Klarungsgrenzen ein | prose-pin | Formulierungen im Skill; Schaden: Doku driftet. |
| `test_prototype.py` | `test_disputed_visuals_and_pixel_gate_exception` | Visual-Check-Referenz enthält Mess- und Pixel-Gate-Regeln | prose-pin | Fremdskill-Referenz; Schaden: Doku driftet. |
| `test_prototype.py` | `test_logic_and_ui_preserve_decision_methods_without_product_writes` | LOGIC.md und UI.md halten Demo-Methoden ohne Produktschreibzugriff | prose-pin | Methodentext ohne Installationsverhalten; Schaden: Doku driftet. |
| `test_prototype.py` | `test_rendered_planner_trigger_keeps_product_gates` | Gerenderter Planner nennt nur prototype, Coder und Reviewer nicht | prose-pin | Acht Literalsätze; die Rollenabgrenzung ist nur Text. |
| `test_prototype.py` | `test_delivery_dependency_and_setup_boundaries` | Integrationsrezept beschreibt Kollisionen und Lieferreihenfolge | prose-pin | Rezepttext; Schaden: Doku driftet. |
| `test_prototype.py` | `test_provenance_covers_complete_original_and_approved_differences` | NOTICE und LICENSE nennen Quelle, Revision und Abweichungen | prose-pin | Lizenz- und Provenienzprosa; Schaden: Angaben veralten. |
| `test_render_reasoning.py` | `test_rendered_coder_names_the_bundled_codex_skill` | Gerenderter Coder nennt genau das native codex-Skill | prose-pin | Fester Satz im Output; ein Literal kommt immer unverändert an. |
| `test_render_reasoning.py` | `test_rendered_development_authority_agrees_and_keeps_role_boundaries` | Ein gemeinsamer Absatz regelt Entwicklungshoheit und Rollengrenzen | prose-pin | Fünf Literalsätze in drei Rollen; reine Identitaetsprüfung. |
| `test_render_reasoning.py` | `test_rendered_environment_invocation_and_conditional_ticket_guide` | Planner nennt dev-environment, Reihenfolge und Demo-Karte | prose-pin | Literalzitate und Reihenfolge; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_rendered_runtime_authority_reaches_codex_and_review_helpers` | Coder und Reviewer geben Laufzeitbefugnis an Codex und Helfer | prose-pin | Drei Literalsätze in Coder und Reviewer; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_codex_session_lifecycle_resumes_the_same_task` | Coder hält eine Session pro Ticket und resumiert sie | prose-pin | Vier Literalsätze zur Sessionführung; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_coder_retains_worker_guard_and_removes_only_duplicate_model_sentence` | Coder behält Worker-Guard und verliert einen Doppelsatz | prose-pin | Reiner Satzvergleich; Schaden: keiner. |
| `test_render_reasoning.py` | `test_coder_contract_drops_engineering_duties_and_keeps_guard_literals` | Coder-SOUL ohne bestimmte Pflichten und exakt 9507 Bytes | prose-pin | Pinnt Wortlaute und exakte Byte- und Zeilenzahl; Schaden: keiner. |
| `test_render_reasoning.py` | `test_voltagent_update_reads_version_inventory_without_parent_rebinding` | Update liest Revision und sichert sechs Dateien | prose-pin | Rezeptabsatz; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_reviewer_renders_risk_escalation_and_separate_critical_pass` | Reviewer regelt Reasoning-Stufen und separaten Critical Pass | prose-pin | Siebzehn Literalsätze; die einzelne Platzhalterprüfung deckt test_nonplaceholder_bytes_preserved ab. |
| `test_render_reasoning.py` | `test_reviewer_uses_original_sdlc_sequencing` | Reviewer nutzt installiertes sdlc-review in Originalreihenfolge | prose-pin | Sieben Literalsätze plus Feldnamen; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_reviewer_customer_decision_route_refines_upstream_without_waiving_guards` | Kundenfrage geht über Coder, Guards bleiben bindend | prose-pin | Vier Literalsätze zur Routing-Politik; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_reviewer_avoids_failed_retries_and_redundant_evidence_work` | Reviewer wiederholt fehlgeschlagene Aufrufe nicht | prose-pin | Acht Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_card_output_contract_reaches_each_rendered_role` | Drei Rollen verlangen kompakte, labelbasierte Kartenausgabe | prose-pin | Feste Format- und Ausgabesätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_correction_contract_preserves_evidence_and_independent_verdict` | Korrektur behält Evidenz und unabhaengiges Urteil | prose-pin | Sechs Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_coder_separates_recoverable_errors_from_unavailability` | Coder unterscheidet behebbare Fehler, Quota und Ausfall | prose-pin | Vier Satzzitate; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_coder_handoff_names_commit_result_and_material_gaps` | Handoff nennt Commit, Ergebnis und Lücken | prose-pin | Wortlautkatalog; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_planner_preserves_scope_safeguards_without_budget_counter` | Planner behält Scope- und Git-Schutzregeln ohne Budgetzaehler | prose-pin | Fünf Satzzitate; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_planner_renders_platform_repair_authorization_boundary` | Plattformreparatur braucht ausdrückliche Kundenfreigabe | prose-pin | Zwei Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_planner_renders_safe_continuation_without_optional_platform_gate` | Planner macht optionale Plattformarbeit nicht zur Voraussetzung | prose-pin | Drei Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_coder_checks_reported_obstacles_before_escalating` | Hindernisprüfung liegt bei Codex, nicht im Coder-Text | prose-pin | Zählt Vorkommen eines Absatzes; Schaden: keiner. |
| `test_render_reasoning.py` | `test_planner_checks_blocker_premises_before_adding_requirements` | Planner prüft Blocker-Praemissen genau einmal | prose-pin | Zählt Vorkommen eines Absatzes; Schaden: keiner. |
| `test_render_reasoning.py` | `test_coder_owns_in_scope_decisions_and_shared_path_fixes` | Coder entscheidet im Rahmen und behebt gemeinsame Pfade | prose-pin | Vier Literalsätze plus Negativliste; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_coder_codex_assignment_and_positive_documentation_replace_write_bans` | Coder beschreibt Codex-Auftrag statt Schreibverbote | prose-pin | Drei Literalsätze plus Negativliste; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_coder_progress_is_not_a_discretionary_attempt_or_timeout_budget` | Coder-Text ohne Versuchs- oder Timeout-Budgets | prose-pin | Negativliste von Sätzen; Schaden: keiner. |
| `test_render_reasoning.py` | `test_coder_harness_brake_keeps_scoped_test_execution_with_its_author` | Harness-Defekt stoppt begrenzt, Testlauf bleibt beim Autor | prose-pin | Vier Literalsätze plus Negativliste; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_full_suite_runs_once_on_the_final_candidate` | Volle Suite läuft einmal auf dem finalen Kandidaten | prose-pin | Drei Literalsätze zur Teststrategie; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_project_binding_owns_hermes_md_and_isolates_local_inputs` | Planner besitzt HERMES.md, Coder lässt lokale Eingaben stehen | prose-pin | Fünf Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_reviewer_returns_questions_to_coder_without_inventing_defects` | Reviewer gibt Fragen an den Coder zurück, ohne Defekte zu erfinden | prose-pin | Sieben Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_planner_screens_blockers_and_resumes_through_state_appropriate_route` | Planner prüft Blocker und nutzt den passenden Wiederaufnahmeweg | prose-pin | Neun Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_planner_amends_binding_baselines_and_closes_from_existing_results` | Planner ändert Bindungen und schließt aus vorhandenen Ergebnissen | prose-pin | Neun Satzzitate; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_compression_preserves_authority_evidence_owner_and_exception` | Komprimierte Sätze behalten Qualifizierer und Eigentümer | prose-pin | Entfernt Qualifizierer aus Literalen; reine Textmechanik. |
| `test_render_reasoning.py` | `test_compact_contract_reaches_each_writer_without_external_style_load` | Alle Rollen nutzen kompakten Stil ohne externes Style-Skill | prose-pin | Stil- und Formatliterale; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_ticket_reporting_keeps_failures_without_success_catalogues` | Coder und Reviewer melden Fehlschlaege statt Erfolgskataloge | prose-pin | Wortlautkatalog; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_planner_synthesis_carries_domain_context_and_test_seams` | Planner-Synthese trägt Glossar-, ADR- und Testnahtregeln | prose-pin | Siebzehn Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_selected_design_checks_stay_in_existing_conditional_workflow` | Designprüfungen bleiben im bestehenden bedingten Ablauf | prose-pin | Fünf Literalsätze und Schrittzaehlung; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_cac_migration_requires_companion_readback_not_only_file_application` | CAC-Migration verlangt Companion-Readback statt nur Dateien | prose-pin | Rezeptabschnitt; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_existing_team_updates_require_separate_authorized_kanban_reconciliation` | Update gleicht Kanban-Tools nur mit eigener Freigabe ab | prose-pin | Rezeptabschnitt; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_english_contract_at_each_consumer` | Drei Rollen und Codex nutzen technisches Englisch | prose-pin | Sprach- und Formatliterale; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_reviewer_removes_graph_exception_without_replacing_review_policy` | Reviewer-Ablauf ohne Graph-Ausnahme und mit elf Schritten | prose-pin | Abwesenheits- und Zaehlprüfung im Text; Schaden: keiner. |
| `test_render_reasoning.py` | `test_scope_library_ui_and_finding_contracts_reach_reviewer` | Reviewer prüft Scope, SemVer, Visuals und Befundformat | prose-pin | Fünfzehn Literalsätze zur Reviewer-Politik; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_equipment_recipes_use_positive_assignments` | Ausruestungsrezepte nennen Zielrollen positiv, ohne Altlasten | prose-pin | Tabellenzeilen und Formulierungen; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_selected_reviewer_analysis_requires_native_readbacks_before_completion` | Analyse-Assets brauchen native Readbacks vor Abschluss | prose-pin | Rezeptinhalt; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_selected_reviewer_analysis_restoration_covers_current_and_retired_teams` | Wiederherstellung umfasst aktuelle und ausgemusterte Teams | prose-pin | Rezeptinhalt; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_planner_loads_domain_workflow_without_new_approval_phase` | Planner laedt grilling und domain-modeling bedingt | prose-pin | Vierzehn Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_consumers_read_accepted_definitions_without_mutating_domain_workflow` | Reviewer liest Glossar und ADR, Coder schreibt sie nicht um | prose-pin | Drei Literalsätze; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_update_includes_domain_companions_before_dependent_files` | Update nennt Domain-Companions vor abhaengigen Dateien | prose-pin | Rezeptabschnitt; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_removed_loading_instruction_fails_with_heading_intact` | Entfernte Ladeanweisung bricht die Prüfung bei intakter Überschrift | prose-pin | Selbstprüfung der Textsuche; Schaden: keiner. |
| `test_render_reasoning.py` | `test_normal_handoff_uses_git_baseline_and_native_card` | Handoff nutzt Git-Baseline und bestehende Karte | prose-pin | Karten- und Doku-Regeln; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_partial_creation_resumes_from_persisted_cards` | Teilweise Erstellung setzt aus persistierten Karten fort | prose-pin | Freigabereferenz; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_partial_release_preserves_completed_transitions` | Teilfreigabe erhält abgeschlossene Transitionen | prose-pin | Freigabereferenz; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_correction_updates_existing_assignment_and_plan_reference` | Korrektur aktualisiert Zuweisung und Planverweis | prose-pin | Kartenregel; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_operator_blocker_keeps_evidence_and_ownership_on_card` | Operator-Blocker bleiben mit Evidenz und Eigentümer auf der Karte | prose-pin | Kartenregel; Schaden: Doku driftet. |
| `test_render_reasoning.py` | `test_removed_file_duties_do_not_survive_in_loaded_procedures` | Entfernte Dateipflichten fehlen in den geladenen Referenzen | prose-pin | Negativliste alter Formulierungen; Schaden: keiner. |
| `test_retro.py` | `test_required_method_load_is_reachable` | SKILL.md verlangt vollständiges Laden von method.md mit acht Linsen | prose-pin | Ladeanweisung als Satz; Schaden: Doku driftet. |
| `test_retro.py` | `test_source_identity_and_mit_permission_are_retained` | NOTICE nennt vier Quellen und Revision, LICENSE den MIT-Text | prose-pin | Lizenzprosa; Schaden: Angaben veralten. |
| `test_retro.py` | `test_text_scenarios_cover_operative_guidance` | Acht Anfrage-Szenarien an Skill-Wortlaute gebunden | prose-pin | Szenariokatalog; Schaden: Doku driftet. |
| `test_retro.py` | `test_mutations_remove_instructions_not_just_headings` | Entfernte Sätze brechen die Szenarioprüfung | prose-pin | Prüft nur die eigene Mutationsmechanik. |
| `test_retro.py` | `test_role_and_economy_boundaries` | method.md hält Rollen-, Review- und Token-Grenzen | prose-pin | Methodentext; Schaden: Doku driftet. |
| `test_retro.py` | `test_brownfield_reference_is_only_a_reliable_route` | Brownfield verweist nur bei explizitem Wunsch auf retro | prose-pin | Vier Zitatstellen; Schaden: Doku driftet. |
| `test_retro.py` | `test_short_prioritized_proposals_and_bounded_evidence` | Skill verlangt kurze priorisierte Vorschlaege mit Evidenzbindung | prose-pin | Formatvorgaben als Wortlaut; Schaden: Doku driftet. |
| `test_review_investigation.py` | `test_small_correction_and_substantive_parallel_cases_have_distinct_entry` | Reviewer unterscheidet kleine Korrektur und parallele Untersuchung | prose-pin | Regex auf feste Sätze im gerenderten SOUL; kein Platzhaltertest. |
| `test_review_investigation.py` | `test_missing_spec_cannot_be_waived` | Fehlende Spezifikation darf Spec-Prüfung nicht aufheben | prose-pin | Feste Reviewer-Sätze; Schaden: Doku driftet. |
| `test_review_investigation.py` | `test_correctness_does_not_fall_between_axes` | Korrektheit fällt nicht zwischen Spec- und Technikachse | prose-pin | Feste Reviewer-Sätze; Schaden: Doku driftet. |
| `test_review_investigation.py` | `test_synthesis_and_correction_reuse_preserve_accountable_verdict` | Zusammenführung und Korrektur behalten ein verantwortliches Urteil | prose-pin | Feste Reviewer-Sätze; Schaden: Doku driftet. |
| `test_review_investigation.py` | `test_technical_helper_credit_is_conditional_and_requires_returned_evidence` | Technik-Helfer bekommt Gutschrift nur bei erfüllten Bedingungen | prose-pin | Feste Reviewer-Sätze; Schaden: Doku driftet. |
| `test_review_investigation.py` | `test_removing_operative_bodies_fails_contracts_not_only_headings` | Entfernte Abschnittskoerper brechen die Vertraege | prose-pin | Selbstprüfung der Textmuster; Schaden: keiner. |
| `test_review_investigation.py` | `test_each_critical_credit_condition_is_required_not_just_a_heading` | Jede Bedingung der Critical-Pass-Gutschrift ist einzeln nötig | prose-pin | Satzgenaue Bedingungsliste; Schaden: Doku driftet. |
| `test_team_engine.py` | `test_update_orders_one_approval_and_requires_launcher_readbacks_on_retry` | update.md ordnet eine Freigabe und verlangt Launcher-Readbacks | prose-pin | Rezeptabschnitt Wort für Wort; Schaden: Doku driftet. |
| `test_triage_recovery.py` | `test_review_provenance_is_read_back_without_reopening` | Review-Provenienz wird gelesen, ohne Review neu zu öffnen | behaviour | Tiefe Recovery-Semantik; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_recomputation_can_advance_other_eligible_cards` | Neuberechnung darf andere faellige Karten vorschieben | behaviour | Karten-Nebenwirkung außerhalb des Ziels; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_legacy_active_planner_review_returns_through_its_current_owner` | Aktives Planner-Review geht über den aktuellen Eigentümer zurück | behaviour | Legacy-Migrationspfad; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_legacy_parked_blocked_review_reopens_original_coder_then_independent_reviewer` | Legacy-Review oeffnet zum Coder und dann zum Reviewer | behaviour | Legacy-Sonderfall; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_legacy_parked_triage_review_restores_source_phase_before_gated_reopen` | Triage-Review stellt erst die Quellphase wieder her | behaviour | Legacy-Sonderfall; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_distinct_needs_input_questions_recur_to_same_card_triage` | Mehrere needs_input-Fragen laufen auf dieselbe Triage-Karte | behaviour | Zählerverhalten des nativen Boards; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_reviewer_question_customer_answer_returns_coder_then_review` | Reviewer-Frage geht über Coder zurück in Review | behaviour | Ablauf außerhalb des Ziels; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_ordinary_unblock_preserves_block_counter_and_native_failure_reset` | Unblock behält Blockzaehler und setzt native Fehler zurück | behaviour | Natives Zählerverhalten; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_ordinary_unblock_respects_parent_and_duplicate_transition` | Unblock respektiert Parent und wiederholt keine Transition | behaviour | Doppelte Transition ist Randfall; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_technical_review_interruption_restores_review_and_provenance` | Technische Review-Unterbrechung stellt Review und Provenienz wieder her | behaviour | Recovery-Semantik; Schaden: Regression unbemerkt. |
| `test_triage_recovery.py` | `test_triaged_review_interruption_restores_review_and_provenance` | Triage-Review-Unterbrechung stellt Review und Provenienz wieder her | behaviour | Variante des vorigen Falls; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_pre200_update_reports_and_replaces_local_text` | 1.1.22-Update ersetzt lokalen Text und meldet die Anpassung | behaviour | Uralte Ausgangsversion; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_pre200_local_planner_route_is_reported_and_replaced` | Alte Planner-Route wird gemeldet und ersetzt | behaviour | Uralte Ausgangsversion; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_113_installation_adopts_confirmed_role_bindings` | 1.1.3-Installation übernimmt bestätigte Rollenbindungen | behaviour | Historische Migration; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_100_soul_baseline_adopts_confirmed_role_bindings` | 1.0.0-Safepoint übernimmt bestätigte Rollenbindungen | behaviour | Historische Migration; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_legacy_safepoint_reports_user_provenance_not_history` | 1.0.0-Safepoint meldet Nutzerprovenienz statt Historie | behaviour | Provenienz-Sonderfall; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_310_layout_retires_requested_demo_and_old_environment` | 3.1.0-Altlayout wird als veraltet erkannt und nicht mehr geliefert | behaviour | Historische Layoutmigration; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_cac_recipe_orders_staging_files_retirement_and_readbacks` | CAC-Rezept ordnet sechs Schritte und ihre Pflichtsätze | prose-pin | Rezeptwortlaut; Schaden: Doku driftet. |
| `test_update_team.py` | `test_cac_recipe_requires_fresh_native_checks_and_journaled_recovery` | CAC-Rezept verlangt frische Native-Checks und Journal-Recovery | prose-pin | Rezeptwortlaut; Schaden: Doku driftet. |
| `test_update_team.py` | `test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat` | Datei-Only-Update lässt Altcompanions pending, schreibt Fremdes nicht | behaviour | CAC-Sonderfall; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_cac_file_rollback_leaves_simulated_companion_changes_for_operator` | Datei-Rollback lässt Companion-Änderungen beim Operator | behaviour | CAC-Sonderfall; Schaden: Regression unbemerkt. |

### 2.2 Teilweise (84)

| Datei | Methode | Prüft | Art | Begründung |
|---|---|---|---|---|
| `test_brownfield_planning.py` | `test_specialist_scenarios_retain_operative_gates` | Vier Referenzen behalten Import-, Daten- und Reopen-Gates | prose-pin | Gates betreffen Datenmutation und Reopen, sind aber nur als Wortlaut gesichert. |
| `test_brownfield_planning.py` | `test_cards_carry_no_skill_pin` | Karten dürfen kein skills-Feld setzen | prose-pin | Sichert einen realen Ausfall (Worker starb an nicht ladbarem Pin), aber nur als Textregel. |
| `test_brownfield_planning.py` | `test_progress_policy_preserves_explicit_and_native_limits_only` | Fortschrittsregel behält nur explizite und native Grenzen | prose-pin | Betrifft Budget- und Berechtigungsgrenzen, sichert sie nur sprachlich. |
| `test_brownfield_planning.py` | `test_recovery_binds_continuation_to_verified_commit_and_existing_card` | Fortsetzung an verifizierten Commit und bestehende Karte gebunden | prose-pin | Verhindert Arbeit auf falschem Commit, aber nur als Wortlaut. |
| `test_brownfield_planning.py` | `test_operator_preview_handoff_checks_owner_state_and_command_scope` | Operator-Abnahme prüft Eigentümer, Credential-Rotation und Befehlsumfang | prose-pin | Beruehrt Credential- und Berechtigungsgrenzen, nur als Text gesichert. |
| `test_build_evidence.py` | `test_reference_carries_mode_specific_rules` | Drei Referenzen tragen Build-Modus-, Container- und JFR-Regeln | prose-pin | Enthält destructive-op-Grenzen (kein global prune), aber nur als Wortlaut. |
| `test_build_evidence.py` | `test_role_rules_and_grant_ownership` | Rollen ändern ihre command_allowlist nicht selbst | prose-pin | Schützt eine Berechtigungsgrenze, nur als Satz in drei Vorlagen. |
| `test_build_evidence.py` | `test_setup_and_update_grant_scoped_commands_and_read_back` | setup.md beschreibt Grant-Merge, Readback und Verbote | prose-pin | Rezepttext für Erlaubnisse; Verhalten prüfen die Grant-Tests. |
| `test_build_evidence.py` | `test_project_grant_blocks_are_independent_of_docker_and_uninstalled_environments` | Grant-Bloecke funktionieren ohne Docker und ohne installierte Umgebung | behaviour | Randfall des Merges; Fehler fällt sonst erst beim Kunden auf. |
| `test_build_evidence.py` | `test_project_grant_readback_is_compared_with_the_prior_merged_list` | Readback wird gegen die zuvor gemergte Liste verglichen | behaviour | Sichert Readback, ist von den Konvergenztests überdeckt. |
| `test_build_evidence.py` | `test_conditional_grant_entries_are_opt_in_and_added_once` | Bedingter user-Grant nur auf Zuruf und nur einmal | behaviour | Kleiner Sonderfall der Grant-Idempotenz. |
| `test_build_evidence.py` | `test_new_setup_records_one_project_password_choice_without_a_role_secret` | Setup fragt das Demo-Passwort einmal und legt es projektlokal ab | prose-pin | Betrifft Secret-Ablage und Rollenfelder, prüft nur Rezept- und Vorlagentext. |
| `test_build_evidence.py` | `test_environment_adoption_retires_the_setup_value_and_keeps_roles_inactive` | 4.0.0-Adoption entfernt DEMO_PASSWORD, Rollen bleiben bis Readback inaktiv | prose-pin | Sicherheitsrelevante Reihenfolge, aber nur Rezeptwortlaut. |
| `test_build_evidence.py` | `test_managed_files_are_authoritative_and_adaptations_carry_path_and_version` | Verwaltete Ziele autoritativ; Anpassungen nennen Pfad und Version | prose-pin | Betrifft Update-Entscheidung über eigene Zusätze, nur als Satz. |
| `test_dev_environment.py` | `test_recipes_copy_selected_paths_with_git_modes_and_load_references` | Rezept nennt Revision, Modus 100755, native Discovery und Referenzen | prose-pin | Rezepttext; Modus und Revision sind installrelevant, aber ungeprüft. |
| `test_dev_environment.py` | `test_setup_acquires_fixed_commits_and_delivers_to_every_profile` | Setup akquiriert feste Commits und liefert an jedes Zielprofil | prose-pin | Kernschritt der Installation, nur als Textzitat geprüft. |
| `test_dev_environment.py` | `test_setup_readback_names_both_skills_in_every_profile` | Readback nennt beide Skills in jedem zugewiesenen Profil | prose-pin | Readback ist die Installationsbestaetigung, hier nur als Satz. |
| `test_dev_environment.py` | `test_setup_and_update_link_both_acquisition_recipes` | setup.md und update.md verlinken beide Akquisitionsrezepte | structure | Toter Link bricht den Installationspfad, aber nur für Menschen. |
| `test_dev_environment.py` | `test_role_contracts_route_environment_work_and_keep_no_retired_skill` | Drei Rollen routen Umgebungsarbeit, kein ausgemustertes Skill | prose-pin | Negativprüfung auf Altlasten schützt, der Rest ist Wortlaut. |
| `test_dev_environment.py` | `test_planner_demo_report_uses_provisioned_demo_accounts_or_reports_block` | Demo-Bericht nutzt provisionierte Konten, Passwoerter bleiben von Karten fern | prose-pin | Secret-Grenze, aber nur als Rollentext gepinnt. |
| `test_devteam_cleanup.py` | `test_frontmatter_name_and_trigger_are_explicit` | Frontmatter-Name und Auslöser des Skills gesetzt | structure | Name und Auffindbarkeit sind laderelevant, die Beschreibung ist Wortlaut. |
| `test_devteam_cleanup.py` | `test_branch_and_evidence_protection_is_stated` | Skill verbietet Löschen von Evidenz und nicht freigegebenen Branches | prose-pin | Schützt vor Datenverlust, aber nur als Satz im Skilltext. |
| `test_diagnosing_bugs.py` | `test_secrets_scope_and_existing_native_guards_remain_binding` | Diagnose verbietet Secret-Expansion und überschreitet keine Betriebsrechte | prose-pin | Sicherheitsgrenze, aber nur als Wortlaut im Skill. |
| `test_diagnosing_bugs.py` | `test_coder_explicit_routing_and_validation_survive_renderer` | Coder-SOUL und Codex-Agents verlangen den Diagnose-Cue | prose-pin | Bleibt die Gleichheit von Rendering und Platzhalterersetzung; der Satzkatalog nicht. |
| `test_diagnosing_bugs.py` | `test_delivery_loading_and_updates_use_existing_paths` | Sechs Rezepte erwaehnen das Skill, Integration nennt Zielpfad und Readback | prose-pin | Betrifft den Update-Pfad des Skills, ist aber reine Textsuche. |
| `test_diagnosing_bugs.py` | `test_export_relative_links_and_contract_mutations` | Exportkopie behält relative Links, Vertragsmutationen und Zielrolle | structure | Prüft Exportierbarkeit und Manifestkonsistenz, nicht den Lauf. |
| `test_prototype.py` | `test_metadata_and_conditional_branch_loading` | Frontmatter und bedingte LOGIC/UI-Verweise im SKILL.md | structure | Metadaten sind laderelevant, der Rest ist Wortlaut. |
| `test_render_reasoning.py` | `test_authoring_contract_is_project_owned` | Paket enthält cac-authoring.md und Team-Codex-Text, keine Altkomponenten | structure | Sichert mitgelieferte Autorenreferenz, nicht die Installation. |
| `test_render_reasoning.py` | `test_manifest_export_contains_authoring_and_codex_texts` | Export aus Manifestdateien enthält AGENTS.md und Autorenreferenz | structure | Prüft Exportvollständigkeit, nicht den echten Lieferpfad. |
| `test_render_reasoning.py` | `test_demo_handover_is_planned_released_and_checked_by_the_named_role` | Demo-Handover in drei Rollen inklusive secret-freier Karte | prose-pin | Überwiegend Literale; bleibt nur, dass kein Platzhalter im Output steht. |
| `test_render_reasoning.py` | `test_codex_routing_and_cli_use_concrete_values` | Coder nennt konkrete Reasoning-, Modell- und Thread-Werte | prose-pin | Fünf Literalsätze; bleibt nur die Zusicherung ohne Platzhalterreste. |
| `test_render_reasoning.py` | `test_voltagent_specialists_keep_original_settings_outside_parent_matrix` | VoltAgent-Spezialisten behalten eigene Modell- und Reasoningwerte | prose-pin | Setzt low/medium in einen Satz ein (bleibt), prüft sonst nur Literale. |
| `test_render_reasoning.py` | `test_voltagent_source_contract_is_pinned_and_unchanged` | Upstream-Komponente: 40-Zeichen-Revision, Lizenz, sechs Subpfade | structure | Sichert Pinning und Lieferumfang, nicht das Einspielen. |
| `test_render_reasoning.py` | `test_coder_routes_decisions_outside_its_mandate_to_planner` | Coder routet Entscheidungen an den Planner, validiert das Profilfeld | prose-pin | Bleibt, dass PLANNER_PROFILE eingesetzt und ein falsches Profil abgelehnt wird; der Satzkatalog nicht. |
| `test_render_reasoning.py` | `test_wait_window_matches_the_configured_terminal_timeout` | Wait-Fenster in Coder und Reviewer entspricht dem gesetzten terminal.timeout | structure | Prüft Settings-Konsistenz, zusätzlich aber exakte Byte- und Zeilenzahlen. |
| `test_render_reasoning.py` | `test_worker_wait_cap_and_card_hang_cap_are_recipe_level` | Warte- und Haengegrenzen stehen im Rezept, nicht im Rollentext | prose-pin | Betrifft gesetzte Timeout-Werte, prüft sie nur als Textzeilen. |
| `test_render_reasoning.py` | `test_reviewer_preserves_external_permission_limits_and_ordinary_checks` | Reviewer erhält keine zusätzlichen externen Rechte | prose-pin | Berechtigungsgrenze, aber nur als Satz in der Vorlage. |
| `test_render_reasoning.py` | `test_cac_delivery_precedes_personalization_and_role_readback_follows_write` | CAC-Lieferung vor Personalisierung, Readback nach dem Schreiben | prose-pin | Reihenfolge im Setup-Rezept ist installrelevant, aber nur Text. |
| `test_render_reasoning.py` | `test_planner_story_and_card_contract_survives_rendering` | Planner-Kartenvertrag überlebt das Rendern | prose-pin | Bleibt, dass der Rollenname an der Platzhalterstelle steht; der Satzkatalog nicht. |
| `test_render_reasoning.py` | `test_new_planner_explicitly_enables_native_kanban_on_each_surface` | Planner aktiviert Kanban für cli, mattermost und api_server mit Readback | prose-pin | Betrifft gesetzte Tool-Settings, prüft nur Rezeptzeilen. |
| `test_render_reasoning.py` | `test_setup_readback_requires_kanban_availability_not_only_board_settings` | Verifikation prüft Tool-Verfuegbarkeit je Plattform | prose-pin | Readback-Rezept für Tool-Settings, aber nur als Text. |
| `test_render_reasoning.py` | `test_retirement_scope_is_general_and_identity_resolved` | Ausmusterung loest Identitaet gegen das Manifest auf und raet nie | prose-pin | Verhindert Löschen auf Verdacht, aber nur Rezeptwortlaut. |
| `test_render_reasoning.py` | `test_retirement_requires_preapply_pending_state_and_verified_resume` | Ausmusterung sichert vor dem Entfernen und verifiziert danach | prose-pin | Backup vor Löschung ist eine Sicherheitsgrenze, hier nur Text. |
| `test_render_reasoning.py` | `test_original_questionnaire_is_planner_only_and_request_driven` | to-questionnaire ist Planner-only, im Rezept und in der Planung verlinkt | structure | Prüft Lieferzuordnung und Verweise, nicht den Lauf. |
| `test_render_reasoning.py` | `test_setup_uses_native_pins_and_unchanged_local_codex_plugin_source` | Setup nutzt native Plugin-Pins und unveränderte Ponytail-Quelle | prose-pin | Betrifft Installationsbefehle, ist aber nur Rezepttext. |
| `test_render_reasoning.py` | `test_plugin_delivery_requires_live_resolution_not_only_installed_files` | Plugin gilt erst bei lebender Aufloesung als geliefert | prose-pin | Trifft die Lücke zwischen Dateien und Nutzbarkeit, aber nur als Text. |
| `test_render_reasoning.py` | `test_companion_update_covers_all_assets_before_completion` | Companion-Update prüft alle Assets vor Abschluss | prose-pin | Betrifft Update-Vollständigkeit, jedoch nur als Rezeptkatalog. |
| `test_render_reasoning.py` | `test_evidence_reuse_preserves_required_final_state_gates` | Evidenz-Wiederverwendung erhält Final-State-Gates | prose-pin | Final-State-Gate ist eine echte Abnahmegrenze, hier nur Text. |
| `test_retro.py` | `test_frontmatter_trigger_and_identity` | Frontmatter-Name, Version, Lizenz und drei Auslöser | structure | Name und Version sind laderelevant, die Auslöser sind Wortlaut. |
| `test_review_investigation.py` | `test_helpers_receive_neutral_exact_state_and_role_limits` | Helfer erhalten exakten Stand, getrennte Aufträge und Read-only-Grenzen | prose-pin | Enthält Berechtigungsgrenzen der Helfer, aber nur als gerenderter Text. |
| `test_review_investigation.py` | `test_baseline_native_outcomes_and_final_state_checks_remain` | Basispflichten und Final-State-Prüfungen bleiben erhalten | prose-pin | Final-State-Gate ist eine echte Grenze, hier nur als Text. |
| `test_review_investigation.py` | `test_manifest_export_contains_method_in_reviewer_soul_without_new_skill` | Reviewer-Methode steckt im SOUL-Export, kein neues Skill | structure | Prüft Manifest-Export und Transportpfad, nicht die Installation. |
| `test_setup_settings.py` | `test_an_unknown_argument_never_echoes_a_supplied_value` | Unbekanntes Argument gibt den übergebenen Wert nicht zurück | safety | Sicherheitsgrenze, weitgehend von der Ablehnung des --value-Arguments abgedeckt. |
| `test_team_engine.py` | `test_setup_gates_completion_on_recorded_engine` | setup.md stellt den Engine-Abschnitt vor Abschluss und Summary | prose-pin | Reihenfolge der Rezeptabschnitte; betrifft den Abschluss-Readback, nur als Text. |
| `test_team_engine.py` | `test_absent_unit_readback_requests_empty_properties` | Fehlende Unit liefert leere Properties statt Fehler | behaviour | Randfall des Readbacks bei frischer Installation. |
| `test_triage_recovery.py` | `test_native_transition_preserves_spec_counters_and_child_gate` | Recovery setzt Karte auf ready, erhält Zaehler und Kind-Gate | behaviour | Verhalten des mitinstallierten Skripts, aber nicht Teil des Maker-Ziels. |
| `test_triage_recovery.py` | `test_parent_keeps_recovered_card_in_todo` | Karte mit blockiertem Parent landet in todo | behaviour | Parent-Gate des Skripts; Randfall außerhalb des Ziels. |
| `test_triage_recovery.py` | `test_request_changes_reapplies_parent_gate_and_rejects_stale_owner` | request_changes prüft Parent-Gate und lehnt veralteten Eigentümer ab | behaviour | Stale-Owner-Ablehnung schützt, der Rest ist Board-Semantik. |
| `test_update_team.py` | `test_keep_rejects_unmodified_target` | keep auf unverändertes Ziel wird abgelehnt | behaviour | Verhindert sinnlose Auswahl, ein Eingabefehler-Randfall. |
| `test_update_team.py` | `test_pre290_installation_adopts_confirmed_codex_paths` | 2.8.x-Installation übernimmt bestätigte Codex-Pfade, verlangt Bindungen | behaviour | Alte-Team-Migration; Schaden: Regression unbemerkt. |
| `test_update_team.py` | `test_fresh_team_needs_no_demo_password_and_renders_none` | Auch unsichere Altwerte werden nicht gerendert | safety | Sicherheitsgrenze, weitgehend von den Nachbartests abgedeckt. |
| `test_update_team.py` | `test_old_installation_missing_path_binding_stops_without_writes` | Fehlende Pfadbindung stoppt ohne Schreiben | safety | Schutz vor Teilinstallation, betrifft nur Altbestände. |
| `test_update_team.py` | `test_old_installation_rejects_conflicting_planner_id` | Widerspruechliche Planner-ID wird abgelehnt | safety | Verhindert falsches Profil, nur für Altbestände relevant. |
| `test_update_team.py` | `test_old_copy_installation_adopts_bound_launcher_from_maker_setup` | Alte Kopie übernimmt den gebundenen Launcher aus dem Maker-Setup | behaviour | Migrationspfad für Bestandsteams. |
| `test_update_team.py` | `test_same_name_environment_replacement_is_not_retired_after_install` | Gleichnamige Umgebung wird nach Installation nicht ausgemustert | behaviour | Verhindert Löschen frisch installierter Dateien; Randfall der 4.0.0-Adoption. |
| `test_update_team.py` | `test_legacy_souls_preserve_drift_and_do_not_adopt_skills` | 1.0.0-SOULs behalten Drift, Skills werden nicht übernommen | behaviour | Altbestand ohne Skill-Baseline; Grenze bleibt wichtig, Fall selten. |
| `test_update_team.py` | `test_reviewer_investigation_reaches_existing_soul_and_replaces_local_policy` | Neue Reviewer-Methode erreicht bestehenden SOUL und ersetzt lokale Politik | behaviour | Belegt Template-Abgleich für einen einzelnen Abschnitt. |
| `test_update_team.py` | `test_reviewer_investigation_local_text_is_reported_and_replaced` | Lokaler Reviewtext wird gemeldet und ersetzt | behaviour | Variante des vorigen Tests mit kleinerem Umfang. |
| `test_update_team.py` | `test_local_managed_text_replacement_precedes_both_sides` | Gleichzeitige lokale und Upstream-Änderung wird zugunsten Upstream ersetzt | behaviour | Randfall des Merge, aber relevant für eigene Zusätze. |
| `test_update_team.py` | `test_domain_tree_addition_gates_files_without_installing_upstream` | Neuer Domain-Baum wird gegated und nicht selbst installiert | behaviour | Verhindert stilles Nachziehen von Upstream, Randfall. |
| `test_update_team.py` | `test_questionnaire_addition_gates_files_without_installing_upstream` | Neuer Questionnaire-Baum wird gegated und nicht selbst installiert | behaviour | Gleiche Grenze, anderer Baum. |
| `test_update_team.py` | `test_all_asset_pin_changes_gate_same_version_without_companion_writes` | Jede Pin-Änderung wird gegated, externe Assets bleiben unberührt | behaviour | Breite Charakterisierung, von Einzeltests teilweise abgedeckt. |
| `test_update_team.py` | `test_cac_quarantine_interruptions_and_coordinated_rollback` | Quarantaene-Unterbrechungen und Rollback laufen mit echten Dateien | behaviour | Belegt Rollback-Reihenfolge, betrifft nur die CAC-Migration. |
| `test_update_team.py` | `test_cac_quarantine_exposes_drift_and_preserves_occupied_shared_targets` | Drift, Hardlink und belegte Ziele werden erkannt und geschützt | safety | Hardlink- und Symlink-Schutz relevant, CAC-Kontext eng. |
| `test_update_team.py` | `test_cac_native_recheck_detects_new_claim_without_file_drift` | Neuer Claim wird ohne Dateiänderung erkannt | behaviour | Aktivitaetsprüfung, hier nur im CAC-Kontext. |
| `test_update_team.py` | `test_obsolete_classification_is_stable_across_preparations` | Klassifikation ist zwischen zwei Planlaeufen identisch | behaviour | Determinismus-Nachweis ohne eigenen Schutzwert. |
| `test_update_team.py` | `test_symlink_in_obsolete_tree_is_indeterminate` | Symlink im ausgemusterten Baum macht den Zustand unbestimmt | safety | Schützt vor Löschen über Links, Randfall. |
| `test_update_team.py` | `test_partially_missing_obsolete_tree_is_locally_modified` | Teilweise fehlender Baum gilt als lokal geändert | behaviour | Verhindert falsche Einstufung als unberührt. |
| `test_update_team.py` | `test_fully_removed_obsolete_tree_is_absent` | Vollständig entfernter Baum gilt als absent | behaviour | Zustandslogik der Ausmusterung. |
| `test_update_team.py` | `test_unknown_activity_is_not_reported_as_idle` | Unbekannte Aktivitaet wird nicht als idle gemeldet | safety | Fail-closed-Meldung, aber nur ein Zustandsfall. |
| `test_update_team.py` | `test_documented_exact_base_keeps_existing_local_changes` | Bestätigter Basiscommit übernimmt Bestand ohne Verlust lokaler Änderungen | behaviour | Altbestandsaufnahme, relevant für eigene Zusätze. |
| `test_update_team.py` | `test_missing_proposal_stops_with_clear_error` | Fehlendes Proposal bricht mit klarer Meldung ab | safety | Eingabefehlerpfad, kein Datenrisiko. |
| `test_update_team.py` | `test_present_empty_file_is_replaced_as_a_local_deviation` | Leere vorhandene Datei gilt als lokale Abweichung und wird ersetzt | behaviour | Grenzfall der Abweichungserkennung. |
| `test_update_team.py` | `test_malformed_inventory_entries_do_not_hide_valid_team` | Kaputte Inventareintraege verdecken kein gültiges Team | safety | Robustheit der Discovery, von den Record-Faellen teilweise abgedeckt. |

### 2.3 Behalten (137)

| Datei | Methode | Prüft | Art | Begründung |
|---|---|---|---|---|
| `test_bound_recovery.py` | `test_maker_installs_callable_binding_without_runtime_setup` | Erzeugter Launcher läuft ohne setup.md, quotet Task-IDs, lehnt falsche Argumentzahl ab | behaviour | Kern der Installation: gebundener Launcher muss nach Löschen von setup.md funktionieren. |
| `test_bound_recovery.py` | `test_binding_rejects_wrong_profile_and_script` | Binder verweigert fremdes Profil, fremdes Skript, relativen Interpreter, Zeilenumbruch | safety | Verhindert Launcher gegen fremdes Profil oder fremde DB. |
| `test_brownfield_planning.py` | `test_complete_skill_tree_is_in_manifest` | Dateibaum des Planner-Skills vollständig im Manifest, ohne Symlinks | structure | Nur so installiert der Maker jede Datei statt einer Teilmenge. |
| `test_brownfield_planning.py` | `test_references_are_reachable_and_links_resolve` | Referenzliste und relative Markdown-Links loesen auf | structure | Tote Links ergeben ein unbrauchbar installiertes Skill. |
| `test_build_evidence.py` | `test_complete_role_skill_tree_and_targets` | build-evidence: vier Dateien, Ziele Reviewer und Team-Codex, Manifesteintrag | structure | Definiert Empfänger und Vollständigkeit der Installation. |
| `test_build_evidence.py` | `test_bound_dev_grants_converge_without_rewriting_correct_roles` | Dokumentierter Grant-Block konvergiert für drei Profile, schreibt nur Fehlendes | behaviour | Kern von Settings setzen: idempotenter Merge ohne Verlust fremder Einträge. |
| `test_build_evidence.py` | `test_demo_and_docker_grants_preserve_existing_entries` | Demo- und Docker-Grants erhalten bestehende Einträge je Rolle | behaviour | Verhindert Überschreiben bestehender Erlaubnisse beim Setup. |
| `test_build_evidence.py` | `test_project_grant_merge_rejects_glob_launcher_entries` | Merge lehnt Glob-Metazeichen in Launcher-Einträgen ab | safety | Ein Glob-Grant würde beliebige Befehle freigeben. |
| `test_build_evidence.py` | `test_dev_grant_preview_and_input_failures_do_not_write` | Preview schreibt nicht; ungültige Eingaben und fehlender Launcher brechen ab | behaviour | Verhindert halbe Erlaubnislisten nach fehlerhaftem Setup. |
| `test_dev_environment.py` | `test_manifest_declares_both_components_for_all_hermes_roles` | Zwei Upstream-Komponenten mit Repo, Revision, Subpfaden und drei Zielprofilen | structure | Legt fest, was in Planner, Coder und Reviewer installiert wird. |
| `test_dev_environment.py` | `test_selected_paths_exclude_repository_planning_files` | Subpfade ohne AGENTS.md, HERMES.md, docs oder Repo-Tests | structure | Verhindert Planungsdateien des Upstream-Repos in Profilen. |
| `test_dev_environment.py` | `test_package_versions_match` | SKILL.md-Version entspricht manifest.json | structure | Versionsgleichheit ist Voraussetzung für Update-Erkennung. |
| `test_devteam_cleanup.py` | `test_manifest_binding_targets_planner_only` | cleanup-Skill im Manifest enthalten, nur Planner zugewiesen | structure | Definiert Zieldatei und Rolle der Installation. |
| `test_diagnosing_bugs.py` | `test_complete_owned_tree_has_exact_team_codex_assignment` | Skill-Baum vollständig, Ziel nur Team-Codex, Lizenz und Notice vorhanden | structure | Prüft vollständige Installation beim richtigen Empfänger. |
| `test_diagnosing_bugs.py` | `test_metadata_remains_implicitly_callable_and_portable` | Frontmatter, Version und keine absoluten Pfade im Skill | structure | Falscher Name oder absolute Pfade brechen die portierbare Installation. |
| `test_prototype.py` | `test_complete_planner_only_package_and_export_inventory` | Fünf Paketdateien, Planner-only, Manifest, keine absoluten Pfade | structure | Sichert vollständige Installation nur im Planner. |
| `test_render_reasoning.py` | `test_role_fields_and_manifest_match` | Platzhalterfelder je Rolle entsprechen den Manifest-render_fields | structure | Falsche Feldlisten brechen das Rendern der drei Rollen. |
| `test_render_reasoning.py` | `test_missing_reasoning_values_are_rejected` | Renderer verweigert fehlende Reasoning-Werte | render | Sonst entsteht ein SOUL mit Lücke oder falschem Standardwert. |
| `test_render_reasoning.py` | `test_new_role_templates_carry_no_demonstration_password_field` | Keine Rollenvorlage enthält ein DEMO_PASSWORD-Feld | safety | Verhindert Secrets in gerenderten SOULs und Profilen. |
| `test_render_reasoning.py` | `test_historical_demo_password_render_keeps_literal_semantics` | Altes Manifest rendert Literal, lehnt unsichere Werte ab | safety | Sichert Update-Pfad alter Teams und verhindert Injection. |
| `test_render_reasoning.py` | `test_codex_path_fields_are_required_and_absolute` | CODEX_BINARY, PROCESS_HOME und HOME sind Pflicht und absolut | render | Relativer oder fehlender Pfad macht die installierte Rolle unbrauchbar. |
| `test_render_reasoning.py` | `test_rendered_codex_command_preserves_paths_arguments_and_stdin` | Gerenderter Codex-Befehl läuft mit Quoting, argv, stdin und Env | render | Führt das gerenderte Rezept aus und prüft die eingesetzten Werte. |
| `test_render_reasoning.py` | `test_rendered_codex_resume_uses_recorded_session_and_followup_prompt` | Resume-Befehl nutzt Session-ID, Modell und Follow-up-Prompt | render | Prüft die Wertersetzung im zweiten Rezept. |
| `test_render_reasoning.py` | `test_native_tokens_are_not_fixed_to_one_provider` | Renderer akzeptiert medium/high, low/xhigh und Zahlenwerte | render | Prüft, dass der eingesetzte Wert im Output erscheint, providerunabhaengig. |
| `test_render_reasoning.py` | `test_reasoning_values_cannot_inject_cli_or_instructions` | Reasoning-Werte mit Leerzeichen, Umbruch oder Shell-Teilen abgelehnt | safety | Sonst landen injizierte Fragmente im SOUL und in CLI-Aufrufen. |
| `test_render_reasoning.py` | `test_planner_renders_confirmed_workspace_and_separate_repository_roots` | Planner rendert bestätigten Workspace und getrennte Repo-Wurzeln absolut | render | Falsche oder relative Pfade brechen jede installierte Planung. |
| `test_render_reasoning.py` | `test_nonplaceholder_bytes_preserved` | Renderer ersetzt nur Platzhalter, alle anderen Bytes bleiben gleich | render | Faengt stille Renderer-Änderungen, die installierte SOULs verändern. |
| `test_render_reasoning.py` | `test_default_equipment_retains_other_roles_and_sdlc` | Zielmatrix aller Own-Skills und Upstream-Komponenten bleibt unverändert | structure | Diese Matrix ist der Installationsplan für drei Profile. |
| `test_render_reasoning.py` | `test_owned_retro_delivery_and_collision_contract` | retro ist Planner-only, vollständig inventarisiert, kollisionsbehandelt | structure | Sichert Manifest und Dateibestand des mitgelieferten Skills. |
| `test_render_reasoning.py` | `test_original_domain_tree_is_planner_only_in_existing_component` | grill-me trägt vier Subpfade und Lizenz, Planner-only | structure | Legt fest, welche Upstream-Bäume in welches Profil gehen. |
| `test_render_reasoning.py` | `test_independent_assets_have_commit_targets_not_hermes_pins` | Upstream-Assets tragen Commit-Pins, native Komponenten nicht | structure | Falsche Pins installieren fremde oder falsche Staende. |
| `test_retro.py` | `test_complete_portable_package` | Fünf Paketdateien, keine Symlinks, keine absoluten Pfade | structure | Sichert vollständige und portable Installation des Planner-Skills. |
| `test_retro.py` | `test_all_local_markdown_links_resolve_inside_package` | Alle relativen Markdown-Links bleiben im Paket und existieren | structure | Tote Links machen das installierte Skill unbrauchbar. |
| `test_setup_settings.py` | `test_shared_choice_creates_a_private_operator_file` | Geteiltes Passwort landet in Datei mit Modus 0600 beim Eigentümer | safety | Kern des Settings-Schreibens: Secret bleibt privat. |
| `test_setup_settings.py` | `test_random_choice_stores_the_mode_without_a_value` | Zufallsmodus speichert nur den Modus | behaviour | Der Modus ist die gesetzte Einstellung; kein Wert darf entstehen. |
| `test_setup_settings.py` | `test_skip_writes_no_file_and_no_directory` | Skip legt weder Datei noch Verzeichnis an | behaviour | Skip ist gültig und darf keine Spur hinterlassen. |
| `test_setup_settings.py` | `test_skip_keeps_an_existing_choice_untouched` | Skip lässt eine bestehende Wahl bytegleich | behaviour | Erneutes Setup darf eine Operatorwahl nicht überschreiben. |
| `test_setup_settings.py` | `test_unrelated_keys_are_preserved_on_write` | Fremde Schlüssel in settings.json bleiben erhalten | behaviour | Settings-Schreiben darf keine fremden Werte verlieren. |
| `test_setup_settings.py` | `test_existing_choice_wins_on_resume` | Bestehende Wahl gewinnt beim Wiederaufsetzen | behaviour | Verhindert Überschreiben durch einen zweiten Lauf. |
| `test_setup_settings.py` | `test_later_operator_choice_is_not_overwritten` | Spaetere Operatorwahl bleibt unangetastet | behaviour | Gleiche Grenze gegen manuelle Änderungen. |
| `test_setup_settings.py` | `test_existing_secret_in_a_tracked_file_blocks` | Bereits versioniertes Secret blockiert den Lauf | safety | Verhindert Secret in Git. |
| `test_setup_settings.py` | `test_existing_secret_adds_the_narrow_rule_without_changing_the_choice` | Bestehendes Secret erhält enge Ignore-Regel, Wahl bleibt gleich | safety | Schliesst die Git-Lücke ohne Änderung der Entscheidung. |
| `test_setup_settings.py` | `test_malformed_settings_block_before_mutation` | Sechs kaputte settings.json-Varianten blockieren vor jeder Änderung | safety | Verhindert Datenverlust durch Überschreiben. |
| `test_setup_settings.py` | `test_duplicate_json_keys_block` | Doppelte JSON-Schlüssel blockieren | safety | Doppelte Schlüssel machen die Wahl mehrdeutig. |
| `test_setup_settings.py` | `test_non_private_existing_file_blocks` | Bestehende Datei mit Modus 0644 blockiert | safety | Ein weltlesbares Secret darf nicht weiterverwendet werden. |
| `test_setup_settings.py` | `test_symlinked_settings_file_blocks` | Symlink als settings.json blockiert | safety | Verhindert Schreiben außerhalb des Projektbereichs. |
| `test_setup_settings.py` | `test_symlinked_demo_directory_blocks` | Symlink als demo-Verzeichnis blockiert | safety | Verhindert Secret-Ablage an fremdem Ort. |
| `test_setup_settings.py` | `test_relative_or_missing_project_blocks` | Relativer, leerer, fehlender oder Datei-Pfad als Projekt blockiert | safety | Nur ein absolutes bestehendes Projektverzeichnis ist gültig. |
| `test_setup_settings.py` | `test_invalid_choice_blocks_before_creating_anything` | Sieben ungültige Wahlformen blockieren ohne Verzeichnis | safety | Verhindert halbe Zustaende bei fehlerhafter Eingabe. |
| `test_setup_settings.py` | `test_tracked_destination_blocks_the_write` | Versioniertes Ziel blockiert den Schreibvorgang | safety | Ein getracktes settings.json würde das Secret committen. |
| `test_setup_settings.py` | `test_git_root_writes_a_narrow_ignore_rule_and_verifies_it` | Im Git-Root wird eine enge Ignore-Regel geschrieben und geprüft | safety | Ohne verifizierte Regel landet das Secret im Repository. |
| `test_setup_settings.py` | `test_existing_project_ignore_rules_are_preserved_and_rule_added_once` | Bestehende Ignore-Regeln bleiben, die neue wird einmal gesetzt | behaviour | Idempotenz und Erhalt fremder Regeln. |
| `test_setup_settings.py` | `test_already_ignored_destination_needs_no_rule` | Bereits ignorierter Pfad bekommt keine zweite Regel | behaviour | Verhindert Regelwildwuchs bei Wiederholung. |
| `test_setup_settings.py` | `test_secret_staging_stays_outside_the_git_work_tree` | Temporaere Secret-Datei liegt im Git-Verzeichnis, nicht im Worktree | safety | Sonst wäre das Secret kurzzeitig versionierbar. |
| `test_setup_settings.py` | `test_outside_git_writes_no_repository_and_no_ignore_file` | Ausserhalb von Git entsteht kein Repo und keine Ignore-Datei | behaviour | Der Writer darf keine Repository-Struktur erfinden. |
| `test_setup_settings.py` | `test_unwritable_demo_directory_blocks_before_the_secret` | Nicht beschreibbares demo-Verzeichnis blockiert vor dem Secret | safety | Verhindert einen halben Schreibvorgang. |
| `test_setup_settings.py` | `test_unwritable_destination_leaves_the_ignore_file_unchanged` | Fehlgeschlagenes Schreiben lässt die Ignore-Datei unverändert | safety | Kein Zustand mit Regel ohne Secret. |
| `test_setup_settings.py` | `test_world_writable_demo_directory_blocks` | Weltbeschreibbares demo-Verzeichnis blockiert | safety | Solches Verzeichnis erlaubt Fremdzugriff auf das Secret. |
| `test_setup_settings.py` | `test_summary_never_contains_the_value` | Die Zusammenfassung enthält den Wert nie | safety | Der Wert darf nicht in Logs oder Ausgaben auftauchen. |
| `test_setup_settings.py` | `test_shared_value_is_read_from_stdin_only` | Geteilter Wert kommt nur über stdin, nicht in die Ausgabe | safety | Verhindert Secret in Argumentliste, Historie oder Log. |
| `test_setup_settings.py` | `test_random_mode_needs_no_stdin` | Zufallsmodus funktioniert ohne stdin | behaviour | Einfacher Pfad, aber Teil der Settings-Funktion. |
| `test_setup_settings.py` | `test_empty_or_multiline_stdin_is_refused_without_a_file` | Leeres, mehrzeiliges oder NUL-haltiges stdin wird ohne Datei abgelehnt | safety | Mehrzeilige Secrets brechen Datei und Geheimhaltung. |
| `test_setup_settings.py` | `test_a_password_argument_is_not_accepted` | Ein --value-Argument wird nicht akzeptiert | safety | Passwort auf der Kommandozeile ist für andere Prozesse sichtbar. |
| `test_setup_settings.py` | `test_refusal_message_never_echoes_the_value` | Fehlermeldungen geben den Wert nicht aus | safety | Sonst landet das Secret in Logs und Ticketausgaben. |
| `test_team_engine.py` | `test_ships_engine_helper_and_its_test` | team_engine.py und sein Test sind im Manifest und vorhanden | structure | Der Updater braucht das Hilfsmodul im Paket. |
| `test_team_engine.py` | `test_create_and_explicit_reuse_preserve_existing_defaults` | Engine-Plan erzeugt oder nutzt Kontext, ohne beim Planen zu schreiben | behaviour | Kern der Dev-Engine, die der Maker beim Setup anlegt. |
| `test_team_engine.py` | `test_shared_or_drifted_target_stops_before_writes` | Geteilter oder abweichender Endpunkt stoppt vor jedem Schreibzugriff | safety | Verhindert Überschreiben fremder Docker-Kontexte. |
| `test_team_engine.py` | `test_interrupted_create_resumes_without_another_start` | Unterbrochene Erstellung setzt fort, ohne doppelt zu starten | behaviour | Wiederaufnahme ist Teil des Setup-Versprechens. |
| `test_team_engine.py` | `test_launcher_snapshot_retains_prior_binding_and_exact_bytes` | Launcher-Snapshot behält Bindung und exakte Bytes | behaviour | Grundlage für Rücknahme und Drift-Erkennung. |
| `test_triage_recovery.py` | `test_missing_nontriage_and_active_run_refuse_without_mutation` | Fehlende, nicht-Triage- oder laufende Karte wird ohne Mutation abgelehnt | safety | Verhindert Mutation an falscher oder aktiver Karte. |
| `test_triage_recovery.py` | `test_wrong_path_does_not_create_database` | Falscher DB-Pfad erzeugt keine Datenbank | safety | Sonst entsteht eine leere Board-Datei an beliebiger Stelle. |
| `test_triage_recovery.py` | `test_native_denial_propagates_without_sql_fallback` | Native Verweigerung wird durchgereicht, kein SQL-Ersatzweg | safety | Ein Fallback würde native Guards umgehen. |
| `test_triage_recovery.py` | `test_delegation_guard_denial_leaves_synthetic_board_unchanged` | Delegations-Guard verweigert, Board bleibt unverändert | safety | Verhindert Schreibzugriff aus Delegationskontexten. |
| `test_triage_recovery.py` | `test_signature_drift_refuses_before_transition` | Geänderte native Signatur wird vor der Transition erkannt | safety | Verhindert Aufruf einer inkompatiblen API. |
| `test_triage_recovery.py` | `test_cli_uses_explicit_db_despite_inherited_board_override` | CLI nutzt gebundene DB trotz gesetzter Board-Umgebungsvariable | safety | Verhindert Schreiben in das falsche Board. |
| `test_triage_recovery.py` | `test_active_claim_and_done_are_not_recovered_again` | Aktive und erledigte Karten werden nicht erneut recovered | safety | Verhindert Eingriff in laufende oder abgeschlossene Arbeit. |
| `test_update_team.py` | `test_codex_readback_cli_rejects_missing_top_level_settings` | init bricht ab, wenn der Codex-Config Modell und Reasoning nicht enthält | behaviour | Sonst installiert der Maker Rollen, die nicht starten können. |
| `test_update_team.py` | `test_codex_readback_rejects_wrong_saved_values` | Fünf abweichende Codex-Configs werden mit Pfad und ohne Secret abgelehnt | behaviour | Prüft gespeicherte Werte gegen die bestätigten Werte. |
| `test_update_team.py` | `test_codex_readback_rejects_missing_confirmed_model` | Fehlendes CODEX_MODEL in der Setup-Datei bricht ab | behaviour | Verhindert Rendern mit leerem Modellfeld. |
| `test_update_team.py` | `test_codex_readback_rejects_blank_confirmed_effort` | Leerer Reasoning-Wert bricht ab | behaviour | Ein leerer Wert würde unbrauchbar in die Rolle gerendert. |
| `test_update_team.py` | `test_codex_readback_rejects_missing_or_invalid_toml` | Fehlende, binaere oder kaputte TOML bricht ab, ohne Inhalt zu leaken | behaviour | Kein Installationslauf auf unlesbarer Konfiguration. |
| `test_update_team.py` | `test_codex_readback_propagates_config_read_failure_before_writes` | Lesefehler der Config wird vor jedem Schreiben durchgereicht | safety | Verhindert Schreiben auf Basis unbekannter Ausgangslage. |
| `test_update_team.py` | `test_codex_readback_ignores_ambient_config_homes` | Umgebungs-HOME und CODEX_HOME ersetzen den bestätigten Pfad nicht | safety | Sonst prüfte der Maker eine fremde Konfiguration. |
| `test_update_team.py` | `test_codex_readback_rejects_relocated_and_symlinked_config` | Verschobenes CODEX_HOME und symlinkte Config werden abgelehnt | safety | Verhindert Lesen und Schreiben über fremde Pfade. |
| `test_update_team.py` | `test_codex_readback_retry_preserves_unmanaged_config` | Wiederholung lässt nicht verwaltete Config-Abschnitte unverändert | behaviour | Der Maker darf fremde Provider-Abschnitte nicht überschreiben. |
| `test_update_team.py` | `test_keep_plan_apply_and_followup` | Eigene Zusätze werden auf Wunsch erhalten, neu gebaselined, nicht erneut gemeldet | behaviour | Zentrale Update-Frage: eigene Zusätze erhalten oder ersetzen. |
| `test_update_team.py` | `test_apply_rejects_settings_type_drift` | Manipulierter Settings-Typ im Proposal blockiert apply | safety | Sonst würden falsch typisierte Settings geschrieben. |
| `test_update_team.py` | `test_settings_required_only_in_target_manifest` | Zielmanifest braucht settings, Quellmanifest nicht | structure | Klaert, woher die zu setzenden Settings kommen. |
| `test_update_team.py` | `test_setup_scalars_survive_initialize_discovery_and_update` | Skalare Setup-Werte überleben Init, Discovery und Update typgleich | behaviour | Sonst verliert das Update bestätigte Einstellungen. |
| `test_update_team.py` | `test_setup_values_reject_structures_and_non_json_numbers` | Strukturen, NaN und Infinity in Setup-Werten werden abgelehnt | safety | Verhindert kaputte oder nicht serialisierbare Metadaten. |
| `test_update_team.py` | `test_setup_record_template_preserves_update_round_trip` | Setup-Vorlage, Launcher und Record überstehen den vollen Rundlauf | behaviour | Deckt Installation, Update, Rollback und Dateimodi in einem Lauf ab. |
| `test_update_team.py` | `test_codex_process_home_conflict_is_rejected` | Abweichendes CODEX_PROCESS_HOME wird abgelehnt | safety | Verhindert Betrieb mit fremdem Prozess-Home. |
| `test_update_team.py` | `test_fresh_team_records_and_renders_no_demonstration_password` | Frisches Team speichert und rendert kein Demo-Passwort | safety | Kern der Secret-Grenze bei der Profilanlage. |
| `test_update_team.py` | `test_311_adoption_retires_password_and_accepts_a_fresh_choice_or_skip` | 3.1.1-Adoption entfernt das Passwort, neue Wahl oder Skip bleibt möglich | safety | Entfernt ein Altsecret, ohne es in Ausgaben zu zeigen. |
| `test_update_team.py` | `test_cli_redaction_swaps_only_the_rendered_literal` | Redaktion ersetzt nur das gerenderte Literal, sonst withholding | safety | Verhindert Secret-Leak in CLI-Ausgaben und Proposals. |
| `test_update_team.py` | `test_bound_launcher_is_regenerated_and_binding_survives_updates` | Gebundener Launcher wird neu erzeugt, Bindung überlebt Updates | behaviour | Der installierte Recovery-Launcher muss Updates überstehen. |
| `test_update_team.py` | `test_complete_skill_tree_and_personalized_baseline` | Alle Skilldateien werden je Zielrolle vollständig gemappt und gebaselined | structure | Direkter Nachweis von vorher nicht da, danach da. |
| `test_update_team.py` | `test_new_recovery_script_is_delivered_by_existing_updater` | Neu hinzugekommenes Skript wird vom bestehenden Updater nachgeliefert | behaviour | Genau der Update-Fall: fehlende Datei nachziehen. |
| `test_update_team.py` | `test_prototype_complete_tree_maps_only_to_planner` | prototype-Baum geht vollständig nur an den Planner, ersetzt lokale Notiz | behaviour | Belegt Skill-Installation und Zusatzbehandlung für ein neues Skill. |
| `test_update_team.py` | `test_new_prototype_tree_collision_and_guarded_rollback` | Kollision mit fremdem Skill blockiert, Rollback behält neue Dateien | behaviour | Verhindert Überschreiben fremder Skills bei der Installation. |
| `test_update_team.py` | `test_new_owned_diagnosis_tree_maps_only_to_codex_and_retains_rollback_additions` | Diagnose-Baum nur an Team-Codex, Abhaengigkeitsgate greift | behaviour | Prüft Zielrolle, Gate und Rollback für ein nachgereichtes Skill. |
| `test_update_team.py` | `test_new_owned_diagnosis_collision_withholds_and_existing_local_edits_survive` | Kollision wird zurückgehalten, lokale Änderungen überleben bis zur Ersetzung | behaviour | Verhindert Datenverlust bei gleichnamigem Fremdskill. |
| `test_update_team.py` | `test_local_edit_is_replaced_and_new_baseline_is_pristine` | Lokale Änderung wird ersetzt, Baseline sauber, Rollback stellt sie wieder her | behaviour | Kernentscheidung des Updates inklusive Umkehrbarkeit. |
| `test_update_team.py` | `test_build_evidence_and_grant_rules_reach_fresh_and_existing_teams` | build-evidence erreicht Reviewer und Team-Codex, Grant-Regeln kommen mit | behaviour | Verbindet Skill-Installation und Erlaubnisgrenzen im Update. |
| `test_update_team.py` | `test_activity_and_semantic_review_gates_and_skip` | apply verlangt Entscheidung und Review; skip ändert nichts | safety | Verhindert Schreibvorgaenge ohne Freigabe. |
| `test_update_team.py` | `test_stale_target_and_metadata_are_rejected` | Zwischenzeitliche Zieländerung blockiert apply | safety | Verhindert Überschreiben fremder Änderungen. |
| `test_update_team.py` | `test_symlink_and_traversal_rejected` | Symlink-Ziel und Pfad-Traversal werden abgelehnt | safety | Verhindert Schreiben außerhalb der Profile. |
| `test_update_team.py` | `test_operational_changes_require_explicit_user_decision` | Rezept- und Pin-Änderungen brauchen eine eigene Freigabe | safety | Sonst ändert ein Datei-Update stillschweigend Betriebsannahmen. |
| `test_update_team.py` | `test_voltagent_revision_change_requires_decision_without_writing_agent_files` | Pin-Änderung wird gegated, fremde Agent-TOMLs bleiben unberührt | safety | Verhindert Überschreiben operatorseigener Dateien. |
| `test_update_team.py` | `test_obsolete_file_is_retained_and_classified` | Entfernte Einzeldatei wird als veraltet erkannt, nicht gelöscht | behaviour | Löschgrenze: der Updater entfernt nichts von selbst. |
| `test_update_team.py` | `test_pristine_obsolete_tree_is_classified_without_deletion` | Sauberer ausgemusterter Baum wird klassifiziert und behalten | safety | Verhindert automatische Löschung installierter Skills. |
| `test_update_team.py` | `test_local_edit_after_approval_invalidates_proposal` | Lokale Änderung nach Freigabe invalidiert das Proposal | safety | Verhindert Schreiben auf veralteter Grundlage. |
| `test_update_team.py` | `test_obsolete_mapping_outside_skill_roots_is_refused` | Mapping außerhalb der Skill-Wurzeln wird abgelehnt und unbestimmt | safety | Verhindert Löschvorschlaege außerhalb verwalteter Bäume. |
| `test_update_team.py` | `test_reviewer_deassignment_retains_installed_skills` | Entzogene Reviewer-Skills bleiben samt lokaler Lerndateien erhalten | behaviour | Belegt Erhalt eigener Zusätze und keine Löschung bei Entzug. |
| `test_update_team.py` | `test_initial_record_rejects_profile_id_drift` | Abweichende Profil-IDs im Setup brechen init | safety | Verhindert Installation in fremde Profile. |
| `test_update_team.py` | `test_version_sources_must_agree` | Manifest- und SKILL-Version müssen übereinstimmen | structure | Sonst erkennt das Update den eigenen Stand nicht. |
| `test_update_team.py` | `test_renderer_change_is_withheld_not_executed` | Geänderter Renderer wird zurückgehalten statt ausgeführt | safety | Verhindert Ausführen von Fremdcode aus einem Update. |
| `test_update_team.py` | `test_apply_rejects_tampered_payload` | Manipulierte Proposal-Nutzlast wird abgelehnt | safety | Verhindert Schreiben beliebiger Bytes in Profile. |
| `test_update_team.py` | `test_baseline_corruption_and_mapping_injection_stop_plan` | Korrupte Baseline und injiziertes Mapping stoppen den Plan | safety | Verhindert Schreiben außerhalb der verwalteten Ziele. |
| `test_update_team.py` | `test_partial_write_failure_keeps_revision_and_can_rollback` | Teilfehler hält Revision und erlaubt Rollback | safety | Kein halb installiertes Profil ohne Rückweg. |
| `test_update_team.py` | `test_additions_are_copied_but_not_deleted_on_rollback` | Neue Dateien werden kopiert und beim Rollback behalten | behaviour | Rollback darf neu Hinzugekommenes nicht löschen. |
| `test_update_team.py` | `test_rollback_refuses_edits_made_after_update` | Rollback verweigert Änderungen nach dem Update | safety | Verhindert Überschreiben späterer Arbeit. |
| `test_update_team.py` | `test_active_process_is_observed_without_stopping_it` | Aktiver Prozess wird erkannt, aber nicht beendet | safety | Der Updater darf keine laufenden Rollen abschiessen. |
| `test_update_team.py` | `test_duplicate_homes_and_hardlinks_are_rejected` | Doppelte Homes und Hardlinks werden abgelehnt | safety | Verhindert Überschreiben desselben Ziels aus zwei Rollen. |
| `test_update_team.py` | `test_delivered_package_versions_agree` | SemVer in SKILL.md und Manifest stimmt überein | structure | Voraussetzung für Update- und Revisionsvergleich. |
| `test_update_team.py` | `test_final_receipt_failure_does_not_advance_metadata` | Fehlgeschlagene Abschlussquittung hebt die Metadaten nicht an | safety | Sonst gilt ein unvollständiger Lauf als erfolgreich. |
| `test_update_team.py` | `test_cli_end_to_end_with_readback` | init, plan, apply, rollback und discover laufen über die CLI | behaviour | Einziger End-to-End-Nachweis über die echte Schnittstelle. |
| `test_update_team.py` | `test_discovery_failure_does_not_hide_independent_team` | Ein kaputtes Home verdeckt ein gültiges Team nicht | behaviour | Discovery muss alle Profile melden, auch bei einem Fehler. |
| `test_update_team.py` | `test_nested_coder_codex_home_supports_init_plan_apply` | Verschachteltes Codex-Home im Coder-Home funktioniert durch alle Schritte | behaviour | Reales Layout; sonst installiert der Maker am falschen Ort. |
| `test_update_team.py` | `test_nested_codex_home_cannot_overlap_managed_skill_area` | Codex-Home darf den Skillbereich nicht überlappen | safety | Verhindert gegenseitiges Überschreiben von Skill und Codex-Home. |
| `test_update_team.py` | `test_missing_managed_files_block_apply_without_advancing_record` | Fehlende verwaltete Dateien blockieren apply ohne Metadatenfortschritt | safety | Verhindert Teilinstallation mit behauptetem Erfolg. |
| `test_update_team.py` | `test_updates_preserve_local_modes_and_private_state` | Lokale Dateimodi und private Zustandsdateien bleiben erhalten | safety | Verhindert Rechteänderung und Offenlegung privater Metadaten. |
| `test_update_team.py` | `test_new_executable_helper_uses_owner_only_mode_and_runs` | Neues Hilfsskript bekommt 0700, läuft und bleibt beim Rollback | safety | Ausführbare Helper dürfen nicht weltlesbar werden. |
| `test_update_team.py` | `test_mode_drift_after_plan_blocks_apply` | Modusänderung nach dem Plan blockiert apply | safety | Verhindert Schreiben bei geänderten Rechten. |
| `test_update_team.py` | `test_rollback_refuses_mode_changes_after_update` | Rollback verweigert Modusänderungen nach dem Update | safety | Gleiche Grenze in der Rückwaertsrichtung. |
| `test_update_team.py` | `test_malformed_records_fail_per_home_and_discovery_continues` | Zwölf kaputte Records scheitern je Home, Discovery läuft weiter | safety | Ein defektes Profil darf die anderen nicht verdecken. |
| `test_update_team.py` | `test_discovery_uses_supplied_native_homes_not_names` | Discovery nutzt gelieferte Homes statt Namen | behaviour | Verhindert Verwechslung von Profilen über Namensgleichheit. |
## 3. Installationspfad: jeder Prüfaufruf

Rezept in `references/setup.md`, `SKILL.md`, `integrations.md`. Aufgeführt sind alle Schritte mit einem ausführbaren Prüfaufruf; Schreibschritte ohne eigenen Aufruf sind am Ende gezählt.

| # | Schritt | Quelle | Art | Urteil | Prüfung | Stellt fest |
|---|---|---|---|---|---|---|
| 1 | Auto-decompose vor Freigabe lesen | `references/setup.md:11 → references/kanban-block-triage-escalation.md:24-29` | probe | conditional | `cd "$HERMES_HOME" && HERMES_HOME="$HERMES_HOME" <gateway-python> -c "import sys; sys.path.insert(0, '<installation-directory>'); from hermes_cli.config import load_config; from gateway.kanban_watchers_common import _resolve_auto_decompose_settings; print(_resolve_auto_decompose_settings(load_config))"` | den aufgelösten Effektivwert `(False, N)` inklusive Vorrangschichten, nicht nur den Dateiwert. |
| 2 | Sandbox-Voraussetzung prüfen | `references/setup.md:15` | probe | conditional | `bwrap --unshare-user --ro-bind / / --dev /dev -- /bin/true` | Exit-Status 0 der Sandbox, also eine Host-Capability, nicht ein Profil- oder Skill-Artefakt. |
| 3 | Profil-Readback nach dem Anlegen | `references/setup.md:104` | readback | yes | `hermes profile show "$PROFILE"` | dass das Profil registriert ist und welcher Home-Pfad ab jetzt für alle Ziele gilt. |
| 4 | Readback terminal.cwd | `references/setup.md:110` | readback | yes | `hermes -p "$PROFILE" config get terminal.cwd` | den gespeicherten Config-Wert, nicht die spätere Laufzeitwirkung. |
| 5 | Readback model.provider | `references/setup.md:111` | readback | yes | `hermes -p "$PROFILE" config get model.provider` | den gespeicherten Provider-Wert inklusive geerbter Definition als Rohwert. |
| 6 | Readback model.default | `references/setup.md:112` | readback | yes | `hermes -p "$PROFILE" config get model.default` | den gespeicherten Modellwert. |
| 7 | Readback agent.reasoning_effort | `references/setup.md:113` | readback | yes | `hermes -p "$PROFILE" config get agent.reasoning_effort` | den gespeicherten Reasoning-Wert. |
| 8 | Readback kanban.auto_subscribe_on_create | `references/setup.md:114` | readback | yes | `hermes -p "$PROFILE" config get kanban.auto_subscribe_on_create` | den gespeicherten Bool-Wert. |
| 9 | Readback security.protected_instruction_files (erste Fundstelle) | `references/setup.md:115` | readback | yes | `hermes -p "$PROFILE" config get security.protected_instruction_files` | den effektiven Wert und damit, ob Rollen die Projektdateien schreiben dürfen. |
| 10 | Readback terminal.timeout | `references/setup.md:128` | readback | yes | `hermes -p "$PROFILE" config get terminal.timeout` | den Profilwert, nicht das Wartefenster, das ein laufender Worker akzeptiert. |
| 11 | Readback timeouts.tools.sequential_call | `references/setup.md:129` | readback | yes | `hermes -p "$PROFILE" config get timeouts.tools.sequential_call` | den gespeicherten Deadline-Wert. |
| 12 | Readback timeouts.tools.concurrent_batch | `references/setup.md:130` | readback | yes | `hermes -p "$PROFILE" config get timeouts.tools.concurrent_batch` | den gespeicherten Deadline-Wert. |
| 13 | Readback skills.creation_nudge_interval | `references/setup.md:137` | readback | no | `hermes -p "$PLANNER" config get skills.creation_nudge_interval` | einen Verhaltenswert, der kein Installationsartefakt des Minimalziels ist. |
| 14 | Readback security.protected_instruction_files (zweite Fundstelle) | `references/setup.md:144` | readback | conditional | `hermes -p "$PROFILE" config get security.protected_instruction_files` | denselben effektiven Wert wie setup.md:115, hier nach einem möglichen lokalen Set. |
| 15 | Grant-Vorschau ohne Schreiben | `references/setup.md:151 (Funktion `dev_grants`, references/setup.md:263-270)` | readback | conditional | `dev_grants preview` | welche Einträge der Merge hinzufügen würde, ohne die native Liste zu ändern. |
| 16 | Aktuelle Allowlist lesen | `references/setup.md:162` | readback | yes | `hermes -p "$PROFILE" config get command_allowlist --json` | den aktuellen Listenstand als JSON, also die Grundlage für einen Merge ohne Verlust. |
| 17 | Eingebauter Grant-Readback im Helfer | `references/setup.md:253-254` | readback | yes | `read_list(profile) != merged → SystemExit("native readback differs from the approved merge")` | Byte-/Wertgleichheit der gespeicherten Liste mit dem genehmigten Ergebnis. |
| 18 | Tool-Auswahl vor dem Kanban-Enable lesen (cli) | `references/setup.md:316` | readback | conditional | `hermes -p "$PLANNER" tools list --platform cli` | die Auswahl vor der Änderung, damit eine Verbreiterung erkennbar wäre. |
| 19 | Tool-Auswahl vor dem Kanban-Enable lesen (mattermost) | `references/setup.md:317` | readback | conditional | `hermes -p "$PLANNER" tools list --platform mattermost` | die Auswahl vor der Änderung. |
| 20 | Tool-Auswahl vor dem Kanban-Enable lesen (api_server) | `references/setup.md:318` | readback | conditional | `hermes -p "$PLANNER" tools list --platform api_server` | die Auswahl vor der Änderung. |
| 21 | Toolset-Einstellungen vor dem Enable lesen (platform_toolsets) | `references/setup.md:319` | readback | conditional | `hermes -p "$PLANNER" config get platform_toolsets` | den Vorher-Stand der Plattform-Zuordnungen. |
| 22 | Toolset-Einstellungen vor dem Enable lesen (toolsets) | `references/setup.md:320` | readback | conditional | `hermes -p "$PLANNER" config get toolsets` | den Vorher-Stand der Root-Auswahl. |
| 23 | Toolset-Einstellungen vor dem Enable lesen (disabled_toolsets) | `references/setup.md:321` | readback | conditional | `hermes -p "$PLANNER" config get agent.disabled_toolsets` | ob eine Unterdrückung existiert, die das neue Kanban-Tool verdecken würde. |
| 24 | Kanban-Nachher-Readback (cli) | `references/setup.md:325` | readback | yes | `hermes -p "$PLANNER" tools list --platform cli` | die wirksame Tool-Auswahl dieser Plattform nach dem Enable. |
| 25 | Kanban-Nachher-Readback (mattermost) | `references/setup.md:326` | readback | yes | `hermes -p "$PLANNER" tools list --platform mattermost` | die wirksame Auswahl der Chat-Oberfläche. |
| 26 | Kanban-Nachher-Readback (api_server) | `references/setup.md:327` | readback | yes | `hermes -p "$PLANNER" tools list --platform api_server` | die wirksame Auswahl der OpenAI-kompatiblen Oberfläche. |
| 27 | Toolset-Nachher-Readback (platform_toolsets) | `references/setup.md:328` | readback | conditional | `hermes -p "$PLANNER" config get platform_toolsets` | Erhalt der Zuordnungen, nicht die Kanban-Verfügbarkeit selbst. |
| 28 | Toolset-Nachher-Readback (toolsets) | `references/setup.md:329` | readback | conditional | `hermes -p "$PLANNER" config get toolsets` | Erhalt der Root-Auswahl. |
| 29 | Toolset-Nachher-Readback (disabled_toolsets) | `references/setup.md:330` | readback | conditional | `hermes -p "$PLANNER" config get agent.disabled_toolsets` | Erhalt der Unterdrückungsliste. |
| 30 | Boardliste als Readback | `references/setup.md:344` | readback | yes | `hermes kanban boards list --json` | Existenz und Bindungen des Boards als native Objekte. |
| 31 | Git-Identität mit Herkunft lesen | `references/integrations.md:64-66` | readback | yes | `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL HOME="$CODEX_PROCESS_HOME" CODEX_HOME="$CODEX_HOME" git -C "$IDENTITY_CWD" config --show-origin --get-regexp '^user\.(name\|email)$'` | welche Datei die Werte liefert und ob eine Fremdquelle sie überschreibt. |
| 32 | Autor-Identität auflösen | `references/integrations.md:67-69` | readback | yes | `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL HOME="$CODEX_PROCESS_HOME" CODEX_HOME="$CODEX_HOME" git -C "$IDENTITY_CWD" var GIT_AUTHOR_IDENT` | die aufgelöste Autor-Zeile inklusive Quelle, ohne einen Commit zu erzeugen. |
| 33 | Committer-Identität auflösen | `references/integrations.md:70-72` | readback | yes | `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL HOME="$CODEX_PROCESS_HOME" CODEX_HOME="$CODEX_HOME" git -C "$IDENTITY_CWD" var GIT_COMMITTER_IDENT` | die aufgelöste Committer-Zeile. |
| 34 | Superpowers-Auflösung im bedienenden Prozess | `references/integrations.md:238-244` | probe | yes | `HERMES_HOME="<PLANNER_HOME>" python3 -B -c '... activate_plugin_now("superpowers", in_process=False) ... sys.exit(0 if ok else 1)'` | ob `superpowers:brainstorming` im bedienenden Prozess auflösbar ist, nicht nur ob Dateien und `enabled` existieren. |
| 35 | Plugin-Inventar eines Profils | `references/integrations.md:18` | readback | conditional | `hermes -p "$PROFILE" plugins list --plain --no-bundled` | welche Plugins das Profil führt, nicht ob ihre Skills im Dienstprozess auflösen. |
| 36 | Memory-Provider lesen | `references/integrations.md:366` | readback | yes | `hermes -p "$PROFILE" config get memory.provider` | den gesetzten Provider-Wert, nicht die Erreichbarkeit des Dienstes. |
| 37 | Mattermost-Readback require_mention | `references/integrations.md:439` | readback | yes | `hermes -p "$PLANNER" config get platforms.mattermost.extra.require_mention` | den gespeicherten Bool-Wert des Feldes. |
| 38 | Mattermost-Readback free_response_channels | `references/integrations.md:440` | readback | yes | `hermes -p "$PLANNER" config get platforms.mattermost.extra.free_response_channels` | den gespeicherten Kanalwert. |
| 39 | Mattermost-Readback allowed_channels | `references/integrations.md:441` | readback | yes | `hermes -p "$PLANNER" config get platforms.mattermost.extra.allowed_channels` | den gespeicherten Allowlist-Wert. |
| 40 | Mattermost-Readback reply_mode | `references/integrations.md:442` | readback | yes | `hermes -p "$PLANNER" config get platforms.mattermost.extra.reply_mode` | den gespeicherten Typ und Wert des Feldes. |
| 41 | Launcher-Bytes gegen den Renderer vergleichen | `references/setup.md:442` | readback | yes | `Vergleich der installierten Bytes mit ´bind_recovery.render_launcher´ (kein eigener CLI-Aufruf im Rezept)` | dass Interpreter, Skript, DB und Planner-ID korrekt in den Launcher geschrieben wurden. |
| 42 | Codex-Instruktionsladung offline nachstellen | `references/integrations.md:107-115` | probe | no | `(   cd "$CHECK_CWD" &&   env -i PATH=/usr/bin:/bin TERM=dumb TMPDIR="$CHECK_TMPDIR" \     HOME="$CHECK_PROCESS_HOME" CODEX_HOME="$CHECK_CODEX_HOME" PONYTAIL_DEFAULT_MODE=full \     "$CODEX_BINARY" debug prompt-input \     -c 'model_provider="fixture"' \     -c 'model_providers.fixture.name="fixture"' \     -c 'model_providers.fixture.base_url="http://127.0.0.1:1/v1"' \     -c 'model_providers.fixture.wire_api="responses"' \     -c "project_doc_max_bytes=$CHECK_PROJECT_DOC_MAX_BYTES" \     SYNTHETIC_FIXTURE_QUERY )` | die geordneten, vollständigen Instruktionsschichten inklusive Byte-Limit, nicht die Verfügbarkeit von Skills oder Settings. |
| 43 | Subskriptionen der Karte lesen | `references/setup.md:461` | readback | no | `hermes -p "$PLANNER" kanban --board "$BOARD" notify-list "$TASK" --json` | die gespeicherten Subskriptionszeilen einer Karte. |
| 44 | Auto-decompose in der Abschlussprüfung erneut auflösen | `references/setup.md:450` | probe | conditional | `cd "$HERMES_HOME" && HERMES_HOME="$HERMES_HOME" <gateway-python> -c "import sys; sys.path.insert(0, '<installation-directory>'); from hermes_cli.config import load_config; from gateway.kanban_watchers_common import _resolve_auto_decompose_settings; print(_resolve_auto_decompose_settings(load_config))"` | denselben Effektivwert wie setup.md:11, hier als Abschlusskontrolle. |
| 45 | Docker-Engine vorschlagen | `references/integrations.md:157-158` | probe | conditional | `python3 -B "$ENGINE_HELPER" propose --team "$TEAM_KEY" --assignments "$ASSIGNMENTS"` | welche Engine geliehen oder neu erzeugt würde, ohne etwas zu verändern. |
| 46 | Docker-Engine gegenlesen | `references/integrations.md:169` | readback | conditional | `python3 -B "$ENGINE_HELPER" readback --proposal "$ENGINE_PROPOSAL" --assignments "$ASSIGNMENTS" --expect "$BINDING"` | Übereinstimmung von Endpoint, Daemon-ID, Context und Builder mit dem genehmigten Binding. |
| 47 | Projektlauncher-Bytes vergleichen (dev.sh) | `references/integrations.md:202` | readback | no | `cmp "$SKILL/scripts/dev.sh" "$PROJECT/dev/dev.sh"` | Bytegleichheit einer bereits installierten Projektdatei. |
| 48 | Projektlauncher-Bytes vergleichen (dev-runner.py) | `references/integrations.md:203` | readback | no | `cmp "$SKILL/scripts/dev-runner.py" "$PROJECT/dev/helpers/dev-runner.py"` | Bytegleichheit der installierten Helferdatei. |
| 49 | Projektlauncher-Bytes vergleichen (run-in-tools.sh) | `references/integrations.md:204` | readback | no | `cmp "$SKILL/scripts/run-in-tools.sh" "$PROJECT/dev/helpers/run-in-tools.sh"` | Bytegleichheit der dritten installierten Datei. |
| 50 | Projekt-Preflight ausführen | `references/integrations.md:205` | behaviour-test | no | `"$PROJECT/dev/dev.sh" preflight` | dass die Projektwerkzeuge lauffähig sind, nicht dass ein Profil eingerichtet ist. |

Ohne eigenen Prüfaufruf: 41 Schritte (Schreibvorgänge, Entscheidungen, Kontext laden).

## 4. Update-Pfad: jeder Prüfaufruf

| # | Schritt | Quelle | Schicht | Art | Urteil | Prüfung | Stellt fest |
|---|---|---|---|---|---|---|---|
| 1 | Teams entdecken | `references/update.md:21` | other | probe | conditional | `python3 -B references/update_team.py discover --homes /private/native-homes.json` | Ob ein Home einen verwalteten Team-Record trägt und ob er lesbar ist; trennt Teams, die weiterlaufen können. |
| 2 | Baseline nach init lesen | `references/update.md:48` | file-update | readback | conditional | `cat <home>/devteam/installation.json` | Dass der Record die erwarteten Rollen und Hashes trägt und die Ausgangsbytes bekannt sind. |
| 3 | Modi prüfen | `references/update.md:49` | file-update | readback | no | `stat -c '%a %n' <home>/devteam <home>/devteam/installation.json` | Dateirechte, nicht Inhalt oder Skill-Liste. |
| 4 | Dokumentierte Vollbaum-Baseline setzen | `references/update.md:58-61` | file-update | probe | conditional | `python3 -B references/update_team.py init ... --base-commit FULL_40_CHARACTER_COMMIT --basis-evidence '...'` | Ob ein exakter Quellstand statt nur einer Versionsnummer belegt ist. |
| 5 | Legacy-Safepoint setzen | `references/update.md:72-73` | file-update | probe | conditional | `python3 -B references/update_team.py legacy-baseline && python3 -B references/update_team.py init --home /actual/planner-home --team-id actual-team-id --legacy-souls` | Dass nur die drei SOULs verwaltet werden und Skills als 'baseline unknown; withheld' gelten. |
| 6 | Erstes Proposal erzeugen | `references/update.md:105` | file-update | probe | yes | `python3 -B references/update_team.py plan --home /actual/planner-home --target HEAD` | Welche Ziele ersetzt, welche als Adaptation gemeldet und welche als obsolete benannt werden; der Helfer prüft dabei Baseline- und Renderer-Identität (update_team.py:675-692). |
| 7 | Proposal-Vergleich lesen | `references/update.md:108` | file-update | readback | yes | `python3 -c "import json; p=json.load(open('<proposal>')); print(p['adaptations'], p['conflicts'], p['obsolete'])"` | Ob ein lokal geänderter Skill erhalten werden soll und ob ein gleichnamiges unverwaltetes Ziel den Lauf blockiert. |
| 8 | Bytes von new_base und merged prüfen | `references/update.md:114` | file-update | probe | yes | `python3 -c "import base64,pathlib; e=json.load(open('<proposal>'))['entries'][0]; print(base64.b64decode(e['merged'])==pathlib.Path(e['target']).read_bytes())"` | Ob ein Eintrag den lokalen Text stehen lässt oder ihn ersetzt (vgl. updater-verhalten-zielbild.md:55). |
| 9 | Zweites Proposal mit --keep erzeugen | `references/update.md:123` | file-update | probe | yes | `python3 -B references/update_team.py plan --home /actual/planner-home --target "$INSPECTED_COMMIT" --keep /actual/adapted-target` | Dass genau die freigegebenen Ziele unverändert bleiben und kein weiteres Ziel stillschweigend mitgezogen wird. |
| 10 | Zweites Proposal gegen die Entscheidungen prüfen | `references/update.md:120` | file-update | readback | yes | `python3 -c "import json; p=json.load(open('<proposal>')); print(p['keep'])"` | Dass nur das zweite, entscheidungsgenaue Proposal an apply geht. |
| 11 | Kanban-Tools je Plattform rücklesen | `references/update.md:136; references/setup.md:316-318` | settings | readback | no | `hermes -p "$PLANNER" tools list --platform cli\|mattermost\|api_server` | Dass die Auswahlen gesetzt sind und nichts Fremdes verändert wurde. |
| 12 | Team-Codex-Prompt-Eingang offline nachstellen | `references/update.md:160; references/integrations.md:108` | other | behaviour-test | no | `env -i ... "$CODEX_BINARY" debug prompt-input -c 'model_provider="fixture"' ... SYNTHETIC_FIXTURE_QUERY` | Ob CAC- und lokale Anweisungen im Codex-Kontext tatsächlich ankommen, inklusive Byte-Deckel. |
| 13 | Upstream-Lieferung byteweise und im Laden prüfen | `references/update.md:162` | upstream-pin | readback | yes | `python3 -c "from tools.skills_tool import find_all_skills, skill_view; ..."` | Dass der Baum vollständig am Ziel liegt und der Loader genau diesen Baum auflöst (updater-verhalten-zielbild.md:110). |
| 14 | Engine-Identität lesen | `~/.hermes/skills/generic-devteam/references/team-engine-readback.md:9-10` | other | readback | no | `docker --context <team-engine> info --format 'name={{.Name}} ... id={{.ID}}'` | Dass die gebundene Engine die erwartete ist. |
| 15 | Engine-Leerzustand lesen | `~/.hermes/skills/generic-devteam/references/team-engine-readback.md:23-26` | other | readback | no | `docker --context <team-engine> ps -a --format '{{.Names}} \| {{.Image}}'` | Ob eine frühere skillverwaltete Demo existiert und zu pensionieren wäre. |
| 16 | DEMO_PASSWORD aus dem Setup-Record entfernen | `references/update.md:184` | settings | readback | no | `python3 -c "import json; d=json.load(open('<record>')); print('DEMO_PASSWORD' in d['confirmed_values'])"` | Dass der alte Wert aus dem aktiven Record verschwunden und alles andere unverändert ist. |
| 17 | Sechs VoltAgent-TOMLs vergleichen | `references/update.md:193` | upstream-pin | probe | no | `git -C <upstream-checkout> ls-tree -r <pin> -- <subpaths>` | Ob die sechs Agent-Dateien dem Pin entsprechen. |
| 18 | Pin-Fundstellen und Erreichbarkeit prüfen | `~/.hermes/skills/generic-devteam/references/upstream-pin.md:23` | upstream-pin | probe | no | `git fetch --depth=1 <url> <sha> && test "$(git rev-parse FETCH_HEAD)" = "<sha>"` | Ob ein Pin publiziert und lieferbar ist und alle Fundstellen mitgezogen sind. |
| 19 | Board-Aktivität vor Schreibzugriffen lesen | `references/update.md:209` | other | probe | no | `sqlite3 -readonly <home>/kanban/boards/<board>/kanban.db "select count(*) from task_runs where ended_at is null; select count(*) from tasks where current_run_id is not null or claim_lock is not null;"` | Ob ein Worker oder eine Sitzung den Vertrag gerade braucht. |
| 20 | skills.auto_load lesen | `references/update.md:229` | retirement | readback | conditional | `hermes -p "$PROFILE" config get skills.auto_load` | Ob noch Einträge auf zu entfernende Skills zeigen. |
| 21 | skills.auto_load bereinigen und rücklesen | `references/update.md:229` | retirement | readback | conditional | `hermes -p "$PROFILE" config set skills.auto_load "$AUTO_LOAD_JSON" && hermes -p "$PROFILE" config get skills.auto_load` | Dass keine Ladezeile mehr auf den entfernten Baum zeigt. |
| 22 | Baum in Quarantäne verschieben und beide Pfade prüfen | `references/update.md:236-239` | retirement | readback | no | `ls -d "$SOURCE" "$DESTINATION"` | Dass der Baum ganz am Ziel liegt und am alten Pfad nichts mehr steht. |
| 23 | Freigegebenes Proposal anwenden | `references/update.md:293-297` | file-update | probe | yes | `python3 -B references/update_team.py apply --home /actual/planner-home --proposal ./devteam/proposals/PROPOSAL.json --activity-decision proceed --semantic-review '...'` | Dass genau die geprüften Bytes geschrieben und je Ziel vorher/nachher Hash und Modus geprüft wurden (update_team.py:820-852). |
| 24 | Apply mit Abhängigkeitsentscheidung | `references/update.md:302-306` | file-update | probe | conditional | `python3 -B references/update_team.py apply ... --dependency-decision '...'` | Dass abhängige Dateien nur mit ausdrücklicher Entscheidung geschrieben werden. |
| 25 | Lauf-Journal lesen | `references/update.md:309; references/update_team.py:831-862` | file-update | readback | yes | `python3 -c "import json; r=json.load(open('<run>/result.json')); print(r['status'], [(f['target'], f['kept']) for f in r['files']])"` | Was tatsächlich geschrieben wurde und ob der Record dem neuen Stand entspricht. |
| 26 | Rollen-Grants vorschlagen | `references/update.md:87; references/setup.md:151` | settings | probe | no | `dev_grants preview` | Welche Grant-Zeilen hinzukommen oder entfallen. |
| 27 | Rollen-Grants anwenden | `references/update.md:311` | settings | probe | no | `dev_grants apply` | Änderung der Berechtigungslisten. |
| 28 | command_allowlist setzen und ganz rücklesen | `references/update.md:312` | settings | readback | no | `hermes -p "$PROFILE" config get command_allowlist` | Dass die Liste exakt dem freigegebenen Array entspricht und fremde Einträge erhalten sind. |
| 29 | Grant-Wirkung mit approvals test messen | `~/.hermes/skills/generic-devteam/references/update-config-nachweis.md:40` | settings | behaviour-test | no | `hermes -p <rolle> approvals test --json -- 'docker compose down -v'` | Ob die Kommandozeile von der Freigabe gedeckt wird — nicht, welche Objekte das Skript danach anfasst. |
| 30 | Profil-Settings abgleichen | `references/update.md:313-316` | settings | readback | no | `hermes -p "$PROFILE" config get "$KEY"` | Dass Laufzeitwerte (u. a. terminal.timeout, kanban.auto_subscribe_on_create) dem Manifest entsprechen. |
| 31 | Baum sichern und Inventar vergleichen | `~/.hermes/skills/generic-devteam/references/skill-delivery-and-removal.md:64-72` | retirement | probe | conditional | `diff -q "$B/inventory.sha256" "$B/inventory.archive.sha256"` | Dass das Backup bytegleich und vollständig ist, bevor gelöscht wird. |
| 32 | Entfernen und Abwesenheit nativ belegen | `references/update.md:357-359` | retirement | readback | yes | `hermes -p <rolle> skills list \| grep -ci <name>` | Dass der Skill nicht mehr gefunden wird und kein Ladeweg mehr auf ihn zeigt. |
| 33 | Erhalt unbeteiligter Rollen zählen | `~/.hermes/skills/generic-devteam/references/skill-delivery-and-removal.md:75` | retirement | readback | no | `ls <home>/skills \| grep -c <name>` | Dass gleichnamige Bäume anderer Rollen unberührt sind. |
| 34 | Guarded Rollback ausführen | `references/update.md:382-383` | file-update | probe | conditional | `python3 -B references/update_team.py rollback --home /actual/planner-home --run /actual/planner-home/devteam/runs/RUN --activity-decision proceed` | Dass vorher/nachher Hashes und Modi geprüft und nur eigene Kandidaten zurückgeschrieben werden. |
| 35 | Gespeicherten Endzustand rücklesen | `references/update.md:393` | file-update | readback | yes | `python3 -c "import json; i=json.load(open('<home>/devteam/installation.json')); print(i['maker_version'], i['maker_commit'], len(i['managed']))"` | Dass Version, Commit und verwaltete Ziele dem Lauf entsprechen und kein uncommitteter Drift behauptet wird. |
| 36 | Nullprobe / Konvergenz nachspielen | `~/.hermes/skills/generic-devteam/references/updater-verhalten-zielbild.md:81` | file-update | probe | yes | `python3 -B references/update_team.py plan --home /actual/planner-home --target "$TARGET"` | Dass so viele Ziele wie managed[] erscheinen und adaptations/conflicts/dependencies/obsolete leer sind bzw. nur die behaltenen Ziele als erwartete Abweichung übrig bleiben (updater-verhalten-zielbild.md:96-99, skill-delivery-and-removal.md:61). |

Ohne eigenen Prüfaufruf: 25 Schritte.

## 5. Woher die Laufzeit kommt

Gemessen am 2026-12-05 auf `f45161b`: `Ran 347 tests in 456.069s`, `OK (skipped=1)` — 7:36 Minuten.

Nicht aus den Textvergleichen. `references/test_update_team.py:18` (`UpdaterTests.setUp`) legt für **jeden** Test ein temporäres Verzeichnis an, kopiert `templates`, `skills` und `references` vollständig hinein, dazu `manifest.json` und `SKILL.md`, und macht `git init` plus Commit. `references` enthält allein die 14 Testdateien mit 7.278 Zeilen. Das passiert 97 Mal, einmal je Test der Klasse.

Ein `setUpClass` mit gemeinsamem Fixture oder eine Kopie ohne `references/test_*.py` senkt die Laufzeit, ohne einen einzigen Test zu verlieren. Das ist ein eigener Hebel neben dem Streichen und muss gemessen werden, bevor entschieden wird.

## 6. Offene Fragen

1. `references/setup.md:303` verlangt die Prüfung von `approvals.single_query_mode`, `unattended_mode` und `cron_mode`, nennt aber keinen Befehl.
2. `references/setup.md:347` fordert den Vergleich von Board-ID, Name und Default-Workspace, ohne einen eigenen Aufruf zu nennen.
3. `references/setup.md:416-424` fordert vollständiges effektives SOUL-Laden über die native Schnittstelle, ohne den Aufruf zu benennen.
4. `references/setup.md:81-83` stellt die Team-Docker-Engine vor die Setup-Vollendung, obwohl sie kein Profil-, Skill- oder Setting-Artefakt erzeugt.
5. `references/integrations.md:180-205` behandelt die Launcher-Readbacks als Teil der Projektinstallation, die eine eigene Anfrage braucht — Zuordnung zum Installationspfad ist offen.
6. `references/setup.md:454-461` stellt die Subskriptionsprüfung auf spätere Aufgaben; `SKILL.md:47` schließt nur synthetische Kommunikationsexperimente aus.
7. Eigene, vom Team angelegte Skills werden vom Updater nirgends enumeriert: `obsolete_candidates` kennt nur gespeicherte Ziele (`update_team.py:624-628`). Woraus entsteht die Liste „eigen Hinzugefügtes“?
8. Zielkonflikt: `update.md:8` und `:313-316` erklären den Settings-Abgleich zum Pflichtschritt; das Update-Ziel nennt nur die Skill-Liste.
9. Unklar, was als Upstream-Skill zählt: `manifest.upstream_components` enthält auch `hermes-core`, `codex-cli` und `codex-custom-agents`, die keine Skill-Bäume sind.
10. Bei `test_dev_environment.py` und `test_build_evidence.py` prüfen mehrere Methoden Rezepttext, obwohl der eigentliche Nachweis (Bytes, Modus, Revision) an anderer Stelle im Rezept steht — ob der Text-Pin dort ersatzlos fällt oder den Readback verlangt, ist je Methode entschieden (Spalte `partial`).

## 7. Was daraus folgt

| Hebel | Wirkung | Voraussetzung |
|---|---|---|
| 126 Methoden streichen | entfällt: reine Identitätsprüfungen, Altlast-Wortlisten, Formatkataloge | Ersatzreadback je betroffener Grenze benennen |
| 84 Methoden teilweise | Wortlaut lösen, Kern behalten (Grenze als Struktur, Feld, Modus, Fehlerfall) | je Methode entscheiden, welcher Satz bleibt |
| 137 Methoden behalten | Existenz, Übereinstimmung, Sicherheit, Updater-Verhalten | keine |
| Fixture teilen (`setUpClass`) | Laufzeit sinkt unabhängig vom Streichen | Messung vor/nach, gleiche Testzahl |
| Ersetzungsprüfungen ergänzen | belegt „installiert“ im Sinne der Zieldefinition | 3-5 Prüfungen: gerenderte SOUL gegen bestätigte Werte, kein `{{`, Skill-Baum am Zielort, Config-Wert gesetzt |

Die Reihenfolge für die Umsetzung ist damit: Zieldefinition, Klassifikation, Ersatzreadback, dann streichen und Fixture teilen, zuletzt die Ersetzungsprüfungen ergänzen.

