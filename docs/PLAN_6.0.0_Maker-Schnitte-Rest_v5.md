# Plan 6.0.0: Der Maker prüft nur, was ein Betreiber wissen muss

> **Warnhinweis — Entscheidungsvorlage, keine Ausführung.**
> Dieser Plan schlägt Änderungen am Maker selbst vor. Er ändert nichts an laufenden Teams, Profilen,
> Skills, Settings oder Erlaubnissen. Umsetzung erst nach ausdrücklicher Freigabe; jeder Schnitt ist ein
> eigener Commit mit eigenem Versionssprung. Zitierte Stellen sind gegen HEAD `13f564d` geprüft;
> Zeilennummern verschieben sich mit der Umsetzung und sind dann über den zitierten Wortlaut zu finden.

**Ziel des Schnitts (wörtlich, Max am 5. Dezember 2026):**

> ziel unseres neuen plans ist: den maker entschlacken von allen unnötigen tests, die über ein
> "installiere das" hinausgehen. maker soll 3 profile anlegen, die nötigen skills installieren und die
> nötigen settings machen. bei update, abgleich mit den templates und upstream skills, eigen
> hinzugefügtes prüfen ob erhalten werden soll oder nicht.

**Maßstab (wörtlich, Max am 6. Dezember 2026):**

> die zeitmessungen sind für mich irrelevant. die referenz auf 4-5 minuten kannst du vergessen. verwende
> weniger zeit darin die zeit zu messen mehr darin das ziel zu erreichen. nachweis ist nicht "nun nur noch
> 1minute!" sondern dass der maker viel schlanker ist, und nur noch sinnvolle dinge getestet werden und
> das in einem testlauf.

> mir ist egal ob der code 200 zeilen oder 20000 hat. der maker soll ein devteam installieren. er soll die
> settings setzen, skills usw. und enden mit 3 profilen, die wie vorgesehen arbeiten sollten. er soll
> nicht prüfen "wenn ich in die soul schreibe hubbabubba, steht dann da auch hubbabubba?". er soll nicht
> prüfen "wenn ich den skill A installiere, ist dann der skill A installiert? oder vielleicht doch eher B?".

**Arbeitsgrundlage:** `schlank`, HEAD `13f564d`, Maker 6.0.0, lokal, nicht gepusht.
**Zitierweise:** Kurzverweise `:N` beziehen sich auf die Datei, die im selben Absatz davor genannt ist.

**Beantwortet:** `REVIEW_6.0.0_Maker-Schnitte-Rest_v1.md` (CHANGES_REQUESTED) und
`REVIEW_6.0.0_Maker-Schnitte-Rest_v2.md` (APPROVED). Zuordnung in der Dispositionstabelle am Ende.
**Gegenüber v3:** alle Messkapitel gestrichen — keine Umfangstabellen, keine Zielzahlen, keine
Byte-Vergleiche. Inhaltlich unverändert sind die drei Schnitte, die Regel, welcher Test fallen darf, und
die Risikoaussage.

---

## 1. Die Regel: was ist hier ein sinnvoller Test

Ein Test am Maker ist sinnvoll, wenn sein Rotwerden bedeutet: ein gebautes Team arbeitet nicht mehr.
Ein Test ist nicht sinnvoll, wenn er nur zeigt, dass der Maker geschrieben hat, was er schreiben wollte.

Daraus bleiben genau drei Fragen:

1. **Kommt ein Team heraus?** Drei Profile, Rollen gebunden, Skills installiert und ladbar, Settings gesetzt.
2. **Arbeitet es?** Ausprobiert beim Aufsetzen, nicht in der Suite.
3. **Bleibt es beim Update heil?** Datei unverändert, lokal geändert, zusätzlich, fehlt — und die
   Entscheidung, Eigenes zu behalten.

Alles, was keine dieser drei Fragen beantwortet, fällt samt Hilfsapparatur.

**Was fällt.** Der Satz wird aus dem gerenderten Rollentext zurückgelesen, obwohl er aus dem Template
stammt (`references/test_render_reasoning.py:260`). Der Satz wird gegen das Dokument geprüft, aus dem er
gelesen wurde (`:322-327`, `:353-361`, `:376-383`, `:385-390`). Der gerenderte Text wird auf Bytes und
Zeilen festgenagelt (`:264-265`). Klausellisten prüfen Satzfragmente (`:353-358`, `:376-383`). Und die
Prüfmethode `check_agent_only_language` (`:329-331`) hat keinen Aufrufer — sie prüft heute nichts und fällt
ersatzlos; ihre Sätze stehen ohnehin in `templates/team-codex-AGENTS.md:3` und
`templates/roles/reviewer.SOUL.md.template:118`.

**Was bleibt.** Immer dann, wenn die geprüfte Datei nicht die Quelle ist:

- **Manifest und Existenz.** `check_source_contract` prüft Pfade, Dateiexistenz und Namensnennungen, keine
  Sätze (`references/test_render_reasoning.py:27-37`).
- **Substitution.** Ein Lauf gegen die reine Ersetzung derselben Quelle: Nicht-Platzhalter-Bytes bleiben
  (`:267-273`), Platzhalter sind vollständig ersetzt.
- **Kreuzprüfung zwischen zwei Artefakten.** Das Wartefenster aus `references/setup.md` ist genau einmal
  gesetzt (`:243-244`), jeder Manifest-Setting-Wert steht als exakte `config set`-Zeile in `setup.md`
  (`:253`), und der gerenderte Rollentext trägt genau dieses Fenster (`:259`). Diese drei prüfen nicht, ob
  der Maker geschrieben hat, was er wollte, sondern ob zwei Dinge auseinanderlaufen. Ohne `:259` vermittelt
  nichts mehr zwischen dem Profilwert und dem Literal `timeout=14400` in
  `templates/roles/coder.SOUL.md.template:40` und `templates/roles/reviewer.SOUL.md.template:9`; dass es
  schiefgeht, hält der Test selbst fest (`:236-240`, Lauf 10).
- **Anker.** Anchor-ID, Manifest-Pfad, Loader-Verweis in `SKILL.md`.
- **Updater-Zustände.** Die vier Zustände mit Erhalt-Entscheidung und Rollback.

**Was der Maker nicht mehr prüft.** Dass Skill A installiert ist, weil er Skill A installiert hat. Dass im
Ziel steht, was er ins Ziel geschrieben hat. Beides ist eine zweite Kopie des Sollzustands — sie kostet
Pflege und findet nichts.

---

## 2. S1 — Wortlaut- und Format-Pins aus den Tests (6.1.0)

**Umfang in Worten.** Alle Zusicherungen, deren Haystack der Text ist, den der Maker selbst geschrieben
hat: Rollentexte, Rezepte, Skills, Manifest-Pfade im gerenderten Ergebnis. Dazu zwei Klausellisten und die
zwei Format-Pins.

**Nicht dazu gehören** die Kreuzprüfungen zwischen zwei Artefakten (`references/test_render_reasoning.py:243-244`,
`:253`, `:259` — siehe §1) und die Fixture-, Record-, Fehler- und Kettenprüfungen:
`references/test_update_team.py:166`, `:1180`, `:1340`, `:1343`, `:1344`, `:1363`, `:1826`, `:2160`,
`:2167`, `:2282`, `:2315`, `:2369` sowie `references/test_build_evidence.py:177`, `:182`, `:188`. Sie
bleiben unverändert.

**Delta-Pflicht.** Jede gestrichene Prüfung steht im Commit als Zeile: Datei, Stelle, was sie geprüft hat,
warum sie weg ist. Hat sie inhaltlich etwas getragen, nennt die Zeile den Ersatz; gibt es keinen, steht
das da. Eine Prüfung ohne Anker und ohne Ersatz fällt ausdrücklich ersatzlos.

**Was danach weiterhin bricht:** ein Renderer, der einen Absatz verliert, einen Platzhalter stehen lässt,
ein Feld nicht ersetzt, Rollen in falscher Reihenfolge zusammensetzt oder eine im Manifest zugesagte Datei
nicht ausliefert. **Was nicht mehr bricht:** eine Umformulierung in `templates/`, `skills/` oder
`references/` — und, der beabsichtigte Preis, auch eine gelöschte Anweisung in `references/setup.md`,
`integrations.md` oder `upstream-sources.md`, solange ihr Anker steht.

**Nachweis.** Ein Lauf: die Suite in einem Aufruf grün. Umformulierungsprobe: je einen Satz in
`templates/roles/planner.SOUL.md.template`, `templates/team-codex-AGENTS.md`, `skills/retro/SKILL.md` und
`references/setup.md` bedeutungsgleich umformulieren — die Suite muss grün bleiben; ein Test, der hier rot
wird, ist noch nicht umgestellt. Feuerprobe: einen Platzhalter aus dem Planner-Template entfernen — die
Render-Tests müssen rot werden, danach zurücknehmen.

**Grenze der Proben.** Umformulierungsprobe und Feuerprobe ändern Rollenvorlagen; dafür gilt die gesonderte Autorisierung aus
`AGENTS.md:12` („Role-template edits and live-team rollout require separate authorization"). Alle Proben
werden vollständig zurückgenommen. Ohne diese Autorisierung entfällt die Rollenvorlage aus der
Umformulierungsprobe.

**Risiko.** Mittel. Es fällt Prüfung weg, die heute Auslieferungstreue bis auf den Satz belegt; der Ersatz
belegt dieselbe Kette strukturell. Die Feuerprobe ist Pflicht, sonst ist der Schnitt ein Ausbau der
Prüfung ohne Ersatz.

---

## 3. S2 — Testmodule nicht mehr ausliefern (7.0.0, Entscheidung nötig)

Ein Team braucht keine Maker-Tests. **Weg A (empfohlen):** die Testmodule bleiben im Repo, stehen nicht
mehr in `manifest.files`; `references/development-verification.md` nennt danach den Maker-Checkout als
Ort der Suite statt der installierten Kopie und wird entsprechend nachgezogen.

**Bestandsteams bleiben unclean, und der Plan sagt das.** Der Updater erreicht diese Dateien nicht:
`removals` arbeitet über `stored`, also über in `installation.json` verwaltete Kopien
(`references/update_team.py:643-679`), und `references/update.md:325` schließt ausdrücklich aus, was der
Maker nicht verwaltet („neither is a file the Maker does not manage"). Das Maker-Paket selbst wird von Hand
nach `skills/generic-devteam/` kopiert (`README.md:58-59`), `desired()` erzeugt nur SOULs und `own_skills`
(`references/update_team.py:320-374`), und `generic-devteam` kommt in `update_team.py` nicht vor. Die
Testdateien bleiben in bestehenden Installationen liegen, bis der Betreiber sie entfernt; der Befehl dafür
steht im Commit und im Bericht. Wer sie automatisch loswerden will, braucht einen eigenen Schnitt, der das
Maker-Paket zur verwalteten Kopie macht — nicht Teil dieses Plans.

**Weg B:** weiter ausliefern. Dann bleibt S1 der einzige Hebel, und die Suite reist mit.

**Nachweis.** `manifest.json` listet keinen Testpfad; eine frische Installation enthält keine Testdatei;
die Suite läuft grün in einem Aufruf. Testarbeit, die der Schnitt auslöst und die im Commit steht:
`references/test_render_reasoning.py:321` verlangt `references/test_retro.py` im Manifest und muss
entfallen; `references/development-verification.md:21`, `:22`, `:29`, `:119`, `skills/retro/README.md:37`
und `AGENTS.md:17` nennen gestrichene Testmodule beziehungsweise den Satz „contract tests pin exact
phrases" und werden nachgezogen.

---

## 4. S3 — Updater-Modul auf die Betreiberfrage (6.2.0)

**Was bleibt.** Die vier Zustände als eine tabellengetriebene Methode: `pristine`, `locally-modified`,
`extra-files`, `absent` × `plan`, `apply`, `rollback`. Dazu Erhalt-Entscheidung, Rollback und die
Codex-/Home-Bindung. Das ist die Betreiberfrage: Was passiert mit einem Team, das vom Soll abweicht?

**Was fällt.** Zusicherungen, die den eigenen Record zurücklesen, Fehlertexte wörtlich vergleichen oder den
Vorschlagstext nachbuchstabieren — dieselbe Selbstauskunft wie in S1, nur im Updater.

**Was ausdrücklich bleibt.** Die Kettenprüfung: `references/test_update_team.py:1340` prüft den Vorschlag,
`:1343` die installierte Datei nach `apply`. Zwei Objekte, keine Doppelung; ohne `:1343` belegt nichts
mehr, dass `apply` geschrieben hat.

**Delta-Pflicht wie in S1.** Jede gestrichene Prüfung mit Datei, Stelle, Gegenstand und Grund im Commit;
wo das Zusammenlegen zweier Methoden eine Prüfung ersetzt, nennt das Delta die übernehmende Methode.

**Kein Zahlenziel.** Wie viele Methoden übrig bleiben, ist kein Erfolgskriterium. Erfolg ist, dass jede
verbliebene Methode eine der drei Fragen beantwortet.

**Nachweis.** Die Zustandstests laufen grün in einem Aufruf; das Delta im Commit ist vollständig.

---

## 5. Was der Plan nicht anfasst

- **Vier der fünf Zielteile bleiben gebaut.** Drei Profile (`references/setup.md:82-95`), Skills
  (`:316-382`), Settings (`:95-127`, Quelle `manifest.json:6`), Update-Abgleich mit Erhalt-Entscheidung
  (`references/update.md:78-125`, `:134-200`). Von deren Tests schneiden S1 und S3.
- **Keine neuen Tests, kein Testgerüst.** Der Plan nimmt weg. Ob ein Team wirklich arbeitet, siehst du
  beim Aufsetzen — dafür kommt hier keine Automatik.
- **Keine laufenden Teams.** Kein Rollout, keine Profile, keine Settings, keine Bestandsbereinigung.
- **Keine redaktionelle Arbeit an der Doku.** Gemeinsame Begriffsketten zwischen Referenzen sind kein
  Fehler und kein Gegenstand dieses Plans.
- **Die Tests der übrigen Module** prüft dieser Plan nicht gegen „nur noch Sinnvolles". Sie bleiben, wie
  sie sind; sie zu durchleuchten wäre ein eigener Schnitt.

---

## 6. Reihenfolge

1. **S1 → 6.1.0.** Wortlaut- und Format-Pins, Delta im Commit, Umformulierungs- und Feuerprobe.
2. **S2 → 7.0.0.** Testmodule raus aus `manifest.files`; die Doku-Verweise nachgezogen.
3. **S3 → 6.2.0.** Updater-Modul auf die Zustandstabelle, Delta im Commit.

Jeder Schnitt: eigener Commit, eigener Versionssprung in `SKILL.md` und `manifest.json`, `HERMES.md` als
Record. Umsetzung erst nach Freigabe.

---

## 7. Offene Entscheidung

**S2, Weg A oder B.** Weg A (empfohlen) nimmt die Testmodule aus der Auslieferung und lässt sie in
bestehenden Teams liegen, bis der Betreiber sie entfernt. Weg B liefert weiter aus; dann bleibt S1 der
einzige Hebel. Ohne Entscheidung gilt Weg A als Vorschlag, nicht als beschlossen.

---

## Review disposition

| ID | Fundstelle | Änderung |
| --- | --- | --- |
| B1 | §1, §2 | Ersatzregel in vier Klassen; Doku-Satzprüfung entfällt, Anker bleiben; Umformulierungs- und Feuerprobe. |
| B2 | §3 | Bereinigung der Bestandsteams aus der Zusage genommen; `removals` als vorhandener Pfad für verwaltete Kopien; Rest und Weg benannt. |
| N1 | §5 | Abdeckung der fünf Zielteile mit Trägerstellen. |
| N2 | §1, §2 | Zählungen entfallen mit den Messkapiteln; Klausellisten und `check_source_contract` als Manifest-Prüfung ohne Satzliste benannt. |
| N3 | §4 | Kein Zahlenziel mehr; die Zustandstabelle ist die Betreiberfrage, nicht der Hebel einer Quote. |
| N4 | §4 | `:1340` und `:1343` bleiben als Vorschlag- und Kettenprüfung. |
| N5 | §3 | `references/test_render_reasoning.py:321`, die vier `development-verification.md`-Stellen, `skills/retro/README.md:37` und `AGENTS.md:17` als Testarbeit benannt. |
| N6 | §4 | Subjekt der Zielmarke entfällt mit der Zielmarke selbst. |
| N7 | §2 | „Ein Lauf" gilt für Abnahme und Apparat; fokussierte Vorläufe zum Entwickeln bleiben Rezept. |
| N8 | §2 | Pfad auf `templates/roles/planner.SOUL.md.template`; Rücknahme und Autorisierung der Proben. |
| N9 | §5 | Duplikat-Messung entfällt; die Aussage bleibt: gemeinsame Begriffsketten sind kein Fehler. |
| N10 | §1, §2 | Kopienzahl entfällt mit dem Messkapitel. |
| N11 | §2 | Alle fünfzehn nicht-doku-prüfenden Zusicherungen mit Stellen benannt; `:1343` als Kettenprüfung eingeordnet. |
| N12 | §4 | Bereichszahlen entfallen mit dem Messkapitel. |
| N13 | §2 | Autorisierung nach `AGENTS.md:12` auf die Rollenvorlagen-Proben begrenzt. |
| B3 | §1, §2 | Kreuzprüfung zwischen zwei Artefakten als eigene bleibende Klasse (`:243-244`, `:253`, `:259`); der Satz aus dem Template nur noch `:260`; „nur S3" → „S1 und S3". |
| N14 | §3 | `references/update.md:325` statt `:326`. |
| N15 | §1 | „zwei Render-Läufe sind identisch" ersetzt durch `:267-273`, Nicht-Platzhalter-Bytes bleiben. |
| N16 | §2 | „Umformulierungsprobe und Feuerprobe" statt „Probe 2 und 3". |
| N17 | §1 | Datei im Absatz genannt; `check_agent_only_language` als aufruferlos benannt und ausdrücklich zum Fallen gestellt. |
| N18 | §5 | „Vier der fünf Zielteile". |
