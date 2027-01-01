# hih-spec

English · [Deutsch](README.de.md)

**The method and the rules behind it.** With the Hybrid Implementation Hypothesis (HIH), an AI agent first writes down what is to be built. People check this brief, and only then does a second agent write the code.

![Workflow in four steps: clarify, approve, build, accept](docs/images/workflow-en.svg)

- **Understand the method:** [docs/method.md](docs/method.md)
- **Use it in a project:** [hih-kit](https://github.com/ocenox/hih-kit), the command line and plugin, with [hih-gui](https://github.com/ocenox/hih-gui) as interface in the browser
- **See the detailed workflow:** figure 23.1 from the book with roles and knowledge sources, as PDF in [English](docs/source/assets/figure-23-1-hih-workflow-en.pdf) and [German](docs/source/assets/abbildung-23-1-hih-workflow-de.pdf)

This repository is the shared contract for all tools: method, data formats, check rules and test cases. It also applies to hih-server, a separate server by OCENOX that is not open source. Everything works without the server. The method comes from [HeptaMS](https://heptams.org), the tools are made by [OCENOX](https://ocenox.com).

## Contents

Current version: **0.7.15** (tag `v0.7.15`, changes in `docs/changelog.md`).

| Path | Contents |
|---|---|
| `docs/method.md` | Method: two agents, four phases, two verification steps, ADL, learning loop; HIH as a change to the code per work item; status machine; one place per kind of data; local store |
| `docs/annotations.md` | Project knowledge inline in the code (`@hih <key>: <value>`): data model, syntax, bindings and symbol names per language, lint, enforcement for the Coding Agent |
| `docs/source/` | Book chapter 3.23 and figure 23.1 (authoritative source, in [English](docs/source/3.23-the-hybrid-implementation-hypothesis.md) and [German](docs/source/3.23-die-hybride-implementierungshypothese.md), with its own license) |
| `docs/de/` | German translation of the method and the annotation format; the English text is authoritative |
| `schema/` | JSON schemas: HIH, ADR, lesson, ticket message, annotation record and export, project and knowledge configuration, lint report |
| `rules/` | Status machine, messages, work items, revisions, lint rules (YAML) |
| `conformance/` | Conformance cases with the expected result; kit and server must pass them |
| `tools/check.py` | Self-check: schemas, rules and cases fit together |

## Versioning

Semantic versioning. Kit and server include the spec as the Git submodule `spec/`, pinned to a tag, and state which spec version they fulfill (e.g. "hih-kit 0.4 fulfills hih-spec 0.3"). The conformance tests of a spec version run in the CI of both projects.

## Source

The method comes from the book *Hepta Management System*, chapter 3.23 (copy: `docs/source/`). If they contradict each other, the chapter applies.

How to use it in a project: the [guide in hih-kit](https://github.com/ocenox/hih-kit/blob/main/docs/guide.md), or `hih guide`.

## License

[MIT](LICENSE), © HEPTAMS LIMITED. The book chapter and its figures under `docs/source/` are under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/), see the README there. HeptaMS™ and Hepta Management System™ are trademarks of Hoyerperium Limited; the license of this repository does not cover them.
