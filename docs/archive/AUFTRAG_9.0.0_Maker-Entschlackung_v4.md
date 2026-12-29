# AUFTRAG 9.0.0 — Maker-Entschlackung, Folgerunde 3 (Plan v3 → v4)

## Auftraggeber-Ziel (wörtlich, 2026-12-06, unverändert)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zusatz, unverändert verbindlich: „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben
wurde." v4 setzt nichts um; die Umsetzung beginnt erst nach dieser Freigabe.

Zweite Vorgabe, unverändert gültig: Jede Aussage nennt die Ebene — **Maker-Entwicklung** (Repo, `dev/`,
Tests, Pläne, Reviews) oder **Maker-Betrieb** (das Ausführen des Skills an einem Team).

## Entscheidungen des Auftraggebers vom 2026-12-06 (getroffen, nicht zu prüfen)

v3 stellte vier Fragen zur Freigabe. Sie sind beantwortet; sie stehen in v4 §13 als Bindung und sind
hier keine offene Frage:

1. Die Grenze ist bestätigt: nur Betriebsverhalten und Autorenvorgaben sind überhaupt entfernbar.
2. Der Upstream-/Companion-Abgleich beim Update bleibt ein Rezept; eigener Code wäre ein neuer Plan.
3. Die Textobergrenze für die ausgelieferten Dateien unter `skill/` bleibt samt Prüfung, weil die
   Paketgröße Platz für spätere Lernungen der Devteams lassen muss.
4. Der Schnitt umfasst genau eine Methode. Die acht Recovery-Tests bleiben, weil sie ausgelieferten Code
   absichern (`skill/skills/brownfield-feature-planning/scripts/recover_triage.py`).

## Was nicht als Befund zählt

- Laufzeit, Dauer oder Kosten der Suite; Anzahl Codezeilen; Abdeckung in Prozent.
- Verhalten fremder Werkzeuge (Docker-Engine, Hermes-Profile, Kanban).
- „v4 setzt noch nichts um" — die Umsetzung folgt der Freigabe; §10 Schritt 0 verlangt sie.
- **Zurückgezogen:** eine pauschale Reduktion der Testzahl. Der Schnitt ist mit Entscheidung 4 gebunden;
  „v4 schneidet zu wenig" ist kein Befund. Ein neuer Streichkandidat außerhalb von §6 ist nicht
  Gegenstand dieses Auftrags.
- Die vier Entscheidungen oben erneut zu verhandeln, ist kein Befund.

## Prüfgegenstand

- Neue Fassung: `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v4.md` ; SHA-256 `5c598d9115307dd1c7491525c0ed54b6689cda043ef2d8eef8c94845a694dbda`
- Bezugsstand: Commit `f04eca4` in `/home/mariko/projects/generic-devteam`; Produkt- und Werkstattbaum
  unverändert, die Plan- und Reviewdateien sind ungetrackt.
- Vorgängerfassung (nicht Gegenstand, nur Vergleichsbasis für den Delta): `/home/mariko/projects/generic-devteam/docs/PLAN_9.0.0_Maker-Entschlackung_v3.md` ; SHA-256 `9f10783b6af82adbe4d22e0be10186682df1699825bfdb85f5d6d2dd6e2ae74f`

Prüfgrundlage (Berichte, nicht Gegenstand):
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md` ; SHA-256 `a9aadaa1e9c987c4132b63dff9008fb588b24e76ba9eb7a68ea37617af2f1bac`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v2.md` ; SHA-256 `6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`
- `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md` ; SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`

## Deine Befunde (Vorrunde 3)

| ID | Befund | Urteil der Vorrunde |
|---|---|---|
| B1 | I1: „Rechtefehler" steht im ausführbaren Nachweis, obwohl die Tests das nicht decken | teilweise |
| B2 | I2: Helper-Nachweis und Agenten-Readback sind zu trennen | erledigt |
| B3 | I3: Renderer und native Settings sind zu trennen | erledigt |
| B4 | U1/U2: Datei-Helper und Companion sind zu trennen | erledigt |
| B5 | §6 gruppiert Passwortfeld-, Resume- und Plugin-Fälle falsch und nennt fünf statt sechs Grants | teilweise |
| B6 | Die Obergrenze wird zugleich übertragen und zur Entscheidung gestellt | teilweise |
| B7 | §9-Zeilen sind nicht deckungsgleich mit ihren Nachweisen | teilweise |
| B8 | §12 braucht keinen MAJOR-Bump | erledigt |
| B9 | Zwei Brownfield-Inventarmethoden fehlten | erledigt |
| B10 | §9: Pfadausnahme, Doku-Inhalt, Suite-Vollständigkeit, Exit-Semantik, Git-Dateimodus | teilweise |
| B11 | U1/U2 verwechseln Helper-Validierung und Freigabe | erledigt |
| B12 | Freigabeentscheidungen und Umsetzungsschritte sind widersprüchlich | offen |
| B13 | §3 und §9 geben Fixture-Läufe als Betriebsnachweis aus | offen |
| N1 | Laufbehauptung ist Autorenangabe | erledigt |
| N2 | Statuskopf trennt Bezugsbaum und Plan-Datei | erledigt |
| N3 | §5 nennt begrenzte Texte „nicht installiert" | offen |

## Auftrag dieser Runde

Es ist eine **Delta-Prüfung** über den verkleinerten Schnitt, keine Vollprüfung.

1. Urteil je Befund aus genau drei Werten: **erledigt / teilweise / nicht erledigt**, mit Planstelle und,
   wo einschlägig, `Datei:Zeile`. Die Tabelle `Review disposition` in v4 ist die Behauptung des Autors —
   prüfe sie, übernimm sie nicht.
2. **Kernfrage:** Trägt v4 das Ziel noch, nachdem neun seiner zehn Kandidaten per Entscheidung bleiben?
   Prüfe, ob der verbleibende Schnitt in sich stimmig ist: §5, §6, §7, §9, §10 und §13 müssen dieselbe
   Zahl und dieselbe Methode nennen.
3. **Vollständigkeit der Entfernung:** Nennt der Plan jede Stelle, die nach dem Schnitt keinen Aufrufer
   mehr hat? Prüfe insbesondere den Parameter `checkout` und den Block
   `dev/references/test_render_reasoning.py:38-43` — gibt es außer der entfallenden Methode einen
   weiteren Aufrufer von `check_source_contract(..., checkout=True)`? Sag ausdrücklich, wenn nichts fehlt.
4. **§9 als ausführbare Abnahme:** Kann eine Zeile grün bleiben, obwohl der Zustand falsch ist? Prüfe
   Erwartung gegen Baum: drei Hunks, keine `+`-Zeile, `Ran 105`, `OK (skipped=1)`, die eine Skip-Stelle,
   `git grep`-Exit 0 als Treffer und 1 als keine Treffer, der leere Paketvergleich.
5. **Ebenentrennung:** Keine Aussage darf eine Handlung von Hermes, dem Bediener oder dem Agenten als
   Maker-Nachweis ausgeben, und kein Fixture-Lauf darf als Betriebsnachweis erscheinen.
6. Prüfe die Abschnittsnummerierung und jeden `§n`-Verweis gegen die Überschriften.
7. **Nicht erneut zu prüfen:** §1 (Ziel), §2 (Ebenen), §4 (Ist-Stand) und §12 (Versionierung) sind
   gegenüber v3 unverändert und wurden bereits geprüft. Prüfe sie nur, wenn der neue Schnitt sie bricht.
8. Bestätige, wenn ein Punkt erledigt ist; erfinde keine Befunde, um Arbeit zu erzeugen.

## Nummerierung

Vergeben sind `B1`–`B13` und `N1`–`N3`. Neue Befunde ab **`B14`** bzw. **`N4`**.

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — die Planfassungen v3 und v4, die Aufträge, die drei
Vorberichte, `dev/`, `skill/`, `AGENTS.md`, `git log/show/diff`. Keine anderen Pläne oder Reviews als
Maßstab, kein `~/.hermes`, keine fremden Repositories.

## Rolle und Verbote

Unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben, keine fünfte
Fassung anlegen, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Einziges Ergebnis ist die
Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v4.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`. Danach Abschnitt 0 (trägt v4 das Ziel, höchstens fünf
Sätze), die Tabelle „Urteil je Befund", dann neue Befunde als `## B14 — …` / `## N4 — …`. Im Berichtskopf
den SHA-256 von v4 wörtlich. Am Ende: Grenzen der Prüfung.
