# AUFTRAG 9.0.0 — Maker-Entschlackung, Planreview v1

## Auftraggeber-Ziel (wörtlich, 2026-12-06)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Jede Zeile dieses Ziels ist eine Prüffrage: Prüfe, ob der Gegenstand genau dieses Ziel trägt und nicht
etwas anderes optimiert.

Zusatz des Auftraggebers, ebenfalls verbindlich: „Mach keine schnelloperation. und keine die nicht von
Fujiko Freigegeben wurde." Der Plan darf also nichts umsetzen; die Umsetzung folgt erst nach Freigabe.
Die Strukturänderung 8.0.0 (`docs/`, `dev/`, `skill/`, Commits `a7abff5`, `c439ef3`, `f04eca4`) gilt als
notwendiger, erledigter Schritt und ist nicht Gegenstand dieses Reviews.

## Was nicht als Befund zählt

- Laufzeit, Dauer oder Kosten der Suite; Anzahl Codezeilen; Abdeckung in Prozent.
- Das Verhalten fremder Werkzeuge (Docker-Engine, Hermes-Profile, Kanban) — der Maker soll es nicht prüfen.
- „Der Plan ist noch nicht umgesetzt" — die Umsetzung ist bewusst nach der Freigabe.
- Fehlende Tests für Inhalte der mitgelieferten Fremd-Skills, solange der Plan diese Grenze ausdrücklich
  zieht und begründet.

## Prüfgegenstand

- Plan: `docs/PLAN_9.0.0_Maker-Entschlackung_v1.md`; SHA-256 `bd0482cf9216e2a40e86fe0dab1fad975dce7672445ca5c67c07e0bb38a8b3c1`
- Bezugsstand: Commit `f04eca4` im Repository `/home/mariko/projects/generic-devteam`. Der Plan selbst
  ist zu Beginn dieses Laufs **ungetrackt**; sein Hash oben ist der Bezug, nicht der Commit.
- Der Plan beruft sich auf Zahlen aus einem früheren Lauf (106 Tests, 350,615 s, Log `/tmp/suite5.log`).
  Diese Zahlen sind berichtet, nicht von dir erneut gemessen; behandle sie als Behauptung des Autors und
  prüfe sie an der Zahl der Testmethoden im Baum (`dev/references/test_*.py`, `def test_`).

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — `docs/` (nur dieser Plan, dieses Auftragsdokument und
der Baum `dev/`, `skill/`, `AGENTS.md`), sowie `git log`, `git show`, `git diff` auf diesem Repository.
Nicht lesen: andere Pläne und Reviews in `docs/` als Maßstab, `~/.hermes`, fremde Repositories.

## Prüffragen

1. Steht das Ziel in §1 wörtlich und vollständig, und prüft der Plan genau dieses Ziel?
2. Deckt §4 die Anforderungen I1–U2 ab, die das Ziel nennt? Fehlt eine Anforderung, die im Zieltext steht,
   oder enthält §4 etwas, das das Ziel nicht verlangt?
3. Ist die Zuordnung in §5 je Modul und je Methode zutreffend — gemessen daran, was der jeweilige Test im
   Baum tatsächlich prüft? Nenne jede Methode, deren Einordnung falsch ist, mit `Datei:Zeile`.
4. Geht mit einer Streichung der Nachweis einer Zielanforderung verloren? Prüfe besonders: bleibt I2
   (Skills installieren) belegt, wenn die modulweisen Skill-Prüfungen entfallen, und bleibt I3 belegt,
   wenn `test_render_reasoning.py` auf neun Methoden schrumpft?
5. Trägt die neue Abnahmeprüfung in §6 die Lücke I1 wirklich — oder prüft sie den Maker gegen seine eigene
   Ausgabe (`desired()` schreibt, `init` liest dieselbe Ausgabe zurück)? Ist das beschriebene Verfahren
   das dokumentierte Installationsverfahren (`skill/references/setup.md`, `update_team.py:442`)?
6. Widerspricht der Plan bestehenden Zusagen: `dev/AGENTS.md`, `dev/references/development-verification.md`,
   `skill/README.md`, Manifest- oder Versionsregeln (SemVer)?
7. **Vollständigkeit der Entfernung:** Jede Stelle im Repository, die einen der in §5.3 genannten
   Testpfade oder Modulnamen weiter nennt — Doku, Rezepte, Skripte, `AGENTS.md`, CI — mit `Datei:Zeile`.
   Sag ausdrücklich, wenn nichts fehlt.
8. Ist die Abnahme in §8 ausführbar und falsifizierbar? Nenne jede Zeile, die grün bleiben kann, obwohl
   der Zustand falsch ist, und jede Zeile, deren Erwartung nicht zum Baum passt.
9. Stimmen die Zahlen (106 Methoden, 14 Module, 41 + 12 = 53 entfernt, 56 erwartet) mit dem Baum überein?
10. Verlangt der Plan Umfang, der über das Ziel hinausgeht — etwa Änderungen an ausgelieferten Texten oder
    an Rollentexten, die niemand beauftragt hat?
11. Urteil.

## Testumfang-Grenze

Belege Entscheidungen unseres Codes (Auswahl, Reihenfolge, Abbruch, Wiederaufnahme, Readback). Was ein
fremdes Werkzeug selbst tut, braucht keinen Test. Eine Prüfung, die nur existiert, um eine Zahl zu
erzeugen, ist kein Beleg.

## Rolle und Verbote

Du bist unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben,
keine zweite Fassung des Plans, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Dein einziges
Ergebnis ist die Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md`

Zeile 1: das Urteil — `APPROVED` oder `CHANGES_REQUESTED`.
Danach: Abschnitt 0 mit der Antwort auf die Prüffrage 1 (trägt der Plan das Ziel?), dann die Befunde
nummeriert als Überschriften (`## B1 — …`, `## N1 — …`), jeder mit `Datei:Zeile`-Beleg und einer
konkreten, kleinsten Abhilfe. Blockierende Befunde (`B*`) und nicht blockierende (`N*`) getrennt.
Am Ende: Grenzen der Prüfung — was du gelesen hast, was du nicht geprüft hast.
Nimm im Berichtskopf den SHA-256 des geprüften Plans wörtlich auf.
