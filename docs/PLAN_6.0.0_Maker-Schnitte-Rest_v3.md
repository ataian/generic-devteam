# Plan 6.0.0: Die restlichen Schnitte am Maker

> **Warnhinweis — Entscheidungsvorlage, keine Ausführung.**
> Dieser Plan schlägt Änderungen am Maker selbst vor. Er ändert nichts an laufenden Teams, Profilen,
> Skills, Settings oder Erlaubnissen. Umsetzung erst nach ausdrücklicher Freigabe; jeder Schnitt ist ein
> eigener Commit mit eigenem Versionssprung. Zitierte Stellen sind gegen HEAD `13f564d` geprüft;
> Zeilennummern verschieben sich mit der Umsetzung und sind dann über den zitierten Wortlaut zu finden.

**Ziel des Schnitts (wörtlich, Max am 5. Dezember 2026):**

> ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> "installiere das" hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht.

**Maßstab des Nachweises (wörtlich, Max am 6. Dezember 2026):**

> die zeitmessungen sind für mich irrelevant. die referenz auf 4-5 minuten kannst du vergessen. verwende
> weniger zeit darin die zeit zu messen mehr darin das ziel zu erreichen. nachweis ist nicht "nun nur noch
> 1minute!" sondern dass der maker viel schlanker ist, und nur noch sinnvolle dinge getestet werden und
> das in einem testlauf.

**Auslöser:** „mach den plan für die noch fehlenden schnitte" — nach dem Befund, dass der Schnitt zu 5.0.0
überwiegend Prosa war und der Apparat aus Tests über Tests steht. Messgröße ist Umfang: Zeilen,
Zusicherungen, ausgelieferte Bytes, Zahl der Testmethoden. Dauer ist keine Messgröße und kommt in diesem
Plan nirgends als Nachweis vor.

**Arbeitsgrundlage:** `schlank`, HEAD `13f564d`, Maker 6.0.0, lokal, nicht gepusht.

**Zitierweise:** Kurzverweise `:N` beziehen sich auf die Datei, die im selben Absatz davor genannt ist.

**Beantwortet:** `REVIEW_6.0.0_Maker-Schnitte-Rest_v1.md` (CHANGES_REQUESTED, SHA-256 `3222d83a02d8672721515d2e0a315772c57d113e63635f28407b4e9f2d0cc471`) und
`REVIEW_6.0.0_Maker-Schnitte-Rest_v2.md` (APPROVED, SHA-256 `e3b8a37ead83c38a65b16f056b7fb348052eca810a4ec9aa58c21ca727d12b58`). Zuordnung in §7.

**v3 ist v2 plus die fünf Genauigkeitsbefunde aus Runde 2.** Zuschnitt, Gates und Nachweise sind
unverändert; geändert sind vier Zählarten, drei Stellenangaben und zwei Sätze zur Reichweite.

**Zwei Vorgaben, die die Freigabe bestätigt:** die Behandlung der Doku-Satzklasse in S1 (§2) und der
Verzicht auf eine automatische Bereinigung der Bestandsteams in S2 (§3). Beides ist die kleinste
Variante; ohne Bestätigung gilt sie als Vorschlag, nicht als entschieden.

---

## 1. Ausgangslage, gemessen

| Größe | Wert | Quelle |
| --- | --- | --- |
| Auslieferung insgesamt | 76 Dateien, 838 KiB | `manifest.json` → `files`, `stat` über jeden Pfad |
| davon Testmodule | 13 Dateien, 241,5 KiB (28,8 %) | `manifest.files` mit `test_` im Pfad |
| Suite | 159 Tests, ein Aufruf, OK (1 Skip) | `python3 -B -m unittest discover -s references -p 'test_*.py'` |
| davon `test_update_team` | 94 Tests, 20 Helfer, 624 Zusicherungen | `references/test_update_team.py` |
| Zusicherungen auf Doku-Wortlaut (≥ 3 Wörter) | 57 | AST-Zählung `assertIn`/`assertNotIn` |
| Zusicherungen mit wörtlich kopiertem Satz | 32 Literale ≥ 40 Zeichen, davon 25 wörtlich (26 mit Whitespace-Normalisierung) | AST, erstes String-Literal, ≥ 3 Wörter, exakter Substring gegen `templates/`, `skills/`, `references/` ohne `test_*`; die Zahl hängt an der Schwelle — deshalb keine Zielgröße |
| Manifest-Prüfung, keine Satzliste | 1 Methode — bleibt | `references/test_render_reasoning.py:27-37` (`check_source_contract`): `manifest.files` vorhanden, jede Datei existiert |
| Prüfmethoden mit Klausellisten | 2 | `references/test_render_reasoning.py:353-358` (Klasse `DomainModelingContractTests` ab `:334`, Testmethode `:340`) und `:376-383` (`check_questionnaire_contract`, `:367`), beide gegen `integrations.md` |
| Format-Pins auf gerenderten Rollentext | 2 | `references/test_render_reasoning.py:264` (19 578 Bytes), `references/test_render_reasoning.py:265` (119 Zeilen) |
| `references/update.md` | 72,7 KiB — größer als der Code, den es beschreibt (63,0 KiB) | `stat` |
| Doku-Duplikate zwischen den Referenzen | 0 doppelte Sätze ≥ 80 Zeichen; 2 Paare mit ≥ 20 gemeinsamen 8-Wort-Folgen (`development-verification.md` ↔ `integrations.md`, `integrations.md` ↔ `upstream-sources.md`) | Shingle-Vergleich, k=8, über `references/*.md`; der Zähler liegt je Tokenisierung zwischen 40 und 50, die Paaridentität ist stabil |

Damit ist der 5.0.0-Schnitt eingeordnet: die Testzahl sank, der Apparat blieb — 57 Stellen prüfen
mehrwortige Formulierungen, ein Teil davon kopiert einen ausgelieferten Satz wörtlich in den Test. Jede redaktionelle
Verbesserung an einem Rollentext bricht heute eine fremde Datei.

Jede Zahl in dieser Tabelle ist ein Umfang, keine Dauer. Wie lange die Suite braucht, ist in diesem Plan
kein Kriterium, keine Zielmarke und kein Nachweis.

---

## 2. S1 — Wortlaut-Pins und Format-Pins aus den Tests (6.1.0)

**Umfang.** 57 mehrwortige Zusicherungen, verteilt auf sechs Module: `test_render_reasoning.py` 28,
`test_update_team.py` 20, `test_brownfield_planning.py` 3, `test_build_evidence.py` 3,
`test_devteam_cleanup.py` 2, `test_retro.py` 1. Dazu zwei Klausellisten
(`references/test_render_reasoning.py:353-358` in `DomainModelingContractTests`, `:376-383` in
`check_questionnaire_contract`), die Prüfmethode `check_agent_only_language` (`:329`) und die zwei
Format-Pins (`:264-265`).

**Nicht jede der 57 ist ein Doku-Pin.** Mindestens 15 prüfen Fixture-, Record- oder Fehlertext
(`references/test_update_team.py:166`, `:1180`, `:1340`, `:1343`, `:1344`, `:1363`, `:1826`, `:2160`,
`:2167`, `:2282`, `:2315`, `:2369`; `references/test_build_evidence.py:177`, `:182`, `:188` prüfen eine
`setup.md`-Formulierung im stderr). Sie bleiben unverändert — in `test_update_team.py` sind es rund sieben
echte Template-Pins. Die Klassentabelle ist deshalb eine Behandlungsregel, keine Inventur; welche
Zusicherung in welche Klasse fällt, steht je Stelle im Commit.

**Ersatzregel — je Klasse eine Behandlung, nicht eine Regel für alle Fälle.** Der Haystack entscheidet,
ob „Erwartung aus der Quelle lesen" überhaupt etwas prüft: steht der Satz in derselben Datei, gegen die
er geprüft wird, entsteht `assertIn(satz, quelle_des_satzes)` — ein Test, der nie rot werden kann.

| Klasse | Heutige Form | Ersatz |
| --- | --- | --- |
| **Durchreich** — Haystack ist die gerenderte oder installierte Datei, der Satz stammt aus dem Template | `assertIn("<Satz aus dem Template>", gerendert)` (`references/test_render_reasoning.py:259-260`), Ziel nach `apply` (`references/test_update_team.py`) | Satz aus der Quelle lesen, dann `assertIn(satz, ziel)` — prüft weiter die Kette, ohne den Wortlaut zu besitzen |
| **Doku-Satzprüfung** — Haystack ist ein Dokument, der Satz stammt aus demselben Dokument | `assertIn("<Satz>", doc)` gegen das Dokument, aus dem der Satz stammt (`:191-194`, `:353-361`, `:376-383` gegen `integrations.md`; `:322-327` gegen `upstream-sources.md`; `:385-390` gegen `SKILL.md` und `verification.md`) | Satzprüfung **entfällt**. Wo ein Strukturanker existiert — Anchor-ID (`id="own-retro"`), Pfad im Manifest, Datei existiert, Loader in `SKILL.md` verweist darauf —, bleibt der Anker. Je Stelle steht der Grund im Commit; eine Zusicherung ohne Anker fällt ersatzlos |
| **Regeltext** — verbotene und Pflichtformulierung | `check_agent_only_language` (`:329-331`) | verbotene Formulierung bleibt (sie ist die Regel), Pflichtsatz kommt aus `templates/team-codex-AGENTS.md` |
| **Format** — eingefrorene Zahlen | `len(reviewer.encode()) == 19578`, `len(reviewer.splitlines()) == 119` (`:264-265`) | Render-Zweimal-Lauf identisch, kein `{{` übrig, Text endet mit Zeilenumbruch, Rollenfelder vollständig — Formstabilität ohne eingefrorene Zahlen |

**Was danach weiterhin bricht:** ein Renderer, der einen Absatz verliert, einen Platzhalter stehen lässt,
ein Feld nicht ersetzt, Rollen in falscher Reihenfolge zusammensetzt, oder eine im Manifest zugesagte
Datei nicht ausliefert. **Was nicht mehr bricht:** eine Umformulierung in `templates/`, `skills/` oder
`references/`, und — der beabsichtigte Preis der Doku-Klasse — auch eine gelöschte Anweisung in
`setup.md`, `integrations.md` oder `upstream-sources.md`, solange ihr Anker steht.

**Nachweis — ein Lauf, kein zweiter Prüfpfad, keine Zeitmessung:**

1. Suite grün in einem Aufruf: die verbliebenen Tests plus die umgestellten, 159 abzüglich der entfernten.
2. Umformulierungsprobe: je einen Satz in `templates/roles/planner.SOUL.md.template`,
   `templates/team-codex-AGENTS.md`, `skills/retro/SKILL.md` und `references/setup.md` bedeutungsgleich
   umformulieren — die Suite muss grün bleiben. Ein Test, der hier rot wird, ist noch nicht umgestellt.
3. Feuerprobe Render: einen Platzhalter aus dem Planner-Template entfernen — die Render-Tests müssen rot
   werden, danach zurücknehmen.
4. Feuerprobe Anker: eine Anchor-ID in `references/integrations.md` und einen Testmodul-Eintrag im
   Manifest entfernen — der Anker-Test muss rot werden, danach zurücknehmen.

Die Proben 2 und 3 ändern Rollenvorlagen; dafür gilt die gesonderte Autorisierung aus `AGENTS.md:12`
(„Role-template edits and live-team rollout require separate authorization"). Probe 4 ändert
`references/integrations.md` und `manifest.json` und ist damit vom Auftrag dieses Plans gedeckt. Beide
werden vollständig zurückgenommen. Ohne die Autorisierung entfällt die Rollenvorlage aus Probe 2, und
die Probe läuft an Skill und `references/setup.md`.

**Risiko.** Mittel. Es fällt Prüfung weg, die heute Auslieferungstreue bis auf den Satz belegt; der
Ersatz belegt dieselbe Kette strukturell. Gegenprobe ist Pflicht, sonst ist der Schnitt ein Ausbau der
Prüfung ohne Ersatz.

---

## 3. S2 — Testmodule nicht mehr ausliefern (7.0.0, Entscheidung nötig)

**Umfang.** 13 Module, 241,5 KiB, also 28,8 % jeder Installation. Der Maker liefert damit seine eigene
Entwicklungssuite an jedes Team aus, samt der 57 Wortlaut-Pins aus S1.

**Zwei Wege, einer empfohlen:**

- **A (empfohlen):** Tests bleiben im Repo, stehen nicht mehr in `manifest.files`. Auslieferung sinkt auf
  rund 597 KiB; `references/development-verification.md:11-12` verweist auf den Maker-Checkout statt auf
  die installierte Kopie.

  **Bestandsteams bleiben unclean, und der Plan sagt das.** Der Updater erreicht diese Dateien nicht:
  `removals` arbeitet über `stored`, also über in `installation.json` verwaltete Kopien
  (`references/update_team.py:643-679`), und `references/update.md:325-326` schließt ausdrücklich aus, was der Maker
  nicht verwaltet („neither is a file the Maker does not manage"). Der Pfad ist außerdem nicht neu,
  sondern seit 1.1.22 vorhanden und getestet (`references/test_update_team.py:1883-1908`, `references/test_update_team.py:2061-2073`). Das
  Maker-Paket selbst wird von Hand nach `skills/generic-devteam/` kopiert (`README.md:58-59`),
  `desired()` erzeugt nur SOULs und `own_skills` (`references/update_team.py:320-374`), und `generic-devteam` kommt in
  `update_team.py` nicht vor. Die 13 Dateien bleiben in bestehenden Installationen liegen, bis der
  Betreiber sie entfernt; der Befehl dafür steht im Commit und im Bericht. Wer sie automatisch loswerden
  will, braucht einen eigenen Schnitt, der das Maker-Paket zur verwalteten Kopie macht — nicht Teil
  dieses Plans.
- **B:** weiter ausliefern. Dann bleibt S1 der einzige Hebel, und die Suite reist mit.

**Nachweis.** `manifest.json` listet keinen Pfad `references/test_*`; eine frische Installation enthält
keine Testdatei; Suite grün in einem Lauf. Testarbeit, die der Schnitt auslöst und die im Commit steht:
`references/test_render_reasoning.py:321` verlangt `references/test_retro.py` im Manifest und muss
entfallen; `references/development-verification.md:21`, `references/development-verification.md:22`,
`references/development-verification.md:29`, `references/development-verification.md:119`,
`skills/retro/README.md:37` und
`AGENTS.md:17` nennen gestrichene Testmodule beziehungsweise den Satz „contract tests pin exact phrases"
und werden nachgezogen. Bestandsteams: keine Bereinigung.

**Risiko.** Hoch im Sinne der SemVer-Stufe: der Betreiber verliert die Möglichkeit, die Suite direkt in
der Installation zu fahren. Deshalb eigener Major-Sprung und eigene Freigabe. Kein Laufzeitrisiko —
keine Rolle lädt eine Testdatei.

---

## 4. S3 — Updater-Testmodul verkleinern (6.2.0)

**Umfang.** `references/test_update_team.py`: 2450 Zeilen, 141,2 KiB, 94 Tests, 20 Helfer, 624
Zusicherungen, eine einzige Klasse. Die Zustands- und Entfernungsfälle sind zehn Methoden (`:1860-2073`);
der Rest verteilt sich auf Codex-Readback (`:156-273`, 9), Absorb und lokale Zusätze (`:293-473`, 7),
Settings und Setup-Record (`:475-649`, 5), Codex-Aufruf und Ausführung (`:708-951`, 9), Skill-Auslieferung
und Kollisionen (`:953-1281`, 8), Reviewer-Investigation (`:1283-1407`, 5), Gates und Pins
(`:1409-1570`, 8), CAC-Migration (`:1583-1858`, 5), Record und Rollback (`:2075-2240`, 14) sowie CLI und
Discovery (`:2264-2446`, 14). Das sind 59 % aller Testmethoden; nur zehn prüfen einen Zustand oder eine
Entfernung.

**Weg.**

1. Zustandsmatrix als eine tabellengetriebene Methode: `pristine`, `locally-modified`, `extra-files`,
   `indeterminate`, `absent` × `plan`, `apply`, `rollback`. Heute prüft jeder Zustand seinen eigenen Fall
   mit eigenem Baum; die Matrix prüft dieselben fünf Zustände gegen dieselben drei Verben.
2. Ein Fixture-Team je Testklasse (`setUpClass`) statt Aufbau pro Test, wo der Test den Baum nur liest.
3. Kettenprüfungen behalten: `references/test_update_team.py:1340` prüft den Vorschlag, `:1343` die
   installierte Datei nach `apply`. Das sind zwei Objekte, keine Doppelung; `:1343` bleibt, sonst belegt
   nichts mehr, dass `apply` den neuen Text geschrieben hat.
4. Der Hebel ist nicht die Matrix allein: sie deckt zehn der 94 Methoden. Die Zahl sinkt über die
   Zusammenlegung gleichartiger Fälle in den übrigen Bereichen — je Vertrag eine tabellengetriebene
   Methode statt einer je Fall. Welche Methode in welche Tabelle geht, steht im Commit.

**Zielmarken.** ≤ 60 Testmethoden **in diesem Modul**; je Zustand bleibt eine Aussage auf den konkreten
Befund. Abnahme ist ein Lauf: ein Einstiegspunkt, `unittest discover`, kein zweiter Harness. Fokussierte
Vorläufe zum Entwickeln (`references/development-verification.md:8-12`, `:29`) bleiben als Rezept stehen
und sind kein zweiter Prüfpfad. Laufzeit ist keine Marke. Wird eine Marke nicht erreicht, steht die
erreichte Zahl im Commit — nicht die geplante.

**Nachweis.** Vorher/nachher dieselbe Beobachtung: Matrix deckt 5 Zustände × 3 Verben ab, Rollback stellt
Bytes und Modi wieder her (bestehender Test bleibt), Receipt-Pfad geprüft; Suite grün in einem Lauf.

**Risiko.** Mittel. Ein zu grober Matrix-Test verliert die Fehlermeldung, die ein Einzelfall heute
festhält; je Zustand bleibt deshalb mindestens eine Aussage auf den konkreten Befund (`findings`, `state`).

---

## 5. Geprüft und nicht geschnitten

- **Doku-Duplikate:** kein Satz ≥ 80 Zeichen steht doppelt (siehe Tabelle). Zwei Paare teilen ≥ 20
  Acht-Wort-Folgen (`development-verification.md` ↔ `integrations.md` 46, `integrations.md` ↔
  `upstream-sources.md` 35) — gemeinsame Begriffsketten, keine kopierten Absätze. Ein Schnitt daran wäre
  redaktionell und nicht maschinell belegbar. Der Punkt „doppelte Demo-Einträge" aus der 6.0.0-Review
  ist mit dem Rückbau entfallen; `demo` kommt in `update.md` nur noch in historischen Absätzen vor.
- **Historische Migrationsabschnitte in `update.md`** (CAC-Migration 12,6 KiB, Workflow-Migration 3,7 KiB):
  bleiben. Die neun Profil-Homes tragen `disposable-demo` in 0.1.0/0.2.3, also Vor-4.x-Bestände; diese
  Abschnitte sind für deren Adoption weiter nötig.
- **`references/update.md` insgesamt** (72,7 KiB): kein maschineller Schnitt belegbar, also kein Auftrag.
  Eine redaktionelle Straffung wäre ein eigener Auftrag mit eigenem Review.

---

## 6. Reihenfolge, Gates, Nicht-Ziele

1. S1 + Format-Pins → 6.1.0, Suite grün in einem Lauf, Umformulierungs- und Feuerproben dokumentiert.
2. S3 → 6.2.0, Testmethoden vorher/nachher, Suite grün in einem Lauf.
3. S2 → 7.0.0, nur nach ausdrücklicher Entscheidung für Weg A.

Jeder Schnitt: eigener Commit, eigener Versionssprung in `SKILL.md` und `manifest.json`, `HERMES.md`
fortgeschrieben und nicht mitcommittet, kein Push.

**Nicht Teil dieses Plans:** Rollout in laufende Teams, Entfernen der neun `disposable-demo`-Bäume,
Änderungen an Profilen, Push, Release — und jede Laufzeitmessung als Kriterium, Zielmarke oder Nachweis.
Erfolg ist Umfang: weniger Apparat, weniger Auslieferung, ein Testlauf, der nur noch Sinnvolles prüft.

**Was der Plan nicht leistet:** die 65 Testmethoden der zwölf übrigen Module prüft er nicht gegen „nur
noch Sinnvolles", und suiteweit bleibt es bei höchstens 159 − 94 + 60 = 125 Methoden. „Viel schlanker" ist
mit S1 bis S3 je Schnitt belegt, nicht als Summe; dafür wäre ein weiterer Schnitt nötig, und der ist nicht
Teil dieses Plans.

**Abdeckung des Ziels:** dieser Plan bedient den ersten Zielteil, die unnötigen Tests. Die übrigen vier
sind gebaut und bleiben unberührt — drei Profile (`references/setup.md:82-95`), Skills
(`references/setup.md:316-382`, `references/update_team.py:345-374`), Settings (`references/setup.md:95-127`,
Quelle `manifest.json:6`), Update-Abgleich mit Erhalt-Entscheidung (`references/update.md:78-125`,
`references/update.md:134-200`). Von deren Tests schneidet nur S3.

**Offen für die Freigabe:** die zwei Vorgaben aus dem Kopf — Behandlung der Doku-Satzklasse und Verzicht
auf die Bereinigung der Bestandsteams — und die Wahl zwischen Weg A und Weg B in S2.

---

## Review disposition

| ID | Fundstelle | Änderung |
| --- | --- | --- |
| B1 | §2 | Ersatzregel in vier Klassen statt einer; für die Doku-Satzklasse entfällt die Satzprüfung, Anker bleiben; Feuerprobe Anker ergänzt; Umformulierungsprobe deckt eine Doku-Datei. |
| B2 | §3 | Bereinigung der Bestandsteams aus der Zusage genommen; `removals` als vorhandenen Pfad für verwaltete Kopien beschrieben; der verbleibende Rest und der Weg zu seiner Beseitigung benannt. |
| N1 | §6 | Absatz zur Abdeckung der fünf Zielteile mit Trägerstellen. |
| N2 | §1, §2 | sechs Module mit Einzelzahlen; Kopienzahl mit reproduzierbarer Zählart statt „21 von 36"; zwei Klausellisten statt drei Satzlisten; `check_source_contract` als eigene Zeile eine Manifest-Prüfung ohne Satzliste. |
| N3 | §4 | Zustands- und Entfernungsfälle als zehn von 94 Methoden benannt, die übrigen Bereiche mit reproduzierbaren Zahlen; die Matrix ist nicht mehr als alleiniger Hebel behauptet. |
| N4 | §4 | `:1340` und `:1343` bleiben als Vorschlag- und Kettenprüfung. |
| N5 | §3 | `references/test_render_reasoning.py:321`, `references/development-verification.md:21`, `:22`, `:29`, `:119`, `skills/retro/README.md:37` und `AGENTS.md:17` als Testarbeit benannt. |
| N6 | §4 | „≤ 60 Testmethoden **in diesem Modul**". |
| N7 | §4 | Fokussierte Vorläufe bleiben als Entwicklungsrezept; „ein Lauf" gilt für die Abnahme und den Apparat. |
| N8 | §2 | Pfad auf `templates/roles/planner.SOUL.md.template`; Autorisierung nach `AGENTS.md:12` für die Rollenvorlagen-Proben, Rücknahme für alle. |
| N9 | §1, §5 | Doppelte Sätze null; zwei Paare mit ≥ 20 gemeinsamen 8-Wort-Folgen, Zählart und Tokenisierung benannt; der Punkt trägt nicht mehr auf einer Null bei den Folgen. |
| N10 | §1, §2 | Kopienzahl mit Schwellen, Filter und Normalisierung benannt (32 Literale ≥ 40 Zeichen, 25 wörtlich) und aus den Zielwerten herausgenommen. |
| N11 | §2 | Die 57 sind mehrwortige Zusicherungen, nicht durchweg Doku-Pins; 15 Fixture-, Record- und Fehlertextfälle mit Stellen benannt, rund sieben echte Template-Pins in `test_update_team.py`; die Klassentabelle ausdrücklich als Behandlungsregel, nicht als Inventur. |
| N12 | §4 | Bereichszahlen korrigiert (9/7/5/9/8/5/8/5/14/14) und „zwölf" auf zehn Zustands- und Entfernungsmethoden. |
| N13 | §2 | Autorisierung nach `AGENTS.md:12` auf die Proben 2 und 3 begrenzt; Probe 4 als vom Planauftrag gedeckt benannt. |
