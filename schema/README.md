# schema

JSON schemas (draft 2020-12) of the data formats. Keys and descriptions are in English. Every schema has an `$id` under `https://hih.heptams.org/spec/0.7/schema/`; references between them are relative (`common.schema.json#/$defs/…`), validators resolve them through the `$id`.

| File | Contents | In the repo or on the server |
|---|---|---|
| `common.schema.json` | ID patterns (HIH, ADR, lesson), status, actors, times, commit, work item | – |
| `hih.schema.json` | The HIH: work item and covered child items, code state, requirement, acceptance criteria (EARS), applied ADRs, context, implementation specification, assumptions, open questions, falsification criteria, expected annotations, status history | Ticket on the server; locally `hih/<ID>/hih.yaml` |
| `adr.schema.json` | Header of an ADR | Frontmatter of `.hih/adl/ADR-NNNN-<slug>.md` |
| `lesson.schema.json` | Lesson / AI error ticket according to chapter 5.34 | Ticket on the server; locally `.hih/lessons/<ID>.yaml` |
| `ticket-message.schema.json` | Typed messages between the requirements side and the coding side | Ticket on the server; locally `hih/<ID>/thread.yaml` |
| `annotation.schema.json` | One record per `@hih` annotation | Index |
| `annotation-export.schema.json` | `hih export --json`, CI ingest to the server | – |
| `project-config.schema.json` | `.hih/config.yml`: mode `local` or `server` | Repo |
| `knowledge-config.schema.json` | `.hih/knowledge/config.yml` | Repo |
| `lint-report.schema.json` | `hih lint --format json` | – |

The schemas check the **form**. Whether an HIH is complete enough for a status transition (e.g. at least one acceptance criterion) is checked by the guards in `../rules/status-machine.yaml`.

**Local files** contain the same data model as YAML. There is no second, free-form version from which data is read back (`docs/method.md`, "One place per kind of data").
