# hih-spec

[English](README.md) · Deutsch

**Die Methode und die Regeln dahinter.** Bei der Hybriden Implementierungshypothese (HIH) schreibt ein KI-Agent zuerst auf, was gebaut werden soll. Menschen prüfen diese Vorgabe, und erst danach schreibt ein zweiter Agent den Code.

![Ablauf in vier Schritten: klären, freigeben, bauen, abnehmen](docs/images/workflow-de.svg)

- **Die Methode verstehen:** [docs/de/method.md](docs/de/method.md)
- **In einem Projekt verwenden:** [hih-kit](https://github.com/ocenox/hih-kit), Kommandozeile und Plugin, mit [hih-gui](https://github.com/ocenox/hih-gui) als Oberfläche im Browser
- **Den Ablauf im Detail sehen:** Abbildung 23.1 aus dem Buch mit Rollen und Wissensquellen, als PDF auf [Deutsch](docs/source/assets/abbildung-23-1-hih-workflow-de.pdf) und [Englisch](docs/source/assets/figure-23-1-hih-workflow-en.pdf)

Dieses Repository ist der gemeinsame Vertrag für alle Werkzeuge: Methode, Datenformate, Prüfregeln und Testfälle. Er gilt auch für hih-server, einen separaten Server von OCENOX, der nicht Open Source ist. Alles funktioniert auch ohne den Server. Die Methode stammt von [HeptaMS](https://heptams.org), die Werkzeuge von [OCENOX](https://ocenox.com).

## Inhalt

Aktuelle Version: **0.7.15** (Tag `v0.7.15`, Änderungen in `docs/changelog.md`).

| Pfad | Inhalt |
|---|---|
| [`docs/de/method.md`](docs/de/method.md) | Methode: zwei Agenten, vier Phasen, zwei Verifikationsschritte, ADL, Lernschleife; HIH als Änderung am Code pro Work Item; Statusmaschine; ein Ort pro Datenart; lokale Ablage |
| [`docs/de/annotations.md`](docs/de/annotations.md) | Projektwissen inline im Code (`@hih <key>: <value>`): Datenmodell, Syntax, Bindungen und Symbolnamen pro Sprache, Lint, Durchsetzung beim Coding Agent |
| `docs/source/` | Buchkapitel 3.23 und Abbildung 23.1 (maßgebliche Quelle, auf [Deutsch](docs/source/3.23-die-hybride-implementierungshypothese.md) und [Englisch](docs/source/3.23-the-hybrid-implementation-hypothesis.md), mit eigener Lizenz) |
| `docs/de/` | Deutsche Übersetzung der Methode und des Annotationsformats; maßgeblich ist der englische Text |
| `schema/` | JSON-Schemas: HIH, ADR, Lesson, Ticket-Nachricht, Annotationsdatensatz und Export, Projekt- und Wissenskonfiguration, Lint-Report |
| `rules/` | Statusmaschine, Nachrichten, Work Items, Revisionen, Lint-Regeln (YAML) |
| `conformance/` | Konformitätsfälle mit dem erwarteten Ergebnis; Kit und Server müssen sie bestehen |
| `tools/check.py` | Selbstprüfung: Schemas, Regeln und Fälle passen zusammen |

## Versionierung

Semantische Versionierung. Kit und Server binden die Spec als Git-Submodul `spec/` ein, auf einen Tag festgelegt, und geben an, welche Spec-Version sie erfüllen (z. B. „hih-kit 0.4 erfüllt hih-spec 0.3“). Die Konformitätstests einer Spec-Version laufen in der CI beider Projekte.

## Quelle

Die Methode stammt aus dem Buch *Hepta Management System*, Kapitel 3.23 (Kopie: `docs/source/`). Bei Widersprüchen gilt das Kapitel.

Anwendung in einem Projekt: der [Leitfaden in hih-kit](https://github.com/ocenox/hih-kit/blob/main/docs/de/guide.md) oder `hih guide`.

## Lizenz

[MIT](LICENSE), © HEPTAMS LIMITED. Das Buchkapitel und seine Abbildungen unter `docs/source/` stehen unter [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/), siehe die README dort. HeptaMS™ und Hepta Management System™ sind Marken von Hoyerperium Limited; die Lizenz dieses Repositorys erstreckt sich nicht auf sie.
