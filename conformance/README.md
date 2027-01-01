# conformance

Conformance cases. For every case, hih-kit and hih-server must produce the result in `expected`. Format: `case.schema.json`.

| Directory | `kind` | Input | Expectation |
|---|---|---|---|
| `schema/<schema>/*.json` | `schema` | `schema`, `document` | `valid` |
| `transitions/*.json` | `transition` | `hih`, `adl`, `transition`, `actor`, optional triggering `message` | `allowed` and `to`, or `error` (+ `guard`) |
| `messages/*.json` | `message` | `hih`, previous `thread`, `adl`, new `message` | `accepted`, `transition`, `status_after`, `blocked_after`, `version_after`, or `error` (+ `guard`) |
| `work-items/*.json` | `work_item` | `tree` (work items), existing `hihs` (simplified), `action`: create, add_child, close_item, complete | create: `allowed` + `covered_items` or `error` (+ `conflicting_hih`); add_child/close_item: `covered_items`; complete: `closed` |
| `annotations/<case>/case.json` | `annotation` | `language`, `file` (under `files/`) | `records`: records in file order, without `commit` |
| `lint/<case>/case.json` | `lint` | `config`, `adl`, `hihs`, optional `active_hih`, optional `diff_files` (since v0.6), `files` (under `files/`) | `findings`: `code`, `severity`, `file`, `line`, sorted by file, line, code, severity |

## Who must fulfill which cases

| Case kind | hih-kit | hih-server |
|---|---|---|
| `schema` | yes | yes |
| `transition` | yes | yes |
| `message` | yes | yes |
| `work_item` | yes | yes |
| `annotation` | yes | no, the server does not parse source code |
| `lint` | yes | no, lint runs in the kit or in the CI of the project |

## Rules for implementations

- **Error codes** are those from `rules/*.yaml` (`error_codes`, names of checks and guards). If there are several violations, the first one in the check order given there counts.
- **Records** are compared field by field; fields that the case does not name (e.g. `commit`) are ignored.
- **Lint message texts** are not compared.
- Kit and server include this repo as the Git submodule `spec/`, pinned to a tag, and run all cases in their CI.
- **Non-ASCII characters** in the annotation fixtures (such as `’`, `≤`) are there on purpose: they test Unicode handling.

## Self-check of the spec

```
python3 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/check.py
```

`tools/check.py` checks the schemas against the metaschema, the rule files for consistency (statuses, transitions, sections) and all cases: schema cases directly, transition, message and work item cases against a small reference evaluation of the rules, annotation and lint cases structurally (source files exist, expected records are schema-valid). Every rule change needs a new or changed case.
