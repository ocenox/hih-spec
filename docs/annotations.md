# Specification: HIH annotations in the code

> **Purpose:** Project knowledge is recorded inline in the code. This document defines *how*: a language-neutral data model, a canonical syntax, bindings per programming language, assignment rules, validation and the enforcement for the Coding Agent.
> **Machine-readable:** record `schema/annotation.schema.json`, export `schema/annotation-export.schema.json`, configuration `schema/knowledge-config.schema.json`, lint rules `rules/lint-rules.yaml`, report `schema/lint-report.schema.json`. Test cases: `conformance/annotations/`, `conformance/lint/`.

## 1. Design principles

1. **A single tag name `@hih`**, subkeys are in the value. This does not collide with existing PHPDoc, JSDoc and Javadoc tags and can be registered in TSDoc and Javadoc once instead of six times.
2. **Language-neutral data model, language-specific notation.** The parser produces the same records for every language.
3. **Idiomatic where the language requires it** (Python docstring section, C# XML doc). Otherwise the same line applies everywhere.
4. **Line-based and readable by regex.** Even without a parser, `grep "@hih adr: ADR-0007"` finds the places in the canonical form; `hih export` also finds the native forms (e.g. the Python section `HIH:`). This is the precondition for small projects not needing an index.
5. **Refer instead of repeating.** Decisions are in the ADL, hypotheses in the ticket or locally in `hih/<ID>/`. The code with its annotations is the permanent specification; an HIH is a change to it (`method.md`). The code carries only IDs plus an optional short title.
6. **Few requirements.** What becomes mandatory is decided by the project configuration (section 6), not by the specification.

## 2. Data model

Every annotation produces one record:

```yaml
key: adr                       # intent | domain | adr | hih | invariant | boundary
value: "ADR-0007"              # for adr/hih: the ID
note: "Persistence only through the repository layer"   # optional free text
target:                        # what the annotation is attached to
  kind: function               # file | module | class | interface | function | method | property | constant | resource
  symbol: "Billing\\DiscountService::calculateDiscount"
  file: src/Billing/DiscountService.php
  line: 42
source: inline                 # inline | sidecar | external (RAG adapter)
commit: 3f2a9c1
```

### Keys (since v0.1)

| Key | Cardinality | Value | Meaning |
|---|---|---|---|
| `intent` | 0..1 | Free text, one to three sentences | Business what and why of this unit, no how |
| `domain` | 0..1 | `Context/Term` | Bounded context or domain term |
| `adr` | 0..n | `ADR-\d{4}` or `ORG-ADR-\d{4}` [short title] | Implements an architecture decision or is subject to it |
| `hih` | 0..n | `HIH-` + 6 characters (`HIH-7k3f2q`) [short title] | Created by this hypothesis, or its business behavior was changed by it |
| `invariant` | 0..n | Free text | Business rule that must never be violated |
| `boundary` | 0..n | Free text | What must explicitly not happen here (layer and module boundaries, forbidden dependencies) |

`ORG-ADR-…` are organization ADRs that apply to several projects. HIH IDs are random and final from creation (`schema/common.schema.json`); they are never rewritten, neither in files nor in annotations.

Unknown keys are a lint error. New keys come only through a new specification version or `x-<name>` (local to the project, indexed but not checked).

## 3. Canonical syntax

```
@hih <key>: <value>
```

- Case: `@hih` and keys in lowercase.
- **Continuation lines:** A following comment line that is indented deeper than `@hih` and does not start with `@` belongs to the value.
- **Several values:** one line per value (`@hih adr: ADR-0007` and `@hih adr: ADR-0012`), no comma lists.
- For `adr` and `hih`, the ID ends at the first space, the rest is `note`.
- **Normalization of the value:** Continuation lines are appended with one space, whitespace is collapsed to one space, start and end are trimmed. A closing `*/` on the same line does not belong to the value.
- `target.line` is the line with `@hih` (or with the key in the Python section), not the line of the declaration.

EBNF:

```
annotation   = "@hih" ws key ":" ws value { continuation } ;
key          = "intent" | "domain" | "adr" | "hih" | "invariant" | "boundary" | "x-" ident ;
value        = text ;
continuation = newline comment-prefix indent text ;   (* indented deeper, does not start with "@" *)
```

## 4. Bindings per language

### Group A: doc comments with tags. Use the canonical syntax directly

**PHP** (PHPDoc; PHPStan, Psalm and phpDocumentor ignore unknown tags):

```php
/**
 * Calculates the discount for framework agreement customers.
 *
 * @hih intent: Framework agreement customers get tiered discounts according to
 *      the contract, not according to the catalog.
 * @hih domain: Sales/FrameworkAgreement
 * @hih adr: ADR-0007 Persistence only through the repository layer
 * @hih invariant: Discount never > 30 %, even with cumulative tiers
 * @hih hih: HIH-7k3f2q
 *
 * @param Contract $contract
 */
public function calculateDiscount(Contract $contract, Order $order): Money
```

**JavaScript / TypeScript** (JSDoc/TSDoc). For TSDoc, `@hih` is registered once as a block tag in `tsdoc.json` so that `eslint-plugin-tsdoc` does not warn:

```json
{ "tagDefinitions": [{ "tagName": "@hih", "syntaxKind": "block", "allowMultiple": true }] }
```

```ts
/**
 * @hih intent: Checks availability before the order is accepted.
 * @hih boundary: No direct access to the warehouse schema, only through InventoryApi.
 */
export function checkAvailability(order: Order): Availability { … }
```

**Java** (Javadoc; Kotlin with KDoc has no parser yet). For Javadoc the tag is registered (`-tag hih:a:"HIH:"`), otherwise the doclet warns:

```java
/**
 * @hih intent: Runs the nightly accrual of the open items.
 * @hih adr: ADR-0011 Batch runs are idempotent
 */
public void runAccrual(LocalDate day) { … }
```

Java annotations between Javadoc and declaration (`@Override`, `@Transactional` …) do not break the assignment.

**Go, Rust, C/C++.** The canonical line is in the doc comment directly before the declaration (C/C++: `/** */`, `///` or `//`; Go: `//`; Rust: `///` for the following item, `//!` for the enclosing module):

```go
// CalculateDiscount calculates the discount.
//
// @hih intent: Framework agreement customers get tiered discounts according to the contract.
// @hih adr: ADR-0007
func CalculateDiscount(c Contract, o Order) Money { … }
```

```rust
/// Calculates the discount.
///
/// @hih intent: Framework agreement customers get tiered discounts according to the contract.
/// @hih invariant: Discount never > 30 %
pub fn calculate_discount(c: &Contract, o: &Order) -> Money { … }
```

For Go: do **not** write `//hih:` without a space, because this form is reserved for compiler directives.

### Group B: idiomatic special forms

**Python.** As a docstring section in Google/NumPy style (Sphinx/Napoleon ignores unknown sections). The keys are indented and without `@hih`:

```python
def calculate_discount(contract: Contract, order: Order) -> Money:
    """Calculates the discount for framework agreement customers.

    HIH:
        intent: Framework agreement customers get tiered discounts according to
            the contract, not according to the catalog.
        adr: ADR-0007 Persistence only through the repository layer
        invariant: Discount never > 30 %
    """
```

The canonical line form `@hih intent: …` in the docstring is accepted too.

The section starts with a line `HIH:`. Entries are indented deeper than `HIH:`, continuation lines deeper than the key of their entry. The section ends at the first blank line or at the first line that is not indented deeper than `HIH:`.

**C#.** As an XML doc element, which the compiler tolerates:

```csharp
/// <summary>Calculates the discount for framework agreement customers.</summary>
/// <hih key="intent">Framework agreement customers get tiered discounts according to the contract.</hih>
/// <hih key="adr">ADR-0007</hih>
public Money CalculateDiscount(Contract contract, Order order) { … }
```

Rules for C# (since v0.4):

- In the `///` doc comment, the element `<hih key="…">…</hih>` (`form: csharp_xml`) and the canonical line `/// @hih intent: …` (`form: canonical`) are valid. Both are doc forms and may be mixed on the same symbol.
- The element may span several lines. The value is its text content with normalized whitespace; for `adr` and `hih`, "ID, optional short title" applies as in the canonical form.
- `target.line` is the line of the opening `<hih`.
- A `<hih>` without `key`, an unknown key, or a doc comment with `<hih` that is not well-formed XML results in HIH001. Doc comments without `<hih` are not checked as XML.
- Attributes between doc comment and declaration do not break the assignment.

### Group C: languages without a doc convention (since v0.5)

The canonical line is in a comment of the language:

| Language | Example | Assignment |
|---|---|---|
| SQL | `-- @hih intent: Daily close per tenant` or `/* … */` | Symbols (§5) |
| Bash | `# @hih intent: Backs up the database` | Symbols (§5) |
| HCL/Terraform | `# @hih boundary: No public IPs` (also `//`, `/* */`) | Symbols (§5) |
| YAML | `# @hih intent: Production deploy pipeline` | File |
| HTML, Markdown | `<!-- @hih intent: Home page -->` | File |
| CSS | `/* @hih intent: Print view */` | File |

### Group D: sidecar file `<file>.hih.md` (since v0.5)

For files whose language has no binding (COBOL, ABAP, Prolog, JSON, binary and Office formats …), and for files whose code should not be changed (legacy, generated, third-party), the knowledge is in a Markdown file next to the target file: `rules/class23.prolog` → `rules/class23.prolog.hih.md`.

```markdown
# class23.prolog

Free text appears in the readable specification, but it produces no records and lint does not check it.

@hih intent: Rule set for the tariff classification.
@hih adr: ADR-0012

## function: discount/3

@hih intent: Discount per customer group.
@hih invariant: Discount never > 30 %
```

- `@hih` lines before the first symbol heading apply to the target file (`kind: file`).
- Free text belongs to the same target as the `@hih` lines around it. The readable specification takes it over completely (since v0.7.5); rules belong in `@hih` lines, because only those are checked and found by search.
- A level 2 heading of the form `## <kind>: <symbol>` opens a section for a symbol; `kind` is a value from `target.kind` except `file`, `symbol` is in the notation of the language (§5). Any other level 1 or level 2 heading ends the section; following `@hih` lines apply to the file again. Headings from level 3 on do not change the target. If the word before the colon is in lowercase and is not a value from `target.kind` (a typo such as `## methd: …`), this is HIH001 at the heading; the `@hih` lines of the section produce no records.
- `@hih` lines are at the start of a line in a paragraph or a list and follow §3; continuation lines are indented. Text in code blocks is not evaluated.
- Record: `source: sidecar`, `sidecar` = path of the sidecar file, `target.file` = target file, `target.line` = line in the sidecar file.

**General description: `overview.hih.md`** (since v0.7.7). In the project directory (next to `.hih/`) this name stands for the product as a whole and needs no target file, unless there is a file `overview`. It opens the readable specification.

- By hand it says only what the code cannot say: what the product is and for whom. It is short.
- A placeholder on a line of its own takes text from the comments in the code, so that it changes together with the code: `{{parts}}` (every part with its summary), `{{parts | <section>}}` (this section from the main comment of every part), `{{<symbol or file>}}` and `{{<symbol or file> | <section>}}`. How the parts work together is written at each part, in a section of its main comment, and collected here.
- A placeholder or ADR that does not exist is an error when the specification is generated.
- It contains no `@hih` lines; rules belong to the code they apply to (HIH010 at the line).

**When does the sidecar file apply? The project decides** (`sidecar` in `.hih/knowledge/config.yml`, section 6):

- Files whose language has no binding are always in sidecar mode.
- Files under `sidecar.include` (and not under `sidecar.exclude`) are in sidecar mode, even if their language has a binding.
- All other files are in inline mode.
- There is exactly one place per file: a sidecar file for a file in inline mode, inline `@hih` in a file in sidecar mode, and a sidecar file without a target file are HIH010. Findings about the sidecar file itself are at its line 1, findings about an unknown symbol at the heading of that symbol.
- If the language has symbol rules, the target file is parsed anyway: the symbols of the sidecar file must be declarations of the target file (same `kind` and `symbol`, otherwise HIH010), and HIH005/HIH006 apply as for inline.

### Optional: native annotations (checked by the compiler)

Where typos in IDs should be noticed at compile time:

- **Java:** `@Hih(intent = "…", adr = {"ADR-0007"})` with `@Retention(RetentionPolicy.SOURCE)`. This leaves nothing in the bytecode and needs only a `compileOnly` dependency.
- **C#:** `[Hih(Adr = "ADR-0007")]` with `[Conditional("HIH_ANNOTATIONS")]`. If the symbol is not defined, the attribute is not written to the metadata.

The parser reads both forms into the same data model. Mixing both forms on the same symbol is a lint error.

## 5. Assignment rules (which symbol an annotation belongs to)

**Languages with symbol rules:** PHP, TypeScript/JavaScript, Python (since v0.1), Java and C# (since v0.4), C, C++, Go, Rust, Bash, SQL and HCL/Terraform (since v0.5). HTML, CSS, Markdown and YAML are assigned at file level only. Languages without a binding are not read inline but through the sidecar file (group D). Kotlin, Swift and others follow in a later spec version.

1. **Symbol level:** The doc comment directly before a declaration belongs to this declaration. For this, the parser uses Tree-sitter comment and declaration nodes, and for Python the docstring node *inside* the declaration.
2. **File level:** A comment in the file header before the first declaration, separated from it by a blank line, applies to the file.
3. **Module level:** Annotations in the header of the module entry file apply to the whole module: `package-info.java`, `__init__.py`, `index.ts`, `mod.rs`/`lib.rs`, `doc.go`. For languages without such a file there is `.hih-module` (YAML, same data model) in the module directory.
4. **Python files:** The module docstring of a normal file applies to the file (`kind: file`), that of `__init__.py` to the module (`kind: module`).
5. **Inheritance when reading:** Queries return effective annotations. A symbol is also subject to the `adr` and `boundary` entries of its module. Data is stored only at the place of the annotation.

### Symbol names (`target.symbol`)

| Language | Form | Example |
|---|---|---|
| PHP | Namespace from `namespace …;`, class with `\`, member with `::`, property with `::$` | `Billing\DiscountService`, `Billing\DiscountService::calculateDiscount`, `Billing\DiscountService::$rate` |
| TypeScript/JavaScript | File path without extension, `:`, name; members with `.` | `src/inventory/availability:checkAvailability`, `src/inventory/availability:StockService.reserve` |
| Python | Module path from the file path (without `.py`, `/` → `.`, leading `src.` is dropped, `__init__` is dropped), members with `.` | `billing.discount.calculate_discount`, `billing.discount.DiscountService.calculate` |
| Java (since v0.4) | Package from `package …;`, types with `.` (nested types `Outer.Inner`), members with `#` as in Javadoc `{@link}`; overloads share one symbol | `com.acme.billing.DiscountService`, `com.acme.billing.DiscountService#calculateDiscount`, `com.acme.billing.DiscountService#rate` |
| C (since v0.5) | Name (external linkage); `static` declarations `path:name` (path without extension) | `calculate_discount`, `src/billing/discount:round_cents` |
| C++ (since v0.5) | Namespaces and classes with `::`; a definition outside the class (`void Foo::bar()`) is the same symbol as the declaration; templates without parameters; overloads share one symbol | `billing::DiscountService::calculate` |
| Go (since v0.5) | Directory relative to the repo (in the root directory: package name from `package`), `.`, name; methods `directory.Type.Method` (also with a pointer receiver) | `internal/billing.CalculateDiscount`, `internal/billing.Service.Close` |
| Rust (since v0.5) | `<crate>::<module path>::Item`; crate = name of the directory that contains `src/`, or `crate` if `src/` is in the repo root directory; module path from the file under `src/` (`lib.rs`, `main.rs` = crate root, `a/mod.rs` and `a.rs` = `a`) plus inline `mod`; methods from `impl`/`trait` as `…::Type::method` | `crate::billing::calculate_discount`, `billing::discount::DiscountService::calculate` |
| Bash (since v0.5) | File path without extension, `:`, function name | `scripts/backup:dump_db` |
| SQL (since v0.5) | Name from `CREATE [OR REPLACE] TABLE/VIEW/FUNCTION/PROCEDURE/TRIGGER <name>` as written, schema-qualified where applicable; recognized by the token sequence, even where the grammar does not fully know the dialect (PL/SQL, T-SQL, PL/pgSQL bodies) | `billing.daily_close` |
| HCL/Terraform (since v0.5) | Terraform address: `<type>.<name>` for `resource`, `data.<type>.<name>`, `module.<name>`, `var.<name>`, `output.<name>`, `local.<name>` (per attribute in `locals`), `provider.<name>` | `aws_s3_bucket.logs`, `module.vpc`, `var.region` |
| C# (since v0.4) | Namespace from `namespace X { … }` or file-scoped `namespace X;` (nested ones combined), types and members with `.` like XML doc IDs without the `T:`/`M:` prefix; overloads share one symbol | `Billing.DiscountService`, `Billing.DiscountService.CalculateDiscount`, `Billing.DiscountService.Rate` |
| Modules | `kind: module`, `symbol` = module name (PHP: from `.hih-module`, TS: directory path, Python: package name, Java: package name from `package-info.java`, Go: directory from `doc.go`, Rust: module path from `//!`; C#, C, C++, Bash, SQL and HCL have no module level) | `billing` |
| File level | `kind: file`, no `symbol` | – |

In `expected_annotations` of the HIH, targets are given as `symbol`, `module:<name>` or `file:<path>`.

### Declaration kinds and visibility for Java and C# (since v0.4)

| Declaration | `target.kind` |
|---|---|
| Java: class, record, enum. C#: class, struct, record, enum | `class` |
| Java: interface, annotation type (`@interface`). C#: interface, delegate | `interface` |
| Method, constructor; C# also operator | `method` |
| Field; C# also property, event, indexer | `property` |
| Java: field with `static` and `final`, and every field of an interface. C#: `const` | `constant` |

Enum constants are not symbols of their own; a comment on one belongs to the enum.

### Declaration kinds and visibility for the languages from v0.5 on

| Declaration | `target.kind` |
|---|---|
| Function; SQL function, procedure, trigger; Bash function | `function` |
| Method (C++ member function, Go method, Rust `impl`/`trait` function) | `method` |
| struct, union, class, enum; Go type except interface; SQL table and view | `class` |
| Rust `trait`, Go interface | `interface` |
| C/C++ macro and `const`/`constexpr` at file level, Go `const`, Rust `const`/`static`, Terraform `local` | `constant` |
| Global variable (C, C++, Go `var`), C++ data member, Rust field, Terraform `variable` and `output` | `property` |
| `typedef`/`using` alias (C, C++), Rust `type` | `interface` |
| Terraform `resource`, `data`, `module`, `provider` | `resource` |
| Rust `mod` (inline) | `module` |

**Public** (HIH005):

- **C:** everything except `static`.
- **C++:** free functions and variables except `static` ones and those in anonymous namespaces; class members in the `public` section (default: `class` private, `struct` public) if the class is public.
- **Go:** the name starts with an uppercase letter; methods additionally only if their type is public.
- **Rust:** `pub` (not `pub(crate)`, `pub(super)`, `pub(in …)`); methods in `impl Trait for Type` are public if the type is.
- **Bash:** the function name does not start with `_`.
- **SQL, HCL:** all declarations.

**Public** in the sense of `required.intent: public` (HIH005):

- **Java:** `public`; members of an interface or annotation type also without a modifier. Package-private, `protected` and `private` are not public.
- **C#:** `public`; members of an interface also without a modifier. `internal`, `protected` and `private` are not public. Without a modifier, a type is `internal` and a member is `private`.
- In both languages, a member is public only if its enclosing type is public.

## 6. Configuration and levels

`.hih/knowledge/config.yml`:

```yaml
spec: 0.2
languages: [php, typescript, python]
paths: { include: [src/**], exclude: [src/generated/**, vendor/**] }
level: 2                       # level, see below
required:
  intent: public               # none | public | all  (public interfaces)
  module_intent: true          # every module needs intent at module level
hih_tag_policy: contract       # contract | every-change (see section 7)
sidecar:                       # since v0.5: files whose knowledge is in <file>.hih.md (group D)
  include: [legacy/**]
  exclude: []
external_sources: []           # RAG adapters: Confluence, network drives, ticket system
```

| Level | Content | For |
|---|---|---|
| 0 | nothing mandatory, only indexing of existing tags | Getting started, existing code |
| 1 | `adr`/`hih` references must be valid | Start with an ADL |
| 2 | + `intent` on modules and public interfaces | Regular operation |
| 3 | + `invariant`/`boundary` where the HIH requires them | Critical domains |

## 7. Validation: `hih lint`

Language-neutral command line tool. It runs on files, on the diff (`--diff <base>`) or on the whole repo. The severity per level, the required inputs and the exit codes are normative in `rules/lint-rules.yaml`; the table below is the short version.

| Code | Severity | Rule |
|---|---|---|
| HIH001 | Error | Syntax error, unknown key |
| HIH002 | Error | `adr` refers to an ADR that does not exist |
| HIH003 | Warning (error from level 2) | `adr` refers to a `superseded`/`deprecated` ADR. The message names the successor. |
| HIH004 | Error | `hih` refers to an unknown HIH |
| HIH005 | Error depending on `required` | missing `intent` on a public interface or module |
| HIH006 | Error (`invariant`/`boundary` below level 3: warning) | Expected annotation from the HIH is missing (section 8.1); one finding per missing value |
| HIH007 | Warning | Symbol changed in the diff, but `intent` is unchanged around the diff hunk, although the HIH describes a business change. This is a heuristic and only a hint. |
| HIH008 | Warning | More than 5 `hih` references on one symbol (history belongs in Git, not in the comment) |
| HIH009 | Error | Doc tag and native annotation mixed on the same symbol |
| HIH011 | Error | ADL change in the implementation diff (since v0.6): the diff changes `.hih/adl/` and other files at the same time. A diff only under `.hih/adl/` (separate ADR MR) is allowed |
| HIH010 | Error | Annotation in the wrong place (since v0.5): sidecar file without a target file (except `overview.hih.md` in the project directory), `@hih` in that file, sidecar file for a file in inline mode, inline `@hih` in a file in sidecar mode, symbol of the sidecar file is not a declaration of the target file |

`hih_tag_policy`:
- `contract` (default): `@hih hih:` is set only if the HIH changes the business contract of the symbol (intent, invariants, interface).
- `every-change`: Every changed public symbol gets the HIH ID. This gives more traceability and more noise.

**Position of findings:** Findings about an annotation are at its line. Target-related findings (HIH006, HIH008) are at the first annotation of the target; if the target has no annotation, at the declaration, or at line 1 for `file:` targets. Without diff information, `intent: changed` is checked like `intent: required`.

Output formats: human-readable, JSON (`schema/lint-report.schema.json`), **Code Climate JSON** (GitLab code quality report, shown in the merge request; GitLab CE is the first target host) and **SARIF** (GitHub code scanning, later).

## 8. Enforcement for the Coding Agent

An instruction alone is not enough, because agents forget conventions under context pressure. Therefore there are five layers, from soft to hard, plus the protection of the ADL (8.7):

### 8.1 The HIH specifies the expected annotations

The Requirements Agent writes a section **"Expected annotations"** in every HIH:

```yaml
expected_annotations:
  - target: "Billing\\DiscountService::calculateDiscount"
    keys: { intent: changed, adr: [ADR-0007], invariant: ["Discount never > 30 %"], hih: [HIH-7k3f2q] }
  - target: "module:Billing"
    keys: { adr: [ADR-0007] }
```

This makes the annotation duty a **verifiable part of the hypothesis**: `hih lint --hih HIH-7k3f2q` reports differences (HIH006), and the verification in phase 4 checks them. It turns from a style preference into an acceptance criterion.

### 8.2 Instruction in the agent context

`/hih-init` writes a short section into `CLAUDE.md` or `AGENTS.md` (read by Codex, Copilot and Cursor), into the system prompt of the subagent `hih-coding` and into the skill description of `/hih-implement`: the format with an example in the project's language, plus the rule "Maintain the annotations of the changed symbols; implement the expected annotations from the HIH".

### 8.3 Feedback during the work: PostToolUse hook (Claude Code)

After every Edit/Write, `hih lint --files <changed file> --hih <active HIH>` runs. If there are findings, the hook ends with exit code 2, and the finding goes back as feedback to the agent, which corrects it immediately. This is the most effective layer, because the error is fixed in the same work step instead of in the review.

```json
{
  "hooks": {
    "PostToolUse": [{ "matcher": "Edit|Write|MultiEdit",
      "hooks": [{ "type": "command", "command": "hih lint --hook post-edit" }] }],
    "Stop": [{ "hooks": [{ "type": "command", "command": "hih lint --hook stop --diff HEAD" }] }]
  }
}
```

### 8.4 Completion gate: Stop hook

Before the Coding Agent reports its work as finished, `hih lint` runs over the whole diff. If there are errors, stopping is blocked (exit code 2), and the agent must rework. Without complete annotations there is no handover to phase 4. HIH011 does not block stopping (since v0.7.11); it is checked in the merge request.

### 8.5 Pre-commit and CI: for all other agents and for humans

- A `pre-commit`/`lefthook` entry runs `hih lint --diff --staged`.
- A CI job runs `hih lint --diff origin/main --format codeclimate`; GitLab shows the findings as a code quality report in the merge request, and the merge is blocked from level 2 on. On GitHub later in the same way with `--format sarif`.

For agents without a hook mechanism (e.g. Codex, Copilot in the editor), this is the hard limit. Cursor offers its own hooks, there 8.3 is set up in the same way.

### 8.6 Learning loop

Repeated violations of the same kind (e.g. always a missing `invariant` for amounts of money) become an **AI error ticket** (chapter 34 of the book, "AI in the improvement loop"). The correction goes into the prompt of the Coding Agent, into the HIH template or into a new lint rule, not into individual corrections.

### 8.7 Protection of the ADL (since v0.6)

Agents propose, humans accept (`method.md`, "ADL as guardrail"; until v0.6.0 only humans were allowed to change ADRs). How strict the tool is, is set by `adl_protection` in `.hih/config.yml`: `propose` (default) or `locked`. At tool level the following applies:

- **PreToolUse hook (Claude Code)**, before `Edit`, `Write`, `MultiEdit`, `NotebookEdit` and `Bash`; rejection is done with `permissionDecision: deny` and a hint about the allowed way:

  | Access by the agent | `propose` | `locked` |
  |---|---|---|
  | Create or change a proposed ADR with a file tool | allowed | rejected |
  | Change an accepted ADR directly | rejected, `hih adr revise` instead | rejected, `hih adr revise` instead |
  | `hih adr new` (status `proposed`), `hih adr revise`, edit a file in `.hih/adr-revisions/` | allowed | allowed |
  | Set the status to `accepted`: file tool, `hih adr new --status accepted`, `hih adr accept`; `hih adr reject` | rejected | rejected |
  | `Bash` command that names `.hih/adl` | read only, `git add`, `git commit` | read only |
  | Lift `adl_protection: locked` | – | rejected |

- **PostToolUse hook (Claude Code):** If an agent has changed an ADR with a file tool, the hook sets its status to `proposed` and reports this to the agent. Shell write access is locked, because the status cannot be reset reliably there.
- **Accepting:** `hih adr accept <ADR-ID> …` accepts one or more ADRs or their revisions, `hih adr reject <ADR-ID>` discards a revision. Both commands are reserved for humans.
- **Revising:** `hih adr revise <ADR-ID>` creates the copy in `.hih/adr-revisions/`; the accepted version stays in force (since v0.7.11, `method.md`, "Revising an ADR").
- **Other agent environments** (e.g. opencode) usually cannot reset the status themselves after a change. They therefore lock `.hih/adl/` and `hih adr accept` in their permissions for file tools and shell, as with `locked`. A run that changes the ADL anyway aborts and sends no report.
- **Stop hook:** HIH011 is not checked there, only in the merge request. The hook asks the agent once to check newly accepted ADRs against existing code and HIHs (since v0.7.11, `method.md`, "HIHs and ADRs").
- **CI:** HIH011 runs with `hih lint --diff` in the merge request. The path `.hih/adl/` belongs in `CODEOWNERS`; where the host does not enforce code owner approvals (GitLab CE), a protected default branch with merging only by maintainers gives the protection.

## 9. Parser (implementation sketch)

- **Languages with symbol rules** are read through a real parser: Tree-sitter with the grammar of the language (comment and declaration nodes), for Python alternatively the language AST. Comment syntax in strings, text blocks and template literals is therefore not a comment. A new language costs a grammar, the mapping of the declarations, plus conformance cases.
- **Languages without a binding** are not read inline; their knowledge is in the sidecar file (group D), which is read as Markdown. There is no line-based fallback.
- **Error tolerance:** A syntax error in the file does not prevent the other annotations from being read.
- **Incremental:** `git diff --name-only <last index commit>` returns the changed files. Only these are parsed again, and their records are replaced.
- **Output:** records according to section 2 into the index (SQLite + FTS + vectors). In addition there is `hih export --json` for the remote MCP.

## 10. Open points

- [ ] Confirm the default of `hih_tag_policy` (`contract`).
- [ ] Should `invariant` entries optionally become machine-checkable (reference to a test: `@hih invariant: … [test: DiscountTest::testCap]`)?
- [ ] Multiple languages in the free texts (define German/English per project, or allow `intent[en]:`?).
- [x] Initial languages (since v0.1): PHP, TypeScript/JavaScript, Python with symbol rules; all others line-based at file level; the line-based part was replaced in v0.5.
- [x] Java and C# with symbol rules (since v0.4).
- [x] C, C++, Go, Rust, Bash, SQL, HCL with symbol rules, HTML/CSS/Markdown/YAML at file level, sidecar file instead of a line-based fallback (since v0.5).
- [ ] Kotlin, Swift, VB.NET.
