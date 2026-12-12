CHANGES_REQUESTED

Maker-Entwicklung · Plan: `docs/PLAN_9.0.0_Maker-Entschlackung_v5.md` · SHA-256: `b982176645269ebd9b09e4a89e958e853449326d87bd8d08f80641abde604b89` · Bezugsstand: `f04eca4` · Prüferin: Fujiko.

## 0 — Trägt v5 das Auftraggeber-Ziel?

**Maker-Entwicklung:** Ja, der Schnitt ist richtig gebunden: Eine Werkstattmethode samt ungenutztem `checkout`-Zweig entfällt, die acht Recovery-Tests und die Prüfung der Textobergrenze bleiben. **Maker-Betrieb:** Profilanlage, Skill-Auslieferung, native Settings und der Update-Abgleich samt Entscheidung über lokale Zusätze bleiben unverändert. **Maker-Entwicklung:** Keine Umsetzungsfreigabe: Die Pfadprüfung weist den beauftragten Bericht zurück, übersieht aber ignorierte Zugänge unter `dev/` und `skill/`; die Hunkzahl kann außerdem den korrekten Sollinhalt zurückweisen. Die Abnahme und den beschriebenen Nachweisverlust präzisieren, ohne den Schnitt auszuweiten.

## Urteil je Befund

| ID | Urteil | Planstelle und Nachweis |
|---|---|---|
| B1 | erledigt | **Maker-Entwicklung:** §3 I1 (`:47–54`) unverändert; §5 führt keinen geprüften Rechtefehler wieder ein. Vorrundenurteil übernommen. |
| B2 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 I2 (`:56–62`) unverändert; §6 (`:123–124`) behauptet keinen nativen Readback. Vorrundenurteil übernommen. |
| B3 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 I3 (`:64–67`), §6 (`:122,125`) und §11 (`:190–191`) trennen weiter Render-/Grant-Nachweis und native Settings; §5 (`:98–100`) wahrt die Trennung. |
| B4 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 U1/U2 (`:69–82`) und §11 (`:184–188`) unverändert; kein neuer Companion-Code oder Testnachweis behauptet. Vorrundenurteil übernommen. |
| B5 | erledigt | **Maker-Entwicklung:** §6 (`:124`) nennt Renderer/Legacy-Baseline und Aufrufvertrag ausdrücklich. Der Titel deckt die zwei Passwortfeld-Fälle und Resume gegen einen Recorder (`dev/references/test_render_reasoning.py:95–115,159–187`). |
| B6 | erledigt | **Maker-Entwicklung:** §5 (`:107–108`), §6 (`:131`), §8 (`:157`) und §13 Punkt 3 (`:210`) lassen Obergrenze und Prüfung im Bestand; keine Übertragung oder neue Entscheidung. |
| B7 | teilweise | **Maker-Entwicklung:** §9 (`:168,170`) verlangt richtigen Sollinhalt und identifiziert den Skip. Ein zusätzlicher Hunk ist aber weiter ein Ablehnungsgrund, selbst bei identischem Solltext. Die Fehlerspalte der Suite nennt den Null-Skip-Fall nicht; die Nachweisspalte lehnt ihn durch `OK (skipped=1)` eindeutig ab. |
| B8 | erledigt | **Maker-Entwicklung:** §12 (`:198–200`) unverändert; §9 (`:172`) bestätigt `8.0.0` in `skill/manifest.json:3` und `skill/SKILL.md:4`. |
| B9 | erledigt | **Maker-Entwicklung:** §6 (`:129`) behält beide Brownfield-Inventarmethoden; unverändert aus der Vorrunde. |
| B10 | teilweise | **Maker-Entwicklung:** §9 (`:167–172`) setzt konkrete Pfade, keine gestagten Änderungen, Sollinhalt und strikte Fallzahl. Die 15 Pfade stimmen vor Ablage dieses Berichts, nicht bei der späteren Abnahme (B15). Die Pfadprüfung erfasst ignorierte Zugänge nicht (B16); die Diff-Form bleibt fälschlich ein Abnahmekriterium (B7). |
| B11 | erledigt | **Maker-Betrieb:** §3 U1/U2 (`:69–82`) unverändert: Agent legt vor, Bediener entscheidet, Helper validiert und übernimmt. §5 widerruft diese Zuweisung nicht. |
| B12 | erledigt | **Maker-Entwicklung:** §10 (`:176,180`) und §13 (`:202–214`) bleiben unverändert; §5 (`:105–110`) und `Review disposition` (`:231`) öffnen keine Entscheidung wieder. |
| B13 | erledigt | **Maker-Entwicklung:** §5 (`:98–100`) begrenzt den Nachweis auf technische Vorbereitung und Prüfung, §6 (`:124`) auf Paket-, Helper- und Rezeptnachweise. Recorder-Aufruf und Plugin-Textprüfung sind kein Live-Nachweis (`dev/references/test_render_reasoning.py:159–187,364–369`). **Maker-Betrieb:** Native Settings und Readbacks bleiben Agentenarbeit. |
| B14 | erledigt | **Maker-Entwicklung:** §5 (`:102–110`) unterscheidet grundsätzlich entfernbare Bereiche vom beschlossenen Schnitt: Nur `test_authoring_contract_is_project_owned` samt `checkout`-Zweig entfällt; Recovery und Obergrenze bleiben ausdrücklich. §6, §7 und §13 bestätigen das; keine Wiedereröffnung. |
| N1 | erledigt | **Maker-Entwicklung:** §4 (`:86–88`) bleibt Autorenangabe; §7 (`:147`) und §9 (`:170`) machen aus dem Sollwert keinen beobachteten Lauf. |
| N2 | erledigt | **Maker-Entwicklung:** Der Kopf (`:3–12`) trennt Entwurf, Vorgänger und Bezugsbaum. Die vorgegebenen Hashes beider Fassungen und der vier Vorberichte stimmen; `dev/` und `skill/` waren unverändert. |
| N3 | erledigt | **Maker-Entwicklung:** §5 (`:105–110`) nennt die begrenzten Texte nicht mehr „nicht installiert“. **Maker-Betrieb:** Der Brownfield-Baum bleibt Lieferumfang (`skill/manifest.json:41–50`). |
| N4 | teilweise | **Maker-Entwicklung:** `skill/README.md:185` und `dev/HERMES.md:3` stimmen (§8 `:158`). §7 (`:140`) trennt Quellbaum und Export richtig, zählt mit „nur“ aber den Verlust unvollständig auf: Zusätzlich entfällt die Existenzprüfung für `dev/references/cac-authoring.md` (`dev/references/test_render_reasoning.py:38–43`, insbesondere `:40`), die §7 `:142–144` bereits nennt. Diese Prüfung in die Verlustliste aufnehmen. Der verbleibende Exportcheck (`:28–37,48–56`) prüft Manifest und kopierte Dateien; im README sucht er `cac-authoring.md` als Teilstring, nicht einen Link oder eine feste Zeile. **Maker-Betrieb:** Die Kopierregel bleibt unverändert (`skill/README.md:51–53`). |

## B15 — Der beauftragte Bericht fällt durch die Pfadabnahme

**Maker-Entwicklung:** §9 (`:167`) nimmt exakt die 15 vor diesem Review beobachteten ungetrackten Verfahrensdateien aus und endet bei `REVIEW_…_v4.md`. Der Auftrag verlangt `docs/REVIEW_9.0.0_Maker-Entschlackung_v5.md` (`docs/AUFTRAG_9.0.0_Maker-Entschlackung_v5.md:112–118`). Sobald dieser Bericht vorliegt, sind es 16; ein ansonsten korrekter Schnitt fällt durch. Den konkreten Bericht in der erlaubten Menge berücksichtigen. „Eine Datei außerhalb dieser Menge unter `docs/` liegt“ auf zusätzliche ungetrackte Pfade begrenzen; unveränderte getrackte Dokumente liegen bereits unter `docs/` und sind keine Abweichung.

## B16 — Ignorierte ungetrackte Pfade bleiben unsichtbar

**Maker-Entwicklung:** §9 (`:172`) verweist für neue ungetrackte Paketpfade auf `:167`, aber `git status --porcelain --untracked-files=all` erfasst keine ignorierten Dateien. `git check-ignore` bestätigt die Regel `.gitignore:2` (`*.pyc`) für `skill/references/example.pyc` und `dev/references/example.pyc`; beide sind Gegenbeispiele ohne angelegte Dateien. Ein solcher neuer Pfad lässt Diff, Index, Manifest und Statusprüfung grün. Den Ausgangsbestand ignorierter Pfade unter `dev/` und `skill/` mit `git ls-files --others --ignored --exclude-standard -- dev/ skill/` vergleichen; bei dieser Prüfung war er leer. **Maker-Betrieb:** Das ist kein zusätzlicher Lieferpfad, weil die Kopierregel nur Manifestpfade übernimmt (`skill/README.md:51–53`).

## §9 — Statischer Abgleich mit dem Bezugsbaum

| Planzeile | Beobachtung und Konsequenz |
|---|---|
| `:167` — Pfade und Index | **Maker-Entwicklung:** Vor dem Bericht exakt die 15 genannten Verfahrenspfade; `HEAD` war `f04eca4`, `git diff --cached --quiet` lieferte `0`, der getrackte Diff war leer. `M dev/references/test_render_reasoning.py` ist das spätere Soll, kein beobachteter Diff. |
| `:168–169` — Solltext | **Maker-Entwicklung:** Den Solltext aus dem Bezugsblob nur im Speicher gebildet: neue Signatur, Löschung `:38–43` und `:45–46`, sonst bytegleich. Myers mit `--unified=0` zeigt `@@ -28 +28 @@` und `@@ -38,9 +38 @@`: eine hinzugefügte Nutzzeile und eine hinzugefügte Leerzeile. Patience zeigt für dieselben Bytes drei Hunks. Nur bytegleichen Sollinhalt und unveränderten Git-Dateimodus als verbindlich werten. `grep -c` mit `0`/Exit `1` ist korrekt als Zusatz beschrieben; `checkout=` prüft den Block nicht. |
| `:170` — Suite | **Maker-Entwicklung:** Statisch 106 → 105 Methoden in 14 Modulen. Verbindlich sind Exit `0`, `Ran 105 tests`, `OK (skipped=1)` und genau `RecoveryTests.test_delegation_guard_denial_leaves_synthetic_board_unchanged` als Skip im `-v`-Ausdruck. Der Grund lautet `No delegation fence in this process` (`dev/references/test_triage_recovery.py:113–122`); der Klassendekorator bei fehlendem nativen Import überspringt alle acht (`:16–27`). Das vorhandene Prüfsetup mit installiertem Hermes-Interpreter verwenden (`dev/references/development-verification.md:21`); auch null Skips oder fehlendes `OK (skipped=1)` in der Fehlerspalte als Abweichung nennen. Kein Laufnachweis in diesem Review. |
| `:171` — Restverweise | **Maker-Entwicklung:** `git grep -n -F 'test_authoring_contract_is_project_owned' -- . ':!docs'` findet am Bezugsstand genau die Methodendefinition (`dev/references/test_render_reasoning.py:45`), Exit `0`; eine Kontrollsuche ohne Treffer lieferte `1`. Die Exit-Regel stimmt. Die Suche prüft getrackte Inhalte außerhalb `docs/`, keine ungetrackten Dateien. |
| `:172` — Paket | **Maker-Entwicklung:** Der Diff unter `skill/` ist am Bezugsstand leer, auch mit expliziter Git-Dateimodusprüfung. Die 60 sortierten, eindeutigen Manifestpfade plus `manifest.json` entsprechen exakt den 61 getrackten Paketpfaden; beide Versionen sind `8.0.0` (`skill/manifest.json:3,23–84`; `skill/SKILL.md:4`). Änderungen an getrackten Bytes, Pins und Git-Dateimodi sind so vom Werkstatt-Schnitt getrennt; die Aussage über neue ungetrackte Pfade braucht B16. |

## Abschnittsnummerierung und Querverweise

**Maker-Entwicklung:** §§1–13 sind eindeutig und lückenlos. Alle 34 `§n`-Verweise, einschließlich `Review disposition`, treffen ihre Überschriften und, wo benannt, den Schritt bzw. Entscheidungspunkt. Nach dem vorgesehenen Schnitt ruft nur der Exporttest den Helper noch auf (`dev/references/test_render_reasoning.py:28,38–56`); es fehlt keine weitere zu entfernende Stelle.

## Grenzen der Prüfung

**Maker-Entwicklung:** Statische Delta-Prüfung v4 → v5 gegen Auftrag, Vorberichte und `f04eca4`; die unveränderten §§1–4 und §§10–13 wurden nicht neu bewertet, außer an Schnittstellen zum Delta und bei Querverweisen. Die vorgeschriebenen CAC-Unterlagen waren Schreibmaßstab, keine fachliche Prüfgrundlage. Keine Tests ausgeführt, keine Implementierung geschrieben, kein Commit, Push, Kanban-, Profil- oder Memory-Schreibzugriff; einzige neue Datei ist dieser Bericht. **Maker-Betrieb:** Kein Setup, Update oder Live-Readback und keine Freigabe zur Umsetzung.
