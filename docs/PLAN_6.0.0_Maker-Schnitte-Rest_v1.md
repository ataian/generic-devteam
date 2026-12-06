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

---

## 1. Ausgangslage, gemessen

| Größe | Wert | Quelle |
| --- | --- | --- |
| Auslieferung insgesamt | 76 Dateien, 838 KiB | `manifest.json` → `files`, `stat` über jeden Pfad |
| davon Testmodule | 13 Dateien, 241,5 KiB (28,8 %) | `manifest.files` mit `test_` im Pfad |
| Suite | 159 Tests, ein Aufruf, OK (1 Skip) | `python3 -B -m unittest discover -s references -p 'test_*.py'` |
| davon `test_update_team` | 94 Tests, 20 Helfer, 624 Zusicherungen | `references/test_update_team.py` |
| Zusicherungen auf Doku-Wortlaut (≥ 3 Wörter) | 57 | AST-Zählung `assertIn`/`assertNotIn` |
| Zusicherungen mit wörtlich kopiertem Satz (≥ 40 Zeichen) | 21 von 36 | Abgleich gegen `templates/`, `skills/`, `references/` |
| Quelltext-Scanner mit Satzlisten | 3 | `references/test_render_reasoning.py:27`, `references/test_render_reasoning.py:329`, `references/test_render_reasoning.py:367` |
| Format-Pins auf gerenderten Rollentext | 2 | `references/test_render_reasoning.py:264` (19 578 Bytes), `references/test_render_reasoning.py:265` (119 Zeilen) |
| `references/update.md` | 72,7 KiB — größer als der Code, den es beschreibt (63,0 KiB) | `stat` |
| Doku-Duplikate zwischen den Referenzen | 0 Sätze ≥ 80 Zeichen doppelt, 0 Paare mit ≥ 20 gemeinsamen 8-Wort-Folgen | Shingle-Vergleich über `references/*.md` |

Damit ist der 5.0.0-Schnitt eingeordnet: die Testzahl sank, der Apparat blieb — 57 Stellen prüfen
Formulierungen, 21 davon kopieren einen ausgelieferten Satz wörtlich in den Test. Jede redaktionelle
Verbesserung an einem Rollentext bricht heute eine fremde Datei.

Jede Zahl in dieser Tabelle ist ein Umfang, keine Dauer. Wie lange die Suite braucht, ist in diesem Plan
kein Kriterium, keine Zielmarke und kein Nachweis.

---

## 2. S1 — Wortlaut-Pins und Format-Pins aus den Tests (6.1.0)

**Umfang.** 57 Doku-Wortlaut-Zusicherungen, davon 21 wörtliche Satzkopien, die drei Scanner
(`check_source_contract`, `check_agent_only_language`, `check_questionnaire_contract`) samt ihren
Klausellisten (`references/test_render_reasoning.py:352-361`, `references/test_render_reasoning.py:376-384`), und die zwei Format-Pins
(`references/test_render_reasoning.py:264-265`). Betroffen sind sieben Module, Schwerpunkt
`test_render_reasoning.py` (28) und `test_update_team.py` (20).

**Ersatzregel — eine Regel für alle Fälle: die Erwartung wird zur Laufzeit aus der Quelle gelesen, nie
im Test kopiert.**

| Heutige Form | Ersatz |
| --- | --- |
| `assertIn("<Satz aus dem Template>", gerendert)` | Satz aus dem Template lesen, dann `assertIn(satz, gerendert)` — prüft weiter, dass der Renderer ihn durchreicht, ohne den Wortlaut zu besitzen |
| Klauselliste gegen `integrations.md`/`upstream-sources.md` | Strukturanker: Anchor-ID vorhanden (`id="own-retro"`), Zielpfad im Manifest, Datei existiert, Loader in `SKILL.md` verweist darauf |
| `check_agent_only_language`: verbotener Satz **und** Pflichtsatz | Verbotener Satz bleibt (er ist die Regel), Pflichtsatz kommt aus `templates/team-codex-AGENTS.md` |
| `len(renderer.encode()) == 19578`, `len(splitlines()) == 119` | Render-Zweimal-Lauf muss identisch sein, kein `{{` übrig, Text endet mit Zeilenumbruch, Rollenfelder vollständig — Formstabilität ohne eingefrorene Zahlen |

**Was danach weiterhin bricht:** ein Renderer, der einen Absatz verliert, einen Platzhalter stehen lässt,
ein Feld nicht ersetzt, Rollen in falscher Reihenfolge zusammensetzt, oder eine im Manifest zugesagte
Datei nicht ausliefert. **Was nicht mehr bricht:** eine Umformulierung in `templates/` oder `skills/`.

**Nachweis — ein Lauf, kein zweiter Prüfpfad, keine Zeitmessung:**

1. Suite grün in einem Aufruf: die verbliebenen Tests plus die umgestellten, 159 abzüglich der entfernten.
2. Feuerprobe in derselben Runde: einen Platzhalter aus dem Planner-Template entfernen — die
   Render-Tests müssen rot werden, danach zurücknehmen. Damit ist belegt, dass die Prüfung nicht
   stillschweigend abgeschaltet wurde, statt nur, dass sie grün steht.
3. Abnahme am Inhalt, nicht an Zahlen: je eine Umformulierung in `templates/planner.SOUL.md`,
   `templates/team-codex-AGENTS.md` und `skills/retro/SKILL.md` bedeutungsgleich ändern und prüfen, dass
   die Suite grün bleibt. Ein Test, der hier rot wird, ist noch nicht umgestellt.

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
  die installierte Kopie. Das Update entfernt die 13 Dateien bei Bestandsteams über den neuen
  `removals`-Pfad (`state: pristine`), mit Backup und Rollback.
- **B:** weiter ausliefern. Dann bleibt S1 der einzige Hebel, und die Suite reist mit.

**Nachweis.** `git grep -c 'references/test_' manifest.json` → 0; ein Fixture-Team mit installierten
Testdateien wird durch `apply` bereinigt (neuer Testfall in `test_update_team.py`, Deckung über den
bestehenden Rollback-Test); Suite grün.

**Risiko.** Hoch im Sinne der SemVer-Stufe: der Betreiber verliert die Möglichkeit, die Suite direkt in
der Installation zu fahren. Deshalb eigener Major-Sprung und eigene Freigabe. Kein Laufzeitrisiko —
keine Rolle lädt eine Testdatei.

---

## 4. S3 — Updater-Testmodul verkleinern (6.2.0)

**Umfang.** `references/test_update_team.py`: 2450 Zeilen, 141,2 KiB, 94 Tests, 20 Helfer, 624
Zusicherungen — 59 % aller Testmethoden für fünf Zustände und drei Verben.

**Weg.**

1. Zustandsmatrix als eine tabellengetriebene Methode: `pristine`, `locally-modified`, `extra-files`,
   `indeterminate`, `absent` × `plan`, `apply`, `rollback`. Heute prüft jeder Zustand seinen eigenen Fall
   mit eigenem Baum; die Matrix prüft dieselben fünf Zustände gegen dieselben drei Verben.
2. Ein Fixture-Team je Testklasse (`setUpClass`) statt Aufbau pro Test, wo der Test den Baum nur liest.
3. Doppelte Erwartungen entfernen: `references/test_update_team.py:1340` und `references/test_update_team.py:1343` prüfen denselben
   Satz zweimal im selben Ablauf, einmal im Proposal und einmal im Ergebnis.

**Zielmarken.** ≤ 60 Testmethoden, und je Zustand bleibt eine Aussage auf den konkreten Befund. Die
Suite bleibt **ein** Lauf: ein Einstiegspunkt, `unittest discover`, keine Einzelaufrufe je Modul. Laufzeit
ist keine Marke. Wird eine Marke nicht erreicht, steht die erreichte Zahl im Commit — nicht die geplante.

**Nachweis.** Vorher/nachher dieselbe Beobachtung: Matrix deckt 5 Zustände × 3 Verben ab, Rollback stellt
Bytes und Modi wieder her (bestehender Test bleibt), Receipt-Pfad geprüft; Suite grün in einem Lauf.

**Risiko.** Mittel. Ein zu grober Matrix-Test verliert die Fehlermeldung, die ein Einzelfall heute
festhält; je Zustand bleibt deshalb mindestens eine Aussage auf den konkreten Befund (`findings`, `state`).

---

## 5. Geprüft und nicht geschnitten

- **Doku-Duplikate:** gemessen null (siehe Tabelle). Der Punkt „doppelte Demo-Einträge" aus der
  6.0.0-Review ist mit dem Rückbau entfallen; `demo` kommt in `update.md` nur noch in historischen
  Absätzen vor, die alte Records beschreiben.
- **Historische Migrationsabschnitte in `update.md`** (CAC-Migration 12,6 KiB, Workflow-Migration 3,7 KiB):
  bleiben. Die neun Profil-Homes tragen `disposable-demo` in 0.1.0/0.2.3, also Vor-4.x-Bestände; diese
  Abschnitte sind für deren Adoption weiter nötig.
- **`references/update.md` insgesamt** (72,7 KiB): kein maschineller Schnitt belegbar, also kein Auftrag.
  Eine redaktionelle Straffung wäre ein eigener Auftrag mit eigenem Review.

---

## 6. Reihenfolge, Gates, Nicht-Ziele

1. S1 + Format-Pins → 6.1.0, Suite grün in einem Lauf, Feuerprobe und Umformulierungsprobe dokumentiert.
2. S3 → 6.2.0, Testmethoden vorher/nachher, Suite grün in einem Lauf.
3. S2 → 7.0.0, nur nach ausdrücklicher Entscheidung für Weg A.

Jeder Schnitt: eigener Commit, eigener Versionssprung in `SKILL.md` und `manifest.json`, `HERMES.md`
fortgeschrieben und nicht mitcommittet, kein Push.

**Nicht Teil dieses Plans:** Rollout in laufende Teams, Entfernen der neun `disposable-demo`-Bäume,
Änderungen an Profilen, Push, Release — und jede Laufzeitmessung als Kriterium, Zielmarke oder Nachweis.
Erfolg ist Umfang: weniger Apparat, weniger Auslieferung, ein Testlauf, der nur noch Sinnvolles prüft.

**Prüfauftrag für den Review:** Trägt S1 den Verlust an Wortlautprüfung wirklich, oder verliert die
Auslieferung eine Zusicherung, die kein Strukturanker ersetzt? Ist Weg A in S2 für Betreiber vertretbar,
die die Suite bisher vor Ort gefahren haben? Bleibt in S3 je Zustand eine Aussage auf den konkreten
Befund stehen?
