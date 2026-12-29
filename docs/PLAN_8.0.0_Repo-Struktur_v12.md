# Plan 8.0.0: Drei Verzeichnisse — docs, dev, skill

> **Fassung v12**, Entscheidungsvorlage, keine Ausführung. Runde 11 ließ **B17** (unlesbare Umzugsquelle
> galt als frei) und **B18** (`core.ignoreCase` versteckte eine Zusatzdatei) offen. §10 liest jetzt jede
> Quelle als Blob, stellt die Arbeitsbaummenge selbst auf statt über `git status` und gleicht zusätzlich den
> Git-Index inhaltlich mit dem Commit ab. Vor dieser Fassung gegen 45 Fälle ausgeführt. Stand: HEAD
> `5c2334e`, Maker 7.0.0.

**Auftrag (wörtlich, Max am 6. Dezember 2026):**

> ich will dann dass es im repo docs/ dev/ und skill/ gibt. docs ist für dokumente wie pläne, specs, usw.
> in dev/ ist die "werkstatt", also alles was gebraucht wird um den maker weiterzuentwickeln. in skill/ ist
> der eigentliche maker skill selbst. also das was "ausgeliefert" wird. das womit man dann teams installieren
> und updaten kann.

**Regel.** `skill/` enthält genau das, was zum Installieren und Updaten eines Teams nötig ist, nichts weiter.
`dev/` enthält die Werkstatt: Tests, Prüfrezept, Autorenstandard, Entwickler- und Koordinationsdatei.
`docs/` enthält Dokumente. Das Manifest listet ausschließlich Dateien unter `skill/`.

---

## 1. Zielbild

```
AGENTS.md            Wegweiser: Repo-Layout, Verweis auf dev/AGENTS.md
.gitignore
docs/                86 getrackte Dateien (bleiben) plus die Lose aus dem Root
dev/
  AGENTS.md          Maker-Paketregeln, Version 8.0.0, Testaufruf und Byte-Deckel ab neuer Wurzel
  HERMES.md          Koordination; README liegt unter skill/, Plandateien unter docs/
  references/
    cac-authoring.md
    development-verification.md
    test_*.py (14, einschließlich test_delivery_residue.py)
skill/               wird ausgeliefert
  SKILL.md  README.md  LICENSE  NOTICE.md  manifest.json
  references/        setup.md update.md update_team.py render_text.py bind_recovery.py
                     team_engine.py integrations.md native-workflow.md code-analysis.md
                     verification.md upstream-sources.md kanban-block-triage-escalation.md
                     main-agent-wrapper.md
  templates/         roles/*.template  setup-record.md  team-codex-AGENTS.md
  skills/            9 eigene Skillbäume, unverändert
```

`skill/manifest.json` hat nach dieser Fassung **60** Einträge in `files` (heute 62, §4 D1) und steht selbst
nicht in `files`.

---

## 2. Was nicht angefasst wird

- **Keine Inhalte.** Es wandern Dateien, es werden Pfade, Aufrufbasis und Auflösung nachgezogen.
- **Keine laufenden Teams, keine Profile**, kein Rollout, kein Push, keine Installation.
- **Kein Umbau der Tests.** S1, S3 und S2 bleiben inhaltlich stehen; die Module bekommen Wurzeln, Imports
  und Fixtures für den neuen Ort.
- **`docs/` wird nicht durchsortiert.** Nur die Lose aus dem Root kommen dazu.

---

## 3. T0 und T1 — Ausgangsstand und Verschiebung (erster Commit)

**T0 — Koordinationsstand festschreiben.** `HERMES.md` trägt eine lokale, nicht committete Änderung. Sie wird
vor T1 als eigener Commit festgeschrieben (Koordinationsdatei, kein Versionsbump). Danach sind Index und
getrackte Arbeitsbaumdateien unverändert; ungetrackte Dateien wie `.hermes/` und die früheren Planfassungen
bleiben, wie sie sind — T0 räumt sie weder auf noch nimmt es sie auf. Diesen Commit macht die Koordination,
nicht der Implementer.

**T1 — Verschiebung.**

1. Vor dem ersten `git mv` das Prüfskript aus §10 anlegen — `dev/layout_check.py`, Wortlaut unverändert — und
   ausführen:

   ```
   python3 dev/layout_check.py collisions
   ```

   Exit `0` → weiter; `1` → Kollision, anhalten; `2` → Prüffehler, anhalten. Das Skript ist auf den
   freigegebenen Bezugsstand `5c2334e` festgelegt (`BASE` in §10): es vergleicht die Bytes von `manifest.json`
   mit dem Blob dieses Commits und leitet die Ziele aus dieser Liste ab, nicht aus der Datei unter Prüfung.
   Jedes Ziel wird im Commitbaum, im Arbeitsbaum (`os.lstat`) und über **jeden** Vorfahren geprüft: ein
   Vorfahr, der ein Symlink ist oder kein Verzeichnis, blockiert den Umzug — auch wenn er auf ein Verzeichnis
   zeigt. Der Commitbaum kommt aus **einem** vollständigen Auszug (`git ls-tree -r -t -z HEAD`, einmal gelesen);
   ein einzelner Abfrageaufruf kann einen Lesefehler nicht von einem fehlenden Pfad unterscheiden, ein
   gescheiterter Auszug fällt ganz aus. Dasselbe Prinzip für Git-Warnungen: ein Lauf, der etwas nicht lesen
   konnte, endet mit `GITWARNUNG` und Exit `2`, auch wenn Exit `0` und die Ausgabe leer sind. Nur
   nachweisbares Nichtvorhandensein gilt als frei; ein Zugriffsfehler (etwa ein Verzeichnis mit Modus `000`)
   endet mit `NICHT PRUEFBAR`, nicht als Freigabe. Belegte Existenz ist keine belegte Lesbarkeit: jede Quelle
   (Dokument, Manifesteintrag, Werkstattdatei) wird vor der Freigabe als Blob gelesen. Ein unlesbarer
   Quellblob käme beim `git mv` unbemerkt in den Commit — `ls-tree` listet Bäume, nicht Blattinhalte. Ein Index-Eintrag unter `skill/` ist vor dem Umzug eine
   Kollision (`KOLLISION(INDEX)`) — er würde vom ersten `git mv` überschrieben.

   **Ausgeführt** im Checkout `5c2334e`: `Ziele=90 Treffer=0`, Exit `0`. Gegenproben: Ziel als Verzeichnis, als
   hängender Symlink, Ziel nur in `HEAD` als Baum, getrackte Nicht-ASCII-Quelle mit vorhandenem Ziel, `skill`
   als Datei, `skill` als Symlink auf ein Verzeichnis, `skill/references` als Symlink auf ein vorhandenes
   Verzeichnis, Verzeichnis mit Modus `000` → je `KOLLISION…`, Exit `1`; Zugriffsfehler auf ein
   Verzeichnis mit Modus `000` → `NICHT PRUEFBAR`, Exit `2`; gekürztes Manifest (auch mit `assume-unchanged`),
   `./SKILL.md` im Manifest, doppelter JSON-Schlüssel, `NaN`, Byte `0xff` → je Exit `2`.

2. `git mv` je Datei, damit die Historie folgt:
   - `AGENTS.md` → `dev/AGENTS.md`; `HERMES.md` → `dev/HERMES.md`
   - `references/test_*.py` (14) → `dev/references/`; `references/cac-authoring.md`,
     `references/development-verification.md` → `dev/references/`
   - `vortrag/`, `AUFTRAG_*`, `REVIEW_*`, `UEBERGABE_*` → `docs/`
   - `manifest.json` → `skill/manifest.json`; alle übrigen Manifestdateien → `skill/` mit unveränderter
     Struktur darunter
3. Neue Root-`AGENTS.md`: drei Verzeichnisse, je ein Satz, „Regeln für Arbeit am Maker: `dev/AGENTS.md`".
4. Abnahme: `git ls-files | grep -vE '^(docs|dev|skill)/'` liefert genau `AGENTS.md` und `.gitignore`.

---

## 4. T2 — Manifest und Pfadauflösung

### D1 — Manifest und Werkstattdateien

`cac-authoring.md` und `development-verification.md` stehen heute in `manifest.files`
(`manifest.json:29,31`) und verlassen `files` ausdrücklich: danach 60 Einträge. Alle übrigen Pfadstrings
bleiben unverändert, weil sie schon heute paketrelativ lauten. `manifest.json` steht nicht in `files`.

### D2 — Paketwurzel ist commitabhängig

Der Updater liest Baseline und Ziel über Git (`references/update_team.py:133–160,263–273,848–860`).
`git show <commit>:<pfad>` adressiert ab Commit-Wurzel, `ls-tree -- <pfad>` ab Aufrufort.

**Auflösung.** `package_prefix(repo, rev)` ermittelt den Präfix je Commit und cached ihn pro Repository und
aufgelöstem Commit:

```
git -C <repo> cat-file -e <rev>:manifest.json        -> Präfix ""
git -C <repo> cat-file -e <rev>:skill/manifest.json  -> Präfix "skill/"
sonst: Fehler mit Commit und beiden versuchten Pfaden
```

Die Prüfung ist eine Existenzprüfung; für jeden gelesenen Pfad gilt zusätzlich der bestehende Vertrag
„reguläre Datei" (`NOTICE.md:109–113`).

**Was den Präfix bekommt.** Alle Git-Lesepfade: Versionsmanifest und `SKILL.md` samt Legacy-Auflösung,
Manifest und Rollenvorlagen für Felddeklaration und Rendering, Dateimodus und Blob-Read, Auflistung der
Skillbäume, beide Renderer, operative Referenzen sowie der Vergleich von altem und neuem Manifest. In
`desired` wird der Präfix bei `ls-tree` gesucht **und von den zurückgegebenen Namen entfernt**, bevor Einstieg,
Launcher, Ziele und gespeicherte `source`-Werte verglichen werden.

**Was ihn nicht bekommt.** Zielpfade, Transportpfade und gespeicherte logische Zuordnungen:
`role_templates.template_path`, `own_skills.skill_path` und `upstream_components.*.recipe_ref` bleiben
paketrelativ; `subpaths`, `legal_files` und die Quellseite von `source_to_target` bleiben fremdquellenrelativ
(`manifest.json:95–98,181–187,195–205,440–461,617–629`).

**Wurzeln je Aufruf.** `--repo` zeigt auf den Repositoryroot; Default `parents[2]`. Für eine separat
installierte Kopie ist der Default falsch, dort wird der bestätigte Git-Root mit `--repo` gebunden. `apply`
benutzt Repo-Pfad und Zielcommit aus dem Vorschlag und erreicht dieselben Leser über das erneute `prepare`;
`discover` braucht Git für nicht erfasste Teams; `rollback` arbeitet aus seiner Run-Evidenz
(`references/update_team.py:901–913,1014–1029,1062–1091,1114–1124`).

**Testfälle.** §6 Punkt 3 sichert beide Richtungen.

### D3 — Die Testmodule

Die 14 Module liegen nach T1 in `dev/references/`. `PACKAGE = ROOT.parent / "skill"` allein genügt nicht: fünf
Module importieren Produktionsmodule, die nicht mehr neben ihnen liegen (`bind_recovery`, `team_engine`,
`render_text`, `update_team`). Je Modul:

| Modul | Anpassung |
|---|---|
| `test_bound_recovery.py` | `PACKAGE`; beide Binder-Imports an die Paketquelle binden; Launcher-Vorlage aus dem Paket |
| `test_review_investigation.py` | `PACKAGE` für Renderer, `rendered`-Default, Manifest und Exportquelle; Rendererimport neu anbinden; temporärer Export bleibt eigene Basis |
| `test_team_engine.py` | `PACKAGE`; `team_engine` gezielt importieren; fehlender Helfer bleibt Fehler, kein stilles Überspringen |
| `test_update_team.py` | drei Basen: Checkout-Root für historische Fetches, `PACKAGE` für Fixture-Kopie und Versionsvergleich, CLI aus `PACKAGE/references/update_team.py` statt `with_name(...)`; `import update_team as u` zeigt auf die Paketquelle; neue Layoutprobe darf alte Root-Fixtures nicht umdeuten; Fixtures müssen einen Zielcommit mit `skill/` bauen |
| `test_render_reasoning.py` | `PACKAGE` für Vorlagen, Rezepte, relative Inventarpfade; Rendererimport dorthin. Werkstatt liest CAC und Entwicklungsrezept, Export prüft deren Abwesenheit und den Erhalt der Team-Codex-Vorlage |
| `test_brownfield_planning.py` | `PACKAGE` für Manifest und Skillbaum; Inventarpfade relativ zur Paketbasis |
| `test_build_evidence.py` | dieselbe Paketbasis einschließlich `relative_to` und Setup-Rezept; Test-zu-Test-Import bleibt |
| `test_dev_environment.py` | `PACKAGE` für Maker-Manifest und Rezepte; Pins und Ausschlüsse der Fremdquelle bleiben fremdquellenrelativ |
| `test_devteam_cleanup.py` | `PACKAGE` für Manifest und Skill-Einstieg |
| `test_diagnosing_bugs.py` | `PACKAGE` für Originalbäume, Manifest und `delivery_contract`; Exportprüfung weiter gegen die temporäre Exportwurzel |
| `test_delivery_residue.py` | `PACKAGE` für Manifest und gelieferte Dateien; den `GUARD`-Skip entfernen, damit ein falscher Manifesteintrag fehlschlägt; den physischen Werkstattpfad der alten `test_setup_settings.py` zusätzlich prüfen; Manifest- und Paketprüfung der Altdateien bleiben |
| `test_prototype.py` | Prototype-Teilbaum als `PROTOTYPE_ROOT`; Maker-Manifest aus der Paketwurzel |
| `test_retro.py` | `RETRO_ROOT` für den Teilbaum; kein Maker-Manifest; README bleibt, Werkstattabschnitt verlegt |
| `test_triage_recovery.py` | nur den direkt geladenen Skriptpfad verlegen, keine Paketvariable |

Der Git-Zugriff auf den Checkout-Root für historische Fixtures ist erlaubt und kein Test-Dateizugriff auf
`docs/`; ein Test liest `docs/` nicht.

---

## 5. T3 — Verweise und Texte

Acht bekannte Stellen zeigen auf eine Werkstattdatei oder in deren Richtung; jede wird einzeln nachgezogen:

| Stelle | Änderung |
|---|---|
| `README.md:52` | CAC aus der Aufzählung der Exportdateien entfernen |
| `README.md:185` | CAC-Link raus, Aussage „die Rollentexte tragen die Schreibregel" bleibt |
| `README.md:188` | Link auf das Entwicklungsrezept raus; als Checkout-Arbeit ohne Paketbezug abgrenzen |
| `NOTICE.md:155` | Werkstattdatei nicht als Paketinhalt nennen; Setup-Verifikation `NOTICE.md:151–153` bleibt |
| `references/upstream-sources.md:41` | kein verpflichtendes Laden des Autorenstandards aus dem Paket |
| `manifest.json:29`, `:31` | beide Einträge aus `files` streichen (D1) |
| `skills/retro/README.md:35–44` | Prüfabschnitt samt Parser-Voraussetzung und Aussagegrenzen in die Werkstatt verlegen; Paketprovenienz bleibt, kein Verweis aus dem installierten Retro-Paket nach `dev/` |

Dazu die Aufruf- und Einstiegsstellen:

- **Kopieranleitung** (`README.md:50–64`, `NOTICE.md:109–113`): kopiert wird der **Inhalt** von `skill/`; der
  Zielordner enthält unmittelbar `SKILL.md`, nicht die Ebene `skill/`. Aus einem Arbeitsbaum wird nur das
  verifizierte Paket übernommen: `git status --porcelain` aus dem Repo-Root, Abgleich der getrackten Pfade,
  keine ignorierten Dateien wie Bytecode. Kopierpaket und bestätigte Git-Quelle für Teambaselines bleiben
  getrennt. Herkunfts-/Local-Edit-Vergleich und Discovery-Readback bleiben.
- **Einstieg** (`README.md:9–12,32–44`, `references/main-agent-wrapper.md:8–13`): Repositoryroot ist nicht mehr
  der Skillbaum; der Einstieg heißt `skill/SKILL.md`. Bootstrap-Text und README-Versprechen lauten gleich;
  der relative Link *innerhalb* der verschobenen README bleibt `SKILL.md`.
- **Binder und Baseline** (`review v2 B8`): `python3 -B references/bind_recovery.py --home <planner-home>`
  (`references/setup.md:393–400`) läuft nach dem Umzug nicht mehr aus dem Checkout-Root. Der Aufruf wird an
  die geprüfte Paketwurzel beziehungsweise einen absoluten Paketpfad gebunden, der Binder findet seine
  Launcher-Vorlage weiter paketrelativ (`references/bind_recovery.py:33–48`), und der folgende `init`-Schritt
  (`references/setup.md:449–454`) nennt die bestätigte Git-Quelle.
- **CLI-Beispiele** (`references/update.md:21,45,58,72,73,105,289,300,362`): Aufrufbasis eindeutig machen;
  `git status --porcelain` und der `git show`-Beleg (`references/update.md:42,95`) gelten für den bestätigten
  Checkout, und der Blobpfad folgt dem Layout des jeweiligen Baseline-Commits.
- **Werkstattdateien**: `dev/AGENTS.md` erhält Version 8.0.0, Byte-Deckel und Testaufruf ab der neuen Wurzel;
  `dev/HERMES.md` nennt die Basen für README (`skill/`) und Plandateien (`docs/`); sein CAC-Link bleibt lokal;
  `dev/references/development-verification.md` bekommt Test-CWDs, die zwei zu versetzenden Links (`:23`,
  `:27`) und den Engine-Helferpfad (`:33`).

**Nicht zu ändern:** `references/setup.md:406,447` und `references/update.md:118` verlinken die operative
`verification.md` — bleiben. `references/integrations.md:132` nennt die Entwicklungsprüfung in einer
Ausschlussliste für den gepinnten Fremdskill — bleibt als Fremdausschlussregel. Zielprojekt-`AGENTS.md`/
`HERMES.md` (`README.md:139`, `references/setup.md:44`) sind keine Maker-Verweise.

---

## 6. T4 — Nachweis

1. **Suite grün:** `cd dev && python3 -B -m unittest discover -s references -p 'test_*.py'` — ein Lauf, 0 Fehler.
2. **Paketmenge exakt, aus dem Commit.** Nach dem Umzug und dem lokalen Commit der Karte, aus dem Repo-Root:

   ```
   python3 dev/layout_check.py package-set
   ```

   Beurteilt wird der **Commit** (`HEAD`), nicht der Index: Pfadmenge, Dateimodi und Blob-Hashes stammen aus
   `git ls-tree -r HEAD -- skill/`, das Manifest aus `git show HEAD:skill/manifest.json`. Dazu muss der
   Arbeitsbaum zu diesem Commit passen (`git status --porcelain --untracked-files=all -- skill` leer), jeder
   erwartete Pfad eine reguläre Datei ohne Symlink im Pfad sein **und** seine Bytes müssen dem Commit-Blob
   entsprechen. Das ist die Kopierquelle: nicht der Status, sondern der Inhalt entscheidet. Index-Flags
   (`assume-unchanged`, `skip-worktree`) und `status.showUntrackedFiles=no` können den Status verbergen, den
   Bytevergleich nicht; ein Lesefehler endet mit `NICHT LESBAR` und Exit `2`.

   Exit `0` mit `Paketmenge exakt: …`. `1` bei `FEHLT …`, `UEBERZAEHLIG …`, `DATEITYP …` (nur `100644` und
   `100755`), `MANIFEST WEICHT VON DER BASIS AB`, `ARBEITSBAUM WEICHT VOM COMMIT AB`, `KEINE REGULAERE DATEI …`,
   `INHALT WEICHT VOM COMMIT AB …`, `AUSFUEHRBARKEIT WEICHT VOM COMMIT AB …`, `INDEX WEICHT VOM COMMIT AB …`,
   `ZUSATZ IM ARBEITSBAUM …`, `FEHLT IM ARBEITSBAUM …`, `KEINE REGULAERE DATEI …` oder `SYMLINK IM PFAD …`;
   `2` bei Git-Fehlern, Git-Warnungen, Lese- oder JSON-Fehlern. Der Lauf
   lässt den Git-Index unverändert (`GIT_OPTIONAL_LOCKS=0`); `sha256sum .git/index` vor und nach dem Lauf ist
   gleich.

   **Ausgeführt** in einem simulierten Repository mit echtem `skill/`-Baum und Commit: `Paketmenge exakt: 61
   Pfade`, Exit `0`; gelöschte, durch ein Verzeichnis, einen Symlink oder fremden Inhalt ersetzte Datei,
   gelöschte Datei mit `assume-unchanged`, gekürztes Index-Manifest bei korrekter Arbeitsbaumdatei,
   `rm --cached` plus `add -N`, fremder Inhalt mit `assume-unchanged` oder `skip-worktree`, gekürztes Manifest
   auf Platte mit `assume-unchanged`, ungetrackte Zusatzdatei bei `showUntrackedFiles=no` → je Exit `1` mit dem
   passenden Befund; Datei mit Modus `000` → `NICHT LESBAR`, Exit `2`; nicht auflistbares Verzeichnis mit
   versteckter Zusatzdatei → `GITWARNUNG`, Exit `2`; Ausführungsbit bei `core.fileMode=false` →
   `AUSFUEHRBARKEIT WEICHT VOM COMMIT AB`, Exit `1`; zweite Datei `readme.md` bei `core.ignoreCase=true` →
   `ZUSATZ IM ARBEITSBAUM`, Exit `1`; FIFO im Paket → `KEINE REGULAERE DATEI`, Exit `1`; nicht auflistbares
   Verzeichnis → `NICHT PRUEFBAR`, Exit `2`; gestagtes, abweichendes Manifest → `INDEX WEICHT VOM COMMIT AB`,
   Exit `1`; Commit mit Symlink-Modus (`120000`) → `DATEITYP`, Exit `1`.

3. **Updater gegen echtes Layout** — zwei Fälle in der vorhandenen temporären Fixture, kein reales Team, kein
   zweites Testsystem:
   a. `init` gegen eine Baseline im **alten** Layout, dann `plan` und `apply` gegen einen Zielcommit im
      **neuen** Layout mit echtem `skill/`-Baum, passendem Versionspaar und den Kandidatenbytes des
      Renderers; danach den angewandten Vorschlag nachlesen: Repo-Pfad, Zielcommit, paketrelative
      `source`-Werte, unveränderte Zielpfade, kein Werkstattfile im Maker-Export.
   b. **Frisches `init` gegen das neue Layout ohne `--base-commit`** — nur dieser Zweig verlangt exakte
      installierte Sollbytes und prüft die Team-Codex-Konfiguration
      (`references/update_team.py:443–465,848–872`).
   Die Werkstattfreiheit wird am vollständigen Maker-Export geprüft, nicht am Team-Update allein.
4. **Links gezielt kontrolliert:** jedes Linkziel, einschließlich `references/…` und jeder `../dev/…`-Verweis,
   auf Existenz geprüft; keine pauschalen Zähler. Treffer in Ausschlusslisten und Zielprojektdateien sind
   zulässig und werden im Commit als solche benannt.
5. `git log --follow --oneline skill/references/setup.md` zeigt die Historie vor der Verschiebung — Stichprobe
   für die Rename-Erkennung, kein Nachweis für alle Pfade.
6. **Version:** `skill/SKILL.md` und `skill/manifest.json` tragen beide 8.0.0 und stimmen überein.

---

## 7. Bestandsinstallation

Der Wrapper-Bootstrap lässt einen lokalen Wrapper den Checkout aktualisieren und dann dessen Root-`SKILL.md`
laden. Nach dem Umzug ist das `skill/SKILL.md`. Der Umbau dokumentiert den neuen Einstieg und ändert keinen
Wrapper in einem Profil; wer den alten Bootstrap betreibt, braucht eine separat autorisierte Pfadkorrektur.
Folgeschritt in `dev/HERMES.md`, nicht im Umfang dieses Commits.

**8.0.0** ist begründet: Einstiegspunkt und Paketlayout ändern sich für jeden, der den Maker kopiert oder
aktualisiert.

---

## 8. Risiko und Reihenfolge

Hoch für Auflösung und Verweise, niedrig für Inhalt. Drei belegte Bruchstellen — Git-Präfix (D2),
Wrapper-Einstieg (§7), Binder-Aufruf (§5) — bekommen je einen ausdrücklichen Nachweis, nicht nur einen Satz.
Rückbau ist ein `git revert` je Commit.

T0, dann T1+§4 in einen Commit, §5 in einen zweiten, §6 mit dem Versionssprung am Ende. Kein Push, kein
Rollout, keine Installation in ein Profil.

---

## 9. Antwort auf die Reviews

| ID | Stand | Stelle |
|---|---|---|
| v1 B1 | behoben | §4 D1, §6 Punkt 2 |
| v1 B2 | behoben, Tabellenzeilen getrennt (v2 N5) | §4 D3, 14 Zeilen |
| v1 B3 | behoben, `ls-tree`-Präfix und reguläre Datei ergänzt | §4 D2 |
| v1 B4 | behoben auf Planebene | §7 |
| v1 B5 | behoben: beide Fixture-Fälle | §6 Punkt 3 a und b |
| v2 B6 | in v3 bis v6 versucht, in v7 behoben: Zielinventar für alle drei Gruppen, unverändertes Manifest als Voraussetzung | §3 T1 Schritt 1, §10 |
| v2 B7 | in v3 bis v6 versucht, in v7 behoben: Mengenvergleich in Python statt `comm` über Zeilenströme | §6 Punkt 2, §10 |
| v2 B8 | behoben: Binder-Aufruf und `init`-Quelle | §5 |
| v2 N1–N4 | behoben | §1, §5 |
| v2 N5 | behoben: 14 Modulzeilen | §4 D3 |
| v2 N6 | behoben: T0 trennt die lokale `HERMES.md`-Änderung; T0 räumt keine ungetrackten Dateien auf | §3 T0 |
| v3 B6 | in v4 versucht, in v5 behoben: jede Erzeugungsstufe meldet ihren Fehler (`INVENTARFEHLER`, Exit `2`); Probe 90/0/`0`, Gegenproben `2` und `1` | §3 T1 Schritt 1 |
| v3 B7 | in v4 versucht, in v5 behoben: Manifeststruktur vor dem Vergleich geprüft, rechte Datei ohne verdeckenden `echo` erzeugt, Exit `0` nur bei `Paketmenge exakt`, Abweichung `1` | §6 Punkt 2 |
| v4 B6 | in v5 und v6 versucht, in v7 behoben: Prüfskript statt Shell-Kette | §3 T1 Schritt 1, §10 |
| v4 B7 | in v5 und v6 versucht, in v7 behoben: `json.loads` lehnt Mehrfachdokumente ab | §6 Punkt 2, §10 |
| v5 B6 | in v6 versucht, in v7 behoben: Manifest muss gegenüber HEAD unverändert sein, Struktur und Eindeutigkeit geprüft | §10 |
| v5 B7 | behoben: genau ein JSON-Dokument verlangt (`json.loads`) | §10 |
| v6 B6 | behoben: erwartete Ziele stammen aus der geprüften Liste, nicht aus einer Zählung derselben Datei | §10 |
| v6 B9 | behoben: Steuerzeichen im Pfad werden als `MANIFESTFEHLER` abgewiesen | §10 |
| v7 B6 | behoben: `BASE`-Blob statt der Datei unter Prüfung, Ziele aus der freigegebenen Liste | §10 |
| v7 B10 | behoben: Namen NUL-getrennt, Vorfahren geprüft, `cat-file -e` erkennt Bäume, `./`-Pfade abgewiesen | §10 |
| v7 B11 | behoben: Abgleich gegen die freigegebene Liste, Git-Modi `100644`/`100755`, Symlink abgewiesen | §10 |
| v7 B12 | behoben: doppelte JSON-Schlüssel, `NaN`/`Infinity` und Dekodierfehler → `MANIFESTFEHLER` | §10 |
| v8 B10 | behoben: jeder Vorfahr, der ein Symlink ist, blockiert — unabhängig vom Ziel | §3 T1, §10 |
| v8 B11 | behoben: `package-set` prüft zusätzlich Arbeitsbaum gegen Commit und reguläre Dateien | §6 Punkt 2, §10 |
| v8 B13 | behoben: Beurteilung aus `git ls-tree HEAD`, nicht aus Index und Arbeitsbaum gemischt | §6 Punkt 2, §10 |
| v9 B11 | behoben: Bytes jeder erwarteten Datei gegen den Commit-Blob, Lesefehler → Exit `2` | §6 Punkt 2, §10 |
| v9 B14 | behoben: Zugriffsfehler → `NICHT PRUEFBAR`, Exit `2`; nur Nichtvorhandensein gilt als frei | §3 T1, §10 |
| v9 N | behoben: `GIT_OPTIONAL_LOCKS=0`, `--untracked-files=all`; Index bleibt unverändert | §10 |
| v10 B15 | behoben: ein vollständiger Baumauszug, jede Git-Warnung → `GITWARNUNG`, Exit `2` | §3 T1, §10 |
| v10 B16 | behoben: dieselbe Warnungsregel schließt das Gate bei unlesbarem Verzeichnis | §6 Punkt 2, §10 |
| v10 N | behoben: Ausführungsbit gegen den Commit, unabhängig von `core.fileMode` | §6 Punkt 2, §10 |
| v11 B17 | behoben: jede Quelle wird als Blob gelesen, Lesefehler → Exit `2` | §3 T1, §10 |
| v11 B18 | behoben: Arbeitsbaummenge per `os.walk`, nicht über `git status`; Index inhaltlich gegen Commit | §6 Punkt 2, §10 |
| v4/v5/v6 N1–N2 | aufgenommen: Erfolgsfall heißt `Paketmenge exakt`, Historientabelle angeglichen | Kopf, §6, §9 |
---

## 10. Prüfskript `dev/layout_check.py`

Wird in T1 angelegt, bleibt in der Werkstatt und ist nicht Teil des Pakets. Es schreibt nichts und kennt zwei
Aufrufe: `collisions` (vor dem Umzug, §3) und `package-set` (nach Umzug und Commit, §6). `BASE` ist der
freigegebene Bezugsstand; die erwartete Paketliste stammt aus dessen Manifest, nie aus der Datei, die gerade
geprüft wird. T1 legt `dev/` vorher als echtes Verzeichnis an; das Skript bleibt darin und ist selbst kein Ziel.

**Grenze des Gates.** Es prüft Irrtümer beim Umzug, nicht einen Akteur, der die Git-Historie umschreibt
(`git replace`, geänderte `BASE`) oder die Arbeitskopie nach dem Gate verändert. Eine solche Manipulation ist
kein Betriebsfall, sondern ein Vorfall. Ignorierte Dateien (etwa `__pycache__`) und leere Verzeichnisse sind
kein Teil der Kopie und werden nicht geprüft; kopiert wird nach geprüfter Pfadliste, nicht als Verzeichnisbaum.

```python
#!/usr/bin/env python3
"""Read-only gate for the 8.0.0 layout move.

    python3 dev/layout_check.py collisions     # before the first git mv
    python3 dev/layout_check.py package-set    # after the move and the local commit

The expected inventory comes from the approved base commit, not from the file under test.
Exit 0 = gate passed, 1 = finding, 2 = check error. No file is written.
"""
import json
import os
import posixpath
import stat
import subprocess
import sys
from pathlib import Path
from typing import NoReturn

BASE = "5c2334e"
WORKSHOP = ("references/cac-authoring.md", "references/development-verification.md")
REGULAR = {"100644", "100755"}
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0")


def fail(code: int, message: str) -> NoReturn:
    print(message)
    raise SystemExit(code)


def git(*args: str) -> bytes:
    """Nur ein Lauf ohne Warnung ist ein Befund wert.

    Git meldet unlesbare Verzeichnisse und Objekte auf stderr, mit Exit 0 und leerem
    stdout. Wer stderr wegwirft, verwechselt „nicht feststellbar" mit „nichts da".
    """
    result = subprocess.run(["git", *args], capture_output=True, env=ENV)
    if result.returncode != 0:
        fail(2, "GITFEHLER " + " ".join(args))
    if result.stderr.strip():
        fail(2, "GITWARNUNG " + " ".join(args) + ": " + result.stderr.decode("utf-8", "replace").strip()[:200])
    return result.stdout


def decode(raw: bytes, source: str) -> str:
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail(2, f"MANIFESTFEHLER {source}")


def entries_of(text: str, source: str) -> list[str]:
    def no_duplicate_keys(pairs):
        keys = [key for key, _ in pairs]
        if len(set(keys)) != len(keys):
            fail(2, f"MANIFESTFEHLER {source}")
        return dict(pairs)

    def no_constants(_):
        fail(2, f"MANIFESTFEHLER {source}")

    try:
        data = json.loads(text, object_pairs_hook=no_duplicate_keys, parse_constant=no_constants)
    except json.JSONDecodeError:
        fail(2, f"MANIFESTFEHLER {source}")
    if not isinstance(data, dict):
        fail(2, f"MANIFESTFEHLER {source}")
    files = data.get("files")
    if not isinstance(files, list) or not files:
        fail(2, f"MANIFESTFEHLER {source}")
    result = []
    for entry in files:
        if not isinstance(entry, str) or not entry:
            fail(2, f"MANIFESTFEHLER {source}")
        if any(ord(char) < 32 or char == "\x7f" for char in entry):
            fail(2, f"MANIFESTFEHLER {source}")
        if entry.startswith("/") or posixpath.normpath(entry) != entry or ".." in entry.split("/"):
            fail(2, f"MANIFESTFEHLER {source}")
        result.append(entry)
    if len(set(result)) != len(result):
        fail(2, f"DOPPELTER EINTRAG {source}")
    return result


def read_manifest(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        fail(2, f"MANIFESTFEHLER {path}")


def base_text() -> str:
    return decode(git("show", f"{BASE}:manifest.json"), f"{BASE}:manifest.json")


def base_entries() -> list[str]:
    return entries_of(base_text(), f"{BASE}:manifest.json")


def approved() -> list[str]:
    return [entry for entry in base_entries() if entry not in WORKSHOP]


def tracked(*args: str) -> list[str]:
    out = git("ls-files", "-z", *args)
    return [decode(item, "ls-files") for item in out.split(b"\0") if item]


def head_entries() -> dict[str, tuple[str, str]]:
    """Vollständiger Baumauszug von HEAD: Pfad → (Modus, Blob-Sha).

    Ein einzelner Abfrageaufruf je Ziel kann einen Lesefehler nicht von einem fehlenden
    Pfad unterscheiden; ein gescheiterter Auszug fällt ganz aus.
    """
    result: dict[str, tuple[str, str]] = {}
    for record in git("ls-tree", "-r", "-t", "-z", "HEAD").split(b"\0"):
        if not record:
            continue
        meta, path = record.split(b"\t", 1)
        mode, _, sha = meta.split(b" ")
        result[decode(path, "ls-tree")] = (mode.decode(), sha.decode())
    if not result:
        fail(2, "LEERER BAUM")
    return result


def readable_blob(head: dict[str, tuple[str, str]], source: str) -> None:
    """Belegte Existenz ist keine belegte Lesbarkeit.

    `ls-tree` listet Bäume, nicht Blattinhalte. Ein unlesbarer Quellblob käme beim
    `git mv` unbemerkt mit in den Commit.
    """
    entry = head.get(source)
    if entry is None:
        fail(2, f"QUELLE NICHT IM COMMIT {source}")
    git("cat-file", "blob", entry[1])


def mode_of(path: Path) -> int | None:
    """lstat-Modus oder None, wenn der Pfad sicher nicht existiert.

    Ein Zugriffsfehler ist ein Prüffehler, kein Freibrief: pathlib liefert bei EACCES
    ``exists() == False``, was wie ein freies Ziel aussieht.
    """
    try:
        return os.lstat(path).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError:
        fail(2, f"NICHT PRUEFBAR {path}")


def bad_ancestors(target: str) -> list[str]:
    found = []
    for parent in Path(target).parents:
        if str(parent) in (".", ""):
            continue
        mode = mode_of(parent)
        if mode is None:
            continue
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            found.append(str(parent))
    return found


def worktree_entries(root: str) -> tuple[list[str], list[str]]:
    """Arbeitsbaum selbst aufstellen, nicht über den Git-Status.

    `git status` verschweigt bei `core.ignoreCase=true` eine zweite Datei, die sich nur
    in der Groß-/Kleinschreibung unterscheidet, und meldet ein nicht auflistbares
    Verzeichnis nur als Warnung. Ein Verzeichnisumbruch muss beides sehen.
    """
    files: list[str] = []
    special: list[str] = []

    def onerror(error: OSError) -> NoReturn:
        fail(2, f"NICHT PRUEFBAR {error.filename}")

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False, onerror=onerror):
        for name in list(dirnames):
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                special.append(os.path.relpath(full, root))
                dirnames.remove(name)
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            mode = mode_of(Path(full))
            if mode is None:
                continue
            if stat.S_ISREG(mode):
                files.append(rel)
            else:
                special.append(rel)
    return sorted(files), sorted(special)


def collisions() -> int:
    if read_manifest(Path("manifest.json")) != base_text():
        fail(2, "MANIFEST GEAENDERT")
    files = approved()
    head = head_entries()

    docs_sources = [name for name in tracked() if name.startswith(("AUFTRAG_", "REVIEW_", "UEBERGABE_", "vortrag/"))]
    dev_sources = ["AGENTS.md", "HERMES.md"] + list(WORKSHOP)
    dev_sources += [name for name in tracked("references") if name.startswith("references/test_") and name.endswith(".py")]

    skill = [f"skill/{entry}" for entry in files] + ["skill/manifest.json"]
    dev = [f"dev/{entry}" for entry in WORKSHOP] + ["dev/AGENTS.md", "dev/HERMES.md"]
    dev += [f"dev/{name}" for name in dev_sources if name.startswith("references/test_")]

    if len(set(skill)) != len(skill):
        fail(2, "SKILL-ZIELE NICHT EINDEUTIG")

    for source in docs_sources + files + dev_sources:
        readable_blob(head, source)

    hits = 0
    for staged in tracked("skill"):
        print(f"KOLLISION(INDEX) {staged}")
        hits += 1

    targets = [f"docs/{name}" for name in docs_sources] + skill + dev
    ancestors: set[str] = set()
    for target in targets:
        if target in head:
            print(f"KOLLISION(HEAD) {target}")
            hits += 1
        if mode_of(Path(target)) is not None:
            print(f"KOLLISION(ARBEITSBAUM) {target}")
            hits += 1
        ancestors.update(bad_ancestors(target))
    for parent in sorted(ancestors):
        print(f"KOLLISION(VORFAHREN) {parent}")
    hits += len(ancestors)

    print(f"Ziele={len(targets)} Treffer={hits}")
    return 1 if hits else 0


def package_set() -> int:
    expected = sorted(approved() + ["manifest.json"])
    head = head_entries()

    committed: dict[str, str] = {}
    for name, (mode, _) in head.items():
        if not name.startswith("skill/"):
            continue
        short = name[len("skill/"):]
        if mode == "040000":
            continue
        if mode not in REGULAR:
            fail(1, f"DATEITYP {short} ({mode})")
        committed[short] = mode
    if not committed:
        fail(2, "LEERER BAUM")

    missing = sorted(set(expected) - set(committed))
    extra = sorted(set(committed) - set(expected))
    for name in missing:
        print(f"FEHLT {name}")
    for name in extra:
        print(f"UEBERZAEHLIG {name}")
    if missing or extra:
        print("ABWEICHUNG")
        return 1

    manifest = entries_of(decode(git("show", "HEAD:skill/manifest.json"), "HEAD:skill/manifest.json"), "HEAD:skill/manifest.json")
    if manifest != approved():
        fail(1, "MANIFEST WEICHT VON DER BASIS AB")

    index: dict[str, tuple[str, str]] = {}
    for record in git("ls-files", "-s", "-z", "--", "skill").split(b"\0"):
        if not record:
            continue
        meta, path = record.split(b"\t", 1)
        mode, sha, _ = meta.split(b" ")
        index[decode(path, "ls-files")[len("skill/"):]] = (mode.decode(), sha.decode())
    hits = 0
    for name in sorted(set(index) | set(committed)):
        if index.get(name) != (committed.get(name), head.get(f"skill/{name}", ("", ""))[1]):
            print(f"INDEX WEICHT VOM COMMIT AB {name}")
            hits += 1

    present, special = worktree_entries("skill")
    for name in special:
        print(f"KEINE REGULAERE DATEI {name}")
        hits += 1
    for name in sorted(set(present) - set(expected)):
        print(f"ZUSATZ IM ARBEITSBAUM {name}")
        hits += 1
    for name in sorted(set(expected) - set(present)):
        print(f"FEHLT IM ARBEITSBAUM {name}")
        hits += 1

    bad: set[str] = set()
    for name in sorted(set(expected) & set(present)):
        path = Path("skill") / name
        try:
            data = path.read_bytes()
        except OSError:
            fail(2, f"NICHT LESBAR {name}")
        if data != git("cat-file", "blob", head[f"skill/{name}"][1]):
            print(f"INHALT WEICHT VOM COMMIT AB {name}")
            hits += 1
        mode = mode_of(path)
        if mode is None or bool(mode & stat.S_IXUSR) != (committed[name] == "100755"):
            print(f"AUSFUEHRBARKEIT WEICHT VOM COMMIT AB {name}")
            hits += 1
        bad.update(bad_ancestors(str(path)))
    for parent in sorted(bad):
        print(f"SYMLINK IM PFAD {parent}")
    hits += len(bad)
    if hits:
        return 1

    print(f"Paketmenge exakt: {len(expected)} Pfade")
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "collisions":
        sys.exit(collisions())
    if mode == "package-set":
        sys.exit(package_set())
    sys.exit("Aufruf: layout_check.py collisions|package-set")
```
