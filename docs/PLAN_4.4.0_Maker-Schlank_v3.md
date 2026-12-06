# Plan 5.0.0: Weniger Prüfungen, ein Update-Durchlauf

> **Warnhinweis — Entscheidungsvorlage, keine Ausführung.**
> Dieser Plan schlägt Änderungen am Maker vor. Er ändert nichts an den Skills, Tools, Settings,
> Erlaubnissen oder Profilen, die der Maker einrichtet. Umsetzung erst nach ausdrücklicher Freigabe.
> Zitierte Dateistellen sind gegen HEAD `f45161b` geprüft; Zeilennummern können sich mit der
> Umsetzung verschieben und sind dann über den zitierten Text wiederzufinden.
>
> **v3 beantwortet `REVIEW_4.5.0_Maker-Schlank_v1.md` (CHANGES_REQUESTED, SHA-256
> `5f8907c37ccbe97930f06127f250695a06db59678fe84679e337737abb7bf720`).**
> Gegen v2: vier Blocker eingearbeitet (Streichumfang offengelegt, `prepare`/`apply`-Vertrag,
> Versionsbump `SKILL.md`+`manifest.json`, Soll-Liste mit Upstream-Zielen), dazu die Hinweise zur
> Prüfgrenze, zum Absorb-Anker, zum Diff, zur Vollständigkeit und zum Versionstyp.
> Die Pläne v1-v3 lagen zunächst unter `PLAN_4.5.0_…`; die Appversion im Namen ist der Stand, von
> dem geplant wird (4.4.0), nicht das Zielrelease. Das Review prüfte v2 unter dem alten Pfad, Bytes
> unverändert.

**Maker-Version:** 4.4.0 (`f45161b`) → Ziel 5.0.0
**Versionstyp:** MAJOR — `--keep` und die Proposal-Felder `adaptations`/`keep` entfallen, `SCHEMA`
steigt von 1 auf 2; ein vor dem Update erzeugtes Proposal ist nicht mehr anwendbar (`AGENTS.md:6`:
MAJOR für Inkompatibilität).
**Grundlage:** `docs/ANALYSE_4.4.0_Maker-Pruefungen_v1.md` (Messung, Klassifikation aller 347 Methoden).

## 1. Ziel

Wörtlich:

> „den maker entschlacken von allen unnötigen tests, die über ein 'installiere das' hinausgehen.
> maker soll 3 profile anlegen, die nötigen skills installieren und die nötigen settings machen.
> bei update, abgleich mit den templates und upstream skills, eigen hinzugefügtes prüfen ob erhalten
> werden soll oder nicht."

Und zur Prüftiefe:

> „ja die bleiben. aber als 'simple installier' routinen. höchstens ein test 'ist es aufrufbar' oder
> whatever. aber kein 'nun prüfen wir ob dieses tool X überhaupt tool X Sachen macht'. wir prüfen nur
> die funktion von etwas installierten, nicht das tool selbst."

Daraus drei Ziele:

1. **Suite auf Installation und Update reduzieren.** Geprüft wird, dass der Maker seine Arbeit getan
   hat — nicht, dass ein fremdes Werkzeug seine Fachaufgabe erfüllt.
2. **Installationsumfang bleibt unverändert.** Drei Profile, ihre Skills, Settings und Grants werden
   weiterhin genau so eingerichtet wie heute.
3. **Update wird ein Durchlauf.** Neuen Text rendern, gegen den installierten Text vergleichen,
   jede Abweichung bewerten, den neuen Text schreiben. Eigene Skills außerhalb der Soll-Liste
   werden benannt und nicht angefasst.

## 2. Ausgangsstand (gemessen am 2026-12-05, `f45161b`)

| Größe | Wert | Beleg |
|---|---|---|
| Testmethoden | 347 | AST-Auszählung über `references/test_*.py` |
| Laufzeit | 456,069 s | `python3 -B -m unittest discover -s references -p 'test_*.py'` |
| Ergebnis | `OK (skipped=1)` | derselbe Lauf |
| Prosa-Pins | 145 klassifiziert, 143 entfallen | Klassifikation je Methode, Anhang |
| Historische Migrationspfade | 8 | prüfen 1.0.0/1.1.x/2.8.x/3.1.0 |
| Fremde Fachfunktion | 13 | Karten-Transitions und -Zähler des native Boards |
| Verbleibende Prüfungen | 183 | Installation, Sicherheit, Update-Mechanik |
| Installierte Teams | brann 4.3.0, elizabeth 4.0.1, jack 4.0.8, mal 4.0.8 | `devteam/installation.json` je Profil |

Kein installiertes Team steht unter 4.0.0. Die acht Migrationspfade für 1.0.0 bis 3.1.0 haben
deshalb keinen Adressaten mehr. Die Teamstände sind berichtete Evidenz, nicht Teil dieses Plans.

## 3. Entscheidungen

**D1 — Prosa-Pin entfällt.** Ein Test, der einen festen Satz in einer Datei sucht, prüft die
Änderungshistorie, nicht das Verhalten. Er entfällt, auch wenn der Satz eine Regel beschreibt.
Die Regel bleibt im Text; ihre Löschung fällt im Diff auf.

**D1a — Die 145 sind eine Klassifikation, die 143 die Entscheidung.** Die Analyse trennt 126
Streichen von 84 „Wortlaut lösen, Kern behalten". Maßgeblich ist die Auftraggeberentscheidung: jede
reine Wortlautprüfung entfällt, auch die 39 Grenzfälle. Damit weicht der Plan bewusst von der
Analyse ab; die Abweichung steht hier, nicht in einer stillen Zahl. Zwei Prosa-Pins bleiben:
`test_plugin_delivery_requires_live_resolution_not_only_installed_files`
(`references/test_render_reasoning.py:1537`) prüft die Lieferdefinition — ein Plugin gilt erst bei
lebender Auflösung als geliefert (`references/integrations.md:235`); `test_cards_carry_no_skill_pin`
(`references/test_brownfield_planning.py:231`) sichert einen real eingetretenen Ausfall, bei dem ein
Worker an einem nicht ladbaren Pin starb. Drei Methoden, die die Analyse streichen wollte, bleiben
mit Grund: `test_proposal_chain_budgets` (einzige Bremse gegen unbegrenztes Wachstum der Skill-Bäume),
`test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat` und
`test_cac_file_rollback_leaves_simulated_companion_changes_for_operator` (beide prüfen, dass ein
Datei-Only-Update und sein Rollback keine fremden Companion-Dateien anfassen).

**D2 — Drei Schichten, nicht zwei.** Geprüft wird, was der Maker selbst tut.
- *Installation:* Datei am Ziel, Modus, Pfad, Manifest-Eintrag, Platzhalter korrekt ersetzt,
  Einstellung geschrieben und zurückgelesen — bleibt.
- *Eigener Helfer mit Wirkung auf nativen Zustand:* seine Sicherheitsgrenzen bleiben — kein Schreiben
  bei Fehler, Abbruch bei veraltetem Stand, kein fremdes Profil, keine zweite Transition. Seine
  Fachsemantik entfällt, wenn sie nur den nativen Zustand beschreibt (Karten-Zähler, Kind-Gate,
  Provenienz).
- *Fremdwerkzeug-Fachfunktion:* entfällt; je Companion bleibt höchstens ein Aufruf- oder
  Auflösungs-Smoke.

Beispiel: Der Maker installiert Superpowers und prüft, dass das Plugin aufgelöst wird. Er prüft nicht,
ob Superpowers gut brainstormt. Er schreibt den Recovery-Launcher und prüft, dass er mit falschem
Profil abbricht. Er prüft nicht, wie das Kanban-Board seine Zähler führt.

**D3 — Verhalten der eigenen Mechanik bleibt.** Jede Prüfung des Updaters, des Renderers, des
Secret-Schreibers und der Grant-Übernahme bleibt: geschriebene Bytes, Rollback, Teilfehler,
Sicherheitsgrenzen. Ebenso Platzhalterersetzung: ob `{{PLANNER_PROFILE}}` im fertigen Text durch den
bestätigten Wert ersetzt ist, ist die Prüfung, die zählt.

**D4 — Historische Pfade entfallen, wenn kein Team sie adressiert.** Acht Methoden prüfen Updates
von 1.0.0, 1.1.3, 1.1.22, 2.8.x und 3.1.0. Kein installiertes Team steht auf diesen Ständen.

**D5 — Ein Laufzeithebel, getrennt von der Streichung.** `test_update_team.py:18` kopiert pro Test
den ganzen Baum und legt einen Git-Commit an, 97-mal. Ein gemeinsames Fixture je Klasse senkt die
Laufzeit, ohne eine Prüfung zu verlieren. Wird als eigener Schritt gemessen, nicht als Ziel verkauft.

**D6 — Neuer Text ist die Zielfassung.** Beim Update gilt: neu gerenderter Text gewinnt. Ein lokal
hinzugefügter Absatz bleibt nur, wenn er projekt- oder teamspezifisches Wissen trägt, das der Maker
nicht kennen kann, und der Operator ihn freigibt. Ein lokal geänderter Absatz wird nicht übernommen,
sondern mit alt und neu als möglicher Verlust gemeldet.

**D7 — Ein Durchlauf.** Heute: `plan` → Review → `plan --keep` → `apply`. Künftig: `plan` erzeugt
die Abweichungsliste, `apply --absorb` schreibt. Kein zweiter Planlauf, keine zweite Bewertung
derselben Abweichung.

**D8 — Soll-Liste je Rolle aus beiden Quellen, fremde Skills unangetastet.** Die Soll-Liste umfasst
`own_skills` **und** `upstream_components`, jeweils über ihre `targets` je Rolle. Was unter einer
Skill-Wurzel liegt und nicht darin steht, wird benannt; gelöscht wird nichts.

## 4. Teil A — Suite reduzieren

### Schritt 1: 143 Prosa-Pins entfernen

Je Datei die im Anhang genannten Methoden löschen. Verteilung der 143; die zwei Ausnahmen aus D1a
(`test_plugin_delivery_…` in `test_render_reasoning.py`, `test_cards_carry_no_skill_pin` in
`test_brownfield_planning.py`) sind bereits abgezogen:

| Datei | Methoden | Beispielgegenstand |
|---|---|---|
| `test_render_reasoning.py` | 68 | Gerenderter Coder nennt genau das native codex-Skill |
| `test_brownfield_planning.py` | 19 | SKILL.md enthaelt fuenf Regelsaetze, vier Ueberschriften, Byte- und Zeilenlaengen |
| `test_build_evidence.py` | 11 | Drei Referenzen tragen Build-Modus-, Container- und JFR-Regeln |
| `test_dev_environment.py` | 10 | Rezept nennt Revision, Modus 100755, native Discovery und Referenzen |
| `test_review_investigation.py` | 9 | Reviewer unterscheidet kleine Korrektur und parallele Untersuchung |
| `test_prototype.py` | 7 | Vertragssaetze vorhanden, ihre Entfernung bricht den Test |
| `test_retro.py` | 7 | SKILL.md verlangt vollstaendiges Laden von method.md mit acht Linsen |
| `test_diagnosing_bugs.py` | 6 | Zwoelf Diagnose-Szenarien an Wortlaute im Skill gebunden |
| `test_devteam_cleanup.py` | 2 | Skill sagt, kein Lieferfluss-Schritt verlangt Cleanup |
| `test_team_engine.py` | 2 | setup.md stellt den Engine-Abschnitt vor Abschluss und Summary |
| `test_update_team.py` | 2 | CAC-Rezept ordnet sechs Schritte und ihre Pflichtsaetze |

Prüfschritt: `git diff --stat` zeigt nur `references/test_*.py`; die Zahl der Testmethoden sinkt
von 347 auf 204.

### Schritt 2: 8 historische Migrationspfade entfernen

`test_pre290_installation_adopts_confirmed_codex_paths`, `test_pre200_update_reports_and_replaces_local_text`,
`test_pre200_local_planner_route_is_reported_and_replaced`, `test_113_installation_adopts_confirmed_role_bindings`,
`test_100_soul_baseline_adopts_confirmed_role_bindings`, `test_legacy_safepoint_reports_user_provenance_not_history`,
`test_310_layout_retires_requested_demo_and_old_environment`, `test_legacy_souls_preserve_drift_and_do_not_adopt_skills`.

Prüfschritt: `grep -rn "pre200\|pre290\|test_113_\|test_100_" references/` liefert keinen Treffer
mehr; die verbleibenden 196 Methoden laufen grün.

### Schritt 3: 13 Prüfungen fremder Fachfunktion entfernen

Diese Methoden prüfen, ob das native Board seine Zähler, Kind-Gates, Provenienz und Rückwege richtig
führt — nicht, ob der Maker installiert hat. 13 Methoden, alle aus `test_triage_recovery.py`;
`test_team_engine.py` behält seine beiden Docker-Fälle (der eine prüft „kein Schreiben beim Planen",
der andere die Wiederaufnahme ohne Doppelstart — beides eigene Mechanik), und
`test_request_changes_reapplies_parent_gate_and_rejects_stale_owner` bleibt als Stale-Owner-Grenze.
Die Zahl 13 ist nicht die „16 Prüfaufrufe" aus `analyse:41`; das ist ein anderer Gegenstand.

| Datei | Methode | Gegenstand |
|---|---|---|
| `test_triage_recovery.py` | `test_distinct_needs_input_questions_recur_to_same_card_triage` | Mehrere needs_input-Fragen laufen auf dieselbe Triage-Karte |
| `test_triage_recovery.py` | `test_legacy_active_planner_review_returns_through_its_current_owner` | Aktives Planner-Review geht ueber den aktuellen Eigentuemer zurueck |
| `test_triage_recovery.py` | `test_legacy_parked_blocked_review_reopens_original_coder_then_independent_reviewer` | Legacy-Review oeffnet zum Coder und dann zum Reviewer |
| `test_triage_recovery.py` | `test_legacy_parked_triage_review_restores_source_phase_before_gated_reopen` | Triage-Review stellt erst die Quellphase wieder her |
| `test_triage_recovery.py` | `test_native_transition_preserves_spec_counters_and_child_gate` | Recovery setzt Karte auf ready, erhaelt Zaehler und Kind-Gate |
| `test_triage_recovery.py` | `test_ordinary_unblock_preserves_block_counter_and_native_failure_reset` | Unblock behaelt Blockzaehler und setzt native Fehler zurueck |
| `test_triage_recovery.py` | `test_ordinary_unblock_respects_parent_and_duplicate_transition` | Unblock respektiert Parent und wiederholt keine Transition |
| `test_triage_recovery.py` | `test_parent_keeps_recovered_card_in_todo` | Karte mit blockiertem Parent landet in todo |
| `test_triage_recovery.py` | `test_recomputation_can_advance_other_eligible_cards` | Neuberechnung darf andere faellige Karten vorschieben |
| `test_triage_recovery.py` | `test_request_changes_reapplies_parent_gate_and_rejects_stale_owner` | request_changes prueft Parent-Gate und lehnt veralteten Eigentuemer ab |
| `test_triage_recovery.py` | `test_review_provenance_is_read_back_without_reopening` | Review-Provenienz wird gelesen, ohne Review neu zu oeffnen |
| `test_triage_recovery.py` | `test_reviewer_question_customer_answer_returns_coder_then_review` | Reviewer-Frage geht ueber Coder zurueck in Review |
| `test_triage_recovery.py` | `test_technical_review_interruption_restores_review_and_provenance` | Technische Review-Unterbrechung stellt Review und Provenienz wieder her |
| `test_triage_recovery.py` | `test_triaged_review_interruption_restores_review_and_provenance` | Triage-Review-Unterbrechung stellt Review und Provenienz wieder her |

Prüfschritt: `test_triage_recovery.py` behält acht Methoden: die Sicherheitsgrenzen
(`test_missing_nontriage_and_active_run_refuse_without_mutation`, `test_wrong_path_does_not_create_database`,
`test_native_denial_propagates_without_sql_fallback`, `test_delegation_guard_denial_leaves_synthetic_board_unchanged`,
`test_signature_drift_refuses_before_transition`, `test_cli_uses_explicit_db_despite_inherited_board_override`,
`test_active_claim_and_done_are_not_recovered_again`) und `test_request_changes_reapplies_parent_gate_and_rejects_stale_owner`.

### Schritt 4: Updater-Fixture teilen

`references/test_update_team.py:18` kopiert in `setUp` je Test `templates`, `skills`, `references`,
`manifest.json`, `SKILL.md` und committet (`:25-33`). Umbau auf `setUpClass`: einmal kopieren und
committen, je Test nur die Dateien zurücksetzen, die der Test schreibt (Rückkopie aus dem
Klassenabbild plus `git reset --hard` auf den Fixture-Commit für den Baum).

Prüfschritt: `test_update_team.py` wird vor dem Umbau und danach einzeln gemessen (Ausgang: 97
Methoden); die Ergebnisse je Methode sind vor und nach dem Umbau gleich. Die Ausgangsmessung wird
**vor** Schritt 1 genommen, sonst ist der Vergleich nach den Streichungen nicht mehr möglich.

### Schritt 5: Suite messen

```sh
python3 -B -m unittest discover -s references -p 'test_*.py'
```

Prüfschritt: 183 Tests, `OK`, Laufzeit gemessen und im Commit genannt. Kein Test wird wegen
Laufzeit gelöscht, der nicht schon unter Schritt 1 bis 3 fällt.

## 5. Teil B — Update auf einen Durchlauf

### Schritt 6: Soll-Liste je Rolle lesen

Datei: `references/update_team.py`, neue Lesefunktion `role_skill_inventory()`. Zwei Quellen, weil
`desired()` nur `manifest['own_skills']` liest (`:326-349`) und Upstream-Skills im selben Rollen-Root
landen (`references/setup.md:392`, `references/integrations.md:133`, `:142`, `:261`, `:343`):

- Soll aus `own_skills`: erste Pfadkomponente unter dem Rollen-Root, wie heute.
- Soll aus `upstream_components`: je Komponente `targets[harness]` → Rollen; Skill-Name ist die letzte
  Komponente jedes `subpaths`-Eintrags, der unter `skills/` liegt. Eintraege `.` (hermes-core,
  codex-cli) und Lizenzdateien zählen nicht.
- Wurzeln: `<home>/skills` für `hermes`, `<home>/.agents/skills` für `codex` (`:339`).
- Ist: Verzeichnisse unter beiden Wurzeln. Fremd: Ist minus Soll. Ein Name, der in beiden Quellen
  vorkommt, ist Soll.

Das Proposal erhält `foreign: [...]` mit Rolle, Name, Root, Dateizahl, Bytes. Es wird nichts gelöscht,
nichts verschoben, nichts geschrieben.

Prüfschritt: Ein Team mit einem selbst angelegten Skill zeigt ihn unter `foreign`; installierte
Upstream-Skills (`grill-me`, `dev-environment`, `disposable-demo`, `find-skills`) erscheinen nicht
dort. Team-Codex wird über `.agents/skills` mitgeprüft.

### Schritt 7: Abweichung als Text ins Proposal

Datei: `references/update_team.py:744-756`. Heute (gekürzt):

```python
if previous is None:
    merged, conflict = (new, False) if local is None or local == new else (local, True)
elif local is None:
    merged, conflict = b'', True
else:
    merged, conflict = new, False
    if local != base:
        if target in keep:
            merged = local
        adaptations.append({'path': target, 'version': old['maker_version'], 'state': 'modified'})
```

Neu:

- `local` und `new` werden in Absätze zerlegt (Trennlinie: Leerzeile).
- Vergleich mit `difflib.SequenceMatcher` über die beiden Absatzlisten (a = `local`, b = `new`).
  - `delete` (nur in `local`): lokal hinzugefügter Absatz → `added`-Kandidat, Einfügeposition
    `j1` im neuen Text.
  - `replace` (in beiden, abweichend): `changed` → Verlust; `alt` und `neu` beide im Proposal.
  - `insert` (nur in `new`): keine Aktion.
- Damit ist der Zusatz am Dateiende abgedeckt (`j1 == len(new)`), es braucht keinen Anker. Ein
  textgleicher, aber verschobener Absatz kann als hinzugefügter erscheinen; er wird dann als
  Kandidat gemeldet und nicht still übernommen.
- `merged` bleibt der neue Text. Ein gleichnamiger lokaler Text an einem neuen Ziel ist kein
  `conflict` mehr, sondern eine Abweichung.
- Proposal-Feld je Ziel: `local_delta: {'added': [{'id': 1, 'text': ..., 'index': j1}], 'changed': [{'alt': ..., 'neu': ...}]}`.
- `adaptations` entfällt; `--keep` (`:957`) und die Prüfung `invalid keep` (`:760-762`) entfallen.

Prüfschritt: Ein Ziel mit lokalem Zusatz erscheint unter `local_delta.added` mit Index; ein Ziel mit
geändertem Absatz unter `local_delta.changed` mit beiden Texten; `conflicts` bleibt leer.

### Schritt 8: Einarbeiten statt Behalten

Der `apply`-Weg muss mitgeändert werden, sonst lehnt er jedes neue Proposal ab:

- `prepare` (`:668`, Aufruf `:981`) verliert `keep`; die CLI-Option `--keep` (`:957-958`) entfällt.
- `apply` ruft `prepare` erneut auf (`:805`) und vergleicht die Einträge ohne `merged` und
  `absorbed`; die Freigabe bestimmt die eingefügten Absätze, alles andere muss byte-gleich sein.
- Journalfeld `kept` (`:830`) wird `absorbed` mit den freigegebenen IDs.
- `SCHEMA` (`:27`) steigt von 1 auf 2: ein vor dem Update erzeugtes Proposal ist nicht mehr anwendbar.
  Der Plan sagt das ausdrücklich; es ist gewollt.
- Neue Option `--absorb <target>#<id>`, mehrfach, im `apply`-Parser (`:959-966`). Nur IDs aus dem
  Proposal dieser Datei sind zulässig; sonst Abbruch.
- `merged = new` plus die freigegebenen Absätze an ihrem `index`.

**Die 13 Tests, die den alten Mechanismus prüfen, werden umgestellt, nicht gelöscht** — die Erwartung
bleibt (lokaler Text wird gemeldet und ersetzt), nur Feldname und Option ändern sich:
`test_keep_plan_apply_and_followup` (`:233`), `test_keep_rejects_unmodified_target` (`:277`),
`test_setup_record_template_preserves_update_round_trip` (`:419`),
`test_cli_redaction_swaps_only_the_rendered_literal` (`:688`),
`test_prototype_complete_tree_maps_only_to_planner` (`:1014`),
`test_new_owned_diagnosis_collision_withholds_and_existing_local_edits_survive` (`:1139`),
`test_reviewer_investigation_reaches_existing_soul_and_replaces_local_policy` (`:1193`),
`test_reviewer_investigation_local_text_is_reported_and_replaced` (`:1223`),
`test_local_edit_is_replaced_and_new_baseline_is_pristine` (`:1234`),
`test_build_evidence_and_grant_rules_reach_fresh_and_existing_teams` (`:1268`),
`test_local_managed_text_replacement_precedes_both_sides` (`:1285`),
`test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat` (`:1768`),
`test_present_empty_file_is_replaced_as_a_local_deviation` (`:2239`).

Prüfschritt: `apply --absorb` schreibt den neuen Text plus genau die freigegebenen Absätze an ihrem
Index; ein zweiter Lauf ohne Freigabe schreibt den neuen Text ohne sie; die dreizehn Tests laufen
nach der Umstellung grün.

Zwei weitere Tests erwarten heute einen `conflict` bei fremdem Text an einem neuen Ziel und werden
mit umgestellt, weil D6 den Konflikt durch die gemeldete Abweichung ersetzt:
`test_new_prototype_tree_collision_and_guarded_rollback` und
`test_new_owned_diagnosis_collision_withholds_and_existing_local_edits_survive`. Die guarded
Rollback-Mechanik selbst bleibt unverändert.

### Schritt 9: Ablauf im Rezept beschreiben

Datei: `references/update.md`. Zu ersetzen sind nicht drei Sätze, sondern alle Stellen, die den alten
Mechanismus verlangen:

- `:108` — `adaptations`, „retains the local text for this run".
- `:112` — „its local edit is an adaptation that the approved decision either replaces or retains".
- `:115` — „Inspect every `adaptations` entry … is not an adaptation".
- `:116` — „choose **keep** or **Maker text**".
- `:120`, `:123` — `--keep`, zweiter `plan`-Lauf.
- `:172`, `:175` — Bindung an `adaptations` im Engine-Abschnitt.

ALT (`:108`):
> „a locally modified text file is reported under `adaptations` with the target path and the installed Maker version; the approved decision either replaces it with the new Maker output or retains the local text for this run."

NEU:
> "A locally modified text file is reported under `local_delta` with its path, the installed Maker version, every added paragraph with its insert index, and every changed paragraph with both texts. The new text is the target; an absorbed paragraph is inserted at its recorded index. Nothing else of the local text survives."

ALT (`:116`):
> „Ask the user to choose **keep** or **Maker text** per affected file. `keep` preserves the whole file for this run only."

NEU:
> "Report an added paragraph as an absorb candidate and a changed paragraph as a loss with both texts. Ask the operator once per candidate; the decision goes to `apply`, not to a second `plan` run."

ALT (`:120`):
> „run `plan` again against the inspected commit. Repeat `--keep` once per retained absolute target path …"

NEU:
> "Pass the decision to `apply` as `--absorb <target>#<n>`; a second `plan` run is not needed."

Prüfschritt: `grep -n "adaptations\|--keep\|retains the local text" references/update.md references/development-verification.md README.md`
liefert keinen Treffer mehr außer den dort ausdrücklich als historisch gekennzeichneten Stellen.
`references/development-verification.md:20` (Fixtures für „adaptations") wird im selben Zug
mitgeändert; `README.md:169` („preserve … unrelated local adaptations") bekommt den neuen Begriff.

## 6. Teil C — Tests für das neue Verfahren

### Schritt 10: Sechs Verhaltensprüfungen

In `references/test_update_team.py` bzw. `references/test_dev_environment.py`:

1. `test_local_addition_is_reported_as_absorb_candidate`
2. `test_absorb_inserts_at_the_recorded_index` — inklusive Zusatz am Dateiende
3. `test_absorb_rejects_unknown_id`
4. `test_changed_paragraph_is_reported_as_loss_with_both_texts`
5. `test_foreign_skill_is_reported_and_left_untouched`
6. `test_setup_delivers_each_skill_to_every_assigned_profile` — ersetzt den Readback-Satz, den
   Schritt 1 streicht, durch eine Prüfung der Zieltabelle je Rolle (drei Profile plus Team-Codex).

Prüfschritt: Diese sechs laufen einzeln grün; sie prüfen geschriebene Bytes und Zieltabelle, nicht
Wortlaut.

## 7. Abschluss

### Schritt 11: Version und Abnahme

- `manifest.json:3` und `SKILL.md:4` gemeinsam auf 5.0.0 (`AGENTS.md:5`).
- `references/test_dev_environment.py:184` ist keine Versionserwartung, sondern ein README-Satz in
  `test_readme_keeps_the_environment_creation_offer` — die Methode steht selbst auf der Streichliste
  und entfällt mit Schritt 1. Die Versionsgleichheit prüfen `references/test_dev_environment.py:236-238`
  und `references/test_update_team.py:1990-1997`; beide bleiben unverändert.
- Volle Suite grün, Zahl und Laufzeit im Commit.
- `README.md`: der Satz zum Update-Verfahren wird auf `local_delta`/`absorb` umgestellt.

## 8. Verifikation (nach der Umsetzung)

| Prüfung | Erwartung |
|---|---|
| `python3 -B -m unittest discover -s references -p 'test_*.py'` | 183 Tests, `OK`, Exit 0 |
| `grep -rn "adaptations" references/ README.md` | nur noch in historischen Abschnitten, die einzeln begründet sind |
| `grep -rn -- "--keep" references/ README.md` | kein Treffer |
| `git diff --stat` | `references/`, `manifest.json`, `SKILL.md`, `README.md`, dieser Plan |
| Trockenlauf gegen ein Testteam | `local_delta` gefüllt, `foreign` ohne Upstream-Skills, kein Schreibzugriff ohne `--absorb` |
| Profilzustand jack/mal | unverändert (nur gelesen) |

## 9. Nichtziele

- Keine Änderung an Profilanzahl, Rollen, Skills, Settings, Grants oder Modellen.
- Keine Änderung an `manifest.json`-Struktur, an Upstream-Pins oder an Integrationsrezepten.
- Keine automatische Versionserkennung; das Update startet Max.
- Keine Löschung fremder Skills, auch nicht nach `foreign`-Meldung.
- Keine Änderung an laufenden Teams in diesem Plan.

## 10. Risiken

| Risiko | Wirkung | Umgang |
|---|---|---|
| Prosa-Pin entfernt, Satz später gelöscht | Regel verschwindet unbemerkt | Diff bleibt Pflicht; Review liest die geänderten Rollentexte |
| Fachfremder Test entfernt | Bruch im Fremdwerkzeug fällt erst im Betrieb auf | Aufruf-/Auflösungs-Smoke bleibt; das Werkzeug ist nicht unser Eigentum |
| `local_delta` falsch geschnitten | Textverlust | `replace` wird als Verlust mit beiden Texten gemeldet, nie still |
| `SCHEMA` 2 und entfallenes `--keep` | alte Proposals unbrauchbar | MAJOR-Bump; Operator erzeugt nach dem Update ein neues Proposal |
| `foreign` zu weit | Maker-eigene Upstream-Skills als Team-Eigentum gemeldet | Soll aus beiden Quellen und beiden Wurzeln; Prüfschritt in Schritt 6 |
| Fixture-Umbau | Tests hängen an frischem Git-Stand | Rückkopie plus `git reset --hard` je Test; Messung vor und nach dem Umbau |

## Review disposition

| ID | Fundstelle in v3 | Änderung |
|---|---|---|
| B1 | §3 D1a, §2 | Die 145 sind Klassifikation, 143 die Entscheidung; Abweichung zur Analyse offengelegt; zwei Prosa-Ausnahmen und drei behaltene Analyse-Kandidaten begründet. |
| B2 | §5 Schritt 8 | `prepare` (`:668`/`:981`), Key-Liste (`:807`), Journal (`:830`), `SCHEMA` (`:27`), `--keep` (`:957`) und die 13 Tests sind benannt und umzustellen. |
| B3 | §7 Schritt 11, §8 | `SKILL.md:4` und `manifest.json:3` gemeinsam auf 5.0.0; `:184` als README-Satz richtiggestellt und mit der Methode gestrichen; Diff-Erwartung um `SKILL.md` ergänzt. |
| B4 | §5 Schritt 6 | Soll aus `own_skills` **und** `upstream_components`, beide Wurzeln (`skills`, `.agents/skills`); Prüfschritt deckt Upstream-Skills. |
| N1 | §6 Schritt 10 Nr. 6 | Neuer Verhaltens-Test für die Lieferung an jedes zugewiesene Profil ersetzt den gestrichenen Readback-Satz. |
| N2 | §5 Schritt 3 | „13" von der Analyse-Zahl „16 Prüfaufrufe" ausdrücklich getrennt. |
| N3 | §5 Schritt 3 Prüfschritt | Sieben Methoden in `test_triage_recovery.py` namentlich aufgezählt statt „sechs". |
| N4 | §3 D2 | Drei Schichten statt zwei; `test_request_changes…`, `test_create_and_explicit_reuse…` und `test_interrupted_create…` bleiben als Sicherheitsgrenze bzw. eigene Mechanik. |
| N5 | §3 D1a, D2 | Plugin-Auflösung ist die Lieferdefinition und bleibt als Prosa-Ausnahme; „Plugin-Auflösung" ist kein Streichgrund mehr. |
| N6 | §3 D2, §5 Schritt 3 | Die Behauptung „Aufruf-Smoke bleibt bereits" ist entfernt; benannt sind die zwei Ausnahmen und der Rezept-Probe. |
| N7 | §3 D1a | `test_cards_carry_no_skill_pin` bleibt als zweite Prosa-Ausnahme mit dem realen Ausfall als Grund. |
| N8 | §5 Schritt 8, §10 | `SCHEMA` 1→2 und die Unanwendbarkeit alter Proposals stehen im Plan; MAJOR-Bump. |
| N9 | §5 Schritt 9, §8 | Prüfschritt erweitert: `:112`/`:115`/`:172`/`:175`, `development-verification.md:20`, `README.md:169`; `scripts/` ist aus der Prüfung entfernt, weil es im Maker nicht existiert. |
| N10 | §5 Schritt 6 | Zweite Wurzel `<home>/.agents/skills` für Team-Codex; Namenskollision ist Soll. |
| N11 | §5 Schritt 9, §8 | Vollständigkeitsliste der Stellen; `README.md:169` statt der unzutreffenden Bedingung „falls dort noch 'retains the local text' steht". |
| N12 | Kopf, §5 Schritt 8 | Versionstyp MAJOR mit `AGENTS.md:6` begründet. |
| N13 | §5 Schritt 7 | Absatzvergleich über `difflib.SequenceMatcher`: `delete` = Kandidat mit Index, `replace` = Verlust mit alt/neu, `insert` = keine Aktion; Dateiende abgedeckt. |
| N14 | §3 D6, §5 Schritt 7, §6 Nr. 4 | `changed` trägt beide Texte; der Bericht zeigt sie. |
| N15 | §4 Schritt 4 | Rückkopie plus `git reset --hard` je Test; Ausgangsmessung vor Schritt 1. |

## Anhang: vollständige Streichliste (164)

**test_brownfield_planning.py** (19)
  `test_compact_core_has_operative_instructions`, `test_core_contract_detects_missing_rule_not_just_heading`
  `test_domain_clarification_uses_planner_workflow`, `test_expand_migrate_contract_preserves_green_states_and_native_gates`
  `test_integrated_acceptance_uses_existing_phase_and_reviewer`, `test_operator_preview_handoff_checks_owner_state_and_command_scope`
  `test_phase_release_keeps_story_content_exact_bindings_and_recovery`, `test_plan_separates_binding_scope_from_coder_discretion`
  `test_progress_policy_preserves_explicit_and_native_limits_only`, `test_project_specific_choices_are_not_generic_defaults`
  `test_recovery_binds_continuation_to_verified_commit_and_existing_card`, `test_recovery_screens_current_blocker_and_keeps_customer_return_in_execution`
  `test_specialist_scenarios_retain_operative_gates`, `test_status_inspection_reconciles_run_and_handoff_evidence`
  `test_story_decomposition_precedes_phase_and_ticket_mapping`, `test_synthesis_and_domain_rules_have_one_role_source`
  `test_technical_review_interruption_does_not_require_coder_rework`, `test_wide_mechanical_changes_load_conditional_method_before_acceptance`
  `test_workflow_migration_orders_old_ownership_before_new_authority`
**test_build_evidence.py** (11)
  `test_demo_handover_build_and_reviewer_contract_without_owned_references`, `test_environment_adoption_retires_the_setup_value_and_keeps_roles_inactive`
  `test_existing_team_adoption_reconciles_only_verified_launcher_grants`, `test_grants_keep_the_docker_paragraph_and_matching_rules`
  `test_managed_files_are_authoritative_and_adaptations_carry_path_and_version`, `test_new_setup_records_one_project_password_choice_without_a_role_secret`
  `test_reference_carries_mode_specific_rules`, `test_release_and_recovery_guidance_is_maker_owned`
  `test_role_rules_and_grant_ownership`, `test_setup_and_update_grant_scoped_commands_and_read_back`
  `test_single_file_mount_evidence_checks_running_target`
**test_dev_environment.py** (10)
  `test_planner_demo_completion_report_uses_project_channel`, `test_planner_demo_report_uses_provisioned_demo_accounts_or_reports_block`
  `test_planning_binds_build_checks_and_tests_to_the_installed_launcher`, `test_readme_keeps_the_environment_creation_offer`
  `test_recipe_preamble_preserves_complete_trees_and_names_the_subpath_exception`, `test_recipes_copy_selected_paths_with_git_modes_and_load_references`
  `test_role_contracts_route_environment_work_and_keep_no_retired_skill`, `test_setup_acquires_fixed_commits_and_delivers_to_every_profile`
  `test_setup_readback_names_both_skills_in_every_profile`, `test_sources_and_notice_record_provenance_and_permission_boundary`
**test_devteam_cleanup.py** (2)
  `test_branch_and_evidence_protection_is_stated`, `test_skill_stays_outside_the_delivery_flow`
**test_diagnosing_bugs.py** (6)
  `test_coder_explicit_routing_and_validation_survive_renderer`, `test_delivery_loading_and_updates_use_existing_paths`
  `test_full_method_pointer_and_original_symptom_signal`, `test_secrets_scope_and_existing_native_guards_remain_binding`
  `test_source_notice_and_full_mit_license`, `test_static_proportional_scenarios`
**test_prototype.py** (7)
  `test_delivery_dependency_and_setup_boundaries`, `test_direct_clarification_scenarios_and_missing_clause_mutations`
  `test_disputed_visuals_and_pixel_gate_exception`, `test_logic_and_ui_preserve_decision_methods_without_product_writes`
  `test_provenance_covers_complete_original_and_approved_differences`, `test_rendered_planner_trigger_keeps_product_gates`
  `test_synthetic_offline_copy_preserves_clarification_boundaries`
**test_render_reasoning.py** (68)
  `test_cac_delivery_precedes_personalization_and_role_readback_follows_write`, `test_cac_migration_requires_companion_readback_not_only_file_application`
  `test_card_output_contract_reaches_each_rendered_role`, `test_coder_checks_reported_obstacles_before_escalating`
  `test_coder_codex_assignment_and_positive_documentation_replace_write_bans`, `test_coder_contract_drops_engineering_duties_and_keeps_guard_literals`
  `test_coder_handoff_names_commit_result_and_material_gaps`, `test_coder_harness_brake_keeps_scoped_test_execution_with_its_author`
  `test_coder_owns_in_scope_decisions_and_shared_path_fixes`, `test_coder_progress_is_not_a_discretionary_attempt_or_timeout_budget`
  `test_coder_retains_worker_guard_and_removes_only_duplicate_model_sentence`, `test_coder_routes_decisions_outside_its_mandate_to_planner`
  `test_coder_separates_recoverable_errors_from_unavailability`, `test_codex_routing_and_cli_use_concrete_values`
  `test_codex_session_lifecycle_resumes_the_same_task`, `test_compact_contract_reaches_each_writer_without_external_style_load`
  `test_companion_update_covers_all_assets_before_completion`, `test_compression_preserves_authority_evidence_owner_and_exception`
  `test_consumers_read_accepted_definitions_without_mutating_domain_workflow`, `test_correction_contract_preserves_evidence_and_independent_verdict`
  `test_correction_updates_existing_assignment_and_plan_reference`, `test_demo_handover_is_planned_released_and_checked_by_the_named_role`
  `test_english_contract_at_each_consumer`, `test_equipment_recipes_use_positive_assignments`
  `test_evidence_reuse_preserves_required_final_state_gates`, `test_existing_team_updates_require_separate_authorized_kanban_reconciliation`
  `test_full_suite_runs_once_on_the_final_candidate`, `test_new_planner_explicitly_enables_native_kanban_on_each_surface`
  `test_normal_handoff_uses_git_baseline_and_native_card`, `test_operator_blocker_keeps_evidence_and_ownership_on_card`
  `test_partial_creation_resumes_from_persisted_cards`, `test_partial_release_preserves_completed_transitions`
  `test_planner_amends_binding_baselines_and_closes_from_existing_results`, `test_planner_checks_blocker_premises_before_adding_requirements`
  `test_planner_loads_domain_workflow_without_new_approval_phase`, `test_planner_preserves_scope_safeguards_without_budget_counter`
  `test_planner_renders_platform_repair_authorization_boundary`, `test_planner_renders_safe_continuation_without_optional_platform_gate`
  `test_planner_screens_blockers_and_resumes_through_state_appropriate_route`, `test_planner_story_and_card_contract_survives_rendering`
  `test_planner_synthesis_carries_domain_context_and_test_seams`, `test_project_binding_owns_hermes_md_and_isolates_local_inputs`
  `test_removed_file_duties_do_not_survive_in_loaded_procedures`, `test_removed_loading_instruction_fails_with_heading_intact`
  `test_rendered_coder_names_the_bundled_codex_skill`, `test_rendered_development_authority_agrees_and_keeps_role_boundaries`
  `test_rendered_environment_invocation_and_conditional_ticket_guide`, `test_rendered_runtime_authority_reaches_codex_and_review_helpers`
  `test_retirement_requires_preapply_pending_state_and_verified_resume`, `test_retirement_scope_is_general_and_identity_resolved`
  `test_reviewer_avoids_failed_retries_and_redundant_evidence_work`, `test_reviewer_customer_decision_route_refines_upstream_without_waiving_guards`
  `test_reviewer_preserves_external_permission_limits_and_ordinary_checks`, `test_reviewer_removes_graph_exception_without_replacing_review_policy`
  `test_reviewer_renders_risk_escalation_and_separate_critical_pass`, `test_reviewer_returns_questions_to_coder_without_inventing_defects`
  `test_reviewer_uses_original_sdlc_sequencing`, `test_scope_library_ui_and_finding_contracts_reach_reviewer`
  `test_selected_design_checks_stay_in_existing_conditional_workflow`, `test_selected_reviewer_analysis_requires_native_readbacks_before_completion`
  `test_selected_reviewer_analysis_restoration_covers_current_and_retired_teams`, `test_setup_readback_requires_kanban_availability_not_only_board_settings`
  `test_setup_uses_native_pins_and_unchanged_local_codex_plugin_source`, `test_ticket_reporting_keeps_failures_without_success_catalogues`
  `test_update_includes_domain_companions_before_dependent_files`, `test_voltagent_specialists_keep_original_settings_outside_parent_matrix`
  `test_voltagent_update_reads_version_inventory_without_parent_rebinding`, `test_worker_wait_cap_and_card_hang_cap_are_recipe_level`
**test_retro.py** (7)
  `test_brownfield_reference_is_only_a_reliable_route`, `test_mutations_remove_instructions_not_just_headings`
  `test_required_method_load_is_reachable`, `test_role_and_economy_boundaries`
  `test_short_prioritized_proposals_and_bounded_evidence`, `test_source_identity_and_mit_permission_are_retained`
  `test_text_scenarios_cover_operative_guidance`
**test_review_investigation.py** (9)
  `test_baseline_native_outcomes_and_final_state_checks_remain`, `test_correctness_does_not_fall_between_axes`
  `test_each_critical_credit_condition_is_required_not_just_a_heading`, `test_helpers_receive_neutral_exact_state_and_role_limits`
  `test_missing_spec_cannot_be_waived`, `test_removing_operative_bodies_fails_contracts_not_only_headings`
  `test_small_correction_and_substantive_parallel_cases_have_distinct_entry`, `test_synthesis_and_correction_reuse_preserve_accountable_verdict`
  `test_technical_helper_credit_is_conditional_and_requires_returned_evidence`
**test_team_engine.py** (2)
  `test_setup_gates_completion_on_recorded_engine`, `test_update_orders_one_approval_and_requires_launcher_readbacks_on_retry`
**test_triage_recovery.py** (13)
  `test_distinct_needs_input_questions_recur_to_same_card_triage`, `test_legacy_active_planner_review_returns_through_its_current_owner`
  `test_legacy_parked_blocked_review_reopens_original_coder_then_independent_reviewer`, `test_legacy_parked_triage_review_restores_source_phase_before_gated_reopen`
  `test_native_transition_preserves_spec_counters_and_child_gate`, `test_ordinary_unblock_preserves_block_counter_and_native_failure_reset`
  `test_ordinary_unblock_respects_parent_and_duplicate_transition`, `test_parent_keeps_recovered_card_in_todo`
  `test_recomputation_can_advance_other_eligible_cards`, `test_review_provenance_is_read_back_without_reopening`
  `test_reviewer_question_customer_answer_returns_coder_then_review`, `test_technical_review_interruption_restores_review_and_provenance`
  `test_triaged_review_interruption_restores_review_and_provenance`
**test_update_team.py** (10)
  `test_100_soul_baseline_adopts_confirmed_role_bindings`, `test_113_installation_adopts_confirmed_role_bindings`
  `test_310_layout_retires_requested_demo_and_old_environment`, `test_cac_recipe_orders_staging_files_retirement_and_readbacks`
  `test_cac_recipe_requires_fresh_native_checks_and_journaled_recovery`, `test_legacy_safepoint_reports_user_provenance_not_history`
  `test_legacy_souls_preserve_drift_and_do_not_adopt_skills`, `test_pre200_local_planner_route_is_reported_and_replaced`
  `test_pre200_update_reports_and_replaces_local_text`, `test_pre290_installation_adopts_confirmed_codex_paths`
