CHANGES_REQUESTED

Maker-Entwicklung · Plan: `docs/PLAN_9.0.0_Maker-Entschlackung_v6.md` · SHA-256: `057ea3c6f5be4a47e519ddf5308d8371acc0b99781bc8264ca25c1824c4f20fe` · Bezugsstand: `f04eca4` · Prüferin: Fujiko.

## 0 — Urteil

**Maker-Entwicklung:** Der Schnitt bleibt auf eine Werkstattmethode samt `checkout`-Zweig begrenzt; die acht Recovery-Tests und die Prüfung der Textobergrenze bleiben. **Maker-Betrieb:** Profilanlage, Skill-Auslieferung, native Settings und Update-Abgleich samt Entscheidung über lokale Zusätze bleiben unverändert. **Maker-Entwicklung:** Keine Umsetzungsfreigabe: §9 lässt eine nicht beauftragte Planfassung mit passendem Namen und eine nicht ignorierte ungetrackte Datei unter `skill/` passieren. **Maker-Entwicklung:** §§1–13 sind eindeutig und lückenlos; alle 28 `§n`-Verweise einschließlich `Review disposition` wurden gegen ihre Ziele und gegebenenfalls gegen den genannten Schritt oder Entscheidungspunkt geprüft und stimmen (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:10–243`).

## Urteil je Befund

| ID | Urteil | Planstelle und Nachweis |
|---|---|---|
| B1 | erledigt | **Maker-Entwicklung:** §3 I1 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:48–55`); Vorrundenurteil unverändert übernommen. |
| B2 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 I2 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:57–63`); Vorrundenurteil unverändert übernommen. |
| B3 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 I3, §11 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:65–68,191–192`); Vorrundenurteil unverändert übernommen. |
| B4 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 U1/U2 und §11 Companion (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:70–83,185–189`); Vorrundenurteil unverändert übernommen. |
| B5 | erledigt | **Maker-Entwicklung:** §6 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:125`); Vorrundenurteil unverändert übernommen. |
| B6 | erledigt | **Maker-Entwicklung:** §5, §6 und §13 Punkt 3 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:106–109,132,214`); Vorrundenurteil unverändert übernommen. |
| B7 | erledigt | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:169,171`): Bytegleichheit und Git-Dateimodus entscheiden; die Hunkzahl ist ausdrücklich kein Kriterium. Die Fehlerspalte nennt null Skips und `OK` ohne `skipped=1`; der zulässige Skip ist weiter eindeutig (`dev/references/test_triage_recovery.py:113–122`). Kein Suite-Lauf in diesem Review. |
| B8 | erledigt | **Maker-Entwicklung:** §12 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:200–204`); die geänderte Paketzeile in §9 (`:173`) hält `8.0.0` fest. Vorrundenurteil übernommen. |
| B9 | erledigt | **Maker-Entwicklung:** §6 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:130`); Vorrundenurteil unverändert übernommen. |
| B10 | teilweise | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:168–173`): Sollinhalt, Dateimodus, Index und ignorierte Pfade unter `dev/` und `skill/` sind gebunden. Die Pfadmenge ist nicht abschließend geprüft: weitere passende Dokumentnamen (B15) und nicht ignorierte ungetrackte Paketpfade (B17) können passieren. |
| B11 | erledigt | **Maker-Betrieb:** §3 U1/U2 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:70–83`); Vorrundenurteil unverändert übernommen. |
| B12 | erledigt | **Maker-Entwicklung:** §10 und §13 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:175–181,206–218`); Vorrundenurteil unverändert übernommen. |
| B13 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §5 und §6 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:99–101,125`); Vorrundenurteil unverändert übernommen. |
| B14 | erledigt | **Maker-Entwicklung:** §5 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:103–111`); Vorrundenurteil unverändert übernommen. |
| B15 | teilweise | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:168`): Die `docs/`-Fehlbedingung ist auf zusätzliche ungetrackte Pfade außerhalb des Schemas begrenzt; unveränderte getrackte Dokumente fallen nicht darunter. Die Zahl ist kein Kriterium: 16 oder 17 passende Verfahrensdateien wären zulässig, ebenso der tatsächlich beobachtete Bestand von 18 (6 Aufträge, 6 Pläne, 5 Berichte, 1 Übergabe) und der beauftragte 19. Pfad `docs/REVIEW_9.0.0_Maker-Entschlackung_v6.md` (`docs/AUFTRAG_9.0.0_Maker-Entschlackung_v6.md:118`; vor Ablage nicht vorhanden). `docs/notes.md` passt nicht, ein nicht beauftragter `docs/PLAN_9.0.0_Maker-Entschlackung_v7.md` aber schon: Mit einem gewöhnlichen zusätzlichen Entwurf vor der Abnahme bliebe das Gate grün. Nur die konkreten Verfahrenspfade und den beauftragten Bericht ausnehmen, nicht beliebige Versionsnummern. |
| B16 | erledigt | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:173`): `git ls-files --others --ignored --exclude-standard -- dev/ skill/` deckt ignorierte ungetrackte Pfade in beiden Bäumen ab. Am beobachteten Stand `f04eca4`: Exit `0`, leere Ausgabe; der Ausgangsbestand von null ist belegt. |
| N1 | erledigt | **Maker-Entwicklung:** §4 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:87–89`); Vorrundenurteil übernommen, §9 (`:171`) bleibt eine Sollvorgabe. |
| N2 | erledigt | **Maker-Entwicklung:** Kopf (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:3–13`): Bezugscommit, Vorgänger und Entwurfsstatus bleiben getrennt. Hashes beider Fassungen und aller fünf Vorberichte stimmen mit dem Auftrag überein. |
| N3 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §5 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:106–109`); Vorrundenurteil unverändert übernommen. |
| N4 | erledigt | **Maker-Entwicklung:** §7 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:141–146`) nennt alle drei Verluste: Existenz der Werkstattregel, physische Abwesenheit unter `skill/references/` im Quellbaum und Prüfung der vier Werkstattverweise (`dev/references/test_render_reasoning.py:36,40–43`). §8 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:159`): `dev/HERMES.md:3` verweist auf die Autorenregel; `skill/README.md:185` enthält den Teilstring `cac-authoring.md`. Der verbleibende Exporttest sucht den Teilstring in der kopierten README, keinen Link und keine feste Zeile (`dev/references/test_render_reasoning.py:37,48–56`). |

## B17 — Nicht ignorierte ungetrackte Paketpfade bleiben ungeprüft

**Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v6.md:168,173`) prüft den getrackten Diff und Index, ungetrackte Verfahrens- und Werkstattpfade sowie ignorierte ungetrackte Pfade unter `dev/` und `skill/`. Eine gewöhnliche, nicht ignorierte Datei wie `skill/references/local-notes.md`, vor der Abnahme abgelegt und nicht gestagt, fällt unter keine dieser Prüfungen; sie ändert auch weder Manifest noch Zahl der getrackten Paketpfade. Das Gegenbeispiel ist statisch: Die Datei wurde nicht angelegt; am echten Ausgangsbestand listet `git ls-files --others --exclude-standard` die ungetrackten Verfahrenspfade, während `git diff --name-status f04eca4` sie nicht meldet. §9 muss die vollständige Menge nicht ignorierter ungetrackter Repository-Pfade prüfen und außer den konkreten Verfahrenspfaden aus B15 keinen Zusatz zulassen; die Prüfung ignorierter Pfade aus B16 bleibt davon getrennt.

**Maker-Betrieb:** Ein nicht manifestierter Pfad wird nach der bestehenden Kopierregel nicht ausgeliefert (`skill/README.md:51–53`); B17 betrifft allein die Pfadabnahme der Maker-Entwicklung.

## Grenzen der Prüfung

**Maker-Entwicklung:** Statischer Delta- und Vertragsreview v5 → v6 gegen Auftrag, Vorberichte und `f04eca4`; der getrackte Diff war leer, der Index unverändert. Unveränderte Abschnitte und erledigte Befunde wurden nicht erneut bewertet, außer an Schnittstellen zum Delta und bei Querverweisen. Die Abnahme erfasst laut §11 keine späteren Schreibvorgänge, umgeschriebene Historie oder nur im Bericht erkennbare Laufursachen; die beiden Pfadlücken brauchen keine dieser Voraussetzungen. Keine Tests ausgeführt, keine Implementierung geschrieben, kein Commit, Push, Kanban-, Profil- oder Memory-Schreibzugriff; einzige neue Datei ist dieser Bericht.

**Maker-Betrieb:** Kein Team eingerichtet oder aktualisiert und kein nativer Readback durchgeführt.
