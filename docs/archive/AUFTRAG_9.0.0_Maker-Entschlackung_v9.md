# AUFTRAG 9.0.0 — Maker-Entschlackung, Folgerunde 8 (Plan v8 → v9)

## Auftraggeber-Ziel (wörtlich, 2026-12-06, unverändert)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zusatz, unverändert verbindlich: „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben
wurde." v9 setzt nichts um.

## Entscheidung des Auftraggebers vom 2026-12-06 zu dieser Fassung (getroffen, nicht zu prüfen)

Auf die Rückfrage, ob die Abnahme weiterhin die Menge der Dateien prüfen soll, hat der Auftraggeber
geantwortet: „ein test der die menge der dateien testet? baust du wieder tests ein die wir eigentlich
loswerden wollten?" Daraus folgt: Die Abnahme wird auf wenige Befehle reduziert. Die Dateimengen-Rituale
(B10, B15, B18, B19) entfallen als Gegenstand. Das ist eine Entscheidung über den Gegenstand des Plans,
keine Behauptung, der Befund sei unbegründet.

Der Plan bleibt bei: genau eine gestrichene Methode, Suite 106 → 105, kein Versionswechsel.

## Bedrohungsmodell der Abnahme — Grenze für Blocker

§11 nennt die Grenzen. Ein Szenario aus diesem Bereich ist ein `N`-Befund. Ein belegter Fall, in dem das
Gate auf korrektem Zustand fälschlich ablehnt oder auf falschem Zustand grün meldet, ist ein Blocker.

## Was nicht als Befund zählt

- Dass die Abnahme weniger prüft als in v8 — das ist die Entscheidung oben.
- Der Vorschlag, eine entfernte Prüfung wieder einzuführen, solange die Umsetzung selbst korrekt abgesichert ist.
- Laufzeit, Kosten, Codezeilen, Abdeckung in Prozent.
- „v9 setzt noch nichts um".
- Ein neuer Streichkandidat außerhalb von §6.

## Prüfgegenstand

- Neue Fassung: `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v9.md` ; SHA-256 `a9d7a062ca390b94eb0b09b245adea9e0b04428acd2eba774c492495f3ed2da4`
- Bezugsstand: Commit `f04eca4` in `/home/mariko/projects/generic-devteam`.
- Vorgängerfassung (Vergleichsbasis, nicht Gegenstand): `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v8.md` ; SHA-256 `7f6b334134396492f734c843ea100c3976cc7f72b1556bdd5e0947447506e36e`

Prüfgrundlage (Berichte, nicht Gegenstand):
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v8.md` ; SHA-256 `e02a4ba35c4b546fb1164e98642b8b66ba0b3dc4c9c0407424d7a1de4af5e7e9`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v7.md` ; SHA-256 `5e674e708a043aad74d49b8dbb59d069e60c0ff6b45047c0d5702a0258385623`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v6.md` ; SHA-256 `c1dbd33fddc5292ceaa96d2bb500a87fda43b621784417dcdfb5f5511d49a066`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v5.md` ; SHA-256 `e1f305bf2694a789c5f435fe067bbabd977a85f89928d87ee05f7d2259b22adf`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v4.md` ; SHA-256 `2d90f08a173d4090baeaf571a00c4eb980b19c5f1ff717884f916402fc0cdb18`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md` ; SHA-256 `a9aadaa1e9c987c4132b63dff9008fb588b24e76ba9eb7a68ea37617af2f1bac`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v2.md` ; SHA-256 `6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md` ; SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`

## Der geänderte Umfang dieser Runde

Gegenüber v8 geändert: Kopf und Chain, §9 vollständig ersetzt, die Tabelle `Review disposition`.
Alles andere unverändert.

## Deine Befunde (Vorrunde 7)

| ID | Befund | Urteil der Vorrunde |
|---|---|---|
| B1 | I1: Rechtefehler im ausführbaren Nachweis | erledigt |
| B2 | I2: Helper und Agenten-Readback | erledigt |
| B3 | I3: Renderer und native Settings | erledigt |
| B4 | U1/U2: Datei-Helper und Companion | erledigt |
| B5 | §6-Titel | erledigt |
| B6 | Obergrenze | erledigt |
| B7 | §9: Hunkzahl als Ablehnungsgrund | erledigt |
| B8 | §12 ohne MAJOR-Bump | erledigt |
| B9 | Brownfield-Inventarmethoden | erledigt |
| B10 | §9: Pfadmenge nicht abschließend geprüft | teilweise |
| B11 | U1/U2: Vorlage, Entscheidung, Übernahme | erledigt |
| B12 | Entscheidungen und Schritte | erledigt |
| B13 | Fixtures als Betriebs-/Installationsnachweis | erledigt |
| B14 | §5 schloss die Streichung aus | erledigt |
| B15 | §9: nicht beauftragter Entwurf mit passendem Namen passiert | teilweise |
| B16 | Ignorierte Pfade | erledigt |
| B17 | Nicht ignorierte ungetrackte Paketpfade ungeprüft | erledigt |
| B18 | §9 lehnt den beauftragten Bestand und zulässige Berichte ab | teilweise |
| B19 | §9 übernimmt den Ausgangsbestand ungeprüft als Soll | offen |
| N1 | Laufbehauptung | erledigt |
| N2 | Statuskopf | erledigt |
| N3 | „nicht installiert“ | erledigt |
| N4 | §7-Verlustliste, Dateizeilen | erledigt |
| N5 | Markdown-Tabelle zerlegt den Erfassungsbefehl | offen |

## Auftrag dieser Runde

1. Urteil je Befund aus genau drei Werten, mit Planstelle und `Datei:Zeile`.
2. **Kernfrage:** Sichert die neue §9 den einen beabsichtigten Schnitt ab? Prüfe konkret, ob
   (i) eine nur umbenannte Methode auffällt, (ii) ein zusätzlicher gestrichener Test auffällt,
   (iii) ein Fehler in `check_source_contract` auffällt.
   Wenn eine dieser drei Lücken bleibt **und** die Suite sie nicht fängt, nenne den kleinsten Befehl, der sie schließt.
   Ist die Lücke durch die Suite gedeckt, ist sie kein Befund.
3. Prüfe, ob §9 als Anweisung ausführbar ist (Befehle, Erwartungswerte, Exit-Bedeutung) und ob N5 erledigt ist.
4. Prüfe die Abschnittsnummerierung und jeden `§n`-Verweis.
5. **Nicht erneut zu prüfen:** B1–B9, B11–B14, N1–N4 und alle Abschnitte außer §9. Prüfe sie nur, wenn der neue
   Text sie bricht. Die entfallenen Befunde B10, B15–B19 sind als Entscheidung des Auftraggebers zu behandeln.
6. Bestätige, wenn ein Punkt erledigt ist; erfinde keine Befunde, um Arbeit zu erzeugen.

## Nummerierung

Vergeben sind `B1`–`B19` und `N1`–`N5`. Neue Befunde ab **`B20`** bzw. **`N6`**.

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — Planfassungen v8 und v9, Aufträge, die acht Vorberichte,
`dev/`, `skill/`, `AGENTS.md`, `git log/show/diff/status/grep`. Keine anderen Pläne, kein `~/.hermes`,
keine fremden Repositories.

## Rolle und Verbote

Unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben, keine zehnte
Fassung, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Einziges Ergebnis ist die
Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v9.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`. Danach Abschnitt 0 (höchstens fünf Sätze), die Tabelle
„Urteil je Befund", dann neue Befunde als `## B20 — …` / `## N6 — …`. Im Berichtskopf den SHA-256 von v9
wörtlich. Am Ende: Grenzen der Prüfung.
