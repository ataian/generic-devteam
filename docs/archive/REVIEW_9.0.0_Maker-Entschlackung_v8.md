CHANGES_REQUESTED

Maker-Entwicklung · Plan: `docs/PLAN_9.0.0_Maker-Entschlackung_v8.md` · SHA-256: `7f6b334134396492f734c843ea100c3976cc7f72b1556bdd5e0947447506e36e` · Bezugsstand: `f04eca4` · Prüferin: Fujiko

## 0 — Urteil

**Maker-Entwicklung:** Keine Umsetzungsfreigabe: §9 prüft, ob der ungetrackte Bestand gleich bleibt, aber nicht, ob sein Ausgangsbestand beauftragt ist (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170`, B19).
**Maker-Entwicklung:** Am Gate-Wortlaut gilt (a) den erst nach der Umsetzung erscheinenden `docs/PLAN_9.0.0_Maker-Entschlackung_v9.md` ablehnen, (b) die nicht ignorierte ungetrackte `skill/references/local-notes.md` ablehnen, (c) `docs/REVIEW_9.0.0_Maker-Entschlackung_v8.md` durchlassen, wenn er wie im beauftragten Ablauf vor der Umsetzung abgelegt wird und bei der Abnahme noch vorliegt; wäre er erst danach hinzugekommen, würde §9 ihn ablehnen (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170–179`).
**Maker-Entwicklung:** Ein `??`-Pfad nur in der Vorher- oder nur in der Nachher-Menge macht `diff` nicht leer; `M dev/references/test_render_reasoning.py` verfälscht keine der Mengen, weil `grep '^??'` den getrackten Eintrag ausschließt und Git ihn getrennt als Diff meldet (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170`).
**Maker-Entwicklung:** Die Pfadprüfung kommt ohne feste Anzahl aus; die im Rohtext gezeigte Pipeline ist vom Repository-Root ausführbar, für die Nacherfassung ist nur der Zielpfad genannt, und in der gerenderten Tabelle ist die Pipeline nicht wörtlich kopierbar (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:168–170`, N5).
**Maker-Entwicklung:** Die Abschnitte 1–13 sind lückenlos und eindeutig, `Review disposition` folgt unnummeriert, und jeder `§n`-Verweis führt zum gemeinten Abschnitt, gegebenenfalls zum richtigen Schritt oder Entscheidungspunkt (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:12,57,78,103,133–134,179,182,191,196,214–217,226,230,235,237,239,247`).

## Urteil je Befund

| ID | Urteil | Ebene, Planstelle und Nachweis |
|---|---|---|
| B1 | erledigt | **Maker-Entwicklung:** §3 I1 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:50–57`); Vorrundenurteil übernommen. |
| B2 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 I2 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:59–65`); Vorrundenurteil übernommen. |
| B3 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 I3 und §11 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:67–70,193–194`); Vorrundenurteil übernommen. |
| B4 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §3 U1/U2 und §11 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:72–85,187–191`); Vorrundenurteil übernommen. |
| B5 | erledigt | **Maker-Entwicklung:** §6 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:127`); Vorrundenurteil übernommen. |
| B6 | erledigt | **Maker-Entwicklung:** §§5–6 und §13 Punkt 3 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:108–111,134,216`); Vorrundenurteil übernommen. |
| B7 | erledigt | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:171,173`); Vorrundenurteil übernommen. |
| B8 | erledigt | **Maker-Entwicklung:** §§9 und 12 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:175,202–206`); Vorrundenurteil übernommen. |
| B9 | erledigt | **Maker-Entwicklung:** §6 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:132`); Vorrundenurteil übernommen. |
| B10 | teilweise | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170,175`); nicht ignorierte ungetrackte Pfade werden repositoryweit erfasst und in beide Richtungen verglichen, aber nicht abschließend gegen den beauftragten Ausgangsbestand geprüft (B19). |
| B11 | erledigt | **Maker-Betrieb:** §3 U1/U2 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:72–85`); Vorrundenurteil übernommen. |
| B12 | erledigt | **Maker-Entwicklung:** §§10 und 13 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:177–183,208–220`); die Entscheidungen und die Freigabe vor Änderungen bleiben gebunden. |
| B13 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §§5–6 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:101–103,127`); Vorrundenurteil übernommen. |
| B14 | erledigt | **Maker-Entwicklung:** §5 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:105–113`); Vorrundenurteil übernommen. |
| B15 | teilweise | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170,240`); der erst nach der Umsetzung erscheinende Entwurf fällt durch, der beauftragte v8-Bericht im Ausgangsbestand besteht; ein unbestellter Entwurf in beiden Mengen besteht jedoch ebenfalls (B19). |
| B16 | erledigt | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170,175`); die getrennte Prüfung ignorierter Pfade unter `dev/` und `skill/` bleibt erhalten. |
| B17 | erledigt | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170`); `skill/references/local-notes.md` fällt auch dann durch, wenn die Datei in beiden Mengen steht: Sie liegt nicht unter `docs/`. |
| B18 | teilweise | **Maker-Entwicklung:** §9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170,243`); die falsche feste Zahl ist weg, der beauftragte Bestand einschließlich des v8-Berichts kann passieren; die verlangte Bindung an ausdrücklich beauftragte Pfade vor der Abnahme fehlt weiterhin (`docs/REVIEW_9.0.0_Maker-Entschlackung_v7.md:41`, B19). |
| N1 | erledigt | **Maker-Entwicklung:** §§4 und 9 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:89–91,173`); Vorrundenurteil übernommen. |
| N2 | erledigt | **Maker-Entwicklung:** Kopf (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:3–15`); Entwurfsstatus, Vorgänger und Bezugsstand bleiben getrennt; die vorgegebenen Hashes stimmen. |
| N3 | erledigt | **Maker-Entwicklung / Maker-Betrieb:** §5 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:108–111`); Vorrundenurteil übernommen. |
| N4 | erledigt | **Maker-Entwicklung:** §§7–8 (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:143–148,161`); Vorrundenurteil übernommen. |

## B19 — §9 übernimmt den beobachteten Ausgangsbestand ungeprüft als Soll

**Maker-Entwicklung — Gegenbeispiel zum Wortlaut:** Anders als in Fall (a) liegt der nicht beauftragte, nicht ignorierte `docs/PLAN_9.0.0_Maker-Entschlackung_v9.md` schon vor der ersten Erfassung vor und bleibt bis zur Abnahme liegen. Er kommt in beiden Listen vor, liegt unter `docs/` und erscheint weder im getrackten Diff noch im Index. Bei ansonsten korrektem Werkstatt-Diff und grüner Suite meldet §9 damit grün, obwohl der Entwurf nicht zum beauftragten Verfahrensbestand gehört (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:170,240`; `docs/REVIEW_9.0.0_Maker-Entschlackung_v7.md:41`).

**Maker-Entwicklung — erforderlich:** Vor Schritt 1 die beobachtete Menge gegen die freigegebenen exakten Verfahrenspfade einschließlich des v8-Berichts prüfen und diesen Sollbestand für Schritt 2 festhalten. Weitere Berichte nur nach ausdrücklichem Auftrag und Aufnahme des exakten Pfads vor der Abnahme zulassen. Keine feste Anzahl und keine Namensschablone einführen; getrackten Diff, Index und ignorierte Pfade weiter getrennt prüfen.

## N5 — Die Markdown-Tabelle zerlegt den Erfassungsbefehl

**Maker-Entwicklung:** In §9 stehen die drei unmaskierten Shell-Pipes innerhalb einer GFM-Tabellenzeile (`docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:168–170`). GFM wertet sie trotz Backticks als Spaltentrenner. Im Rohtext ist der Vorher-Befehl gültig; die gerenderte Nachweiszelle zeigt ihn nicht vollständig. Beide Erfassungsbefehle außerhalb der Tabelle vollständig und kopierbar angeben, einschließlich des jeweiligen Zielpfads.

## Grenzen der Prüfung

**Maker-Entwicklung:** Statischer Delta- und Vertragsreview v7 → v8 mit lesenden Git-Abfragen am Bezugsstand `f04eca4`. Vor Ablage des Berichts war der getrackte Diff leer, der Index unverändert, und die Statusabfrage mit ignorierten Pfaden meldete nichts unter `dev/` oder `skill/`. Der Statusfilter wurde ohne Dateiumleitung ausgeführt; die Fälle (a)–(c) und B19 wurden aus dem Wortlaut abgeleitet, ohne Beispieldateien anzulegen. Keine Tests ausgeführt, keine Umsetzung; einzige Änderung ist dieser Bericht. B19 setzt weder einen Schreibvorgang nach der Abnahme noch umgeschriebene Historie oder eine nur im Laufbericht erkennbare Fehlerursache voraus (§11, `docs/PLAN_9.0.0_Maker-Entschlackung_v8.md:198–200`).

**Maker-Betrieb:** Kein Team eingerichtet oder aktualisiert und kein nativer Readback durchgeführt.
