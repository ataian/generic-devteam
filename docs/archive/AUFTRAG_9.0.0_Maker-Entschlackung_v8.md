# AUFTRAG 9.0.0 — Maker-Entschlackung, Folgerunde 7 (Plan v7 → v8)

## Auftraggeber-Ziel (wörtlich, 2026-12-06, unverändert)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zusatz, unverändert verbindlich: „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben
wurde." v8 setzt nichts um.

Zweite Vorgabe, unverändert gültig: Jede Aussage nennt die Ebene — **Maker-Entwicklung** oder
**Maker-Betrieb**.

## Entscheidungen des Auftraggebers vom 2026-12-06 (getroffen, nicht zu prüfen)

1. Grenze bestätigt: nur Betriebsverhalten und Autorenvorgaben sind überhaupt entfernbar.
2. Der Upstream-/Companion-Abgleich bleibt ein Rezept; eigener Code wäre ein neuer Plan.
3. Die Textobergrenze für `skill/` bleibt samt Prüfung.
4. Der Schnitt umfasst genau eine Methode; die acht Recovery-Tests bleiben.

## Bedrohungsmodell der Abnahme — Grenze für Blocker

§11 nennt die Grenzen: Das Gate fängt keinen Akteur, der nach der Abnahme erneut schreibt, keine
umgeschriebene Historie und keinen fehlerhaften Lauf, dessen Ursache nur im Bericht steht. Ein Szenario aus
diesem Bereich ist ein `N`-Befund. Ein belegter Fall, in dem das Gate auf korrektem Zustand fälschlich
ablehnt oder auf falschem Zustand grün meldet, ist ein Blocker.

## Was nicht als Befund zählt

- Laufzeit, Kosten, Codezeilen, Abdeckung in Prozent.
- Verhalten fremder Werkzeuge (Docker, Hermes-Profile, Kanban).
- „v8 setzt noch nichts um".
- Eine pauschale Reduktion der Testzahl oder ein neuer Streichkandidat außerhalb von §6.
- Die vier Entscheidungen erneut zu verhandeln.

## Prüfgegenstand

- Neue Fassung: `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v8.md` ; SHA-256 `7f6b334134396492f734c843ea100c3976cc7f72b1556bdd5e0947447506e36e`
- Bezugsstand: Commit `f04eca4` in `/home/mariko/projects/generic-devteam`.
- Vorgängerfassung (Vergleichsbasis, nicht Gegenstand): `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v7.md` ; SHA-256 `3252f000676f8629f4229ee22b6568be8fa9ad973d46e47be98c7b8cfb64153f`

Prüfgrundlage (Berichte, nicht Gegenstand):
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v7.md` ; SHA-256 `5e674e708a043aad74d49b8dbb59d069e60c0ff6b45047c0d5702a0258385623`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v6.md` ; SHA-256 `c1dbd33fddc5292ceaa96d2bb500a87fda43b621784417dcdfb5f5511d49a066`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v5.md` ; SHA-256 `e1f305bf2694a789c5f435fe067bbabd977a85f89928d87ee05f7d2259b22adf`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v4.md` ; SHA-256 `2d90f08a173d4090baeaf571a00c4eb980b19c5f1ff717884f916402fc0cdb18`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md` ; SHA-256 `a9aadaa1e9c987c4132b63dff9008fb588b24e76ba9eb7a68ea37617af2f1bac`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v2.md` ; SHA-256 `6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md` ; SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`

## Der geänderte Umfang dieser Runde

Gegenüber v7 geändert: Kopf und Chain, genau eine Zelle in §9 (die Pfadzeile), die Tabelle
`Review disposition`. Alles andere unverändert.

## Deine Befunde (Vorrunde 6)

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
| B18 | §9 lehnt den beauftragten v7-Bestand und zulässige Berichte ab | offen |
| N1 | Laufbehauptung | erledigt |
| N2 | Statuskopf | erledigt |
| N3 | „nicht installiert“ | erledigt |
| N4 | §7-Verlustliste, Dateizeilen | erledigt |

## Auftrag dieser Runde

1. Urteil je Befund aus genau drei Werten, mit Planstelle und `Datei:Zeile`.
2. **Kernfrage — prüfe die drei Fälle am Gate-Wortlaut und melde je Fall ablehnen oder durchlassen:**
   (a) ein nicht beauftragter Entwurf `docs/PLAN_9.0.0_Maker-Entschlackung_v9.md` erscheint nach der Umsetzung;
   (b) `skill/references/local-notes.md` liegt ungetrackt und nicht ignoriert;
   (c) der Bericht dieser Runde `docs/REVIEW_9.0.0_Maker-Entschlackung_v8.md` liegt zum Abnahmezeitpunkt vor.
   Prüfe dabei ausdrücklich, ob der vom Gate verlangte getrackte Werkstatt-Diff `M dev/references/test_render_reasoning.py`
   die ungetrackte Menge verfälscht, und ob ein Pfad, der nur vor oder nur nach der Umsetzung existiert, auffällt.
3. Prüfe, ob §9 ohne feste Zahl auskommt und ob die Erfassungsbefehle wörtlich ausführbar sind.
4. Prüfe die Abschnittsnummerierung und jeden `§n`-Verweis.
5. **Nicht erneut zu prüfen:** B1–B9, B11–B14, B16, B17, N1–N4 und alle Abschnitte außer §9. Prüfe nur, wenn der
   neue Text sie bricht.
6. Bestätige, wenn ein Punkt erledigt ist; erfinde keine Befunde, um Arbeit zu erzeugen.

## Nummerierung

Vergeben sind `B1`–`B18` und `N1`–`N4`. Neue Befunde ab **`B19`** bzw. **`N5`**.

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — Planfassungen v7 und v8, Aufträge, die sieben Vorberichte,
`dev/`, `skill/`, `AGENTS.md`, `git log/show/diff/status/ls-files`. Keine anderen Pläne, kein `~/.hermes`,
keine fremden Repositories.

## Rolle und Verbote

Unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben, keine neunte
Fassung, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Einziges Ergebnis ist die
Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v8.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`. Danach Abschnitt 0 (höchstens fünf Sätze), die Tabelle
„Urteil je Befund", dann neue Befunde als `## B19 — …` / `## N5 — …`. Im Berichtskopf den SHA-256 von v8
wörtlich. Am Ende: Grenzen der Prüfung.
