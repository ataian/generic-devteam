CHANGES_REQUESTED

# Review: Plan 4.5.0 — Weniger Prüfungen, ein Update-Durchlauf (v2)

**Prüfgegenstand:** `docs/PLAN_4.5.0_Maker-Schlank_v2.md`, SHA-256 `2662c51b…7ff1c` — bestätigt.
**Grundlage:** `docs/ANALYSE_4.4.0_Maker-Pruefungen_v1.md`, SHA-256 `a6f63947…77ca0` — bestätigt.
**Stand:** `/home/mariko/projects/generic-devteam`, HEAD `f45161b502971b3f6cd3eb5e51ffda78b225a28f` —
bestätigt; Arbeitsbaum bis auf vier ungetrackte Dateien sauber. Geprüft als Vertrag, nicht als Code:
kein Testlauf, keine Änderung am Baum.

Kennungen: blockierend B, nicht blockierend N, je Befund genau eine Kennung und genau eine Fundstelle im
Text; Verweise nennen den Abschnitt.

## 0 Urteil zuerst

**Nicht reif für die Umsetzungsentscheidung.** Vier blockierende Befunde:

1. Der Streichumfang widerspricht der eigenen Grundlage: der Plan setzt die Wortlaut-Klassifikation
   (145) mit der Löschmenge gleich und landet bei 178 statt 221 Prüfungen. Belegt in Abschnitt 2.
2. Der Merge-Umbau trägt den `apply`-Vertrag nicht: `prepare`/`apply` führen `keep` und
   `adaptations`, 13 überlebende Tests prüfen beides, der Plan nennt keinen davon. Abschnitt 5.
3. Der Versionsschritt greift die falsche Stelle und lässt `SKILL.md` aus, obwohl `AGENTS.md:5` beide
   Dateien zusammen verlangt. Abschnitt 4.
4. Die Soll-Liste leitet nur aus `desired()` ab und meldet damit maker-installierte Upstream-Skills als
   "eigen hinzugefügt" — die einzige Liste, die der Auftrag für "erhalten oder nicht" verlangt.
   Abschnitt 6.

**Reif ist:** der Aufbau (Ziel, Entscheidungen, Schritte, Anhang als Rückverfolgung), D7
(`plan:91-93`), die Nichtziele (`plan:299-305`) und die Prüfidee D2 (`plan:64-68`). Die Streichliste
ist mechanisch sauber: 169 eindeutige Namen, alle in HEAD vorhanden, Blockzahlen gleich den
Überschriften (eigene Zählung).

**Vor der Umsetzung zu klären:** (a) Streichumfang 169 gegen 126/221 der Analyse — das ist eine
Entscheidung des Auftraggebers, keine Umsetzungsfrage. (b) Der Umbau von `prepare`/`apply` samt der 13
betroffenen Tests und der Versionsbump `SKILL.md:4` + `manifest.json:3`.

## 1 Abdeckung

Je Zeile der Zielaussage die Fundstelle:

| Zielzeile | Fundstelle | Urteil |
|---|---|---|
| "entschlacken von allen unnötigen tests, die über ein 'installiere das' hinausgehen" | `plan:34-35`, `plan:60-72`, `plan:99-160` | gedeckt; Umfang strittig (Abschnitt 2) |
| "3 profile anlegen, die nötigen skills installieren und die nötigen settings machen" | `plan:36-37`, `plan:301`; Belege bleiben: `references/test_dev_environment.py:64`, `:236`, `references/test_update_team.py:2106`, alle 32 Methoden in `references/test_setup_settings.py` | gedeckt als Nichtänderung, ein Readback fällt (unten) |
| "bei update, abgleich mit den templates und upstream skills" | `plan:182-194` | teilweise: Templates ja, Upstream nein (Abschnitt 6) |
| "eigen hinzugefügtes prüfen ob erhalten werden soll oder nicht" | `plan:86-89`, `plan:220`, `plan:228-234` | Mechanismus gedeckt, Liste verunreinigt (Abschnitt 6), Absorb lückenhaft (Abschnitt 8) |
| "wir prüfen nur die funktion von etwas installierten, nicht das tool selbst" | `plan:64-72` | Absicht gedeckt, Anwendung nicht entscheidbar (Abschnitt 3) |
| "im zweifelsfall kriegt der user ein diff angezeigt" | `plan:220`, `plan:247`, `plan:314` | nicht gedeckt: Text und Zeile je Absatz, kein Diff (Abschnitt 8) |
| "ein Durchlauf" | `plan:91-93`, `plan:239-259` | gedeckt |
| "ich erwarte in zukunft keine solche sachen mehr … teams direkt updaten" | `plan:303` | gedeckt |

N1: `plan:36-37` behauptet den unveränderten Installationsumfang, aber `plan:110` streicht mit
`test_setup_acquires_fixed_commits_and_delivers_to_every_profile`
(`references/test_dev_environment.py:135`) den Readback-Satz, dass Setup feste Commits holt und an
*jedes* Zielprofil liefert, ersatzlos; die Drei-Profil-Lieferung trägt danach nur noch
`references/test_dev_environment.py:64` (Manifest) und `references/test_update_team.py:2106`
(Versionsgleichheit). Für die Zielzeile "3 Profile anlegen" ist das die dünnste verbleibende Stelle.

## 2 Zahlen

Eigene AST-Zählung über `references/test_*.py`: 347 Methoden in 14 Dateien, Verteilung je Datei
identisch mit `analyse:45-60` (97 `test_update_team.py`, 89 `test_render_reasoning.py`, 32
`test_setup_settings.py`, 23 `test_brownfield_planning.py`, 21 `test_triage_recovery.py`, 19
`test_build_evidence.py`, 14 `test_dev_environment.py`, 10 `test_retro.py`, 10
`test_review_investigation.py`, 9 `test_diagnosing_bugs.py`, 9 `test_prototype.py`, 8
`test_team_engine.py`, 4 `test_devteam_cleanup.py`, 2 `test_bound_recovery.py`). 347 stimmt.

- 145 stimmt als Klassifikation: Summe der Wortlaut-Spalte aus `analyse:45-54` = 145, und
  `plan:105-117` gibt je Datei exakt diese Zahlen wieder (69/20/11/10/9/7/7/6/2/2/2).
- 8 stimmt: die Liste `plan:124-127` hat acht eindeutige Einträge und entspricht den historischen
  Pfaden in `analyse:182-187`, `:256`, `:262`.
- 16 stimmt als Anzahl, nicht als Gegenstand (siehe unten).
- 169 stimmt mechanisch: 169 eindeutige Namen im Anhang, keiner doppelt, alle in HEAD vorhanden,
  Blockzahlen gleich den Überschriften, Summe der Blockzahlen 169 (eigene Zählung; `plan:318-418`).
- 178 stimmt arithmetisch: 145+8+16 = 169, 347−169 = 178 (`plan:52`, `:177`, `:292`). Die Kette
  347→202→194→178 (`plan:120`, `:130`, `:177`) ist nachvollziehbar.

B1: **145 ist eine Klassifikation, keine Löschmenge.** Die Analyse trennt beides: 145 Methoden prüfen
Wortlaut (`analyse:27`), streichen will sie 126 (`analyse:34`), für 84 verlangt sie "Wortlaut lösen,
Kern behalten" (`analyse:33`, `:551`). `plan:101-117` löscht alle 145 und damit 46 Methoden, die die
Analyse nicht freigibt: 44 aus "teilweise", 2 aus "behalten" — darunter
`test_cards_carry_no_skill_pin` (`analyse:198`),
`test_setup_readback_names_both_skills_in_every_profile` (`analyse:213`),
`test_create_and_explicit_reuse_preserve_existing_defaults` und
`test_interrupted_create_resumes_without_another_start` (`analyse:351`, `:353`). Umgekehrt bleiben
drei Methoden stehen, die die Analyse streichen will (`analyse:69`, `:190`, `:191`):
`test_proposal_chain_budgets`, `test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat`,
`test_cac_file_rollback_leaves_simulated_companion_changes_for_operator`. Mengenvergleich der
Namenslisten beider Dokumente gegen die AST-Namen von HEAD: 123 der 169 Plantreffer sind
Analyse-Streichkandidaten, 44 "teilweise", 2 "behalten". 178 steht damit gegen 221.

N2: `plan:51` nennt "Fremde Fachfunktion 16" und meint 14 Triage- plus 2 Engine-Methoden
(`plan:141-156`). Die Analyse verwendet dieselbe Zahl für etwas anderes: 16 Prüfaufrufe im
Update-Pfad "ohne Bezug zum Ziel" (`analyse:41`). Wer die Tabellen nebeneinanderlegt, liest eine
Übereinstimmung, die es nicht gibt.

N3: `plan:158` nennt "die sechs Sicherheitsgrenzen", die `test_triage_recovery.py` behalte; nach
21−14 bleiben sieben Methoden (`analyse:355-361`), darunter
`test_missing_nontriage_and_active_run_refuse_without_mutation`. Die Aufzählung im Plan ist
unvollständig gegenüber dem, was er tatsächlich stehen lässt.

## 3 Prüfgrenze

D2 (`plan:64-68`) trennt zwei Schichten: was der Maker tut (bleibt) und was das Fremdwerkzeug fachlich
leistet (entfällt). Nicht geregelt ist die Schicht dazwischen — der vom Maker installierte eigene
Helfer, dessen Wirkung auf nativen Zuständen sichtbar wird.

N4: D2 ist für diese Schicht nicht anwendbar, weil sie zwei ihrer drei Beispiele einander
widersprechenden Lagern zuordnet. Nach der Grenze müssten bleiben, fallen aber:
`test_request_changes_reapplies_parent_gate_and_rejects_stale_owner`
(`references/test_triage_recovery.py:329-344`) prüft, dass eine veraltete `run_id` ohne jede Mutation
abgelehnt wird (`:333-336`) — das ist die Sicherheitsgrenze des eigenen Helfers, die D2 ausdrücklich
behält (`plan:65-66`); `plan:152` streicht sie. `test_create_and_explicit_reuse_preserve_existing_defaults`
(`references/test_team_engine.py:114-135`) prüft `self.assertEqual(self.writes, [])` beim Planen, also
"kein Schreiben" — dasselbe Kriterium; `plan:141` streicht sie.
`test_interrupted_create_resumes_without_another_start` ist Wiederaufnahme ohne Doppelstart, also
Setup-Mechanik, und wird von `analyse:353` ausdrücklich behalten; `plan:142` streicht sie.
`test_setup_gates_completion_on_recorded_engine` (`references/test_team_engine.py:20`) prüft das
Abschluss-Gate auf die aufgezeichnete Engine, also Installationsvollendung; `plan:116` führt sie als
Prosa-Pin und streicht sie. Zustimmend streichbar ist dagegen
`test_native_transition_preserves_spec_counters_and_child_gate`
(`references/test_triage_recovery.py:80-94`): Board-Zähler, Kind-Gate und Event-Zählung sind nativer
Board-Zustand (`plan:68`). Ebenso richtig behalten ist
`test_shared_or_drifted_target_stops_before_writes` (`references/test_team_engine.py:137-154`,
`plan:160`).

N5: Nach der Grenze müsste `test_plugin_delivery_requires_live_resolution_not_only_installed_files`
(`references/test_render_reasoning.py:1537`) bleiben und fällt. Die Lieferdefinition ist die
Auflösung, nicht die Datei (`references/integrations.md:235`, `analyse:242`); `plan:68` nennt
"Plugin-Auflösung" ausdrücklich als Streichgrund und nimmt damit den einzigen Satz weg, der diese
Grenze beschreibt.

N6: `plan:136-137` behauptet, ein Aufruf-Smoke je Companion "bleibe bereits". Von den drei genannten
Methoden ist `test_delivered_package_versions_agree` (`references/test_update_team.py:2106`) ein
SemVer-Vergleich, kein Aufruf; der einzige Auflösungsnachweis für ein Plugin ist ein Rezept-Probe
(`analyse:462`, `references/integrations.md:238-244`), kein Suite-Test. Die Aussage beschreibt den
Ist-Stand falsch, und nach der Streichung prüft nichts in der Suite, dass ein installiertes Companion
überhaupt erreichbar ist.

N7: `test_cards_carry_no_skill_pin` (`references/test_brownfield_planning.py:231`) sichert einen real
eingetretenen Ausfall (`analyse:198`: ein Worker starb an einem nicht ladbaren Pin); `plan:116`
behandelt sie als reinen Prosa-Pin und streicht sie ohne Ersatz. Ein Aufruf-Smoke deckt diesen Fall
nicht.

## 4 Fundstellen

| # | Angabe im Plan | Ist gegen HEAD | stimmt |
|---|---|---|---|
| 1 | `references/update_team.py:744-756` (`plan:198`) | `if previous is None:` ab 744, `adaptations.append` 754-755, `if conflict:` 756; Zitat deckungsgleich mit 744-755, nur der Kommentar 747 ist ausgelassen | ja |
| 2 | `references/update_team.py:760-762` (`plan:221`) | `invalid = set(keep) - {…}` / `if invalid:` / `raise ValueError('Not a current adaptation: …')` | ja |
| 3 | `references/update.md:108` (`plan:241`, `:243-244`) | Satz wörtlich vorhanden, inklusive "retains the local text for this run" | ja |
| 4 | `references/update.md:115-116` (`plan:241`, `:249-250`) | Zitat steht nur in `:116`; `:115` trägt "Inspect every `adaptations` entry … is not an adaptation" und wird nicht ersetzt | nein |
| 5 | `references/update.md:120` (`plan:241`, `:255-256`) | wörtlich vorhanden, vom Plan mit "…" gekürzt | ja |
| 6 | `references/test_update_team.py:18` (`plan:82`, `:164`) | `def setUp` ab 18, kopiert `templates`, `skills`, `references`, `manifest.json`, `SKILL.md`, `git init` + Commit (`:25-33`); 97 Testmethoden in der Klasse | ja |
| 7 | `references/test_dev_environment.py:184` (`plan:284`) | `self.assertIn("An approved update stages and verifies an existing launcher on the dedicated engine.", readme)` — README-Prosa, keine Versionserwartung; die Methode `test_readme_keeps_the_environment_creation_offer` (`:178`) steht selbst auf der Streichliste | **nein** |
| 8 | `plan:6` "Zitierte Dateistellen sind gegen HEAD `f45161b` geprüft" | ein Fehlgriff unter sieben Stichproben (Zeile 7) | nein |

B3: Die zitierte Stelle 7 ist keine Versionserwartung, und eine solche existiert im Testbestand
überhaupt nicht: `4.4.0` steht nur in `SKILL.md:4` und `manifest.json:3`. Geprüft wird die
Versionsgleichheit über `references/test_dev_environment.py:236-238`
(`assertIn(f"version: {MANIFEST['version']}", skill.splitlines())`) und
`references/test_update_team.py:1990-1997`. `plan:283` hebt nur `manifest.json` an, `plan:284`
adressiert eine Methode, die der Plan selbst löscht (`references/test_dev_environment.py:178-189`);
`AGENTS.md:5` verlangt "Update `SKILL.md` and `manifest.json` together". Nach der Umsetzung wie
beschrieben schlägt `test_package_versions_match` fehl, und `plan:295` erwartet als Diff nur
`references/`, `manifest.json`, `README.md` — `SKILL.md` fehlt in dieser Erwartung.

## 5 Merge-Umbau

Der bestehende Vertrag, den Schritt 7/8 tragen müssten: `prepare(repo, home, ref='HEAD', keep=())`
(`references/update_team.py:668`, Aufruf aus der CLI `:981`), `keep` im Proposal (`:767`), Neubau und
Vergleich in `apply` (`:805`, `:807`), Journalfeld `'kept'` (`:830`), `record_hash` (`:792`, `:810`),
`before_hash`/Modus-Nachweis (`:820-846`), Rollback (`:913-932`).

B2: Der Plan trägt diesen Vertrag nicht. Er beschreibt weder `prepare` noch die Key-Liste noch das
Journalfeld: `plan:233` ("`merged = new` plus die freigegebenen Absätze") nennt keinen Ort, und
`plan:228-234` sagt nicht, wie `absorb` in den Neubau gelangt. Bleibt die Key-Liste `:807` mit
`'adaptations'` und `'keep'` stehen, lehnt `apply` jedes neue Proposal als Drift ab (`:807-809`); wird
sie geändert, ist das ein nicht genannter Schritt mit Folgen für `:830` und den Rollback. 13
überlebende Tests prüfen den entfernten Mechanismus und brechen (eigene Auswertung aller Methoden, die
`adaptations` oder `--keep` berühren, gegen die Anhangsliste): `test_keep_plan_apply_and_followup`
(`references/test_update_team.py:233`, nutzt `:249-251`, `:254`, `:264`, `:266`, `:274-275`),
`test_keep_rejects_unmodified_target` (`:277-280`),
`test_setup_record_template_preserves_update_round_trip` (`:419`),
`test_cli_redaction_swaps_only_the_rendered_literal` (`:688`, `:693`),
`test_prototype_complete_tree_maps_only_to_planner` (`:1014`),
`test_new_owned_diagnosis_collision_withholds_and_existing_local_edits_survive` (`:1139`),
`test_reviewer_investigation_reaches_existing_soul_and_replaces_local_policy` (`:1193`),
`test_reviewer_investigation_local_text_is_reported_and_replaced` (`:1223`),
`test_local_edit_is_replaced_and_new_baseline_is_pristine` (`:1234`),
`test_build_evidence_and_grant_rules_reach_fresh_and_existing_teams` (`:1268-1269`),
`test_local_managed_text_replacement_precedes_both_sides` (`:1285`),
`test_cac_file_only_update_leaves_legacy_companions_pending_on_repeat` (`:1768`),
`test_present_empty_file_is_replaced_as_a_local_deviation` (`:2239`). Schritt 10 (`plan:266-277`) fügt
fünf neue Tests hinzu und sagt nichts über diese dreizehn.

N8: `plan:14` erklärt "Kein Bruch der Installation, keine neue Manifest-Struktur", lässt aber
`SCHEMA = 1` (`references/update_team.py:27`) und die beiden neuen Proposal-Felder unerwähnt. Ein
Proposal, das ein Operator vor dem Update erzeugt hat, ist nach dem Umbau nicht mehr anwendbar; ob das
gewollt ist, sagt der Plan nicht.

N9: Der Prüfschritt `grep -n "adaptations\|--keep" references/update.md` (`plan:261`) ist nach den drei
Ersetzungen nicht erreichbar: Treffer bleiben in `references/update.md:76`, `:99`, `:112`
("its local edit is an adaptation"), `:115`, `:120`, `:123`, `:172`, `:175`, `:202`. `:115` beschreibt
denselben Mechanismus wie `:108` und müsste mitgeändert werden. Dasselbe gilt für `plan:293`:
`references/development-verification.md:20` verlangt weiterhin Fixtures, die "adaptations" abdecken,
und der Plan ändert diese Datei nicht.

## 6 Soll-Liste und Entfernung

B4: Die Ableitung aus `desired()` ist nicht tragfähig. `desired()` erzeugt Einträge nur aus
`manifest['own_skills']` (`references/update_team.py:326-349`); Upstream-Komponenten kommen dort nicht
vor, landen aber im selben Rollen-Skill-Root: `references/setup.md:392`
(`<ROLE_HOME>/skills/<name>/`), `references/integrations.md:133` (disposable-demo), `:142`
(dev-environment), `:261` (grill-me, grilling, domain-modeling, to-questionnaire), `:343`
(find-skills). `foreign = Ist − Soll` (`plan:186-189`) meldet damit die vom Maker selbst installierten
Upstream-Skills als "eigen hinzugefügt" — die Liste, die der Auftrag für "erhalten oder nicht"
verlangt, ist unbrauchbar, und der Prüfschritt `plan:193-194` bliebe trotzdem grün.

N10: Die zweite Skill-Wurzel fehlt. Für `harness == 'codex'` liegt das Ziel unter
`<home>/.agents/skills` (`references/update_team.py:339`); `plan:186-188` spricht nur von "dem
Rollen-Skill-Root". Für Team-Codex ist die Soll/Ist-Ableitung damit offen. Ungeklärt bleibt auch, was
gilt, wenn ein Name sowohl in `own_skills` als auch lokal existiert — die Analyse hatte genau diese
Lücke benannt (`analyse:541`: "Eigene, vom Team angelegte Skills werden vom Updater nirgends
enumeriert").

N11: Offene Stellen, die den entfernten Mechanismus weiter verlangen (Vollständigkeit):
`references/update.md:112`, `:115`, `:120`, `:123` (Mechanismus), `:76`, `:99`, `:172`, `:175`, `:202`
(das Wort "adaptations" in anderer Bedeutung, aber vom Prüfschritt erfasst);
`references/development-verification.md:20`; `references/update_team.py:668`, `:752`, `:760`, `:767`,
`:805`, `:807`, `:830`, `:957`, `:981`; die dreizehn Tests aus Abschnitt 5; `README.md:169`
("preserve … unrelated local adaptations"). Die Bedingung in `plan:286` ("falls dort noch
'retains the local text' steht") greift nicht — der Satz steht nicht im README.

Gelöscht wird nichts: `plan:95-97`, `:191`, `:304` sind eindeutig, und der Updater behält den
obsolete-Pfad (`references/update_team.py:763`). Das entspricht dem Auftrag und ist konsistent.

## 7 Nicht verlangter Umfang

Kein Eingriff in Settings, Grants, Profile, Modelle oder Upstream-Pins: `plan:299-305` und `plan:191`
("nichts geschrieben") decken das, und die Schritte 1-11 enthalten keinen solchen Zugriff. Der Umfang
entspricht der Zielaussage; die fünf neuen Tests (`plan:266-277`) und der Fixture-Umbau
(`plan:162-169`) liegen außerhalb ihres Wortlauts, sind aber als eigener Hebel deklariert
(`plan:82-84`) und für den Umbau nötig.

N12: Der Versionstyp passt nicht zur Änderung. `plan:13-14` wählt MINOR und begründet das mit "Kein
Bruch der Installation"; `AGENTS.md:6` verlangt MAJOR für Inkompatibilität, und der Entfall von
`--keep` samt Proposal-Feld ist eine (`references/update_team.py:957-958`, `references/update.md:120`,
`:123`). Die Versionsfrage aus Abschnitt 4 bleibt davon getrennt: sie betrifft die zweite Datei,
nicht die Höhe des Sprungs.

## 8 Lücken

N13: Der Absorb-Mechanismus ist nicht eindeutig. `plan:216` definiert `added` als "Absätze aus `local`,
die im neuen Text nicht vorkommen" — ein lokal geänderter Absatz erfüllt diese Definition ebenfalls,
weil sein Text im neuen Text nicht vorkommt; `plan:217` definiert `changed` parallel, ohne Vorrang.
`plan:231` ("vor dem ersten folgenden Absatz, der in beiden Fassungen vorkommt") bestimmt bei mehrfach
vorkommenden Absätzen oder Überschriften keine Stelle. `plan:232` bricht ohne Anker ab — damit ist der
Zusatz am Dateiende, der häufigste Fall, grundsätzlich nicht absorbierbar. Textgleiche, aber
verschobene Absätze sind weder `added` noch `changed` und verschwinden ohne Meldung; `plan:314` deckt
nur die Umformulierung ab. Offen bleiben damit genau die drei Fälle, die der Auftrag entschieden haben
will: mehrere gleiche Absätze, Zusatz am Dateiende, Zusatz im ersten Absatz.

N14: Es gibt keinen Diff. `plan:220` sieht `text` und `line` je Absatz vor, `plan:234` meldet
`changed` als Verlust; eine Gegenüberstellung von lokalem und neuem Text ist nirgends gefordert, obwohl
der Auftrag sie "im zweifelsfall" verlangt (`plan:26-30` zitiert die Prüftiefe, nicht diese Zeile).

N15: Der Fixture-Umbau ist unterspezifiziert. `plan:165-166` verlangt "je Test nur den veränderten Teil
zurücksetzen", die Tests committen aber selbst und hängen an einem frischen Git-Stand
(`references/test_update_team.py:30-34`, `:236`); welche Zustände zurückgesetzt werden, sagt der Plan
nicht. `plan:168` ("gleiche Testergebnisse vor und nach dem Umbau") ist nach den Streichungen aus
Schritt 1-3 nicht mehr prüfbar, weil der Plan die Streichung vor den Umbau legt.

Keine Lücke bei der Löschgrenze und keine bei der Testumfang-Grenze: der Plan verlangt keinen Test
dafür, dass ein Fremdwerkzeug seine Fachaufgabe erfüllt, und die verbleibenden 178 sichern die
Installation über `references/test_setup_settings.py` (32 Methoden),
`references/test_dev_environment.py:64`, `:236` und `references/test_update_team.py:2106`.

## 9 Grenzen der Prüfung

Kein Testlauf (Auftrag). Die 347 sind eine eigene AST-Zählung über `references/test_*.py`, kein
Suite-Ergebnis; die Laufzeit 456,069 s und `OK (skipped=1)` (`plan:47-48`, `analyse:527`) sind
berichtete Evidenz und nicht nachgeprüft.

Die installierten Teams (`plan:53`: brann 4.3.0, elizabeth 4.0.1, jack 4.0.8, mal 4.0.8) sind
berichtete Evidenz; `devteam/installation.json` liegt außerhalb des erlaubten Baums und wurde nicht
gelesen. Die Aussage "kein Team unter 4.0.0" (`plan:55-56`), auf der D4 ruht, stützt sich damit auf
einen Bericht, nicht auf eine eigene Prüfung.

Gelesen wurden nur die beiden Prüfgegenstände und der Baum unter
`/home/mariko/projects/generic-devteam/` (`references/`, `templates/`, `skills/`, `manifest.json`,
`README.md`, `SKILL.md`, `AGENTS.md`); frühere Pläne und Reviews in `docs/` sowie Profile wurden nicht
gelesen. Alle Zeilenangaben gelten gegen `f45161b`; nach der Umsetzung verschieben sie sich, der Plan
nennt dafür den Rückweg über den zitierten Text (`plan:6-7`).

Die Mengenvergleiche in den Abschnitten 2 und 5 stammen aus einer eigenen Auswertung der Namenslisten
beider Dokumente gegen die AST-Namen von HEAD, nicht aus einer Zeile der Analyse.

---

*Reviewed by Fujiko*
