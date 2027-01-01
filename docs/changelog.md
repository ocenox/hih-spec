# Changelog

## 0.7.15 (2027-01-02)

No change to rules, schemas or conformance cases.

- **Book chapter in English** (`docs/source/`): the chapter from the English edition of the book, with its figure, next to the German one.
- **Spec-Driven Development:** the author has revised the passage in both copies of the chapter. The HIH is an alternative, as in `docs/method.md`.

## 0.7.14 (2027-01-02)

No change to rules, schemas or conformance cases.

- The READMEs name the current version again (in 0.7.13 they still said 0.7.12); `tools/check.py` now checks this.

## 0.7.13 (2027-01-02)

No change to rules, schemas or conformance cases.

- **Spec-Driven Development** (`docs/method.md`): the HIH is an alternative, a different solution to the same problem. Until now the text said that it takes the place of SDD. The core difference is described: SDD revises the whole specification, the HIH specifies the change.

## 0.7.12 (2027-01-02)

Additive: all documents stay valid.

- **`adr_revisions` in the annotation export** (`schema/annotation-export.schema.json`): open revisions of accepted ADRs, so that a server can show them for decision. They are never in force.
- **Conformance cases:** `schema/annotation-export/valid-with-revision`, `invalid-revision-frontmatter`.

## 0.7.11 (2027-01-01)

HIHs and ADRs no longer block each other, so that a team can work in parallel. All documents stay valid. Kit and server must remove three guards; a server that still has them rejects more than the spec requires.

- **HIHs and ADRs** (`docs/method.md`): both can be created at any time. When an ADR is accepted, existing code and HIHs are checked against it. When an HIH is approved, it is checked whether anything stands against the implementation; if so, it goes back to the human.
- **Revising an ADR:** the last accepted version stays in force until a human accepts the new one. Revisions are in `.hih/adr-revisions/`; `.hih/adl/` holds only versions that have been decided, and new proposals. Every agent may propose, including the Coding Agent.
- **`applied_decisions` is information**, not a condition for a transition.
- **Removed guards:** `applied_decisions_accepted`, `adl_decided`, `adl_unchanged`, and with them `records` and the recording of `adl_digest` in the HIH.
- **Schemas:** `adl_digest` stays allowed in HIH and report, is optional and no longer evaluated.
- **Conformance cases:** the kind `adl_digest` is gone, as are `transitions/implement-adl-*` and `messages/report-adl-changed`. `verify` with a listed ADR that is proposed, superseded or unknown, or with other proposals, is now allowed.
- **Replaces** the rules of 0.7.10 for leaving out new ADRs and for the section in the ADR.

## 0.7.10 (2027-01-01)

All documents stay valid, also HIHs that are already verified. hih-server needs no change in the status machine; for the new conformance case it must know the input `recorded`.

- **New ADRs during the implementation** (`docs/method.md`): they can be created and accepted at any time and do not affect verified HIHs. The kit leaves them out of `report.adl_digest`. Until now every new ADR invalidated all running HIHs.
- **Check of a new ADR against the existing state** (`docs/method.md`): code, ADRs in force and running HIHs; the result is a section in the ADR.
- **Hooks** (`docs/annotations.md` §8.7): during an implementation agents may create ADRs, but not change existing ones; the Coding Agent still changes nothing.
- **Conformance cases:** `adl-digest/new-adr-after-verify`, `adl-digest/changed-adr-after-verify`, with the new optional input `recorded`.

## 0.7.9 (2027-01-01)

- README rewritten with a graphic of the workflow. No change to schemas, rules or conformance cases.

## 0.7.8 (2027-01-01)

No change to rules, schemas or conformance cases.

- **License:** MIT. The book chapter under `docs/source/` keeps the license of the book (CC BY-NC-ND 4.0).
- **Spec-Driven Development:** the HIH takes its place (`docs/method.md`). Until now the text said that it complements it.
- **German translation** of the README, the method and the annotation format (`docs/de/`). The English text is authoritative.

## 0.7.7 (2027-01-01)

Additive: all documents stay valid, hih-server needs no change. The kit must implement the exception in HIH010.

- **General description `overview.hih.md`** (`docs/annotations.md`, §4 group D): opens the readable specification, with placeholders that are filled from the comments in the code. No HIH010 for the missing target file, but for `@hih` lines in it.
- **Conformance case:** `lint/overview-file`.

## 0.7.6 (2027-01-01)

All documents stay valid, hih-server needs no change.

- **OpenAPI is mandatory for every project with an API** (`docs/method.md`): generated from the code with existing generators, named under `openapi`, shown in the readable specification.
- **`openapi: []`** in `.hih/config.yml` states that a project has no API.
- **Conformance case:** `schema/project-config/valid-openapi-none`.

## 0.7.5 (2027-01-01)

Text only: records, lint rules and schemas do not change.

- **Free text in sidecar files** (`docs/annotations.md`, §4 group D) is part of the readable specification. Until now the text only said "not evaluated".

## 0.7.4 (2027-01-01)

Additive: all documents stay valid, hih-server needs no change.

- **`openapi`** in `.hih/config.yml` (`schema/project-config.schema.json`): OpenAPI documents of the project, a section of the readable specification.
- **`docs/method.md`:** the description of an API belongs to the specification and is generated from the code, never written separately.
- **Conformance cases:** `schema/project-config/valid-openapi`, `invalid-openapi-outside`.

## 0.7.3 (2027-01-01)

Additive: all documents stay valid, hih-server needs no change.

- **`docs_folder`** in `.hih/config.yml` (`schema/project-config.schema.json`): folder of the readable specification that is generated from the code and kept in the repository. Default `hihSpec`.
- **`docs/method.md`:** the generated specification is a view of the code, not a second source.
- **Conformance cases:** `schema/project-config/valid-docs-folder`, `invalid-docs-folder`.

## 0.7.2 (2026-12-31)

Additive: all documents and messages stay valid.

- **A reason is optional for positive decisions** (`schema/ticket-message.schema.json`, `verification.reason`): `approved` and `confirmed` no longer need one. `rejected`, `falsified` and `rework` still do. An omitted reason is left out, not stored empty.
- **Conformance cases:** `messages/verification-phase2-approved-without-reason`, `verification-phase2-rejected-without-reason`, `verification-phase4-confirmed-without-reason`, `verification-phase4-falsified-without-reason`, `verification-phase4-rework-without-reason`.

## 0.7.1 (2026-12-31)

Text only: no new guard, only schema descriptions change, all documents stay valid.

- **The approval of an HIH covers the documents it refers to** (`docs/method.md`, "The approval covers the documents an HIH refers to"). An HIH never contains an open question about whether a referenced document is approved. ADRs keep their own status.

## 0.7.0 (2026-12-31)

One new guard, and everything in English. Existing documents stay valid, including those with German content. Kit and server must implement the guard `adl_decided`.

- **ADRs are a precondition for every HIH** (`docs/method.md`): `applied_decisions` names the ADRs that matter most and may refer to `proposed` ones. Whether an ADR is accepted is decided only at the ADR, never through an open question in the HIH.
- **Guard `adl_decided`** on `verify`, directly after `applied_decisions_accepted`: no ADR in the ADL is `proposed`. `superseded` and `deprecated` ADRs do not block, an empty ADL passes.
- **Schemas:** descriptions of `applied_decisions` and `open_questions`; `spec`/`spec_version` allow 0.7, schema `$id` under `/spec/0.7/`.
- **Conformance cases:** new `transitions/verify-undecided-adr`, `transitions/verify-retired-adrs`, `transitions/verify-empty-adl`, `messages/verification-phase2-undecided-adr`. In `transitions/verify-ok`, `transitions/verify-no-base-commit` and `messages/verification-phase2-approved`, ADR-0011 is now `accepted`.
- **Language:** docs, rule and schema descriptions, error texts, conformance cases and `tools/check.py` are in English, without any change to the rules. The book chapter and its graphic under `docs/source/` stay in German as the original source.
- **Renamed files:** `docs/methode.md` is now `docs/method.md`, `docs/annotationen.md` is now `docs/annotations.md`, `docs/quelle/` is now `docs/source/`. Fixture files of the cases `annotations/markdown-html-comment`, `annotations/sidecar-java-legacy` and `lint/sidecar-unknown-kind` have English names. Entries below use the new file names.

## 0.6.1 (2026-12-31)

Additive: all previous documents stay valid, hih-server needs no change. The default behavior of the agent hooks changes; to keep the behavior of 0.6.0, set `adl_protection: locked`.

- **New rule for ADRs** (`docs/method.md`, "ADL as guardrail"): Agents may create and change ADRs. Every change by an agent sets the status to `proposed`, only a human sets it to `accepted`. During the implementation of an HIH, the ADL stays locked for agents.
- **`adl_protection`** in `.hih/config.yml` (`schema/project-config.schema.json`): `propose` (default) or `locked` (as in 0.6.0).
- **Enforcement** `docs/annotations.md` §8.7: PreToolUse hook depending on the mode, PostToolUse hook resets the status, `hih adr accept` for humans only. §8.4: HIH011 blocks stopping only during an implementation.
- **Conformance cases:** `schema/project-config/valid-adl-protection-propose`, `valid-adl-protection-locked`, `invalid-adl-protection`.

## 0.6.0 (2026-10-21)

Incompatible: `implementation_report` needs `report.adl_digest`. Otherwise additive; documents with `spec_version` 0.2.x to 0.5.x stay valid.

- **ADL as guardrail** (`docs/method.md`): A change to the ADL is rejected in four places (status machine, merge request, server mirror, agent hooks).
- **`adl_digest`**: digest over the ADL with a fixed computation rule; new definition `adlDigest` in `common.schema.json`, field `adl_digest` in the HIH (set only by `verify`), required field in the `implementation_report`.
- **Status machine:** `verify` records `adl_digest` (new concept `records`). New guard `adl_unchanged` on `implement`; HIHs without `adl_digest` pass.
- **HIH011** "ADL change in the implementation diff" (`needs: [diff]`).
- **Enforcement** `docs/annotations.md` §8.7: PreToolUse hook, permissions of other agent environments, CODEOWNERS or protected branch.
- **Case format:** new kind `adl_digest`; transition and message cases with `adl_digest` and expected `records`; lint cases with `diff_files`.
- **Conformance cases:** 6 `adl_digest` cases, `transitions/implement-adl-changed`, `transitions/implement-adl-legacy`, `messages/report-adl-changed`, `lint/adl-mixed-diff`, `lint/adl-only-diff`; report cases with `adl_digest`, `verify-ok` and `verification-phase2-approved` with `records`.

## 0.5.2 (2026-10-21)

- Docs only (`docs/method.md`): ADRs are decisions made by humans and are created in a separate process outside the HIH workflow. Requirements Agent and Coding Agent only read them; a missing decision is recorded as an open question in the HIH.

## 0.5.1 (2026-10-21)

- Sidecar file: A symbol heading with a lowercase word that is not a valid kind (`## methd: …`) is HIH001; its lines produce no records. New case `lint/sidecar-unknown-kind`.

## 0.5.0 (2026-10-21)

Incompatible in one point: Inline annotations in languages without a binding (previously a line-based fallback, e.g. COBOL, ABAP) are no longer read; their knowledge is in the sidecar file. Otherwise additive.

- **New languages with symbol rules:** C, C++, Go, Rust, Bash, SQL, HCL/Terraform (`docs/annotations.md` §4, §5), with declaration kinds, visibility for HIH005 and module level (Go `doc.go`, Rust `//!`). HTML, CSS, Markdown and YAML at file level.
- **Sidecar file `<file>.hih.md`** (§4 group D): Markdown with canonical lines, symbol sections `## <kind>: <symbol>`. Always for languages without a binding, for all others through `sidecar.include` in the knowledge configuration (legacy, generated or third-party code). Records with `source: sidecar` and `sidecar`.
- **HIH010** "Annotation in the wrong place".
- **Parser:** all languages with a binding through a real parser, error-tolerant; no line-based fallback any more.
- **Schemas:** `target.kind` extended by `resource` (Terraform blocks), `source` by `sidecar`, new field `sidecar`; `sidecar` in `knowledge-config`; case format: annotation cases with `sidecar` and `config`, lint files with `language: sidecar`.
- **Conformance cases:** 13 new annotation cases (Python error-tolerant, C, C++, Go ×2, Rust, Bash, SQL, Terraform, YAML, Markdown, sidecar file ×2) and 2 lint cases for sidecar files.

## 0.4.1 (2026-10-21)

- `spec_version` in `rules/*.yaml` moved to the current version (it was still 0.3.0 in 0.4.0). New documents therefore carry 0.4.x.
- `tools/check.py` checks that all rule files carry the version of the topmost changelog entry.

## 0.4.0 (2026-10-21)

Additive to 0.3: documents with `spec_version` 0.2.x and 0.3.x stay valid.

- **Java and C# with symbol rules** (`docs/annotations.md` §4, §5): symbol names (Java `com.acme.billing.DiscountService#calculateDiscount`, C# `Billing.DiscountService.CalculateDiscount`), declaration kinds, visibility for HIH005, module level through `package-info.java`.
- **C# XML form defined:** `<hih key="…">` and canonical line in the `///` comment, multi-line, `line` = opening `<hih`, HIH001 for a missing `key` or XML that is not well-formed.
- **Parser (§9):** Languages with symbol rules are read through a real parser (Tree-sitter, for Python alternatively the language AST); the permission for a regex lint MVP is dropped.
- **Conformance cases:** `annotations/java-class-and-method`, `annotations/java-package-info`, `annotations/csharp-xml-and-canonical`, `lint/java-csharp-public-and-native`.
- `spec`/`spec_version` allow 0.4, schema `$id` under `/spec/0.4/`.

## 0.3.0 (2026-10-20)

Additive to 0.2: documents with `spec_version` 0.2.x stay valid.

- **`schema/project-config.schema.json`** for `.hih/config.yml`: `store: local | server`, `server.url`, `server.project`, `active_hih`. Never credentials in the file.
- **Revision with content:** `revision.content` carries the new content of the changed sections; new check `revision_content_matches_sections`.
- **ADL in the export:** `annotation-export` can contain `adl` (frontmatter + text per ADR); this is how the server mirrors the ADL without a second path.
- **Error codes** `state_not_editable` and `invalid_document` in `rules/status-machine.yaml`.

## 0.2.1 (2026-10-20)

- Docs only: `conformance/README.md` defines which case kinds kit and server must fulfill.

## 0.2.0 (2026-10-20)

Incompatible with 0.1 (new ID formats, `ticket_ref` is dropped).

- **The HIH is a change to the code, not a living document.** The permanent specification is the code with annotations plus the ADL. New: `base_commit` (code state against which the hypothesis is written), guard `base_commit_present` before the approval.
- **Work items:** The HIH is attached to exactly one ticket at any level of a configurable cascade (`work_item`) and covers its open child items (`covered_items`). No overlap of active HIHs in the same subtree, the scope freezes with the approval, `confirmed` closes the items. New rule file `rules/work-items.yaml`, new case kind `work_item`. `ticket_ref` is dropped.
- **IDs:** HIH and lesson random (`HIH-7k3f2q`, `LL-4mq7tz`, Crockford Base32 lowercase, 6 characters), in both modes, never rewritten. `HIH-draft-…` and sequential HIH numbers are dropped. ADRs stay sequential.
- **One place per kind of data:** one mode per project, no pull/push of HIH files, offline is read-only, no HIH snapshot in the repo.
- **Local store:** `hih/<ID>/hih.yaml` and `thread.yaml` in the data model of the schemas, lessons as `.hih/lessons/<ID>.yaml`. No Markdown version, no separate verification records (these are `verification_result` messages).
- **Revisions:** `work_item` and `covered_items` are content sections, `base_commit` is editorial.

## 0.1.0 (2026-10-20)

First machine-readable version. From here on, kit and server can build against the spec.

- **Schemas** for HIH, ADR, lesson, ticket message, annotation record and export, knowledge configuration, lint report.
- **Rules** as YAML: status machine, messages, revisions, lint `HIH001`–`HIH009`.
- **Conformance cases** for schemas, transitions, messages, annotations (PHP, TypeScript, Python, SQL fallback) and lint, with the self-check `tools/check.py`.
- **Chapter 3.23** and figure 23.1 as source under `docs/source/`.

Definitions that settle earlier concept drafts:

- Status machine extended by `in_review` (phase 2); before, phase 2 was not a status of its own. New transition `rework` (improve the implementation, the hypothesis stays).
- "Question" is not a status, but `blocked: true` in `verified`.
- Local store `hih/<ID>/` (instead of `hih/001-<feature>/`).
- ID patterns: `ORG-ADR-NNNN` for organization ADRs, `HIH-draft-…` for provisional IDs.
- ADR `supersedes` is a list; `superseded_by` is required for status `superseded`.
- CI output on GitLab: `--format codeclimate` (SARIF later for GitHub).
- Symbol rules in v0.1 for PHP, TypeScript/JavaScript, Python; other languages at file level only.
- Lint level `disabled` instead of `off` (YAML 1.1 reads `off` as false).
