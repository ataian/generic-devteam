# AUFTRAG 9.0.0 — Maker-Entschlackung, Folgerunde 4 (Plan v4 → v5)

## Auftraggeber-Ziel (wörtlich, 2026-12-06, unverändert)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zusatz, unverändert verbindlich: „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben
wurde." v5 setzt nichts um; die Umsetzung beginnt erst nach dieser Freigabe.

Zweite Vorgabe, unverändert gültig: Jede Aussage nennt die Ebene — **Maker-Entwicklung** (Repo, `dev/`,
Tests, Pläne, Reviews) oder **Maker-Betrieb** (das Ausführen des Skills an einem Team).

## Entscheidungen des Auftraggebers vom 2026-12-06 (getroffen, nicht zu prüfen)

1. Die Grenze ist bestätigt: nur Betriebsverhalten und Autorenvorgaben sind überhaupt entfernbar.
2. Der Upstream-/Companion-Abgleich beim Update bleibt ein Rezept; eigener Code wäre ein neuer Plan.
3. Die Textobergrenze für die ausgelieferten Dateien unter `skill/` bleibt samt Prüfung.
4. Der Schnitt umfasst genau eine Methode; die acht Recovery-Tests bleiben, weil sie ausgelieferten Code
   absichern.

## Was nicht als Befund zählt

- Laufzeit, Dauer oder Kosten der Suite; Anzahl Codezeilen; Abdeckung in Prozent.
- Verhalten fremder Werkzeuge (Docker-Engine, Hermes-Profile, Kanban).
- „v5 setzt noch nichts um" — die Umsetzung folgt der Freigabe; §10 Schritt 0 verlangt sie.
- **Zurückgezogen:** eine pauschale Reduktion der Testzahl. Der Schnitt ist mit Entscheidung 4 gebunden;
  ein neuer Streichkandidat außerhalb von §6 ist nicht Gegenstand dieses Auftrags.
- Die vier Entscheidungen erneut zu verhandeln, ist kein Befund.

## Prüfgegenstand

- Neue Fassung: `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v5.md` ; SHA-256 `b982176645269ebd9b09e4a89e958e853449326d87bd8d08f80641abde604b89`
- Bezugsstand: Commit `f04eca4` in `/home/mariko/projects/generic-devteam`; Produkt- und Werkstattbaum
  unverändert, die Plan- und Reviewdateien sind ungetrackt.
- Vorgängerfassung (nicht Gegenstand, Vergleichsbasis für den Delta): `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v4.md` ; SHA-256 `5c598d9115307dd1c7491525c0ed54b6689cda043ef2d8eef8c94845a694dbda`

Prüfgrundlage (Berichte, nicht Gegenstand):
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v4.md` ; SHA-256 `2d90f08a173d4090baeaf571a00c4eb980b19c5f1ff717884f916402fc0cdb18`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md` ; SHA-256 `a9aadaa1e9c987c4132b63dff9008fb588b24e76ba9eb7a68ea37617af2f1bac`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v2.md` ; SHA-256 `6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md` ; SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`

## Der geänderte Umfang dieser Runde

Gegenüber v4 geändert sind ausschließlich: der Kopf, §5 (zwei Absätze), zwei Zellen in §6, eine Zelle in
§7, eine Zelle in §8, die ganze Tabelle in §9 und die Tabelle `Review disposition`. Unverändert sind
§§1–4, §10–§13. Diese Delta-Prüfung braucht keinen neuen Vollzug.

## Deine Befunde (Vorrunde 4)

| ID | Befund | Urteil der Vorrunde |
|---|---|---|
| B1 | I1: „Rechtefehler" stand im ausführbaren Nachweis | erledigt |
| B2 | I2: Helper-Nachweis und Agenten-Readback trennen | erledigt |
| B3 | I3: Renderer und native Settings trennen | erledigt |
| B4 | U1/U2: Datei-Helper und Companion trennen | erledigt |
| B5 | §6: Zeilentitel nennt Renderer/Legacy-Baseline und Aufrufvertrag nicht | teilweise |
| B6 | Obergrenze zugleich übertragen und zur Entscheidung gestellt | erledigt |
| B7 | §9: Spalten widersprechen sich bei Diff und `Ran`; Skip-Zahl identifiziert den Fall nicht | teilweise |
| B8 | §12 braucht keinen MAJOR-Bump | erledigt |
| B9 | Zwei Brownfield-Inventarmethoden fehlten | erledigt |
| B10 | §9: Doku-Ausnahme, Diff-Soll, Skip-Ursache, strikte Fallzahl | teilweise |
| B11 | U1/U2: Helper-Validierung und Freigabe | erledigt |
| B12 | Freigabeentscheidungen und Schritte widersprüchlich | erledigt |
| B13 | §5/§6 geben Fixtures oder Rezepte als Betriebs- bzw. Installationsnachweis aus | teilweise |
| B14 | §5 schließt die einzige vorgesehene Streichung wörtlich aus | offen |
| N1 | Laufbehauptung ist Autorenangabe | erledigt |
| N2 | Statuskopf trennt Bezugsbaum und Plan-Datei | erledigt |
| N3 | §5 nennt begrenzte Texte „nicht installiert" | erledigt |
| N4 | §7/§8 beschreiben den verbleibenden Exportnachweis ungenau, zwei Dateizeilen falsch | offen |

## Auftrag dieser Runde

1. Urteil je Befund aus genau drei Werten: **erledigt / teilweise / nicht erledigt**, mit Planstelle und,
   wo einschlägig, `Datei:Zeile`. Die Tabelle `Review disposition` in v5 ist die Behauptung des Autors.
2. **Kernfrage B14:** Nennt §5 jetzt genau einen entfernten Bereich — die Verweisprüfung samt
   `checkout`-Zweig — und bleibt Recovery und Obergrenze ausdrücklich im Bestand? Wird die Entscheidung
   irgendwo wieder geöffnet?
3. **§9 als ausführbare Abnahme:** Kann eine Zeile grün bleiben, obwohl der Zustand falsch ist? Prüfe
   gegen den Baum: die 15 Verfahrensdateien, den leeren Index, den Sollinhalt mit genau zwei Hunks und
   einer `+`-Zeile, `Ran 105`, `OK (skipped=1)` und den benannten Skip-Fall, die `git grep`-Semantik, den
   Paketvergleich.
4. **N4:** Stimmen die Dateizeilen `skill/README.md:185` und `dev/HERMES.md:3`? Beschreibt §7 den
   Unterschied zwischen Quellbaum-Prüfung und Exportprüfung richtig, ohne den Schnitt auszuweiten?
5. **B5/B13:** Stehen die Passwortfeld- und Resume-Fälle jetzt unter einem Titel, der sie deckt? Ist
   keine Aussage mehr als Installations- oder Betriebsnachweis überzogen?
6. Prüfe die Abschnittsnummerierung und jeden `§n`-Verweis gegen die Überschriften.
7. **Nicht erneut zu prüfen:** die in der Vorrunde als erledigt bestätigten Befunde B1–B4, B6, B8, B9,
   B11, B12, N1–N3 sowie die unveränderten Abschnitte §§1–4 und §10–§13. Prüfe sie nur, wenn der neue
   Text sie bricht.
8. Bestätige, wenn ein Punkt erledigt ist; erfinde keine Befunde, um Arbeit zu erzeugen.

## Nummerierung

Vergeben sind `B1`–`B14` und `N1`–`N4`. Neue Befunde ab **`B15`** bzw. **`N5`**.

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — die Planfassungen v4 und v5, die Aufträge, die vier
Vorberichte, `dev/`, `skill/`, `AGENTS.md`, `git log/show/diff`. Keine anderen Pläne oder Reviews als
Maßstab, kein `~/.hermes`, keine fremden Repositories.

## Rolle und Verbote

Unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben, keine
sechste Fassung anlegen, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Einziges Ergebnis ist
die Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v5.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`. Danach Abschnitt 0 (trägt v5 das Ziel, höchstens fünf
Sätze), die Tabelle „Urteil je Befund", dann neue Befunde als `## B15 — …` / `## N5 — …`. Im Berichtskopf
den SHA-256 von v5 wörtlich. Am Ende: Grenzen der Prüfung.
