# Übergabe 9.0.0 — Maker entschlacken

Stand: 2026-12-06, nach dem Urteil der dritten Prüfrunde. Diese Sitzung ist überlastet; eine neue Session
übernimmt hier.

Repository: `/home/mariko/projects/generic-devteam`, Branch `schlank`, HEAD `f04eca4`. Arbeitsbaum clean
bis auf ungetrackte Dateien unter `docs/`.

## 1. Ziel des Auftraggebers (wörtlich)

> „ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> ‚installiere das' hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht."

Zwei bindende Vorgaben von Max:

1. „Mach keine schnelloperation. und keine die nicht von Fujiko Freigegeben wurde." — Umsetzung erst nach
   Planfreigabe.
2. **Zwei Ebenen, immer benennen:** *Maker-Entwicklung* (Repo, `dev/`, Tests, Pläne, Reviews) oder
   *Maker-Betrieb* (der Skill arbeitet an einem Team: Profile, Skills, Settings, Update). Nicht vermischen.
   Diese Regel fehlt noch in `dev/AGENTS.md`; sie ist seine ausdrückliche Vorgabe aus dieser Sitzung.

Die Dreiteilung `docs/`, `dev/`, `skill/` (8.0.0) ist erledigter Schritt, nicht Gegenstand.

## 2. Stand der Planprüfung — drei Runden, alle `CHANGES_REQUESTED`

| Runde | Plan | Urteil | Kern |
|---|---|---|---|
| 1 | `v1` | `CHANGES_REQUESTED` | wollte 53 Methoden streichen und verwechselte Installieren mit Baseline-Erfassung (B1–B8, N1, N2) |
| 2 | `v2` | `CHANGES_REQUESTED` | Schnitt auf 10 Methoden zurückgenommen; B3, B4, B8, N1, N2 erledigt, B1/B2/B5/B6/B7 teilweise, neu B9–B11 |
| 3 | `v3` | `CHANGES_REQUESTED` | erledigt: B2, B3, B4, B8, B9, B11, N1, N2. Teilweise: B1, B5, B6, B7, B10. Neu: **B12, B13, N3** |

Der Bericht der Runde 3 liegt als `docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md`; der dort genannte
SHA-256 des geprüften Plans ist `9f10783b6af82adbe4d22e0be10186682df1699825bfdb85f5d6d2dd6e2ae74f`.

## 3. Was der Plan v3 vorsieht

`docs/PLAN_9.0.0_Maker-Entschlackung_v3.md` — die Arbeitsfassung.

- **10 Methoden entfallen**, 106 → 96 in 13 Modulen: `test_triage_recovery.py` komplett (8),
  `test_brownfield_planning.py::test_proposal_chain_budgets`,
  `test_render_reasoning.py::test_authoring_contract_is_project_owned`.
- **Kein Versionswechsel** des Pakets (nur Werkstatt, `dev/` wird nicht ausgeliefert).
- **Drei bewusste Grenzen** (§11): Companion-Abgleich beim Update, Anlegen der Profile, native Settings.
- **Zwei Doku-Stellen** (§8): `dev/references/development-verification.md:21` und `dev/AGENTS.md:16`.

## 4. Was in v4 zu tun ist — die offenen Befunde

- **B1** §3 I1: „Rechtefehler" aus dem ausführbaren Nachweis nehmen. Die Tests belegen ID-Drift, doppelte
  Ziele, Hardlink/Symlink, Bereichskollision und die Verarbeitung gelieferter Homes — nicht falschen
  UID-Eigentümer und keine unzureichenden Home-Rechte.
- **B5** §6 präzisieren: Passwortfeld-/Alt-Renderer-Fälle gehören zu Renderer bzw. Legacy-Baseline; der
  Resume-Fall ist ein ausgelieferter Aufrufvertrag gegen einen Recorder; der Plugin-Fall prüft Rezepttext,
  keinen ausgeführten Readback. Die drei Grant-Präfixe erfassen nur fünf Namen — der sechste ist
  `test_dev_grant_preview_and_input_failures_do_not_write`.
- **B6** Obergrenze: §8 schreibt die Übertragung vor, §13 Punkt 3 stellt sie zur Entscheidung. Beides an
  die gewählte Variante koppeln; bei Erhalt die sechs Paargrenzen und die Gesamtgrenze 93 000 Bytes aus
  `dev/references/test_brownfield_planning.py:52-65` übernehmen.
- **B7/B10** §9: fünf erlaubte Pfade statt vier plus doppeltem `dev/AGENTS.md`; vorhandene `docs/`-Artefakte
  exakt ausnehmen statt ganz `docs/`; den Doku-Diff inhaltlich prüfen; die zwei vollständigen
  Methodenkörper als einzige Löschungen verlangen; `-v`-Abgleich über Modul/Klasse/Methodenname; U1/U2
  richtig zuordnen (`:1123-1135` ist ein Refusal-Fall, `:258-328` belegt Ausweis und Übernahme);
  Suite-Vollständigkeit über die erwartete Fallmenge statt „96 mit Erklärung"; `git grep`-Exit 0 heißt
  Treffer, 1 heißt keine Treffer; „Modus" als Git-Dateimodus benennen.
- **B12** Freigabeentscheidungen und Schritte binden: ein Ja zu eigenem Companion-Code widerspricht dem
  Schnitt und braucht einen neu abgegrenzten Plan; Punkt 4 begründet keinen Blocker gegen die Zahl zehn.
- **B13** Readback-Aussagen begrenzen: §3 und §9 dürfen grüne Fixtures nicht als Maker-Betriebsnachweis
  ausgeben; „nicht prüfbar" heißt „nicht durch diese Suite belegt".
- **N3** §5: „Autorenvorgaben für Texte, die niemand installiert" eingrenzen — die begrenzten Texte werden
  ausgeliefert.

## 5. Nächste Schritte

1. `docs/PLAN_9.0.0_Maker-Entschlackung_v4.md` als Kopie von v3 schreiben, je Befund eine Zeile in
   `Review disposition` (IDs B1–B13, N1–N3); neue Befunde des nächsten Laufs ab `B14`/`N4`.
2. Folgerunde starten (§6), Auftrag als eigene Datei `AUFTRAG_9.0.0_Maker-Entschlackung_v4.md`.
3. Bei `APPROVED`: Max vorlegen und seine Antworten auf die vier Entscheidungen aus §13 einholen.
4. Erst danach umsetzen, in der Reihenfolge aus §10 (Schritt 0 ist die Freigabe); danach die Abnahme aus §9
   vollständig fahren.

## 6. Reviewlauf starten (bewährt)

```sh
cd /home/mariko/projects/generic-devteam
python3 ~/.hermes/skills/software-development/agent-review-auftrag/scripts/check-brief.py \
  docs/AUFTRAG_9.0.0_Maker-Entschlackung_v4.md docs/PLAN_9.0.0_Maker-Entschlackung_v4.md \
  docs/REVIEW_9.0.0_Maker-Entschlackung_v4.md docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md
# Exit 0 = startbar, dann als Hintergrundprozess mit notify:
PROMPT="$(cat docs/AUFTRAG_9.0.0_Maker-Entschlackung_v4.md)"; \
env -u OPENAI_API_KEY -u CODEX_API_KEY -u NOUS_API_KEY -u OPENAI_BASE_URL -u HERMES_INFERENCE_ENDPOINT \
hermes -p fujiko --ignore-user-config --provider openai-codex -m gpt-6.2-sol --reasoning high \
  -t file,terminal -z "$PROMPT"
```

Fallstricke aus dieser Sitzung:

- `--run-budget` gibt es in der Gateway-CLI nicht; der Lauf endet mit Exit 2 ohne Bericht. `-z "$PROMPT"`
  ist die funktionierende Form.
- `check-brief.py` las Befund-IDs nur aus Überschriften; Berichte, die alte IDs nur in der Urteilstabelle
  führen, galten als „überzählig". Das Skript ist um die Tabellenzeile ergänzt
  (`~/.hermes/skills/software-development/agent-review-auftrag/scripts/check-brief.py`).
- **Während ein Review läuft, keine Datei im Repo ändern.** Ein Doc-Fix mitten im Lauf macht den
  Bezugsstand im Auftrag falsch; in dieser Sitzung passiert und zurückgenommen.
- Kein Skip als Erfolg: die einzigen Skip-Stellen liegen im entfallenden Triage-Modul.

## 7. Zustand des Repos

- Committet und **ungeprüft**: `a7abff5` (Struktur docs/dev/skill, 8.0.0), `c439ef3` und `f04eca4`
  (Verweise, Einstieg, Kopierregel, Kommandobasis). Suite auf `f04eca4`: 106 Tests, `OK (skipped=1)`.
  Nicht gepusht, nie als Changeset reviewt.
- Kein Team angefasst, kein Rollout, kein Push.
- Kein Test gelöscht, keine Methode entfernt — die Umsetzung hat nicht begonnen.

## 8. Dateien

| Datei | Rolle |
|---|---|
| `docs/PLAN_9.0.0_Maker-Entschlackung_v3.md` | Arbeitsfassung, geprüft, nicht freigegeben |
| `docs/REVIEW_9.0.0_Maker-Entschlackung_v3.md` | Urteil der Runde 3 (`CHANGES_REQUESTED`) |
| `docs/AUFTRAG_9.0.0_Maker-Entschlackung_v3.md` | Auftrag der Runde 3 |
| `docs/PLAN_9.0.0_Maker-Entschlackung_v1.md`, `_v2.md` | Vorgänger, Historie |
| `docs/REVIEW_9.0.0_Maker-Entschlackung_v1.md`, `_v2.md` | Urteile der Runden 1 und 2 |
| `docs/AUFTRAG_9.0.0_Maker-Entschlackung_v1.md`, `_v2.md` | Aufträge der Runden 1 und 2 |

Alle ungetrackt; kein Commit, kein Push.

## 9. Offene Entscheidungen des Auftraggebers (v3 §13)

1. Ist die Grenze richtig — nur Betriebsverhalten und Autorenvorgaben fallen weg?
2. Companion-Abgleich: bewusste Lücke lassen oder eigener Code mit Tests (dann neuer Plan)?
3. Autoren-Obergrenze: als Regel ohne Test behalten (dann Grenzwerte in `dev/AGENTS.md`) oder aufheben?
4. Bleibt es bei zehn Methoden, oder soll der Schnitt später über weitere Betriebsprüfungen gehen?
