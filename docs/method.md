# The Hybrid Implementation Hypothesis (HIH): method

> The source of truth is the book: *Hepta Management System*, chapter 3.23 "Die Hybride Implementierungshypothese: Spezifikation im KI-Zeitalter" (in German; the [English edition](source/3.23-the-hybrid-implementation-hypothesis.md) is in the repository too). This document summarizes the method the way `hih-spec`, `hih-kit` and `hih-server` implement it. If they contradict each other, the chapter applies, except for the relation to Spec-Driven Development (see below).
> Related chapters: 2.9 VFA triad, 3.24 Spec-Driven Development, 5.34 AI in the improvement loop, 7.43 AI-induced incidents.

## Problem

With AI agents, the bottleneck of software development moves from implementation to specification. A coding agent fails mainly in two places:

1. **Ambiguous requirements**: it resolves them with assumptions. The result is code that is technically correct but wrong for the business.
2. **Architecture decisions that are not in the code**: it does not know them, because it follows the existing code.

A larger model or more compute time fixes neither of these two sources of error. What is missing is a clarified, verified specification.

## The HIH

The HIH is a verifiable artifact that makes the requirement unambiguous and connects it with the relevant architecture decisions before any code is written.

- **Hybrid:** It combines the business specification (what and why) and the technical specification (how) in one artifact.
- **Hypothesis:** Its correctness is not assumed. It is checked twice and is either confirmed or falsified.

**The HIH is a change, not a document that is maintained.** The permanent specification of a system is its code with the `@hih` annotations (`annotations.md`) and the ADL. An HIH describes a change to it: one per work item (ticket, story, epic …), written against a specific code state (`base_commit`), and immutable after completion. Whatever it contributes permanently must end up in the code (expected annotations, lint rule HIH006) or as an ADR in the ADL. This definition is made by the implementation in kit and server; the chapter speaks more generally of the Project Knowledge Log.

**Contents:** clarified requirement with acceptance criteria, the decisions from the Architecture Decision Log that matter most for it, the implementation specification derived from them (approach, interfaces, boundaries), assumptions and open questions, falsification criteria, and the expected annotations in the code (see `annotations.md`).

## Two agents instead of one

| Agent | Responsibility |
|---|---|
| **Requirements Agent** | clarifies the what and why, anchors the ADRs, creates and revises the HIH |
| **Coding Agent** | implements the HIH, generates and tests code; **never changes the HIH**, but asks questions or requests deviations |

This separation applies the separation of powers of the VFA triad (chapter 2.9) to the agents: whoever decides *what* is built and also *builds* it loses the corrective for the most important tradeoffs. An all-purpose agent is an anti-pattern.

## Four phases, two verification steps

| Phase | Result | Involved |
|---|---|---|
| 1 Requirement | Requirements HIH | Requirements Agent, stakeholders, optionally developers |
| 2 Verification of the HIH | verified HIH (can be adjusted) | Humans check and adjust: stakeholders, developers |
| 3 Design and coding | working implementation | Coding Agent, developers, architect |
| 4 Verification of the implementation | Release | Stakeholders, architect, developers, QA |

The **first verification step** is the economic lever: a wrong assumption that is corrected before coding costs one sentence, in finished code it costs a rebuild. The **second** checks the result against the hypothesis, the acceptance criteria and the falsification criteria.

## Two knowledge sources

- **Project Knowledge Log:** condensed project knowledge that can be retrieved selectively, instead of an expensive full analysis of the code for every requirement. In this implementation the knowledge is **inline in the code** (`@hih` annotations, see `annotations.md`). A parser builds an index from it; external documents are added through RAG.
- **Architecture Decision Log (ADL):** the versioned Architecture Decision Records (ADRs) of the project. It is input for the Requirements Agent, not only documentation for humans. **ADRs are decisions made by humans.** They are created in a separate process outside the HIH workflow (architect or team, review, merge). There, agents may create and change ADRs as proposals; they become binding only when a human accepts them (see "ADL as guardrail"). Within the HIH workflow, the Requirements Agent and the Coding Agent only read them and follow them. If a decision is missing for a requirement (there is no ADR for it yet), or the requirement contradicts an ADR, the Requirements Agent records this as an open question in the HIH, and the HIH waits for the decision of the humans. Whether an existing ADR is accepted is never an open question (see "HIHs and ADRs").

## Learning loop

What works or does not work in the implementation returns to the ADL as a new or revised ADR, accepted by a human. Lessons Learned come from the retrospective and from AI error tickets (chapter 5.34). With every iteration, the Coding Agent is thus steered more by decisions, without any change to its model.

## HIH and Spec-Driven Development

The HIH is an alternative to Spec-Driven Development (SDD): a different solution to the same problem. Both put the specification before the code. The core difference is how a change is specified:

- **SDD** revises the specification as a whole. Afterwards it has to be checked again how it relates to the implementation. Old parts of the specification are reinterpreted each time, which can cause unintended changes and uses a very large number of tokens.
- **The HIH** specifies directly what has to change. Most of the overall specification is inline in the code, as annotations. It therefore stays in sync and does not have to be matched with the code again.

| Aspect | Spec-Driven Development | HIH |
|---|---|---|
| Guardrails | static constitution | dynamic ADL, fed by Lessons Learned |
| Agents | usually one agent following the spec | two separate agents |
| Verification | optional | two verification steps as hard gates |
| Learning loop | optional | essential part |
| Specification | revised as a whole and matched with the code again | mostly in the code with its annotations, decisions in the ADL; the HIH names only the change, per work item, history after completion |

The printed book (v2.5.13) still describes the HIH as a complement to SDD. The copy of the chapter in `docs/source/` has the revised passage.

## Status machine (normative for kit and server)

Machine-readable in `rules/status-machine.yaml`, messages in `rules/messages.yaml`, revisions in `rules/revisions.yaml`. Test cases: `conformance/transitions/`, `conformance/messages/`.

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

| Status | Phase / board column | Editing |
|---|---|---|
| `draft` | 1 Requirement | direct (humans, Requirements Agent) |
| `in_review` | 2 Verification of the HIH | direct by the requirements side, reviewers comment |
| `verified` | 3 Design & coding | frozen, revision only |
| `implemented` | 4 Verification of the implementation | frozen, revision only |
| `confirmed`, `falsified` | Released | frozen, no revision; findings become a lesson |

- **Approvals only by humans:** `verify`, `reject` (phase 2) and `accept`, `falsify`, `rework` (phase 4). They are triggered by a `verification_result` message. A reason is required for `reject`, `falsify` and `rework`, because someone has to know what to change; for `verify` and `accept` it is optional (since v0.7.2).
- **Preconditions:** `submit` needs at least one acceptance criterion and one falsification criterion. `verify` additionally needs: all open questions answered and `base_commit` is set. `implement` needs an `implementation_report` without lint errors, and no open question from the implementation.
- **`rework`:** The hypothesis still holds, but the implementation does not fulfill it yet. Back to the Coding Agent, without a new check of the hypothesis.
- **Revisions:** From `verified` on, the HIH is frozen. A content revision (requirement, acceptance criteria, applied ADRs, falsification criteria, scope) sets it back to `in_review`; an editorial revision only increases the version.
- **Side state "question":** Not a status of its own, but `blocked: true` in status `verified`. Set by a `question` or `deviation` from the Coding Agent, resolved by `answer` or `hih_revision`.
- **The Coding Agent never changes the HIH.** It writes `question`, `deviation` and `implementation_report`.

## ADL as guardrail (since v0.6)

ADRs bind the agents only if the agents cannot put them into force themselves and cannot adjust them during the implementation. A note in the prompt is not enough for that.

**Rule (since v0.6.1):** Agents may create and change ADRs. Every change by an agent sets the status to `proposed`. Only a human sets it to `accepted`.

- This also applies to pure rewording. A tool cannot reliably detect whether the meaning changes; a human then accepts the ADR again.
- The tool sets the status, not the agent. An attempt by an agent to set `accepted` is rejected.

### HIHs and ADRs (since v0.7.11)

**New HIHs and new ADRs can be created at any time.** Neither waits for the other, and development does not stop for a decision.

**When an ADR is accepted,** it is checked immediately whether the existing code or existing HIHs violate it.

- **Code** that violates it: the places are reported to the human with file and symbol. The code is adapted through an HIH of its own.
- **HIHs** that violate it: the HIH goes back to the human, in `draft` and `in_review` as an open question, in `verified` as a `question`, which pauses the implementation. For `implemented`, the human is told before the acceptance.

**When an HIH is approved,** it is checked whether anything stands against the implementation: accepted ADRs, the existing code or another running HIH. If so, it goes back to the human and is not implemented. An agent checks this before it asks for the approval, and again before the implementation starts, because the human may have approved without an agent.

- **`applied_decisions`** lists the relevant ADRs, if the analysis before the HIH found any, each with a reason; never the whole ADL. The list is information for the people and agents who work on the HIH. It blocks nothing: neither its entries nor their status are a condition for a transition, otherwise a team could not work in parallel.
- **One place for the decision:** Whether an ADR is accepted or rejected is decided only at the ADR itself. An HIH never contains an open question such as "Is ADR-0007 accepted?", and nobody asks the human for it a second time.
- **When an open question is right:** if a decision is missing, meaning there is no ADR for it yet, or if the requirement contradicts an ADR. The question then asks about the substance ("which of these options?"), not about a status. Once an ADR exists, even as `proposed`, the HIH refers to it and the question goes away.
- The HIH does not record the state of the ADL. Whether code fits the ADRs is a question of content that an agent or a human checks, not a comparison of files.

### The approval covers the documents an HIH refers to (since v0.7.1)

An HIH may refer to documents outside itself, such as concepts or API drafts (`knowledge_context`, implementation specification). Its approval in the first verification step covers them.

- **After the approval:** Whoever implements the HIH may treat these documents as approved, even if a document itself still says "draft".
- **No open question about approval:** An HIH never asks whether a referenced document is approved, and nobody asks for a separate approval of it. A question about content that is really undecided is still right.
- **Before the approval:** The humans see which documents the HIH refers to, because they approve them with it. This is information, not a question per document.
- **ADRs keep their own status.** They are decided at the ADR.
- If a document contradicts the HIH or an ADR, the Coding Agent still reports a `question` or `deviation`.

### Revising an ADR (since v0.7.11)

**When an accepted ADR is revised, the last accepted version stays in force until the new one is accepted.** If the revision is rejected, nothing changes; there is never a time without a valid rule.

- The accepted version stays unchanged in `.hih/adl/`. The revision is a copy with the same file name in `.hih/adr-revisions/`. What is there is never in force, whatever its status says.
- Humans and every agent, including the Coding Agent, may propose a revision at any time. The implementation always follows the accepted version.
- Only a human accepts or rejects it. On acceptance the revision replaces the file in `.hih/adl/`, and the check of the existing code and HIHs follows. On rejection it is deleted.
- The annotation export carries open revisions in `adr_revisions` (since v0.7.12), so that a server can show both versions. A decision made on the server reaches the repository as a merge request; until it is merged, the accepted version stays in force.

### Protection of the ADL

**Hardening per project:** `adl_protection` in `.hih/config.yml` (`schema/project-config.schema.json`).

| Value | Agents may |
|---|---|
| `propose` (default) | create new ADRs, change proposed ones and propose revisions |
| `locked` | only create new ADRs and revisions with the tool (`hih adr new`, `hih adr revise`); files in `.hih/adl/` are changed only by humans |

An agent must not lift `locked` itself. If the configuration cannot be read or the value is unknown, `locked` applies.

Regardless of the configured value, changes are rejected in three places:

| Layer | Where | What is rejected | normative |
|---|---|---|---|
| Merge request | CI of the project | a diff that changes `.hih/adl/` and other code at the same time (HIH011). ADRs come only through their own MR, which humans approve | `rules/lint-rules.yaml` |
| Server mirror | ingest | an ADL from a branch other than the default branch; only the default branch is mirrored | `hih-server` |
| Tool | agent hooks | `accepted` set by an agent; direct changes to an accepted ADR; with `locked`, every write access to `.hih/adl/` | `annotations.md` §8.7 |

## Work items: where the HIH is attached

Tickets can be cascaded, for example epic → story → task or book → chapter → page → sentence. The project configures levels and names; the hierarchy belongs to the ticket system (hih-server or e.g. Jira), not to the HIH. Normative: `rules/work-items.yaml`, test cases `conformance/work-items/`.

- An HIH is attached to **exactly one work item at any level** (`work_item`) and covers its open child items (`covered_items`). The team decides by size where in the cascade it is created; a large project can optionally be split by attaching HIHs to lower items.
- **No overlap:** As long as an HIH is active, no second one is created in the same subtree, neither above nor below it.
- **The scope freezes with the approval:** In `draft` and `in_review`, new open child items are added automatically and closed ones drop out. From `verified` on, the scope changes only through a content revision.
- **Completion:** `confirmed` closes the work item and the covered items; with `falsified` they stay open.

## One place per kind of data

Every kind of data has exactly one place where it is written. Everything else is a derived, read-only copy that can be regenerated at any time. There is no translation back and no two-way synchronization.

| Kind of data | Written in | Derived copies (read-only) |
|---|---|---|
| HIH, messages, approvals | Server mode: server. Local mode: `hih/<ID>/` in the repo | – |
| Lessons | Server mode: server. Local mode: `.hih/lessons/` | – |
| ADRs | Git (`.hih/adl/`), agents only as a proposal, accepted only by humans, in a separate merge request | Mirror on the server (default branch only) |
| Annotations | Code | Index locally (SQLite) and on the server (CI export); readable specification in the repository (`docs_folder` in `.hih/config.yml`, default `hihSpec/`) |
| Work items | Ticket system (hih-server or Jira …) | – |

This means:

- **One mode per project**, not mixed. Switching from local to server is a one-time import, not a continuous synchronization.
- **No pull/push of HIH files.** In server mode, kit and MCP change individual sections through the API, with a version check (`hih_version`).
- **Offline is read-only in server mode.** Without the server, write operations fail with a clear message; there is no queue.
- **No HIH snapshot in the repo in server mode.** Traceability works through `@hih hih: <ID>` at the changed code and the reference in the merge request.
- **The readable specification is a view, not a source** (since v0.7.3). It is generated from the annotations and committed, so that a diff shows how the specification changes. It is never edited by hand; the same code always gives the same text.
- **The general description is short** (since v0.7.7): `overview.hih.md` says by hand what the product is and for whom, and takes everything else from the code through placeholders (`docs/annotations.md` §4 group D).
- **The description of an API is part of the specification** (since v0.7.4). **Rule (since v0.7.6):** Every project with an API must have an OpenAPI document for it.
  - It is generated from the code, preferably with an existing generator for the framework (Swagger, OpenAPI), and never written or edited by hand. A check in the project makes sure that it matches the code.
  - It is named under `openapi` in `.hih/config.yml`, and the readable specification shows it as a section "API", so that people get to see it.
  - A change of the API is finished only when the document has been generated again and committed with the code.
  - A project without an API says so with an empty list (`openapi: []`). As long as nothing is stated, the kit points it out.
- **IDs are never rewritten.** HIH and lesson IDs are random (`HIH-7k3f2q`) and are valid from creation in both modes; ADR numbers are sequential, the CI reports duplicates.

## Store in local mode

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

The files contain the same data model as the JSON of the API, only as YAML; there is no Markdown version from which data is read back. Verification records of phases 2 and 4 are messages of type `verification_result` in `thread.yaml`. Completed HIHs stay as history and are no longer changed.
