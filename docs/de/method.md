# Die Hybride Implementierungshypothese (HIH): Methode

> Übersetzung von [method.md](../method.md). Maßgeblich ist der englische Text.

> Maßgebliche Quelle ist das Buch: *Hepta Management System*, Kapitel 3.23 „Die Hybride Implementierungshypothese: Spezifikation im KI-Zeitalter“ (auf Deutsch; die [englische Ausgabe](../source/3.23-the-hybrid-implementation-hypothesis.md) liegt ebenfalls im Repository). Dieses Dokument fasst die Methode so zusammen, wie `hih-spec`, `hih-kit` und `hih-server` sie umsetzen. Bei Widersprüchen gilt das Kapitel, außer beim Verhältnis zu Spec-Driven Development (siehe unten).
> Verwandte Kapitel: 2.9 VFA-Triade, 3.24 Spec-Driven Development, 5.34 KI in der Verbesserungsschleife, 7.43 KI-verursachte Incidents.

## Problem

Mit KI-Agenten verschiebt sich der Engpass der Softwareentwicklung von der Umsetzung zur Spezifikation. Ein Coding-Agent scheitert vor allem an zwei Stellen:

1. **Mehrdeutige Anforderungen**: Er löst sie mit Annahmen auf. Das Ergebnis ist Code, der technisch korrekt, aber fachlich falsch ist.
2. **Architekturentscheidungen, die nicht im Code stehen**: Er kennt sie nicht, weil er sich am Bestandscode orientiert.

Keine dieser beiden Fehlerquellen verschwindet durch ein größeres Modell oder mehr Rechenzeit. Was fehlt, ist eine geklärte, geprüfte Vorgabe.

## Die HIH

Die HIH ist ein prüfbares Artefakt, das die Anforderung eindeutig macht und mit den relevanten Architekturentscheidungen verbindet, bevor Code geschrieben wird.

- **Hybrid:** Sie vereint die fachliche Spezifikation (Was und Warum) und die technische Spezifikation (Wie) in einem Artefakt.
- **Hypothese:** Ihre Richtigkeit wird nicht vorausgesetzt. Sie wird zweimal geprüft und dabei entweder bestätigt oder widerlegt.

**Die HIH ist eine Änderung, kein Dokument, das gepflegt wird.** Die dauerhafte Spezifikation eines Systems sind sein Code mit den `@hih`-Annotationen (`annotations.md`) und das ADL. Eine HIH beschreibt eine Änderung daran: eine pro Work Item (Ticket, Story, Epic …), geschrieben gegen einen bestimmten Codestand (`base_commit`) und nach Abschluss unveränderlich. Was sie dauerhaft beiträgt, muss am Ende im Code stehen (erwartete Annotationen, Lint-Regel HIH006) oder als ADR im ADL. Diese Festlegung trifft die Implementierung in Kit und Server; das Kapitel spricht allgemeiner vom Project Knowledge Log.

**Inhalt:** geklärte Anforderung samt Akzeptanzkriterien, die dafür wichtigsten Entscheidungen aus dem Architecture Decision Log, die daraus abgeleitete Implementierungsvorgabe (Vorgehen, Schnittstellen, Grenzen), Annahmen und offene Fragen, Falsifikationskriterien und die erwarteten Annotationen im Code (siehe `annotations.md`).

## Zwei Agenten statt einem

| Agent | Verantwortung |
|---|---|
| **Requirements Agent** | klärt das Was und Warum, verankert die ADRs, erzeugt und überarbeitet die HIH |
| **Coding Agent** | setzt die HIH um, generiert und testet Code; **ändert die HIH nie**, sondern stellt Fragen oder beantragt Abweichungen |

Diese Trennung überträgt die Gewaltenteilung der VFA-Triade (Kapitel 2.9) auf die Agenten: Wer entscheidet, *was* gebaut wird, und es zugleich *baut*, verliert das Korrektiv für die wichtigsten Tradeoffs. Ein Allzweck-Agent ist ein Anti-Pattern.

## Vier Phasen, zwei Verifikationsschritte

| Phase | Ergebnis | Beteiligte |
|---|---|---|
| 1 Anforderung | Anforderungs-HIH | Requirements Agent, Stakeholder, optional Entwickler |
| 2 Verifikation der HIH | geprüfte HIH (anpassbar) | Menschen prüfen und passen an: Stakeholder, Entwickler |
| 3 Konzeption und Coding | lauffähige Umsetzung | Coding Agent, Entwickler, Architekt |
| 4 Verifikation der Umsetzung | Freigabe | Stakeholder, Architekt, Entwickler, QA |

Der **erste Verifikationsschritt** ist der ökonomische Hebel: Eine Fehlannahme, die vor dem Coding korrigiert wird, kostet einen Satz, im fertigen Code kostet sie einen Umbau. Der **zweite** prüft das Ergebnis gegen die Hypothese, die Akzeptanzkriterien und die Falsifikationskriterien.

## Zwei Wissensquellen

- **Project Knowledge Log:** verdichtetes Projektwissen, das sich gezielt abrufen lässt, statt bei jeder Anforderung den Code teuer und vollständig zu analysieren. In dieser Implementierung steht das Wissen **inline im Code** (`@hih`-Annotationen, siehe `annotations.md`). Ein Parser baut daraus einen Index; externe Dokumente kommen über RAG hinzu.
- **Architecture Decision Log (ADL):** die versionierten Architecture Decision Records (ADRs) des Projekts. Es ist Eingabe für den Requirements Agent, nicht nur Dokumentation für Menschen. **ADRs sind Entscheidungen von Menschen.** Sie entstehen in einem eigenen Prozess außerhalb des HIH-Workflows (Architekt oder Team, Review, Merge). Dort dürfen Agenten ADRs als Vorschlag anlegen und ändern; verbindlich werden sie erst, wenn ein Mensch sie annimmt (siehe „ADL als Leitplanke“). Innerhalb des HIH-Workflows lesen und befolgen der Requirements Agent und der Coding Agent sie nur. Fehlt für eine Anforderung eine Entscheidung (es gibt dazu noch kein ADR) oder widerspricht die Anforderung einem ADR, hält der Requirements Agent das als offene Frage in der HIH fest, und die HIH wartet auf die Entscheidung der Menschen. Ob ein vorhandenes ADR angenommen ist, ist nie eine offene Frage (siehe „HIHs und ADRs“).

## Lernschleife

Was sich in der Umsetzung bewährt oder nicht bewährt, fließt als neues oder revidiertes ADR, von einem Menschen angenommen, in das ADL zurück. Lessons Learned entstehen in der Retrospektive und aus KI-Fehler-Tickets (Kapitel 5.34). So wird der Coding Agent mit jeder Iteration entscheidungsgestützter gesteuert, ohne dass sein Modell verändert wird.

## HIH und Spec-Driven Development

Die HIH ist eine Alternative zu Spec-Driven Development (SDD): eine andere Lösung für dasselbe Problem. Beide stellen die Spezifikation vor den Code. Der Kernunterschied liegt darin, wie eine Änderung spezifiziert wird:

- **SDD** überarbeitet die Spezifikation als Ganzes. Danach muss neu geprüft werden, wie sie sich zur Implementierung verhält. Dabei werden auch alte Teile der Spezifikation jedes Mal neu interpretiert. Das kann unbeabsichtigte Änderungen verursachen und verbraucht sehr viele Token.
- **Die HIH** spezifiziert direkt, was sich ändern muss. Die Gesamtspezifikation steht größtenteils inline im Code, als Annotationen. Sie bleibt dadurch synchron und muss dem Code nicht erst wieder zugeordnet werden.

| Aspekt | Spec-Driven Development | HIH |
|---|---|---|
| Leitplanken | statische Constitution | dynamisches ADL, aus Lessons Learned gespeist |
| Agenten | meist ein Agent, der der Spec folgt | zwei getrennte Agenten |
| Verifikation | optional | zwei Verifikationsschritte als harte Gates |
| Lernschleife | optional | fester Bestandteil |
| Spezifikation | wird als Ganzes überarbeitet und neu mit dem Code abgeglichen | größtenteils im Code mit seinen Annotationen, Entscheidungen im ADL; die HIH nennt nur die Änderung, pro Work Item, nach Abschluss Historie |

Das gedruckte Buch (v2.5.13) beschreibt die HIH noch als Ergänzung zu SDD. Die Kopie des Kapitels in `docs/source/` enthält die überarbeitete Stelle.

## Statusmaschine (normativ für Kit und Server)

Maschinenlesbar in `rules/status-machine.yaml`, Nachrichten in `rules/messages.yaml`, Revisionen in `rules/revisions.yaml`. Testfälle: `conformance/transitions/`, `conformance/messages/`.

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> in_review: submit
    in_review --> draft: reject (human)
    in_review --> verified: verify (human)
    verified --> implemented: implement
    implemented --> confirmed: accept (human)
    implemented --> falsified: falsify (human)
    implemented --> verified: rework (human)
    verified --> in_review: revise_content
    implemented --> in_review: revise_content
    confirmed --> [*]
    falsified --> [*]: Lesson (+ ADR)
```

| Status | Phase / Board-Spalte | Bearbeitung |
|---|---|---|
| `draft` | 1 Anforderung | direkt (Menschen, Requirements Agent) |
| `in_review` | 2 Verifikation der HIH | direkt durch die Anforderungsseite, Prüfende kommentieren |
| `verified` | 3 Konzeption & Coding | eingefroren, nur per Revision |
| `implemented` | 4 Verifikation der Umsetzung | eingefroren, nur per Revision |
| `confirmed`, `falsified` | Freigegeben | eingefroren, keine Revision; Erkenntnisse werden zur Lesson |

- **Freigaben nur durch Menschen:** `verify`, `reject` (Phase 2) und `accept`, `falsify`, `rework` (Phase 4). Ausgelöst werden sie durch eine Nachricht vom Typ `verification_result`. Bei `reject`, `falsify` und `rework` ist eine Begründung Pflicht, weil jemand wissen muss, was zu ändern ist; bei `verify` und `accept` ist sie optional (seit v0.7.2).
- **Vorbedingungen:** `submit` braucht mindestens ein Akzeptanzkriterium und ein Falsifikationskriterium. `verify` braucht zusätzlich: Alle offenen Fragen sind beantwortet, und `base_commit` ist gesetzt. `implement` braucht einen `implementation_report` ohne Lint-Fehler, und es darf keine offene Frage aus der Umsetzung geben.
- **`rework`:** Die Hypothese gilt weiterhin, aber die Umsetzung erfüllt sie noch nicht. Zurück an den Coding Agent, ohne erneute Prüfung der Hypothese.
- **Revisionen:** Ab `verified` ist die HIH eingefroren. Eine inhaltliche Revision (Anforderung, Akzeptanzkriterien, angewendete ADRs, Falsifikationskriterien, Umfang) setzt sie auf `in_review` zurück; eine redaktionelle Revision erhöht nur die Version.
- **Nebenzustand „Rückfrage“:** Kein eigener Status, sondern `blocked: true` im Status `verified`. Gesetzt durch eine `question` oder `deviation` des Coding Agent, aufgelöst durch `answer` oder `hih_revision`.
- **Der Coding Agent ändert die HIH nie.** Er schreibt `question`, `deviation` und `implementation_report`.

## ADL als Leitplanke (seit v0.6)

ADRs binden die Agenten nur, wenn die Agenten sie nicht selbst in Kraft setzen und während der Umsetzung nicht anpassen können. Ein Hinweis im Prompt reicht dafür nicht aus.

**Regel (seit v0.6.1):** Agenten dürfen ADRs anlegen und ändern. Jede Änderung durch einen Agenten setzt den Status auf `proposed`. Nur ein Mensch setzt ihn auf `accepted`.

- Das gilt auch für reine Umformulierungen. Ein Werkzeug kann nicht zuverlässig erkennen, ob sich die Bedeutung ändert; ein Mensch nimmt das ADR dann erneut an.
- Den Status setzt das Werkzeug, nicht der Agent. Versucht ein Agent, `accepted` zu setzen, wird das abgewiesen.

### HIHs und ADRs (seit v0.7.11)

**Neue HIHs und neue ADRs lassen sich jederzeit anlegen.** Keins wartet auf das andere, und für eine Entscheidung hält die Entwicklung nicht an.

**Wird ein ADR angenommen,** wird unmittelbar danach geprüft, ob der bestehende Code oder bestehende HIHs dagegen verstoßen.

- **Code,** der dagegen verstößt: Die Stellen werden dem Menschen mit Datei und Symbol gemeldet. Angepasst wird der Code über eine eigene HIH.
- **HIHs,** die dagegen verstoßen: Die HIH geht zurück an den Menschen, in `draft` und `in_review` als offene Frage, in `verified` als `question`, die die Umsetzung anhält. Bei `implemented` erfährt es der Mensch vor der Abnahme.

**Wird eine HIH freigegeben,** wird geprüft, ob etwas gegen die Umsetzung spricht: angenommene ADRs, der bestehende Code oder eine andere laufende HIH. Ist das so, geht sie zurück an den Menschen und wird nicht umgesetzt. Ein Agent prüft das, bevor er um die Freigabe bittet, und noch einmal, bevor die Umsetzung beginnt, denn der Mensch kann auch ohne Agenten freigegeben haben.

- **`applied_decisions`** listet die relevanten ADRs auf, sofern die Analyse vor der HIH welche ergeben hat, jeweils mit Begründung; nie das ganze ADL. Die Liste ist eine Information für die Menschen und Agenten, die mit der HIH arbeiten. Sie blockiert nichts: Weder ihre Einträge noch deren Status sind Bedingung für einen Übergang, sonst könnte ein Team nicht parallel arbeiten.
- **Ein Ort für die Entscheidung:** Ob ein ADR angenommen oder abgelehnt wird, entscheidet sich nur am ADR selbst. Eine HIH enthält nie eine offene Frage wie „Ist ADR-0007 angenommen?“, und niemand fragt den Menschen ein zweites Mal danach.
- **Wann eine offene Frage richtig ist:** wenn eine Entscheidung fehlt, es also noch kein ADR dazu gibt, oder wenn die Anforderung einem ADR widerspricht. Die Frage zielt dann auf die Sache („welche dieser Optionen?“), nicht auf einen Status. Sobald ein ADR existiert, auch als `proposed`, verweist die HIH darauf, und die Frage entfällt.
- Die HIH hält den Stand des ADL nicht fest. Ob Code zu den ADRs passt, ist eine inhaltliche Frage, die ein Agent oder Mensch prüft, kein Vergleich von Dateien.

### Die Freigabe umfasst die Dokumente, auf die eine HIH verweist (seit v0.7.1)

Eine HIH darf auf Dokumente außerhalb ihrer selbst verweisen, etwa auf Konzepte oder API-Entwürfe (`knowledge_context`, Implementierungsvorgabe). Ihre Freigabe im ersten Verifikationsschritt schließt diese Dokumente ein.

- **Nach der Freigabe:** Wer die HIH umsetzt, darf diese Dokumente als freigegeben behandeln, auch wenn in einem Dokument selbst noch „Entwurf“ steht.
- **Keine offene Frage zur Freigabe:** Eine HIH fragt nie, ob ein referenziertes Dokument freigegeben ist, und niemand verlangt dafür eine gesonderte Freigabe. Eine Frage zu einem Inhalt, der wirklich noch nicht entschieden ist, bleibt richtig.
- **Vor der Freigabe:** Die Menschen sehen, auf welche Dokumente die HIH verweist, weil sie diese mit freigeben. Das ist eine Information, keine Frage pro Dokument.
- **ADRs behalten ihren eigenen Status.** Über sie wird am ADR entschieden.
- Widerspricht ein Dokument der HIH oder einem ADR, meldet der Coding Agent weiterhin eine `question` oder `deviation`.

### Einen ADR überarbeiten (seit v0.7.11)

**Wird ein angenommener ADR überarbeitet, gilt die letzte angenommene Fassung weiter, bis die neue angenommen ist.** Wird die Überarbeitung abgelehnt, ändert sich nichts; es gibt nie eine Zeit ohne gültige Vorgabe.

- Die angenommene Fassung bleibt unverändert in `.hih/adl/`. Die Überarbeitung ist eine Kopie mit demselben Dateinamen in `.hih/adr-revisions/`. Was dort liegt, gilt nie, unabhängig vom eingetragenen Status.
- Menschen und jeder Agent, auch der Coding Agent, dürfen jederzeit eine Überarbeitung vorschlagen. Die Umsetzung richtet sich immer nach der angenommenen Fassung.
- Nur ein Mensch nimmt sie an oder lehnt sie ab. Bei der Annahme ersetzt die Überarbeitung die Datei in `.hih/adl/`, und die Prüfung des bestehenden Codes und der HIHs folgt. Bei der Ablehnung wird sie gelöscht.
- Der Annotationsexport enthält offene Überarbeitungen in `adr_revisions` (seit v0.7.12), damit ein Server beide Fassungen zeigen kann. Eine Entscheidung auf dem Server kommt als Merge Request in das Repository; bis er gemergt ist, gilt die angenommene Fassung weiter.

### Schutz des ADL

**Härtung pro Projekt:** `adl_protection` in `.hih/config.yml` (`schema/project-config.schema.json`).

| Wert | Agenten dürfen |
|---|---|
| `propose` (Standard) | neue ADRs anlegen, vorgeschlagene ändern und Überarbeitungen vorschlagen |
| `locked` | neue ADRs und Überarbeitungen nur mit dem Werkzeug anlegen (`hih adr new`, `hih adr revise`); Dateien in `.hih/adl/` ändern nur Menschen |

Ein Agent darf `locked` nicht selbst aufheben. Ist die Konfiguration nicht lesbar oder der Wert unbekannt, gilt `locked`.

Unabhängig vom eingestellten Wert werden Änderungen an drei Stellen abgewiesen:

| Ebene | Wo | Was abgewiesen wird | normativ |
|---|---|---|---|
| Merge Request | CI des Projekts | ein Diff, der zugleich `.hih/adl/` und anderen Code ändert (HIH011). ADRs kommen nur über einen eigenen MR, den Menschen freigeben | `rules/lint-rules.yaml` |
| Server-Spiegel | Ingest | ein ADL aus einem anderen Branch als dem Default-Branch; nur der Default-Branch wird gespiegelt | `hih-server` |
| Werkzeug | Agenten-Hooks | `accepted`, wenn ein Agent es setzt; direkte Änderungen an einem angenommenen ADR; bei `locked` jeder Schreibzugriff auf `.hih/adl/` | `annotations.md` §8.7 |

## Work Items: woran die HIH hängt

Tickets können kaskadiert sein, zum Beispiel Epic → Story → Task oder Buch → Kapitel → Seite → Satz. Ebenen und Namen konfiguriert das Projekt; die Hierarchie gehört zum Ticketsystem (hih-server oder z. B. Jira), nicht zur HIH. Normativ: `rules/work-items.yaml`, Testfälle `conformance/work-items/`.

- Eine HIH hängt an **genau einem Work Item auf beliebiger Ebene** (`work_item`) und umfasst dessen offene untergeordnete Items (`covered_items`). Das Team entscheidet nach Größe, wo in der Kaskade sie angelegt wird; ein großes Projekt lässt sich optional aufteilen, indem HIHs an tiefere Items gehängt werden.
- **Keine Überlappung:** Solange eine HIH aktiv ist, wird im selben Teilbaum keine zweite angelegt, weder darüber noch darunter.
- **Der Umfang friert mit der Freigabe ein:** In `draft` und `in_review` kommen neue offene untergeordnete Items automatisch hinzu, geschlossene fallen heraus. Ab `verified` ändert sich der Umfang nur durch eine inhaltliche Revision.
- **Abschluss:** `confirmed` schließt das Work Item und die umfassten Items; bei `falsified` bleiben sie offen.

## Ein Ort pro Datenart

Jede Datenart hat genau einen Ort, an dem sie geschrieben wird. Alles andere ist eine abgeleitete, schreibgeschützte Kopie, die sich jederzeit neu erzeugen lässt. Es gibt keine Rückübersetzung und keine Synchronisation in beide Richtungen.

| Datenart | Geschrieben in | Abgeleitete Kopien (schreibgeschützt) |
|---|---|---|
| HIH, Nachrichten, Freigaben | Server-Modus: Server. Lokaler Modus: `hih/<ID>/` im Repo | – |
| Lessons | Server-Modus: Server. Lokaler Modus: `.hih/lessons/` | – |
| ADRs | Git (`.hih/adl/`), durch Agenten nur als Vorschlag, angenommen nur durch Menschen, in einem eigenen Merge Request | Spiegel auf dem Server (nur Default-Branch) |
| Annotationen | Code | Index lokal (SQLite) und auf dem Server (CI-Export); lesbare Spezifikation im Repository (`docs_folder` in `.hih/config.yml`, Standard `hihSpec/`) |
| Work Items | Ticketsystem (hih-server oder Jira …) | – |

Das bedeutet:

- **Ein Modus pro Projekt**, nicht gemischt. Der Wechsel von lokal zu Server ist ein einmaliger Import, keine laufende Synchronisation.
- **Kein Pull/Push von HIH-Dateien.** Im Server-Modus ändern Kit und MCP einzelne Abschnitte über die API, mit Versionsprüfung (`hih_version`).
- **Offline heißt im Server-Modus nur lesen.** Ohne den Server schlagen Schreibvorgänge mit einer klaren Meldung fehl; es gibt keine Warteschlange.
- **Im Server-Modus kein HIH-Snapshot im Repo.** Die Nachverfolgbarkeit läuft über `@hih hih: <ID>` am geänderten Code und den Verweis im Merge Request.
- **Die lesbare Spezifikation ist eine Ansicht, keine Quelle** (seit v0.7.3). Sie wird aus den Annotationen erzeugt und committet, damit ein Diff zeigt, wie sich die Spezifikation ändert. Sie wird nie von Hand bearbeitet; derselbe Code ergibt immer denselben Text.
- **Die allgemeine Beschreibung ist kurz** (seit v0.7.7): `overview.hih.md` sagt von Hand, was das Produkt ist und für wen, und übernimmt alles andere über Platzhalter aus dem Code (`docs/annotations.md` §4 Gruppe D).
- **Die Beschreibung einer API ist Teil der Spezifikation** (seit v0.7.4). **Regel (seit v0.7.6):** Jedes Projekt mit einer API muss ein OpenAPI-Dokument dafür haben.
  - Es wird aus dem Code erzeugt, bevorzugt mit einem vorhandenen Generator für das Framework (Swagger, OpenAPI), und nie von Hand geschrieben oder bearbeitet. Eine Prüfung im Projekt stellt sicher, dass es zum Code passt.
  - Es wird unter `openapi` in `.hih/config.yml` angegeben, und die lesbare Spezifikation zeigt es als Abschnitt „API“, damit es auch gesehen wird.
  - Eine Änderung der API ist erst fertig, wenn das Dokument neu erzeugt und mit dem Code committet ist.
  - Ein Projekt ohne API sagt das mit einer leeren Liste (`openapi: []`). Solange nichts angegeben ist, weist das Kit darauf hin.
- **IDs werden nie umgeschrieben.** HIH- und Lesson-IDs sind zufällig (`HIH-7k3f2q`) und in beiden Modi ab der Erstellung gültig; ADR-Nummern sind fortlaufend, Duplikate meldet die CI.

## Ablage im lokalen Modus

```
hih/
  HIH-7k3f2q/
    hih.yaml                # the HIH, exactly according to schema/hih.schema.json
    thread.yaml             # list of messages, each according to schema/ticket-message.schema.json
.hih/
  adl/ADR-0007-<slug>.md    # frontmatter according to schema/adr.schema.json, free text below it
  lessons/LL-4mq7tz.yaml    # according to schema/lesson.schema.json
  knowledge/config.yml      # according to schema/knowledge-config.schema.json
```

Die Dateien enthalten dasselbe Datenmodell wie das JSON der API, nur als YAML; es gibt keine Markdown-Fassung, aus der Daten zurückgelesen werden. Die Prüfprotokolle der Phasen 2 und 4 sind Nachrichten vom Typ `verification_result` in `thread.yaml`. Abgeschlossene HIHs bleiben als Historie erhalten und werden nicht mehr geändert.
