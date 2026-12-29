# AUFTRAG 9.0.0 — Maker-Entschlackung, Folgerunde (Plan v1 → v2)

## Auftraggeber-Ziel (wörtlich, 2026-12-06, unverändert seit der Vorrunde)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zusatz, unverändert verbindlich: „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben
wurde." Die Umsetzung beginnt erst nach Freigabe; v2 setzt nichts um.

## Was nicht als Befund zählt

- Laufzeit, Dauer oder Kosten der Suite; Anzahl Codezeilen; Abdeckung in Prozent.
- Verhalten fremder Werkzeuge (Docker-Engine, Hermes-Profile, Kanban).
- „v2 setzt noch nichts um" — die Umsetzung folgt der Freigabe.
- Fehlende Tests für Inhalte fremder Skills, solange die Grenze in §4 gezogen und begründet ist.
- **Zurückgezogene Anforderung:** Eine pauschale Reduktion der Testzahl ist kein Kriterium. v1 wollte 53
  Methoden streichen; diese Forderung ist zurückgenommen, weil deine Befunde B2/B3/B5 sie widerlegt haben.
  Ein Befund „v2 schneidet zu wenig" ist deshalb kein Blocker, sondern eine Frage an den Auftraggeber
  (Plan §12).

## Prüfgegenstand

- Neue Fassung: `docs/PLAN_9.0.0_Maker-Entschlackung_v2.md`; SHA-256 `1ab9882e004f2018ce58c2c6bf3336349bd4d07a5b0c91dee18481180b76d41a`
- Bezugsstand: Commit `f04eca4` in `/home/mariko/projects/generic-devteam`. Produkt- und Werkstattbaum
  sind unverändert; die Plan- und Auftragsdateien sind ungetrackt, ihr Hash ist der Bezug.
- **Prüfgrundlage, nicht Gegenstand:** dein Vorbericht `docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md`;
  SHA-256 `c37e35f60f672903c97aa6fcf22fe2104d1b10d56defb6f4182664bf4a47cafc`

Superseded — nicht als gültige Eingabe lesen:
- `docs/AUFTRAG_9.0.0_Maker-Entschlackung_v1.md`, SHA-256 `0bf74c2b67745b6854c0b6addbacdaa7be0c68a1257a2e139f853c9b41689d6d`
- `docs/PLAN_9.0.0_Maker-Entschlackung_v1.md`, SHA-256 `bd0482cf9216e2a40e86fe0dab1fad975dce7672445ca5c67c07e0bb38a8b3c1`

## Deine Befunde aus der Vorrunde

| ID | Befund |
|---|---|
| B1 | I1: `init` erfasst eine Installation; es legt keine Profile an |
| B2 | I2: Manifestzuordnung ist nicht vollständige Skill-Auslieferung |
| B3 | I3: Die neun Renderer-Methoden decken native Settings nicht ab |
| B4 | U1/U2: Die erhaltene Suite belegt den Datei-Helper, nicht den Upstream-Abgleich |
| B5 | §5: Liefer-, Konfigurations- und Helferprüfungen sind falsch gruppiert |
| B6 | Die Streichliste lässt aktive Verweise und widersprüchliche Zusagen zurück |
| B7 | Jede Abnahmezeile in §8 braucht eine eindeutige Fehlbedingung |
| B8 | §11 begründet keinen MAJOR-Bump des Makers |
| N1 | Statische Zahlen stimmen, die Laufbehauptung ist nicht verifiziert |
| N2 | Der Statuskopf verwechselt Bezugsbaum und Plan-Datei |

## Auftrag dieser Runde

1. Urteil je Befund aus genau drei Werten: **erledigt / teilweise / nicht erledigt**, dazu die Planstelle
   und, wo einschlägig, `Datei:Zeile` im Maker. Die Tabelle `Review disposition` in §12 von v2 ist die
   Behauptung des Autors — prüfe sie, übernimm sie nicht.
2. Suche neue Brüche, die erst durch die Korrektur entstanden sind: Widersprüche zwischen §2, §5, §6 und
   §8, Verweise auf gestrichene Stellen, eine Behauptung ohne Nachweiszeile.
3. **Vollständigkeit der Umfangsreduktion:** Jede Stelle im aktiven Baum, die eine der zehn entfallenden
   Methoden oder das entfallende Modul weiter verlangt oder voraussetzt — mit `Datei:Zeile` — und sag
   ausdrücklich, wenn nichts fehlt.
4. Prüfe, ob die zehn Streichungen eine Anforderung I1–U2 mitträgt, die danach unbelegt ist. Wo ja,
   benenne die Anforderung und die verbleibende Deckung.
5. Prüfe §8 als ausführbare Abnahme: Kann eine Zeile grün bleiben, obwohl der Zustand falsch ist? Passt
   eine Erwartung nicht zum Baum (Zählungen, Pfade, Manifestregel, Skip-Verhalten)?
6. Prüfe §2 auf Rollentrennung: Ist irgendwo wieder eine Maker-Prüfung behauptet, die in Wahrheit eine
   Handlung von Hermes oder des Agenten ist?
7. Bestätige, wenn ein Punkt erledigt ist; erfinde keine Befunde, um Arbeit zu erzeugen.

## Nummerierung

Deine IDs `B1`–`B8` und `N1`–`N2` sind vergeben. Neue Befunde ab **`B9`** bzw. **`N3`**. Die Befunde der
Vorrunde stehen in v2 unter `Review disposition`; öffne einen davon nur, wenn die Korrektur ihn wieder
aufbricht.

## Zugriffsgrenze

Lesen: `/home/mariko/projects/generic-devteam` — beide Planfassungen, beide Aufträge, dein Vorbericht,
`dev/`, `skill/`, `AGENTS.md`, `git log/show/diff` auf diesem Repository. Keine anderen Pläne oder
Reviews als Maßstab, kein `~/.hermes`, keine fremden Repositories.

## Rolle und Verbote

Du bist unabhängige Prüferin. Nur lesen. Nichts ändern, keine Tests ausführen, keinen Code schreiben,
keine dritte Fassung anlegen, kein Commit, kein Push, keine Profil- oder Memory-Änderung. Dein einziges
Ergebnis ist die Berichtsdatei.

## Ausgabeformat

Write exactly one new file: `/home/mariko/projects/generic-devteam/docs/REVIEW_9.0.0_Maker-Entschlackung_v2.md`

Zeile 1: `APPROVED` oder `CHANGES_REQUESTED`.
Danach: Abschnitt 0 (trägt v2 das Ziel, in höchstens fünf Sätzen), die Tabelle „Urteil je Befund",
dann neue Befunde als Überschriften `## B9 — …` / `## N3 — …` mit Beleg und kleinster Abhilfe.
Im Berichtskopf den SHA-256 von v2 wörtlich aufnehmen. Am Ende: Grenzen der Prüfung.
