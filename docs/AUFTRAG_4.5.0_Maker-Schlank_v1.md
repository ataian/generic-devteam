# AUFTRAG — Maker-Plan 4.5.0 (Weniger Prüfungen, ein Update-Durchlauf) v2

Rolle: unabhängige Prüferin. Du liest und prüfst; du änderst nichts.

## Prüfgegenstand

1. **Plan:** `/home/mariko/projects/generic-devteam/docs/PLAN_4.5.0_Maker-Schlank_v2.md` SHA-256 `2662c51b742d64716fdfbb61003344543b5b009322fd74b8837fa0366177ff1c`
2. **Analyse (Grundlage der Zahlen):** `/home/mariko/projects/generic-devteam/docs/ANALYSE_4.4.0_Maker-Pruefungen_v1.md` SHA-256 `a6f63947a73921329568c40d9c37ea31c0abc6294e339bc0c346feb168b77ca0`
3. **Stand, gegen den geprüft wird:** `/home/mariko/projects/generic-devteam`, HEAD `f45161b502971b3f6cd3eb5e51ffda78b225a28f`.

Beide Dateien sind ungetrackt; der Arbeitsbaum ist sonst sauber. Prüfe den Plan als Vertrag für die
Umsetzung, nicht als umgesetzten Code: kein Testlauf, keine Implementierung, keine zweite Fassung.

Zitierweise: `plan:<zeile>` für den Prüfgegenstand, `analyse:<zeile>` für die Analyse, `Datei:Zeile` für
alles andere.

**Befunde durchgehend numeriert, Präfix je Klasse:** `B<n>` blockierend, `N<n>` nicht blockierend,
`S<n>` Vorschlag. Jede ID genau einmal, jede Zeile, die einen Befund trägt, beginnt mit ihrer ID
(`N1. …`, nicht im Fließtext versteckt).

Zugriff: lesen erlaubt sind `docs/PLAN_4.5.0_Maker-Schlank_v2.md`, `docs/ANALYSE_4.4.0_Maker-Pruefungen_v1.md`
sowie der Baum unter `/home/mariko/projects/generic-devteam/` (`references/`, `templates/`, `skills/`,
`manifest.json`, `README.md`, `SKILL.md`). Nicht lesen: `~/.hermes/profiles/`, fremde Checkouts, frühere
Pläne und Reviews im `docs/`-Ordner.

Belege, die der Plan nur berichtet (die Suite-Messung mit 347 Tests und 456,069 s, die Zahl der
installierten Teams), sind berichtete Evidenz: führe sie getrennt von eigenen Prüfungen, weder als
Abdeckung noch als Befund.

Verboten: Dateien ändern, anlegen, löschen; Tests starten; committen oder pushen; Profile, Boards oder
Konfiguration anfassen; Code oder eine zweite Fassung des Plans schreiben.

## Zielaussage des Auftraggebers (verbindlich, wörtlich)

> „den maker entschlacken von allen unnötigen tests, die über ein 'installiere das' hinausgehen.
> maker soll 3 profile anlegen, die nötigen skills installieren und die nötigen settings machen.
> bei update, abgleich mit den templates und upstream skills, eigen hinzugefügtes prüfen ob erhalten
> werden soll oder nicht."

> „ja die bleiben. aber als 'simple installier' routinen. höchstens ein test 'ist es aufrufbar' oder
> whatever. aber kein 'nun prüfen wir ob dieses tool X überhaupt tool X Sachen macht'. wir prüfen nur
> die funktion von etwas installierten, nicht das tool selbst."

> „der neue text gewinnt immer. ein parameter anders, das kannst du dann melden als evtl. 'verlust' […]
> aber ein neuer abschnitt, ein neuer satz, das ist 'bewerte den wert' […] im zweifelsfall kriegt der
> user ein diff angezeigt."

> „ich erwarte in zukunft keine solche sachen mehr. ich werde teams direkt updaten wenn im maker was
> neues ist […] das wäre dann der zeitpunkt die änderungen zu analysieren im sinne von 'vielleicht
> braucht der maker davon was'."

## Prüffragen

1. **Abdeckung.** Deckt der Plan jede Zeile der Zielaussage ab? Je Zeile die Fundstelle nennen:
   Testreduktion, unveränderter Installationsumfang, Soll-Liste, Update-Merge, fremde Skills, ein
   Durchlauf.
2. **Zahlen.** Stimmen 347, 145, 8, 16, 169 und 178 zueinander und gegen die Analyse — und sind die
   Rechnungen im Plan (347→202→194→178) nachvollziehbar? Widerspricht eine Zahl einer Tabelle im selben
   Dokument?
3. **Prüfgrenze.** Ist die Grenze „Installation prüfen, nicht das Werkzeug" in D2 so formuliert, dass ein
   Umsetzer sie ohne Rückfrage anwendet? Benenne jede Methode in der Streichliste (plan:Anhang), die
   nach dieser Grenze eigentlich bleiben müsste — und jede, die bleibt und nach der Grenze fallen
   müsste. Stichprobe genügt, aber die Grenzfälle aus `test_triage_recovery.py` und `test_team_engine.py`
   sind ausdrücklich zu prüfen.
4. **Fundstellen.** Stimmt jede im Plan zitierte `Datei:Zeile` gegen HEAD — insbesondere
   `references/update_team.py:744-756`, `:760-762`, `references/update.md:108`, `:115-116`, `:120`,
   `references/test_update_team.py:18`, `references/test_dev_environment.py:184`? Tabelle Angabe → Ist →
   stimmt.
5. **Merge-Umbau.** Trägt die Beschreibung in Schritt 7/8 den bestehenden Vertrag: `conflicts`,
   `adaptations`, `keep`, `record_hash`, `before_hash`, `apply`-Prüfungen, Rollback? Welche Aufrufer,
   Rezepte oder Tests brechen, die der Plan nicht nennt? Suche im Baum nach `adaptations`, `--keep`,
   `local_delta`, `absorb`.
6. **Absorb-Determinismus.** Ist „vor dem ersten folgenden Absatz, der in beiden Fassungen vorkommt"
   eindeutig und ohne stillen Textverlust umsetzbar? Welcher Fall bleibt offen (mehrere gleiche Absätze,
   Zusatz am Dateiende, Zusatz im ersten Absatz)?
7. **Soll-Liste.** Ist die Ableitung aus `desired()` tragfähig — auch für Team-Codex, für Upstream-Bäume
   und für Skills, die der Maker nicht verwaltet? Wird irgendwo doch gelöscht?
8. **Vollständigkeit der Entfernung.** Nenne jede Stelle im Baum, die den entfernten Mechanismus weiter
   verlangt (`adaptations`, `--keep`, „retains the local text") mit `Datei:Zeile`. Sage ausdrücklich,
   wenn nichts fehlt.
9. **Umfang.** Was ändert der Plan, das die Zielaussage nicht verlangt? Insbesondere: greift er in
   Settings, Grants, Profile oder Upstream-Pins ein?
10. **Urteil.** Ziel erreicht — ja / nein / mit Einschränkungen, plus die zwei wichtigsten Punkte, die
    vor der Umsetzung geklärt werden müssen.

**Testumfang-Grenze:** Der Plan prüft bewusst nur die eigene Installation und Mechanik, nicht die
Fachfunktion installierter Fremdwerkzeuge. Verlange keine Tests dafür, dass ein Fremdwerkzeug seine
Aufgabe tut; prüfe nur, ob der Plan seine eigene Grenze einhält und ob die verbleibenden Prüfungen die
Installation wirklich absichern.

## Ausgabe

Genau eine Datei: `/home/mariko/projects/generic-devteam/REVIEW_4.5.0_Maker-Schlank_v1.md`

Abschnitte: 0 Urteil zuerst · 1 Abdeckung · 2 Zahlen · 3 Prüfgrenze · 4 Fundstellen · 5 Merge-Umbau ·
6 Soll-Liste und Entfernung · 7 Nicht verlangter Umfang · 8 Lücken · 9 Grenzen der Prüfung.

Erste Zeile: `APPROVED` oder `CHANGES_REQUESTED`. Jede Aussage mit `Datei:Zeile`. Keine Empfehlung ohne
Beleg. Ordne jeden Befund als blockierend, nicht blockierend oder Vorschlag ein und sage, ob der Entwurf
für die Umsetzungsentscheidung des Auftraggebers reif ist.
