# AUFTRAG 9.0.0 — Code-Review der Umsetzung (Arbeitsbaum, nicht Plan)

## Worum es geht

Der Auftraggeber hat am 2026-12-06 entschieden, den Plan nicht weiter zu prüfen, sondern die fertige
Änderung. Grund: Der Schnitt selbst ist seit vier Fassungen unverändert und mehrfach bestätigt; die letzten
Runden betrafen nur die Formulierung der Abnahme. Der Prüfgegenstand ist jetzt der echte Diff.

## Der beauftragte Schnitt (unverändert seit v4, bestätigt)

Plan: `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v4.md` bis `_v9.md`, im Kern §5/§6.
Gestrichen wird genau eine Testmethode und ihr ungenutzter Zweig, weil sie die Projektbindung im
Entwicklungs-Checkout prüft und damit über „installiere das" hinausgeht:

1. Parameter `checkout` aus `def check_source_contract(self, root, *, checkout=False):`
2. Block `if checkout:` (fünf Zeilen)
3. Methode `test_authoring_contract_is_project_owned`

Alles andere bleibt. Suite 106 → 105 Methoden. Kein Versionswechsel.

## Prüfgegenstand (Arbeitsbaum, uncommitted)

- Repository: `/home/mariko/projects/generic-devteam` , Branch `schlank`, HEAD `f04eca4`
- Geänderte Datei: `dev/references/test_render_reasoning.py`
  SHA-256 vorher (`f04eca4`): `a8cb6454e576e9fe22ae1a17242e04282547de176d9fb8c52e79eeb06aa61804`
  SHA-256 nachher (Arbeitsbaum): `01e97b2eda46c52c2635062539bc02b3d39d149ce12fa299426413b6c6ca5709`
- `git diff f04eca4 -- dev/references/test_render_reasoning.py` ist der vollständige Gegenstand.
- Kein anderer getrackter Pfad ist geändert; die ungetrackten Dateien unter `docs/` sind Verfahrensdokumente.

## Evidenz des Umsetzers (von mir nachgeprüft, nicht nur gemeldet)

- `Ran 105 tests in 366.189s` — `OK (skipped=1)` (Gesamtsuite `dev/references`)
- Modullauf `python3 -B -m unittest test_render_reasoning`: `Ran 20 tests`, `OK`
- `git grep -n 'checkout' -- dev/references/test_render_reasoning.py`: Exit 1, keine Ausgabe
- Der Diff enthält genau die drei Stellen und sonst nichts.

## Dein Auftrag

Prüfe den Diff, nicht den Plan. Beantworte konkret:

1. Ist genau der beauftragte Schnitt erfolgt — nicht mehr und nicht weniger?
2. Verliert die Datei Abdeckung, die über den Projektbindungs-Check hinausgeht? Prüfe insbesondere, ob
   `check_source_contract` nach dem Entfernen des Zweigs noch dasselbe prüft wie vorher, wenn man es vom
   Exporttest aus aufruft.
3. Bleibt irgendwo ein Verweis auf die gelöschte Methode oder den Parameter — in `dev/`, in `skill/`, in
   `dev/AGENTS.md`, `dev/HERMES.md`, `dev/references/development-verification.md`?
4. Ist die Testzahl 105 schlüssig (vorher 106, genau eine Methode entfernt)?
5. Ist die Änderung minimal, oder wurde nebenbei etwas umformatiert, umbenannt oder ergänzt?

## Was nicht Gegenstand ist

- Die Formulierung der Abnahme in §9 des Plans. Der Auftraggeber hat sie bewusst entschlackt.
- Die Testzahl als Ziel an sich; geprüft wird nur, ob sie zur Änderung passt.
- Neue Streichkandidaten. Wenn du einen siehst, nenne ihn als Hinweis, nicht als Blocker.

## Rolle und Verbote

Unabhängige Prüferin. Nur lesen: `git log/show/diff/status/grep`, Dateien lesen. Nichts ändern, keine Tests
ausführen (die Evidenz oben liegt vor), keinen Code schreiben, kein Commit, kein Push, keine
Profil- oder Memory-Änderung, keine neue Planfassung. Einziges Ergebnis ist die Berichtsdatei.

## Nummerierung

Neue Befunde als `C1`, `C2`, … (Code-Review, unabhängig von den B/N-Nummern der Planrunden).

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Code_v1.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`. Danach Abschnitt 0 (höchstens fünf Sätze), dann je Befund
ein Abschnitt `## C1 — …` mit Belegstelle `Datei:Zeile`, dann eine kurze Liste, was du geprüft und nicht
beanstandet hast. Im Kopf den SHA-256 der geprüften Datei wörtlich. Am Ende: Grenzen der Prüfung.
