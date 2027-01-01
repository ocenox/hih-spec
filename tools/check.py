"""Self-check of hih-spec: schemas, rules and conformance cases fit together.

Usage (from the repo root directory):
    python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
    .venv/bin/python tools/check.py

This script is not an implementation for kit or server. It contains a small
reference evaluation of the status machine, the message rules and the ADL digest, so that rules and
expected results of the cases do not drift apart. Annotation and lint cases
are checked only structurally; kit and server do their evaluation.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / "schema"
RULES_DIR = ROOT / "rules"
CONF_DIR = ROOT / "conformance"

errors: list[str] = []


def fail(where: str, msg: str) -> None:
    errors.append(f"{where}: {msg}")


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

def load_schemas() -> tuple[dict[str, dict], Registry]:
    schemas: dict[str, dict] = {}
    registry = Registry()
    for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(doc)
        name = path.name.removesuffix(".schema.json")
        schemas[name] = doc
        registry = registry.with_resource(doc["$id"], Resource.from_contents(doc))
    return schemas, registry


def validator(name: str) -> Draft202012Validator:
    return Draft202012Validator(SCHEMAS[name], registry=REGISTRY)


def schema_errors(name: str, doc) -> list[str]:
    return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in validator(name).iter_errors(doc)]


# ---------------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------------

def load_rules() -> dict[str, dict]:
    return {p.stem: yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(RULES_DIR.glob("*.yaml"))}


def check_versions() -> None:
    """Rule files and READMEs carry the version of the topmost changelog entry."""
    changelog = (ROOT / "docs" / "changelog.md").read_text(encoding="utf-8")
    current = next(line.split()[1] for line in changelog.splitlines() if line.startswith("## "))
    for name, rules in RULES.items():
        if str(rules.get("spec_version")) != current:
            fail(f"rules/{name}.yaml", f"spec_version {rules.get('spec_version')} != changelog {current}")
    for name in ("README.md", "README.de.md"):
        if f"**{current}** (" not in (ROOT / name).read_text(encoding="utf-8"):
            fail(name, f"current version is not {current}")


def check_rules() -> None:
    sm, msgs, rev, lint = RULES["status-machine"], RULES["messages"], RULES["revisions"], RULES["lint-rules"]
    states = set(sm["states"])
    status_enum = set(SCHEMAS["common"]["$defs"]["hihStatus"]["enum"])
    if states != status_enum:
        fail("rules/status-machine.yaml", f"states {sorted(states)} != hihStatus enum {sorted(status_enum)}")
    actor_kinds = set(SCHEMAS["common"]["$defs"]["actorKind"]["enum"])
    for name, t in sm["transitions"].items():
        for s in t["from"] + [t["to"]]:
            if s not in states:
                fail("rules/status-machine.yaml", f"{name}: unknown status {s}")
        for a in t["actors"]:
            if a not in actor_kinds:
                fail("rules/status-machine.yaml", f"{name}: unknown actor kind {a}")
        for g in t.get("guards", []):
            if g not in sm["guards"]:
                fail("rules/status-machine.yaml", f"{name}: unknown guard {g}")
    for s in sm["blocked_flag"]["allowed_in"]:
        if s not in states:
            fail("rules/status-machine.yaml", f"blocked_flag: unknown status {s}")

    msg_types = set(SCHEMAS["ticket-message"]["properties"]["type"]["enum"])
    if set(msgs["types"]) != msg_types:
        fail("rules/messages.yaml", f"types {sorted(msgs['types'])} != schema enum {sorted(msg_types)}")
    for name, m in msgs["types"].items():
        for s in m["states"]:
            if s not in states:
                fail("rules/messages.yaml", f"{name}: unknown status {s}")
        for c in m.get("checks", []):
            if c not in msgs["checks"]:
                fail("rules/messages.yaml", f"{name}: unknown check {c}")
        eff = m.get("effect", {})
        for t in [eff.get("transition"), (eff.get("transition_if") or {}).get("transition"),
                  *((eff.get("transition_by_outcome") or {}).values())]:
            if t and t not in sm["transitions"]:
                fail("rules/messages.yaml", f"{name}: unknown transition {t}")

    sections = set(SCHEMAS["ticket-message"]["$defs"]["section"]["enum"])
    rev_sections = set(rev["content_sections"]) | set(rev["editorial_sections"])
    if rev_sections != sections:
        fail("rules/revisions.yaml", f"sections {sorted(rev_sections)} != schema enum {sorted(sections)}")
    if set(rev["content_sections"]) & set(rev["editorial_sections"]):
        fail("rules/revisions.yaml", "section is both content and editorial")

    wi = RULES["work-items"]
    for s in wi["active_states"] + wi["coverage"]["until_frozen"]["states"] + [wi["coverage"]["frozen_from"]]:
        if s not in states:
            fail("rules/work-items.yaml", f"unknown status {s}")
    for s, st in sm["states"].items():
        if st.get("terminal") and st.get("work_items") not in ("close", "keep_open"):
            fail("rules/status-machine.yaml", f"{s}: work_items must be close or keep_open")

    for code, r in lint["rules"].items():
        if sorted(r["severity"]) != [0, 1, 2, 3]:
            fail("rules/lint-rules.yaml", f"{code}: severity must cover levels 0–3")
        for v in r["severity"].values():
            if v not in ("error", "warning", "disabled"):
                fail("rules/lint-rules.yaml", f"{code}: invalid severity {v}")


# ---------------------------------------------------------------------------
# Reference evaluation of status machine and messages
# ---------------------------------------------------------------------------

def guard_ok(guard: str, hih: dict, adl: list[dict], message: dict | None) -> bool:
    if guard == "acceptance_criteria_present":
        return bool(hih.get("acceptance_criteria"))
    if guard == "falsification_criteria_present":
        return bool(hih.get("falsification_criteria"))
    if guard == "open_questions_resolved":
        return all(q["resolved"] for q in hih.get("open_questions", []))
    if guard == "lint_clean":
        return message is not None and message.get("report", {}).get("lint", {}).get("errors") == 0
    if guard == "base_commit_present":
        return bool(hih.get("base_commit"))
    raise ValueError(f"unknown guard {guard}")


def eval_transition(name: str, hih: dict, actor: dict, adl: list[dict], message: dict | None = None) -> dict:
    sm = RULES["status-machine"]
    t = sm["transitions"].get(name)
    if t is None:
        return {"allowed": False, "error": "unknown_transition"}
    if hih["status"] not in t["from"]:
        return {"allowed": False, "error": "transition_not_allowed"}
    if actor["kind"] not in t["actors"]:
        return {"allowed": False, "error": "actor_not_allowed"}
    if t.get("requires_unblocked") and hih.get("blocked", False):
        return {"allowed": False, "error": "blocked"}
    for g in t.get("guards", []):
        if not guard_ok(g, hih, adl, message):
            return {"allowed": False, "error": "guard_failed", "guard": g}
    return {"allowed": True, "to": t["to"]}


def open_items(thread: list[dict]) -> set[str]:
    """IDs of open question/deviation messages."""
    open_ids: set[str] = set()
    for m in thread:
        if m["type"] in ("question", "deviation"):
            open_ids.add(m["id"])
        elif m["type"] == "answer":
            open_ids.discard(m.get("in_reply_to"))
        elif m["type"] == "hih_revision":
            open_ids -= {x["id"] for x in thread if x["type"] == "deviation"}
    return open_ids


def minimum_change_kind(changed: list[str]) -> str:
    return "content" if set(changed) & set(RULES["revisions"]["content_sections"]) else "editorial"


def eval_message(hih: dict, thread: list[dict], adl: list[dict], msg: dict) -> dict:
    rules = RULES["messages"]["types"]
    if schema_errors("ticket-message", msg):
        return {"accepted": False, "error": "invalid_message"}
    if msg["hih_version"] != hih["version"]:
        return {"accepted": False, "error": "stale_version"}
    r = rules[msg["type"]]
    if msg["author"]["kind"] not in r["authors"]:
        return {"accepted": False, "error": "author_not_allowed"}
    if hih["status"] not in r["states"]:
        return {"accepted": False, "error": "state_not_allowed"}

    by_id = {m["id"]: m for m in thread}
    for check in r.get("checks", []):
        ok = True
        if check == "reply_target_exists":
            ok = msg.get("in_reply_to") in by_id
        elif check == "reply_target_is_question_or_deviation":
            ok = by_id[msg["in_reply_to"]]["type"] in ("question", "deviation")
        elif check == "revision_follows_current_version":
            rv = msg["revision"]
            ok = rv["from_version"] == hih["version"] and rv["to_version"] == rv["from_version"] + 1
        elif check == "change_kind_matches_sections":
            rv = msg["revision"]
            ok = not (minimum_change_kind(rv["changed_sections"]) == "content" and rv["change_kind"] == "editorial")
        elif check == "revision_content_matches_sections":
            rv = msg["revision"]
            ok = "content" not in rv or set(rv["content"]) == set(rv["changed_sections"])
        elif check == "phase_matches_state":
            phase = msg["verification"]["phase"]
            ok = (phase == 2 and hih["status"] == "in_review") or (phase == 4 and hih["status"] == "implemented")
        if not ok:
            return {"accepted": False, "error": check}

    eff = r.get("effect", {})
    transition = eff.get("transition")
    if "transition_by_outcome" in eff:
        transition = eff["transition_by_outcome"][msg["verification"]["outcome"]]
    ti = eff.get("transition_if")
    if ti and msg["revision"]["change_kind"] == ti["change_kind"] and hih["status"] in ti["state"]:
        transition = ti["transition"]

    status = hih["status"]
    if transition:
        res = eval_transition(transition, hih, msg["author"], adl, msg)
        if not res["allowed"]:
            return {"accepted": False, **{k: v for k, v in res.items() if k != "allowed"}}
        status = res["to"]

    version = hih["version"] + (1 if eff.get("increment_version") else 0)
    remaining = open_items(thread + [msg])
    blocked = bool(remaining) and status in RULES["status-machine"]["blocked_flag"]["allowed_in"]
    out = {"accepted": True, "transition": transition, "status_after": status,
           "blocked_after": blocked, "version_after": version}
    return out


# ---------------------------------------------------------------------------
# Reference evaluation of work items (rules/work-items.yaml)
# ---------------------------------------------------------------------------

def subtree(tree: list[dict], key: str) -> list[str]:
    """Item and all descendants in tree order (depth-first, order as in `tree`)."""
    children: dict[str | None, list[str]] = {}
    for item in tree:
        children.setdefault(item["parent"], []).append(item["key"])
    out: list[str] = []

    def walk(k: str) -> None:
        out.append(k)
        for c in children.get(k, []):
            walk(c)

    walk(key)
    return out


def open_descendants(tree: list[dict], key: str) -> list[str]:
    state = {i["key"]: i["state"] for i in tree}
    return [k for k in subtree(tree, key)[1:] if state[k] == "open"]


def eval_work_item(case: dict) -> dict:
    rules = RULES["work-items"]
    tree = [dict(i) for i in case["tree"]]
    hihs = {h["id"]: h for h in case.get("hihs", [])}
    action = case["action"]
    keys = {i["key"] for i in tree}

    if action["type"] == "create":
        key = action["work_item"]
        if key not in keys:
            return {"allowed": False, "error": "unknown_work_item"}
        if next(i for i in tree if i["key"] == key)["state"] != "open":
            return {"allowed": False, "error": "work_item_closed"}
        for h in hihs.values():
            if h["status"] not in rules["active_states"]:
                continue
            a = h["work_item"]
            if key in subtree(tree, a) or a in subtree(tree, key):
                return {"allowed": False, "error": "overlap", "conflicting_hih": h["id"]}
        return {"allowed": True, "covered_items": open_descendants(tree, key)}

    h = hihs[action["hih"]]
    if action["type"] in ("add_child", "close_item"):
        if action["type"] == "add_child":
            tree.append({"key": action["key"], "parent": action["parent"], "state": "open"})
        else:
            next(i for i in tree if i["key"] == action["key"])["state"] = "closed"
        if h["status"] in rules["coverage"]["until_frozen"]["states"]:
            return {"covered_items": open_descendants(tree, h["work_item"])}
        return {"covered_items": list(h["covered_items"])}

    if action["type"] == "complete":
        if action["outcome"] == "confirmed":
            return {"closed": [h["work_item"], *h["covered_items"]]}
        return {"closed": []}
    raise ValueError(action["type"])


# ---------------------------------------------------------------------------
# Conformance cases
# ---------------------------------------------------------------------------

def check_docs(where: str, case: dict) -> None:
    """Check embedded documents against their schemas (except for intentionally invalid ones)."""
    for key, name in (("hih", "hih"), ("message", "ticket-message")):
        if key in case:
            for e in schema_errors(name, case[key]):
                if not (key == "message" and case.get("expected", {}).get("error") == "invalid_message"):
                    fail(where, f"{key} invalid: {e}")
    for adr in case.get("adl", []):
        for e in schema_errors("adr", adr):
            fail(where, f"adl invalid: {e}")
    for m in case.get("thread", []):
        for e in schema_errors("ticket-message", m):
            fail(where, f"thread invalid: {e}")
    for h in case.get("hihs", []) if case["kind"] != "work_item" else []:
        for e in schema_errors("hih", h):
            fail(where, f"hihs invalid: {e}")
    if "config" in case:
        for e in schema_errors("knowledge-config", case["config"]):
            fail(where, f"config invalid: {e}")


def check_case(path: Path) -> None:
    where = str(path.relative_to(ROOT))
    case = json.loads(path.read_text(encoding="utf-8"))
    for e in schema_errors("conformance-case", case):
        fail(where, f"case format: {e}")
        return
    kind, exp = case["kind"], case["expected"]

    if kind == "schema":
        errs = schema_errors(case["schema"], case["document"])
        if exp["valid"] and errs:
            fail(where, f"expected valid, errors: {errs}")
        if not exp["valid"] and not errs:
            fail(where, "expected invalid, but is valid")
        return

    check_docs(where, case)

    if kind == "transition":
        got = eval_transition(case["transition"], case["hih"], case["actor"], case.get("adl", []), case.get("message"))
        if got != exp:
            fail(where, f"expected {exp}, reference returns {got}")
    elif kind == "message":
        got = eval_message(case["hih"], case.get("thread", []), case.get("adl", []), case["message"])
        if got != exp:
            fail(where, f"expected {exp}, reference returns {got}")
    elif kind == "work_item":
        got = eval_work_item(case)
        if got != exp:
            fail(where, f"expected {exp}, reference returns {got}")
    elif kind == "annotation":
        base = path.parent / "files"
        for rel in [case["file"]] + ([case["sidecar"]] if "sidecar" in case else []):
            if not (base / rel).is_file():
                fail(where, f"source file missing: files/{rel}")
        for rec in exp["records"]:
            for e in schema_errors("annotation", rec):
                fail(where, f"expected record invalid: {e}")
    elif kind == "lint":
        base = path.parent / "files"
        for f in case["files"]:
            if not (base / f["path"]).is_file():
                fail(where, f"source file missing: files/{f['path']}")
        codes = set(RULES["lint-rules"]["rules"])
        for f in exp["findings"]:
            if f["code"] not in codes:
                fail(where, f"unknown lint code {f['code']}")


def outline(path: Path) -> list[int]:
    """Heading levels of a Markdown file, without code blocks."""
    levels, code = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            code = not code
        elif not code and re.match(r"#{1,6} ", line):
            levels.append(len(line) - len(line.lstrip("#")))
    return levels


def check_translations() -> None:
    pairs = [(ROOT / "docs" / p.name, p) for p in sorted((ROOT / "docs/de").glob("*.md"))]
    for english, german in [(ROOT / "README.md", ROOT / "README.de.md"), *pairs]:
        if outline(english) != outline(german):
            fail(german.name, f"other headings than {english.relative_to(ROOT)}; update the translation")


def main() -> int:
    check_versions()
    check_rules()
    check_translations()
    cases = sorted(CONF_DIR.rglob("*.json"))
    cases = [c for c in cases if c.name != "case.schema.json" and "files" not in c.relative_to(CONF_DIR).parts]
    for c in cases:
        check_case(c)
    if errors:
        print(f"{len(errors)} errors:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {len(SCHEMAS)} schemas, {len(RULES)} rule files, {len(cases)} conformance cases")
    return 0


SCHEMAS, REGISTRY = load_schemas()
case_schema = json.loads((CONF_DIR / "case.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(case_schema)
SCHEMAS["conformance-case"] = case_schema
REGISTRY = REGISTRY.with_resource(case_schema["$id"], Resource.from_contents(case_schema))
RULES = load_rules()

if __name__ == "__main__":
    sys.exit(main())
