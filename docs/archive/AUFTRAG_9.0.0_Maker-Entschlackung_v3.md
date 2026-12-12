# AUFTRAG 9.0.0 — Maker-Entschlackung, Folgerunde 2 (Plan v2 → v3)

## Auftraggeber-Ziel (wörtlich, 2026-12-06, unverändert)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zusatz, unverändert verbindlich: „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben
wurde." v3 setzt nichts um; jede Änderung beginnt erst nach Freigabe.

Zweite Vorgabe des Auftraggebers, seit der Vorrunde unverändert gültig: Jede Aussage zur Arbeit am Maker
nennt die Ebene — **Maker-Entwicklung** (Repo, `dev/`, Tests, Pläne, Reviews) oder **Maker-Betrieb** (das
Ausführen des Skills an einem Team). v3 trennt beides in §2.

## Was nicht als Befund zählt

- Laufzeit, Dauer oder Kosten der Suite; Anzahl Codezeilen; Abdeckung in Prozent.
- Verhalten fremder Werkzeuge (Docker-Engine, Hermes-Profile, Kanban).
- „v3 setzt noch nichts um" — die Umsetzung folgt der Freigabe; §10 Schritt 0 verlangt sie ausdrücklich.
- Fehlende Tests für Inhalte fremder Skills, solange §5 die Grenze zieht und begründet.
- **Zurückgezogen:** eine pauschale Reduktion der Testzahl. Ein Befund „v3 schneidet zu wenig" ist eine
  Frage an den Auftraggeber (§13 Punkt 4), kein Blocker.

## Prüfgegenstand

- Neue Fassung: `docs/PLAN_9.0.0_Maker-Entschlackung_v3.md`; SHA-256 `9f10783b6af82adbe4d22e0be10186682df1699825bfdb85f5d6d2dd6e2ae74f`
- Bezugsstand: Commit `f04eca4` in `/home/mariko/projects/generic-devteam`; Produkt- und Werkstattbaum
  unverändert, die Plan- und Reviewdateien sind ungetrackt.
- **Prüfgrundlage, nicht Gegenstand:** `docs/REVIEW_9.0.0_Maker-Entschlackung_v2.md` (SHA-256
  `6e7360d44ebf617ca4219807d52d2c0de9d5da87ee79fd3947c8396d3b215db0`) und `docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md` (SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`).

Superseded — nicht als gültige Eingabe lesen:
- `docs/PLAN_9.0.0_Maker-Entschlackung_v2.md`, SHA-256 `1ab9882e004f2018ce58c2c6bf3336349bd4d07a5b0c91dee18481180b76d41a`
- `docs/PLAN_9.0.0_Maker-Entschlackung_v1.md`, SHA-256 `bd0482cf9216e2a40e86fe0dab1fad975dce7672445ca5c67c07e0bb38a8b3c1`
- `docs/AUFTRAG_9.0.0_Maker-Entschlackung_v2.md`, SHA-256 `3a8beb9560b11794f2ab101c8caea84bdab7834971db8509af5e096b1e52429b`
- `docs/AUFTRAG_9.0.0_Maker-Entschlackung_v1.md`, SHA-256 `0bf74c2b67745b6854c0b6addbacdaa7be0c68a1257a2e139f853c9b41689d6d`

## Deine Befunde (Vorrunde 2)

| ID | Befund | Urteil der Vorrunde |
|---|---|---|
| B1 | I1: `init` erfasst eine Installation; es legt keine Profile an | teilweise |
| B2 | I2: Manifestzuordnung ist nicht vollständige Skill-Auslieferung | teilweise |
| B3 | I3: Die neun Renderer-Methoden decken native Settings nicht ab | erledigt |
| B4 | U1/U2: Die erhaltene Suite belegt den Datei-Helper, nicht den Upstream-Abgleich | erledigt |
| B5 | §5: Liefer-, Konfigurations- und Helferprüfungen sind falsch gruppiert | teilweise |
| B6 | Die Streichliste lässt aktive Verweise und widersprüchliche Zusagen zurück | teilweise |
| B7 | Jede Abnahmezeile in §8 braucht eine eindeutige Fehlbedingung | teilweise |
| B8 | §11 begründet keinen MAJOR-Bump des Makers | erledigt |
| B9 | §5 unterschlägt zwei erhaltene I2-Nachweise | — |
| B10 | §8 akzeptiert falsche Zustände oder prüft am falschen Pfad | — |
| B11 | §2 U1/U2 verwechselt technische Prüfung und Freigabe | — |
| N1 | Statische Zahlen stimmen, die Laufbehauptung ist nicht verifiziert | erledigt |
| N2 | Der Statuskopf verwechselt Bezugsbaum und Plan-Datei | erledigt |

## Auftrag dieser Runde

1. Urteil je Befund aus genau drei Werten: **erledigt / teilweise / nicht erledigt**, mit Planstelle und,
   wo einschlägig, `Datei:Zeile`. Die Tabelle `Review disposition` in v3 ist die Behauptung des Autors —
   prüfe sie, übernimm sie nicht.
2. Prüfe die Abschnittsnummerierung und jeden Querverweis (§n) in v3 auf Übereinstimmung mit den
   Überschriften; die Fassung wurde um einen Abschnitt erweitert.
3. Suche Brüche, die durch diese Korrektur entstanden sind: Widersprüche zwischen §3, §6, §9, §10 und §13.
4. **Vollständigkeit:** jede Stelle im aktiven Baum, die eine der zehn entfallenden Methoden weiter
   verlangt oder voraussetzt, und jede Zusicherung, die nach dem Schnitt falsch wird — mit
   `Datei:Zeile`; sag ausdrücklich, wenn nichts fehlt.
5. Prüfe §9 als ausführbare Abnahme: Kann eine Zeile grün bleiben, obwohl der Zustand falsch ist? Passt
   jede Erwartung zum Baum — Pfade, Zählungen, Manifestmenge, Skip-Verhalten, Exit?
6. Prüfe §2 und §3 auf Ebenentrennung: keine Aussage darf eine Handlung von Hermes oder des Agenten als
   Maker-Nachweis ausgeben und umgekehrt.
7. Bestätige, wenn ein Punkt erledigt ist; erfinde keine Befunde, um Arbeit zu erzeugen.

## Nummerierung

Vergeben sind `B1`–`B11` und `N1`–`N2`. Neue Befunde ab **`B12`** bzw. **`N3`**. Befunde der Vorrunden
stehen in v3 unter `Review disposition`; öffne einen nur, wenn die Korrektur ihn wieder aufbricht.

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — alle drei Planfassungen, alle Aufträge, beide
Vorberichte, `dev/`, `skill/`, `AGENTS.md`, `git log/show/diff`. Keine anderen Pläne oder Reviews als
Maßstab, kein `~/.hermes`, keine fremden Repositories.

## Rolle und Verbote

Unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben, keine vierte
Fassung anlegen, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Einziges Ergebnis ist die
Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`. Danach Abschnitt 0 (trägt v3 das Ziel, höchstens fünf
Sätze), die Tabelle „Urteil je Befund", dann neue Befunde als `## B12 — …` / `## N3 — …`. Im Berichtskopf
den SHA-256 von v3 wörtlich. Am Ende: Grenzen der Prüfung.
