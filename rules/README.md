# rules

Declarative rules (YAML). Kit and server read these files or generate constants from them; they do not invent rules of their own.

| File | Contents |
|---|---|
| `status-machine.yaml` | Statuses, phases, board columns, transitions with allowed actor kinds and guards, side state "question", error codes |
| `messages.yaml` | Message types: who sends them, in which status, which checks, which effect (transition, block, version) |
| `work-items.yaml` | Work items: HIH at any level of the ticket cascade, overlap, freezing of the scope, completion |
| `revisions.yaml` | Which HIH sections make a revision a content revision (back to phase 2) |
| `lint-rules.yaml` | `HIH001`–`HIH011`: severity per level, required inputs, output formats, exit codes |

**YAML note:** YAML 1.1 reads values such as `off`, `on`, `yes`, `no` as booleans. The rules therefore use `disabled` and put texts containing `: ` in quotation marks.

**Error codes** (`error_codes` in the files) are part of the contract: kit, server API and conformance cases use the same codes.
