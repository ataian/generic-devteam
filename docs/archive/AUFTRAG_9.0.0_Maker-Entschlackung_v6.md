# AUFTRAG 9.0.0 — Maker-Entschlackung, Folgerunde 5 (Plan v5 → v6)

## Auftraggeber-Ziel (wörtlich, 2026-12-06, unverändert)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zusatz, unverändert verbindlich: „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben
wurde." v6 setzt nichts um; die Umsetzung beginnt erst nach dieser Freigabe.

Zweite Vorgabe, unverändert gültig: Jede Aussage nennt die Ebene — **Maker-Entwicklung** oder
**Maker-Betrieb**.

## Entscheidungen des Auftraggebers vom 2026-12-06 (getroffen, nicht zu prüfen)

1. Grenze bestätigt: nur Betriebsverhalten und Autorenvorgaben sind überhaupt entfernbar.
2. Der Upstream-/Companion-Abgleich bleibt ein Rezept; eigener Code wäre ein neuer Plan.
3. Die Textobergrenze für `skill/` bleibt samt Prüfung.
4. Der Schnitt umfasst genau eine Methode; die acht Recovery-Tests bleiben.

## Bedrohungsmodell dieser Abnahme — Grenze für Blocker

§11 nennt seit v6 die Grenzen: Das Gate fängt keinen Akteur, der nach der Abnahme erneut schreibt, keine
umgeschriebene Historie und keinen fehlerhaften Lauf, dessen Ursache nur im Bericht steht. Ein Szenario,
das erst durch präparierte Umgebung oder einen nachgelagerten Akteur entsteht, ist ein `N`-Befund, kein
Blocker. Ein belegter Fall, in dem das Gate auf einem korrekten Zustand fälschlich ablehnt oder auf einem
falschen Zustand grün meldet, bleibt ein Blocker.

## Was nicht als Befund zählt

- Laufzeit, Dauer oder Kosten der Suite; Codezeilen; Abdeckung in Prozent.
- Verhalten fremder Werkzeuge (Docker, Hermes-Profile, Kanban).
- „v6 setzt noch nichts um".
- Eine pauschale Reduktion der Testzahl oder ein neuer Streichkandidat außerhalb von §6.
- Die vier Entscheidungen erneut zu verhandeln.

## Prüfgegenstand

- Neue Fassung: `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v6.md` ; SHA-256 `057ea3c6f5be4a47e519ddf5308d8371acc0b99781bc8264ca25c1824c4f20fe`
- Bezugsstand: Commit `f04eca4` in `/home/mariko/projects/generic-devteam`; Produkt- und Werkstattbaum
  unverändert.
- Vorgängerfassung (Vergleichsbasis, nicht Gegenstand): `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v5.md` ; SHA-256 `b982176645269ebd9b09e4a89e958e853449326d87bd8d08f80641abde604b89`

Prüfgrundlage (Berichte, nicht Gegenstand):
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v5.md` ; SHA-256 `e1f305bf2694a789c5f435fe067bbabd977a85f89928d87ee05f7d2259b22adf`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v4.md` ; SHA-256 `2d90f08a173d4090baeaf571a00c4eb980b19c5f1ff717884f916402fc0cdb18`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md` ; SHA-256 `a9aadaa1e9c987c4132b63dff9008fb588b24e76ba9eb7a68ea37617af2f1bac`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v2.md` ; SHA-256 `6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md` ; SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`

## Der geänderte Umfang dieser Runde

Gegenüber v5 geändert: Kopf, je eine Zelle in §7 und §8, vier Zellen in §9, ein neuer Punkt in §11 und die
Tabelle `Review disposition`. §§1–6, §10, §12 und §13 sind unverändert.

## Deine Befunde (Vorrunde 5)

| ID | Befund | Urteil der Vorrunde |
|---|---|---|
| B1 | I1: Rechtefehler im ausführbaren Nachweis | erledigt |
| B2 | I2: Helper und Agenten-Readback | erledigt |
| B3 | I3: Renderer und native Settings | erledigt |
| B4 | U1/U2: Datei-Helper und Companion | erledigt |
| B5 | §6-Titel deckt Passwortfeld- und Resume-Fälle | erledigt |
| B6 | Obergrenze übertragen oder entscheiden | erledigt |
| B7 | §9: Hunkzahl als Ablehnungsgrund, Null-Skip fehlt in der Fehlerspalte | teilweise |
| B8 | §12 ohne MAJOR-Bump | erledigt |
| B9 | Brownfield-Inventarmethoden | erledigt |
| B10 | §9: Pfade, Diff-Form, ignorierte Zugänge | teilweise |
| B11 | U1/U2: Vorlage, Entscheidung, Übernahme | erledigt |
| B12 | Entscheidungen und Schritte | erledigt |
| B13 | Fixtures als Betriebs-/Installationsnachweis | erledigt |
| B14 | §5 schloss die Streichung aus | erledigt |
| B15 | Der beauftragte Bericht fällt durch die Pfadabnahme | offen |
| B16 | Ignorierte ungetrackte Pfade bleiben unsichtbar | offen |
| N1 | Laufbehauptung | erledigt |
| N2 | Statuskopf | erledigt |
| N3 | „nicht installiert“ | erledigt |
| N4 | §7-Verlustliste unvollständig, zwei Dateizeilen | teilweise |

## Auftrag dieser Runde

1. Urteil je Befund aus genau drei Werten, mit Planstelle und `Datei:Zeile`. Die Tabelle
   `Review disposition` ist die Behauptung des Autors.
2. **B15:** Erlaubt §9 die 16 bzw. 17 Verfahrensdateien einschließlich des Berichts dieser Runde, ohne
   fremde Dateien durchzulassen? Ist die Fehlbedingung auf zusätzliche ungetrackte Pfade begrenzt?
3. **B16:** Deckt die neue Zeile ignorierte Pfade unter `dev/` und `skill/` ab, und ist der
   Ausgangsbestand von null belegt?
4. **B7:** Ist die Hunkzahl jetzt eindeutig Beobachtung statt Kriterium? Fängt die Fehlerspalte den
   Null-Skip-Fall?
5. **N4:** Stehen alle drei verlorenen Prüfungen in §7, und sind `skill/README.md:185` und
   `dev/HERMES.md:3` richtig beschrieben?
6. Prüfe die Abschnittsnummerierung und jeden `§n`-Verweis.
7. **Nicht erneut zu prüfen:** die erledigten Befunde B1–B6, B8, B9, B11–B14, N1–N3 und die unveränderten
   Abschnitte §§1–6, §10, §12, §13. Prüfe sie nur, wenn der neue Text sie bricht.
8. Bestätige, wenn ein Punkt erledigt ist; erfinde keine Befunde, um Arbeit zu erzeugen.

## Nummerierung

Vergeben sind `B1`–`B16` und `N1`–`N4`. Neue Befunde ab **`B17`** bzw. **`N5`**.

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — Planfassungen v5 und v6, Aufträge, die fünf Vorberichte,
`dev/`, `skill/`, `AGENTS.md`, `git log/show/diff/ls-files`. Keine anderen Pläne, kein `~/.hermes`, keine
fremden Repositories.

## Rolle und Verbote

Unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben, keine siebte
Fassung, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Einziges Ergebnis ist die
Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v6.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`. Danach Abschnitt 0 (höchstens fünf Sätze), die Tabelle
„Urteil je Befund", dann neue Befunde als `## B17 — …` / `## N5 — …`. Im Berichtskopf den SHA-256 von v6
wörtlich. Am Ende: Grenzen der Prüfung.
