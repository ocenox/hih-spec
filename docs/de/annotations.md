# Spezifikation: HIH-Annotationen im Code

> Übersetzung von [annotations.md](../annotations.md). Maßgeblich ist der englische Text.

> **Zweck:** Projektwissen wird direkt im Code festgehalten. Dieses Dokument legt fest, *wie* das geschieht: ein sprachneutrales Datenmodell, eine kanonische Syntax, Bindungen je Programmiersprache, Zuordnungsregeln, Validierung und die Durchsetzung gegenüber dem Coding Agent.
> **Maschinenlesbar:** Datensatz `schema/annotation.schema.json`, Export `schema/annotation-export.schema.json`, Konfiguration `schema/knowledge-config.schema.json`, Lint-Regeln `rules/lint-rules.yaml`, Bericht `schema/lint-report.schema.json`. Testfälle: `conformance/annotations/`, `conformance/lint/`.

## 1. Entwurfsprinzipien

1. **Ein einziger Tag-Name `@hih`**, die Unterschlüssel stehen im Wert. Das kollidiert nicht mit vorhandenen PHPDoc-, JSDoc- und Javadoc-Tags und lässt sich in TSDoc und Javadoc einmal statt sechsmal registrieren.
2. **Sprachneutrales Datenmodell, sprachspezifische Schreibweise.** Der Parser erzeugt für jede Sprache die gleichen Datensätze.
3. **Idiomatisch, wo die Sprache es verlangt** (Docstring-Abschnitt in Python, XML-Doc in C#). Sonst gilt überall dieselbe Zeile.
4. **Zeilenbasiert und per Regex lesbar.** Auch ohne Parser findet `grep "@hih adr: ADR-0007"` die Stellen in der kanonischen Form; `hih export` findet auch die nativen Formen (z. B. den Python-Abschnitt `HIH:`). Das ist die Voraussetzung dafür, dass kleine Projekte keinen Index brauchen.
5. **Verweisen statt wiederholen.** Entscheidungen stehen im ADL, Hypothesen im Ticket oder lokal in `hih/<ID>/`. Der Code mit seinen Annotationen ist die dauerhafte Spezifikation, eine HIH ist eine Änderung daran (`method.md`). Der Code trägt nur IDs und optional einen Kurztitel.
6. **Wenige Vorgaben.** Was verpflichtend wird, entscheidet die Projektkonfiguration (Abschnitt 6), nicht die Spezifikation.

## 2. Datenmodell

Jede Annotation erzeugt einen Datensatz:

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

### Schlüssel (seit v0.1)

| Schlüssel | Kardinalität | Wert | Bedeutung |
|---|---|---|---|
| `intent` | 0..1 | Freitext, ein bis drei Sätze | Fachliches Was und Warum dieser Einheit, kein Wie |
| `domain` | 0..1 | `Context/Term` | Bounded Context oder Fachbegriff |
| `adr` | 0..n | `ADR-\d{4}` oder `ORG-ADR-\d{4}` [Kurztitel] | Setzt eine Architekturentscheidung um oder unterliegt ihr |
| `hih` | 0..n | `HIH-` + 6 Zeichen (`HIH-7k3f2q`) [Kurztitel] | Durch diese Hypothese entstanden oder im fachlichen Verhalten durch sie geändert |
| `invariant` | 0..n | Freitext | Geschäftsregel, die nie verletzt werden darf |
| `boundary` | 0..n | Freitext | Was hier ausdrücklich nicht geschehen darf (Schicht- und Modulgrenzen, verbotene Abhängigkeiten) |

`ORG-ADR-…` sind Organisations-ADRs, die für mehrere Projekte gelten. HIH-IDs sind zufällig und ab der Erstellung endgültig (`schema/common.schema.json`); sie werden nie umgeschrieben, weder in Dateien noch in Annotationen.

Unbekannte Schlüssel sind ein Lint-Fehler. Neue Schlüssel kommen nur durch eine neue Spezifikationsversion hinzu oder als `x-<name>` (nur für das Projekt gültig, wird indexiert, aber nicht geprüft).

## 3. Kanonische Syntax

```
@hih <key>: <value>
```

- Schreibweise: `@hih` und Schlüssel in Kleinbuchstaben.
- **Fortsetzungszeilen:** Eine folgende Kommentarzeile, die tiefer eingerückt ist als `@hih` und nicht mit `@` beginnt, gehört zum Wert.
- **Mehrere Werte:** eine Zeile pro Wert (`@hih adr: ADR-0007` und `@hih adr: ADR-0012`), keine Kommalisten.
- Bei `adr` und `hih` endet die ID am ersten Leerzeichen, der Rest ist `note`.
- **Normalisierung des Werts:** Fortsetzungszeilen werden mit einem Leerzeichen angehängt, Leerraum wird zu einem Leerzeichen zusammengefasst, Anfang und Ende werden von Leerraum befreit. Ein schließendes `*/` in derselben Zeile gehört nicht zum Wert.
- `target.line` ist die Zeile mit `@hih` (oder mit dem Schlüssel im Python-Abschnitt), nicht die Zeile der Deklaration.

EBNF:

```
annotation   = "@hih" ws key ":" ws value { continuation } ;
key          = "intent" | "domain" | "adr" | "hih" | "invariant" | "boundary" | "x-" ident ;
value        = text ;
continuation = newline comment-prefix indent text ;   (* indented deeper, does not start with "@" *)
```

## 4. Bindungen je Sprache

### Gruppe A: Doc-Kommentare mit Tags. Die kanonische Syntax wird direkt verwendet

**PHP** (PHPDoc; PHPStan, Psalm und phpDocumentor ignorieren unbekannte Tags):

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

**JavaScript / TypeScript** (JSDoc/TSDoc). Für TSDoc wird `@hih` einmal als Block-Tag in `tsdoc.json` registriert, damit `eslint-plugin-tsdoc` nicht warnt:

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

**Java** (Javadoc; für Kotlin mit KDoc gibt es noch keinen Parser). Für Javadoc wird das Tag registriert (`-tag hih:a:"HIH:"`), sonst warnt das Doclet:

```java
/**
 * @hih intent: Runs the nightly accrual of the open items.
 * @hih adr: ADR-0011 Batch runs are idempotent
 */
public void runAccrual(LocalDate day) { … }
```

Java-Annotationen zwischen Javadoc und Deklaration (`@Override`, `@Transactional` …) unterbrechen die Zuordnung nicht.

**Go, Rust, C/C++.** Die kanonische Zeile steht im Doc-Kommentar direkt vor der Deklaration (C/C++: `/** */`, `///` oder `//`; Go: `//`; Rust: `///` für das folgende Element, `//!` für das umschließende Modul):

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

Für Go gilt: `//hih:` **nicht** ohne Leerzeichen schreiben, denn diese Form ist für Compiler-Direktiven reserviert.

### Gruppe B: idiomatische Sonderformen

**Python.** Als Docstring-Abschnitt im Google-/NumPy-Stil (Sphinx/Napoleon ignoriert unbekannte Abschnitte). Die Schlüssel sind eingerückt und stehen ohne `@hih`:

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

Die kanonische Zeilenform `@hih intent: …` im Docstring wird ebenfalls akzeptiert.

Der Abschnitt beginnt mit einer Zeile `HIH:`. Einträge sind tiefer eingerückt als `HIH:`, Fortsetzungszeilen tiefer als der Schlüssel ihres Eintrags. Der Abschnitt endet an der ersten Leerzeile oder an der ersten Zeile, die nicht tiefer eingerückt ist als `HIH:`.

**C#.** Als XML-Doc-Element, das der Compiler toleriert:

```csharp
/// <summary>Calculates the discount for framework agreement customers.</summary>
/// <hih key="intent">Framework agreement customers get tiered discounts according to the contract.</hih>
/// <hih key="adr">ADR-0007</hih>
public Money CalculateDiscount(Contract contract, Order order) { … }
```

Regeln für C# (seit v0.4):

- Im `///`-Doc-Kommentar sind das Element `<hih key="…">…</hih>` (`form: csharp_xml`) und die kanonische Zeile `/// @hih intent: …` (`form: canonical`) gültig. Beide sind Doc-Formen und dürfen am selben Symbol gemischt werden.
- Das Element darf sich über mehrere Zeilen erstrecken. Der Wert ist sein Textinhalt mit normalisiertem Leerraum; für `adr` und `hih` gilt wie in der kanonischen Form „ID, optional Kurztitel“.
- `target.line` ist die Zeile des öffnenden `<hih`.
- Ein `<hih>` ohne `key`, ein unbekannter Schlüssel oder ein Doc-Kommentar mit `<hih`, der kein wohlgeformtes XML ist, führt zu HIH001. Doc-Kommentare ohne `<hih` werden nicht als XML geprüft.
- Attribute zwischen Doc-Kommentar und Deklaration unterbrechen die Zuordnung nicht.

### Gruppe C: Sprachen ohne Doc-Konvention (seit v0.5)

Die kanonische Zeile steht in einem Kommentar der Sprache:

| Sprache | Beispiel | Zuordnung |
|---|---|---|
| SQL | `-- @hih intent: Daily close per tenant` oder `/* … */` | Symbole (§5) |
| Bash | `# @hih intent: Backs up the database` | Symbole (§5) |
| HCL/Terraform | `# @hih boundary: No public IPs` (auch `//`, `/* */`) | Symbole (§5) |
| YAML | `# @hih intent: Production deploy pipeline` | Datei |
| HTML, Markdown | `<!-- @hih intent: Home page -->` | Datei |
| CSS | `/* @hih intent: Print view */` | Datei |

### Gruppe D: Sidecar-Datei `<file>.hih.md` (seit v0.5)

Bei Dateien, für deren Sprache es keine Bindung gibt (COBOL, ABAP, Prolog, JSON, Binär- und Office-Formate …), und bei Dateien, deren Code nicht geändert werden soll (Altbestand, generiert, Drittanbieter), steht das Wissen in einer Markdown-Datei neben der Zieldatei: `rules/class23.prolog` → `rules/class23.prolog.hih.md`.

```markdown
# class23.prolog

Free text appears in the readable specification, but it produces no records and lint does not check it.

@hih intent: Rule set for the tariff classification.
@hih adr: ADR-0012

## function: discount/3

@hih intent: Discount per customer group.
@hih invariant: Discount never > 30 %
```

- `@hih`-Zeilen vor der ersten Symbolüberschrift gelten für die Zieldatei (`kind: file`).
- Freitext gehört zum selben Ziel wie die `@hih`-Zeilen um ihn herum. Die lesbare Spezifikation übernimmt ihn vollständig (seit v0.7.5); Regeln gehören in `@hih`-Zeilen, denn nur diese werden geprüft und von der Suche gefunden.
- Eine Überschrift der Ebene 2 in der Form `## <kind>: <symbol>` eröffnet einen Abschnitt für ein Symbol; `kind` ist ein Wert aus `target.kind` außer `file`, `symbol` steht in der Schreibweise der Sprache (§5). Jede andere Überschrift der Ebene 1 oder 2 beendet den Abschnitt; folgende `@hih`-Zeilen gelten wieder für die Datei. Überschriften ab Ebene 3 ändern das Ziel nicht. Steht das Wort vor dem Doppelpunkt in Kleinbuchstaben und ist es kein Wert aus `target.kind` (ein Tippfehler wie `## methd: …`), ergibt das HIH001 an der Überschrift; die `@hih`-Zeilen des Abschnitts erzeugen keine Datensätze.
- `@hih`-Zeilen stehen am Zeilenanfang in einem Absatz oder einer Liste und folgen §3; Fortsetzungszeilen sind eingerückt. Text in Codeblöcken wird nicht ausgewertet.
- Datensatz: `source: sidecar`, `sidecar` = Pfad der Sidecar-Datei, `target.file` = Zieldatei, `target.line` = Zeile in der Sidecar-Datei.

**Allgemeine Beschreibung: `overview.hih.md`** (seit v0.7.7). Im Projektverzeichnis (neben `.hih/`) steht dieser Name für das Produkt als Ganzes und braucht keine Zieldatei, es sei denn, es gibt eine Datei `overview`. Die Beschreibung eröffnet die lesbare Spezifikation.

- Von Hand steht darin nur, was der Code nicht sagen kann: was das Produkt ist und für wen. Sie ist kurz.
- Ein Platzhalter in einer eigenen Zeile übernimmt Text aus den Kommentaren im Code, sodass er sich zusammen mit dem Code ändert: `{{parts}}` (jeder Teil mit seiner Zusammenfassung), `{{parts | <section>}}` (dieser Abschnitt aus dem Hauptkommentar jedes Teils), `{{<symbol or file>}}` und `{{<symbol or file> | <section>}}`. Wie die Teile zusammenwirken, steht bei jedem Teil in einem Abschnitt seines Hauptkommentars und wird hier zusammengeführt.
- Ein Platzhalter oder ein ADR, den es nicht gibt, ist beim Erzeugen der Spezifikation ein Fehler.
- Die Datei enthält keine `@hih`-Zeilen; Regeln gehören zu dem Code, für den sie gelten (HIH010 an der Zeile).

**Wann gilt die Sidecar-Datei? Das entscheidet das Projekt** (`sidecar` in `.hih/knowledge/config.yml`, Abschnitt 6):

- Dateien, für deren Sprache es keine Bindung gibt, sind immer im Sidecar-Modus.
- Dateien unter `sidecar.include` (und nicht unter `sidecar.exclude`) sind im Sidecar-Modus, auch wenn es für ihre Sprache eine Bindung gibt.
- Alle anderen Dateien sind im Inline-Modus.
- Je Datei gibt es genau einen Ort: Eine Sidecar-Datei zu einer Datei im Inline-Modus, `@hih` inline in einer Datei im Sidecar-Modus und eine Sidecar-Datei ohne Zieldatei sind HIH010. Befunde zur Sidecar-Datei selbst stehen an ihrer Zeile 1, Befunde zu einem unbekannten Symbol an der Überschrift dieses Symbols.
- Hat die Sprache Symbolregeln, wird die Zieldatei trotzdem geparst: Die Symbole der Sidecar-Datei müssen Deklarationen der Zieldatei sein (gleiches `kind` und `symbol`, sonst HIH010), und HIH005/HIH006 gelten wie bei Inline-Annotationen.

### Optional: native Annotationen (vom Compiler geprüft)

Für Fälle, in denen Tippfehler in IDs schon beim Kompilieren auffallen sollen:

- **Java:** `@Hih(intent = "…", adr = {"ADR-0007"})` mit `@Retention(RetentionPolicy.SOURCE)`. Das hinterlässt nichts im Bytecode und braucht nur eine `compileOnly`-Abhängigkeit.
- **C#:** `[Hih(Adr = "ADR-0007")]` mit `[Conditional("HIH_ANNOTATIONS")]`. Ist das Symbol nicht definiert, wird das Attribut nicht in die Metadaten geschrieben.

Der Parser liest beide Formen in dasselbe Datenmodell ein. Beide Formen am selben Symbol zu mischen ist ein Lint-Fehler.

## 5. Zuordnungsregeln (zu welchem Symbol eine Annotation gehört)

**Sprachen mit Symbolregeln:** PHP, TypeScript/JavaScript, Python (seit v0.1), Java und C# (seit v0.4), C, C++, Go, Rust, Bash, SQL und HCL/Terraform (seit v0.5). HTML, CSS, Markdown und YAML werden nur auf Dateiebene zugeordnet. Sprachen ohne Bindung werden nicht inline gelesen, sondern über die Sidecar-Datei (Gruppe D). Kotlin, Swift und weitere folgen in einer späteren Spezifikationsversion.

1. **Symbolebene:** Der Doc-Kommentar direkt vor einer Deklaration gehört zu dieser Deklaration. Der Parser nutzt dafür die Kommentar- und Deklarationsknoten von Tree-sitter und bei Python den Docstring-Knoten *innerhalb* der Deklaration.
2. **Dateiebene:** Ein Kommentar im Dateikopf vor der ersten Deklaration, von ihr durch eine Leerzeile getrennt, gilt für die Datei.
3. **Modulebene:** Annotationen im Kopf der Einstiegsdatei des Moduls gelten für das ganze Modul: `package-info.java`, `__init__.py`, `index.ts`, `mod.rs`/`lib.rs`, `doc.go`. Für Sprachen ohne eine solche Datei gibt es `.hih-module` (YAML, gleiches Datenmodell) im Modulverzeichnis.
4. **Python-Dateien:** Der Modul-Docstring einer normalen Datei gilt für die Datei (`kind: file`), der von `__init__.py` für das Modul (`kind: module`).
5. **Vererbung beim Lesen:** Abfragen liefern die wirksamen Annotationen. Ein Symbol unterliegt auch den `adr`- und `boundary`-Einträgen seines Moduls. Gespeichert wird nur am Ort der Annotation.

### Symbolnamen (`target.symbol`)

| Sprache | Form | Beispiel |
|---|---|---|
| PHP | Namespace aus `namespace …;`, Klasse mit `\`, Member mit `::`, Property mit `::$` | `Billing\DiscountService`, `Billing\DiscountService::calculateDiscount`, `Billing\DiscountService::$rate` |
| TypeScript/JavaScript | Dateipfad ohne Endung, `:`, Name; Member mit `.` | `src/inventory/availability:checkAvailability`, `src/inventory/availability:StockService.reserve` |
| Python | Modulpfad aus dem Dateipfad (ohne `.py`, `/` → `.`, führendes `src.` entfällt, `__init__` entfällt), Member mit `.` | `billing.discount.calculate_discount`, `billing.discount.DiscountService.calculate` |
| Java (seit v0.4) | Package aus `package …;`, Typen mit `.` (verschachtelte Typen `Outer.Inner`), Member mit `#` wie in Javadoc `{@link}`; Überladungen teilen sich ein Symbol | `com.acme.billing.DiscountService`, `com.acme.billing.DiscountService#calculateDiscount`, `com.acme.billing.DiscountService#rate` |
| C (seit v0.5) | Name (externe Bindung); `static`-Deklarationen `path:name` (Pfad ohne Endung) | `calculate_discount`, `src/billing/discount:round_cents` |
| C++ (seit v0.5) | Namespaces und Klassen mit `::`; eine Definition außerhalb der Klasse (`void Foo::bar()`) ist dasselbe Symbol wie die Deklaration; Templates ohne Parameter; Überladungen teilen sich ein Symbol | `billing::DiscountService::calculate` |
| Go (seit v0.5) | Verzeichnis relativ zum Repository (im Wurzelverzeichnis: Package-Name aus `package`), `.`, Name; Methoden `directory.Type.Method` (auch mit Pointer-Receiver) | `internal/billing.CalculateDiscount`, `internal/billing.Service.Close` |
| Rust (seit v0.5) | `<crate>::<module path>::Item`; Crate = Name des Verzeichnisses, das `src/` enthält, oder `crate`, wenn `src/` im Wurzelverzeichnis des Repositorys liegt; Modulpfad aus der Datei unter `src/` (`lib.rs`, `main.rs` = Crate-Wurzel, `a/mod.rs` und `a.rs` = `a`) plus Inline-`mod`; Methoden aus `impl`/`trait` als `…::Type::method` | `crate::billing::calculate_discount`, `billing::discount::DiscountService::calculate` |
| Bash (seit v0.5) | Dateipfad ohne Endung, `:`, Funktionsname | `scripts/backup:dump_db` |
| SQL (seit v0.5) | Name aus `CREATE [OR REPLACE] TABLE/VIEW/FUNCTION/PROCEDURE/TRIGGER <name>` wie geschrieben, gegebenenfalls mit Schema; erkannt an der Tokenfolge, auch wo die Grammatik den Dialekt nicht vollständig kennt (Rümpfe in PL/SQL, T-SQL, PL/pgSQL) | `billing.daily_close` |
| HCL/Terraform (seit v0.5) | Terraform-Adresse: `<type>.<name>` für `resource`, `data.<type>.<name>`, `module.<name>`, `var.<name>`, `output.<name>`, `local.<name>` (je Attribut in `locals`), `provider.<name>` | `aws_s3_bucket.logs`, `module.vpc`, `var.region` |
| C# (seit v0.4) | Namespace aus `namespace X { … }` oder dateiweitem `namespace X;` (verschachtelte zusammengesetzt), Typen und Member mit `.` wie XML-Doc-IDs ohne das Präfix `T:`/`M:`; Überladungen teilen sich ein Symbol | `Billing.DiscountService`, `Billing.DiscountService.CalculateDiscount`, `Billing.DiscountService.Rate` |
| Module | `kind: module`, `symbol` = Modulname (PHP: aus `.hih-module`, TS: Verzeichnispfad, Python: Package-Name, Java: Package-Name aus `package-info.java`, Go: Verzeichnis aus `doc.go`, Rust: Modulpfad aus `//!`; C#, C, C++, Bash, SQL und HCL haben keine Modulebene) | `billing` |
| Dateiebene | `kind: file`, kein `symbol` | – |

In `expected_annotations` der HIH werden Ziele als `symbol`, `module:<name>` oder `file:<path>` angegeben.

### Deklarationsarten und Sichtbarkeit für Java und C# (seit v0.4)

| Deklaration | `target.kind` |
|---|---|
| Java: class, record, enum. C#: class, struct, record, enum | `class` |
| Java: interface, Annotationstyp (`@interface`). C#: interface, delegate | `interface` |
| Methode, Konstruktor; in C# auch Operator | `method` |
| Feld; in C# auch Property, Event, Indexer | `property` |
| Java: Feld mit `static` und `final` sowie jedes Feld eines Interface. C#: `const` | `constant` |

Enum-Konstanten sind keine eigenen Symbole; ein Kommentar an einer solchen Konstante gehört zum Enum.

### Deklarationsarten und Sichtbarkeit für die Sprachen ab v0.5

| Deklaration | `target.kind` |
|---|---|
| Funktion; SQL-Funktion, -Prozedur, -Trigger; Bash-Funktion | `function` |
| Methode (C++-Memberfunktion, Go-Methode, Rust-Funktion in `impl`/`trait`) | `method` |
| struct, union, class, enum; Go-Typ außer Interface; SQL-Tabelle und -View | `class` |
| Rust `trait`, Go-Interface | `interface` |
| C/C++-Makro und `const`/`constexpr` auf Dateiebene, Go `const`, Rust `const`/`static`, Terraform `local` | `constant` |
| Globale Variable (C, C++, Go `var`), C++-Datenmember, Rust-Feld, Terraform `variable` und `output` | `property` |
| `typedef`/`using`-Alias (C, C++), Rust `type` | `interface` |
| Terraform `resource`, `data`, `module`, `provider` | `resource` |
| Rust `mod` (inline) | `module` |

**Öffentlich** (HIH005):

- **C:** alles außer `static`.
- **C++:** freie Funktionen und Variablen, ausgenommen `static` und solche in anonymen Namespaces; Klassenmember im Abschnitt `public` (Voreinstellung: `class` private, `struct` public), wenn die Klasse öffentlich ist.
- **Go:** Der Name beginnt mit einem Großbuchstaben; Methoden zusätzlich nur, wenn ihr Typ öffentlich ist.
- **Rust:** `pub` (nicht `pub(crate)`, `pub(super)`, `pub(in …)`); Methoden in `impl Trait for Type` sind öffentlich, wenn der Typ es ist.
- **Bash:** Der Funktionsname beginnt nicht mit `_`.
- **SQL, HCL:** alle Deklarationen.

**Öffentlich** im Sinne von `required.intent: public` (HIH005):

- **Java:** `public`; Member eines Interface oder Annotationstyps auch ohne Modifier. Package-private, `protected` und `private` sind nicht öffentlich.
- **C#:** `public`; Member eines Interface auch ohne Modifier. `internal`, `protected` und `private` sind nicht öffentlich. Ohne Modifier ist ein Typ `internal` und ein Member `private`.
- In beiden Sprachen ist ein Member nur öffentlich, wenn sein umschließender Typ öffentlich ist.

## 6. Konfiguration und Stufen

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

| Stufe | Inhalt | Für |
|---|---|---|
| 0 | nichts verpflichtend, nur Indexierung vorhandener Tags | Einstieg, Bestandscode |
| 1 | `adr`-/`hih`-Verweise müssen gültig sein | Start mit einem ADL |
| 2 | + `intent` an Modulen und öffentlichen Schnittstellen | Regelbetrieb |
| 3 | + `invariant`/`boundary`, wo die HIH sie verlangt | Kritische Domänen |

## 7. Validierung: `hih lint`

Sprachneutrales Kommandozeilenwerkzeug. Es läuft über Dateien, über den Diff (`--diff <base>`) oder über das ganze Repository. Der Schweregrad je Stufe, die benötigten Eingaben und die Exit-Codes sind in `rules/lint-rules.yaml` normativ festgelegt; die folgende Tabelle ist die Kurzfassung.

| Code | Schweregrad | Regel |
|---|---|---|
| HIH001 | Fehler | Syntaxfehler, unbekannter Schlüssel |
| HIH002 | Fehler | `adr` verweist auf einen ADR, den es nicht gibt |
| HIH003 | Warnung (ab Stufe 2 Fehler) | `adr` verweist auf einen ADR mit Status `superseded`/`deprecated`. Die Meldung nennt den Nachfolger. |
| HIH004 | Fehler | `hih` verweist auf eine unbekannte HIH |
| HIH005 | Fehler, abhängig von `required` | fehlendes `intent` an einer öffentlichen Schnittstelle oder einem Modul |
| HIH006 | Fehler (`invariant`/`boundary` unter Stufe 3: Warnung) | Erwartete Annotation aus der HIH fehlt (Abschnitt 8.1); ein Befund je fehlendem Wert |
| HIH007 | Warnung | Symbol im Diff geändert, `intent` aber rund um den Diff-Hunk unverändert, obwohl die HIH eine fachliche Änderung beschreibt. Das ist eine Heuristik und nur ein Hinweis. |
| HIH008 | Warnung | Mehr als 5 `hih`-Verweise an einem Symbol (die Historie gehört in Git, nicht in den Kommentar) |
| HIH009 | Fehler | Doc-Tag und native Annotation am selben Symbol gemischt |
| HIH011 | Fehler | ADL-Änderung im Implementierungs-Diff (seit v0.6): Der Diff ändert `.hih/adl/` und gleichzeitig andere Dateien. Ein Diff nur unter `.hih/adl/` (eigener ADR-MR) ist erlaubt |
| HIH010 | Fehler | Annotation am falschen Ort (seit v0.5): Sidecar-Datei ohne Zieldatei (außer `overview.hih.md` im Projektverzeichnis), `@hih` in dieser Datei, Sidecar-Datei zu einer Datei im Inline-Modus, `@hih` inline in einer Datei im Sidecar-Modus, Symbol der Sidecar-Datei ist keine Deklaration der Zieldatei |

`hih_tag_policy`:
- `contract` (Voreinstellung): `@hih hih:` wird nur gesetzt, wenn die HIH den fachlichen Vertrag des Symbols ändert (Intent, Invarianten, Schnittstelle).
- `every-change`: Jedes geänderte öffentliche Symbol erhält die HIH-ID. Das bringt mehr Nachverfolgbarkeit und mehr Rauschen.

**Position der Befunde:** Befunde zu einer Annotation stehen an deren Zeile. Zielbezogene Befunde (HIH006, HIH008) stehen an der ersten Annotation des Ziels; hat das Ziel keine Annotation, an der Deklaration oder bei `file:`-Zielen an Zeile 1. Ohne Diff-Informationen wird `intent: changed` wie `intent: required` geprüft.

Ausgabeformate: menschenlesbar, JSON (`schema/lint-report.schema.json`), **Code Climate JSON** (Code-Quality-Bericht von GitLab, wird im Merge Request angezeigt; GitLab CE ist die erste Zielplattform) und **SARIF** (GitHub Code Scanning, später).

## 8. Durchsetzung gegenüber dem Coding Agent

Eine Anweisung allein reicht nicht, weil Agenten Konventionen unter Kontextdruck vergessen. Deshalb gibt es fünf Schichten, von weich bis hart, dazu den Schutz des ADL (8.7):

### 8.1 Die HIH legt die erwarteten Annotationen fest

Der Requirements Agent schreibt in jede HIH einen Abschnitt **„Expected annotations“** (erwartete Annotationen):

```yaml
expected_annotations:
  - target: "Billing\\DiscountService::calculateDiscount"
    keys: { intent: changed, adr: [ADR-0007], invariant: ["Discount never > 30 %"], hih: [HIH-7k3f2q] }
  - target: "module:Billing"
    keys: { adr: [ADR-0007] }
```

Damit wird die Annotationspflicht zu einem **prüfbaren Teil der Hypothese**: `hih lint --hih HIH-7k3f2q` meldet Abweichungen (HIH006), und die Verifikation in Phase 4 prüft sie. Aus einer Stilfrage wird ein Akzeptanzkriterium.

### 8.2 Anweisung im Agentenkontext

`/hih-init` schreibt einen kurzen Abschnitt in `CLAUDE.md` oder `AGENTS.md` (wird von Codex, Copilot und Cursor gelesen), in den System-Prompt des Subagenten `hih-coding` und in die Skill-Beschreibung von `/hih-implement`: das Format mit einem Beispiel in der Sprache des Projekts sowie die Regel „Maintain the annotations of the changed symbols; implement the expected annotations from the HIH“ (die Annotationen der geänderten Symbole pflegen und die erwarteten Annotationen aus der HIH umsetzen).

### 8.3 Rückmeldung während der Arbeit: PostToolUse-Hook (Claude Code)

Nach jedem Edit/Write läuft `hih lint --files <changed file> --hih <active HIH>`. Gibt es Befunde, endet der Hook mit Exit-Code 2, und der Befund geht als Rückmeldung an den Agenten, der ihn sofort korrigiert. Das ist die wirksamste Schicht, weil der Fehler im selben Arbeitsschritt behoben wird und nicht erst im Review.

```json
{
  "hooks": {
    "PostToolUse": [{ "matcher": "Edit|Write|MultiEdit",
      "hooks": [{ "type": "command", "command": "hih lint --hook post-edit" }] }],
    "Stop": [{ "hooks": [{ "type": "command", "command": "hih lint --hook stop --diff HEAD" }] }]
  }
}
```

### 8.4 Abschlussprüfung: Stop-Hook

Bevor der Coding Agent seine Arbeit als fertig meldet, läuft `hih lint` über den gesamten Diff. Gibt es Fehler, wird das Beenden blockiert (Exit-Code 2), und der Agent muss nacharbeiten. Ohne vollständige Annotationen gibt es keine Übergabe an Phase 4. HIH011 blockiert das Beenden nicht (seit v0.7.11); geprüft wird die Regel im Merge Request.

### 8.5 Pre-Commit und CI: für alle anderen Agenten und für Menschen

- Ein `pre-commit`-/`lefthook`-Eintrag führt `hih lint --diff --staged` aus.
- Ein CI-Job führt `hih lint --diff origin/main --format codeclimate` aus; GitLab zeigt die Befunde als Code-Quality-Bericht im Merge Request, und ab Stufe 2 wird der Merge blockiert. Auf GitHub später ebenso mit `--format sarif`.

Für Agenten ohne Hook-Mechanismus (z. B. Codex, Copilot im Editor) ist das die harte Grenze. Cursor bietet eigene Hooks, dort wird 8.3 auf die gleiche Weise eingerichtet.

### 8.6 Lernschleife

Wiederholte Verstöße derselben Art (z. B. immer ein fehlendes `invariant` bei Geldbeträgen) werden zu einem **KI-Fehler-Ticket** (Kapitel 34 des Buchs, „KI in der Verbesserungsschleife“). Die Korrektur fließt in den Prompt des Coding Agent, in die HIH-Vorlage oder in eine neue Lint-Regel, nicht in Einzelkorrekturen.

### 8.7 Schutz des ADL (seit v0.6)

Agenten schlagen vor, Menschen akzeptieren (`method.md`, „ADL als Leitplanke“; bis v0.6.0 durften nur Menschen ADRs ändern). Wie streng das Werkzeug ist, legt `adl_protection` in `.hih/config.yml` fest: `propose` (Voreinstellung) oder `locked`. Auf Werkzeugebene gilt:

- **PreToolUse-Hook (Claude Code)**, vor `Edit`, `Write`, `MultiEdit`, `NotebookEdit` und `Bash`; abgelehnt wird mit `permissionDecision: deny` und einem Hinweis auf den erlaubten Weg:

  | Zugriff durch den Agenten | `propose` | `locked` |
  |---|---|---|
  | Vorgeschlagenen ADR mit einem Dateiwerkzeug anlegen oder ändern | erlaubt | abgelehnt |
  | Angenommenen ADR direkt ändern | abgelehnt, stattdessen `hih adr revise` | abgelehnt, stattdessen `hih adr revise` |
  | `hih adr new` (Status `proposed`), `hih adr revise`, Datei in `.hih/adr-revisions/` bearbeiten | erlaubt | erlaubt |
  | Status auf `accepted` setzen: Dateiwerkzeug, `hih adr new --status accepted`, `hih adr accept`; `hih adr reject` | abgelehnt | abgelehnt |
  | `Bash`-Befehl, der `.hih/adl` nennt | nur lesen, `git add`, `git commit` | nur lesen |
  | `adl_protection: locked` aufheben | – | abgelehnt |

- **PostToolUse-Hook (Claude Code):** Hat ein Agent einen ADR mit einem Dateiwerkzeug geändert, setzt der Hook dessen Status auf `proposed` und meldet das dem Agenten. Der Schreibzugriff über die Shell ist gesperrt, weil sich der Status dort nicht zuverlässig zurücksetzen lässt.
- **Akzeptieren:** `hih adr accept <ADR-ID> …` nimmt einen oder mehrere ADRs oder deren Überarbeitungen an, `hih adr reject <ADR-ID>` verwirft eine Überarbeitung. Beide Befehle sind Menschen vorbehalten.
- **Überarbeiten:** `hih adr revise <ADR-ID>` legt die Kopie in `.hih/adr-revisions/` an; die angenommene Fassung gilt weiter (seit v0.7.11, `method.md`, „Einen ADR überarbeiten“).
- **Andere Agentenumgebungen** (z. B. opencode) können den Status nach einer Änderung meist nicht selbst zurücksetzen. Sie sperren deshalb `.hih/adl/` und `hih adr accept` in ihren Berechtigungen für Dateiwerkzeuge und Shell, wie bei `locked`. Ein Lauf, der das ADL trotzdem ändert, bricht ab und sendet keinen Bericht.
- **Stop-Hook:** HIH011 wird dort nicht geprüft, nur im Merge Request. Der Hook fordert den Agenten einmal auf, neu angenommene ADRs gegen bestehenden Code und HIHs zu prüfen (seit v0.7.11, `method.md`, „HIHs und ADRs“).
- **CI:** HIH011 läuft mit `hih lint --diff` im Merge Request. Der Pfad `.hih/adl/` gehört in `CODEOWNERS`; wo die Plattform Freigaben durch Code Owner nicht erzwingt (GitLab CE), bietet ein geschützter Standardbranch, in den nur Maintainer mergen dürfen, den Schutz.

## 9. Parser (Skizze der Implementierung)

- **Sprachen mit Symbolregeln** werden über einen echten Parser gelesen: Tree-sitter mit der Grammatik der Sprache (Kommentar- und Deklarationsknoten), bei Python alternativ der AST der Sprache. Kommentarsyntax in Strings, Textblöcken und Template-Literalen ist daher kein Kommentar. Eine neue Sprache kostet eine Grammatik, die Abbildung der Deklarationen und Konformitätsfälle.
- **Sprachen ohne Bindung** werden nicht inline gelesen; ihr Wissen steht in der Sidecar-Datei (Gruppe D), die als Markdown gelesen wird. Es gibt keinen zeilenbasierten Fallback.
- **Fehlertoleranz:** Ein Syntaxfehler in der Datei verhindert nicht, dass die übrigen Annotationen gelesen werden.
- **Inkrementell:** `git diff --name-only <last index commit>` liefert die geänderten Dateien. Nur diese werden neu geparst, und ihre Datensätze werden ersetzt.
- **Ausgabe:** Datensätze nach Abschnitt 2 in den Index (SQLite + FTS + Vektoren). Zusätzlich gibt es `hih export --json` für den entfernten MCP.

## 10. Offene Punkte

- [ ] Die Voreinstellung von `hih_tag_policy` (`contract`) bestätigen.
- [ ] Sollen `invariant`-Einträge optional maschinell prüfbar werden (Verweis auf einen Test: `@hih invariant: … [test: DiscountTest::testCap]`)?
- [ ] Mehrsprachigkeit der Freitexte (Deutsch/Englisch je Projekt festlegen oder `intent[en]:` zulassen?).
- [x] Anfangssprachen (seit v0.1): PHP, TypeScript/JavaScript, Python mit Symbolregeln; alle anderen zeilenbasiert auf Dateiebene; der zeilenbasierte Teil wurde in v0.5 ersetzt.
- [x] Java und C# mit Symbolregeln (seit v0.4).
- [x] C, C++, Go, Rust, Bash, SQL, HCL mit Symbolregeln, HTML/CSS/Markdown/YAML auf Dateiebene, Sidecar-Datei statt eines zeilenbasierten Fallbacks (seit v0.5).
- [ ] Kotlin, Swift, VB.NET.
