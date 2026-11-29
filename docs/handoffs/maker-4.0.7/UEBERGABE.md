# Übergabe: Maker 4.0.7 fertigstellen

## Auftrag für die neue Sitzung

Max hat die Änderungen am Demo-Abschlussbericht und die anschließende Übernahme von `disposable-demo` 0.2.3 in den Maker entschieden. **Beauftrage einen Subagenten mit den tatsächlichen Änderungen am Planner-Template, am Pin und an den zugehörigen Vertragstests**, nicht nur mit einer Prüfung. Verifiziere anschließend seinen Diff und die Tests. Diese Datei ist der Arbeitsauftrag für die Übergabe, kein Text für `AGENTS.md` oder eine SOUL.

Max hat seine eigene `/home/mariko/.hermes/SOUL.md` bereits geändert; die frühere Klausel „Ziel sagt das Gegenteil: MUST melden; nicht überschreiben.“ steht nicht mehr in § 14. Die vorangegangene Sitzung hatte deshalb auf eine neue Sitzung verwiesen. Die alte Klausel nicht aus dem Verlauf als aktuelle Vorgabe übernehmen. Das Maker-Planner-Template ist hier das **Ziel der Bearbeitung**: Sein alter Wortlaut ist der zu behebende Widerspruch, keine neue Freigabefrage. Vor Änderungen die aktuellen Projektanweisungen, CAC und den Git-Diff lesen; lokale Ausgangsfassung wiederherstellbar halten.

## Vorhandener Stand — nicht neu machen

- **Maker:** `/home/mariko/projects/generic-devteam`, Branch `develop`, HEAD `7a54ebfc39f1e6abe18ba3177b088b8c3154b027` bei der Übergabe. Bereits lokal geändert: `SKILL.md` und `manifest.json` auf Maker **4.0.7**; `skills/build-evidence/SKILL.md` auf **0.1.1** plus Test in `references/test_build_evidence.py`. Diese Änderungen erhalten. Der Build-Evidence-Nachweis gilt nur, wenn die Abnahme von einer geänderten, einzeln bind-gemounteten Konfigurationsdatei abhängt: die im laufenden Container sichtbaren Bytes gegen die erwartete Fassung prüfen, ohne Geheimnisse auszugeben; Host-Digest oder Reload allein genügen nicht.
- **Upstream:** `/home/mariko/projects/demo_and_dev/disposable-demo`, **0.2.3**, Commit `cf54329d16c809f794de23d8652220b067aa24b1`. Max hat den Push gemeldet; damals wurde der Remote-Stand bestätigt. Hier zeigen lokales `develop` und `origin/develop` auf diesen SHA, der neue Skilltext wurde aus dem Commit gelesen. Erneutes `ls-remote` scheiterte in dieser Sitzung an SSH-Authentifizierung (`Permission denied (publickey)`); keine Änderung an SSH vornehmen. Upstream weder erneut bearbeiten noch pushen. Enthalten: Validierung der gewählten Passwortregel in isolierter Fixture vor der Erstprovisionierung sowie der neue Vertrag für den Abschlussbericht. Zuvor liefen alle 37 Pakettests grün.
- **Tests vor den offenen Änderungen:** Build-Evidence- und Render-Tests grün. Der gebündelte Maker-Testlauf lief ins Timeout. Das separat ausgeführte Modul `test_update_team` bestand alle 88 Tests ohne Skip (`Ran 88 tests in 418.078s`, `OK`, `EXIT=0`; Log: `/home/mariko/.hermes/cache/scratch/module_run.log`). Das Ergebnis gilt für den bisherigen Arbeitsstand, nicht für den noch ausstehenden Planner- und Pin-Diff.
- **Pin-Inventar geprüft:** Beide Commits liefern dieselben 14 manifestgewählten Pfade und Dateimodi; `scripts/demo.sh` bleibt ausführbar (`100755`). Inhaltlich geändert sind nur `SKILL.md`, `README.md`, `references/install.md` und `templates/AGENTS.md`. Der Subagent hat geprüft; die Umsetzung bleibt der Auftrag dieser Übergabe.

## Offene Änderungen — gemeinsam liefern

### 1. Planner: Projektkanal statt lokaler Sonderroute

Ziel: `templates/roles/planner.SOUL.md.template:98`, Abschlussreport-Bullet. Ersetze den alten Block ab `**Direct owner handover for this team only:**` bis einschließlich der Fehlerbehandlung zur nicht lesbaren Kontodatei. Die Sonderroute (Kunden-DM, bestätigter Owner-only-Kontext, private-editor-only, angebliches Chatverbot im Upstream) entfällt. Formuliere die Zielregel direkt und verankere die Kanalwahl im bestehenden Abschlussreport-Bullet, sodass der Versand nicht zusätzlich in die DM erfolgt.

Einsetzbarer englischer Text für den Demo-Teil, am aktuellen Absatz einzupassen:

> Send the demo completion report to the configured Mattermost project channel. For a demo with user accounts, include one row per intended demo user with username, role, and effective provisioned password. For Keycloak read the intended entries from `<project>/demo/.runtime/accounts.json`; for other authentication use the account record linked by the Coder on the card. Use the provisioned values, not guesses from current settings; a file pointer does not replace them. Exclude tokens, bootstrap and service credentials, and non-demo accounts. Keep passwords off cards and out of logs, command arguments, and review evidence. If an effective password is unavailable or the record is unreadable from your execution context, report the blocked handover without claiming completion or widening permissions.

Die Pflicht gilt ausschließlich für vorgesehene Wegwerf-Demo-Konten im Abschlussbericht. Kein zusätzlicher Empfängercheck, keine Suche nach einer DM, keine Einstufung des Kanals oder Berichts als „privat“. Der Bericht enthält weiterhin den geprüften Commit, die verifizierte Browser-URL, bei Bedarf den konkreten SSH-Local-Forward-Befehl, die Aussage der Demodaten, ungeprüften Clientzugang und nicht demonstrierbare Kriterien. Bestehende Regeln zu Planabweichungen, Testgrenzen, Publikation und Retro beibehalten. Keine Zugangsdaten in diese Übergabe, Tests oder Diffs aufnehmen; keinen Report versenden und keine Demo starten.

### 2. Maker-Pin auf den veröffentlichten Stand ziehen

`444ef54beba5f6a9b177d73a58b1980af83a68d4` (0.2.2) → `cf54329d16c809f794de23d8652220b067aa24b1` (0.2.3). Alle aktuell belegten Fundstellen des alten SHA gemeinsam umstellen: `manifest.json:456`, `references/integrations.md:132`, `README.md:141`, `NOTICE.md:29`, `references/test_dev_environment.py:12`. Versionsangabe bei `NOTICE.md` samt Herkunft aktualisieren; Aussagen zu Lizenz und Weitergabe an der neuen Revision prüfen, keine Lizenzrechte unterstellen. Die im Manifest ausgewählten `subpaths` und deren Dateimodi an der neuen Revision verifizieren; Paketumfang nur ändern, wenn der neue Stand dies tatsächlich erfordert. Historische Dokumente unverändert lassen. Installation aus dem exakten Commit, nicht aus Branch-Tip, Working Copy oder Kopie. Referenz: Maker-Skill `references/upstream-pin-delivery.md`.

### 3. Vertragstest nachziehen und abnehmen

`references/test_dev_environment.py:263–277` verlangt den alten Planner-Block ausdrücklich. Ersetze diese Assertions durch den neuen Vertrag: konfigurierter Projektkanal, Pflichtfelder und Quellen, Ausschlüsse, blockierte Übergabe bei fehlenden effektiven Werten. Sichere gegen die Rückkehr der alten Sonderroute ab. Suche weitere operative Träger und Tests der alten Klausel; unverwandte Coder-, Reviewer-, Docker- und Launcher-Regeln beibehalten.

Prüfe den vollständigen Maker-Diff einschließlich der bereits vorhandenen 4.0.7-Arbeit. `git diff --check`, Vertragstest `references/test_dev_environment.py`, Render- und Build-Evidence-Tests ausführen. Die Updater-Tests am finalen Diff separat mit ausreichendem Zeitlimit ausführen. Den neuen SHA, die aus ihm bezogenen Dateien und ihre Modi prüfen. Status von Review, Tests und Git getrennt berichten. Der Maker war bei dieser Übergabe nicht committet oder gepusht. Keine Veröffentlichung durch den Subagenten; Max pusht selbst.

## Nicht Teil dieses Auftrags

Kein SG1-Rollout, keine Änderung an aktiven Planner-SOULs oder anderen Profilen. Der frühere SG1-Vorschlag `6c09b16b754e471e87ac9238d38213dd` zielte auf Maker 4.0.6, nicht auf den hier vorbereiteten Stand; aus ihm keinen erfolgten Rollout ableiten. Die früher besprochenen Build-Launcher-Korrekturen nicht erneut anstoßen und keine zusätzlichen Docker-Checks einführen.
