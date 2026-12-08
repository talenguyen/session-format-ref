"""Validate session-log JSONL lines against the catalogue. Stdlib only.

Reports counts and sanitised labels only; never echoes field values.
"""
import json
import re
from collections import Counter

from .catalogue import CATALOGUE

_LABEL = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,39}$")
_PY = {"str": str, "int": int, "bool": bool, "obj": dict, "list": list}

ENTRY = {c["id"]: c for c in CATALOGUE if c["kind"] == "entry"}
ATTACH = {c["id"]: c for c in CATALOGUE if c["kind"] == "attachment"}
SYSTEM = {c["id"]: c for c in CATALOGUE if c["kind"] == "system-subtype"}
BLOCK = {c["id"]: c for c in CATALOGUE if c["kind"] == "content-block"}


def label(value):
    """Safe-to-paste label: identifier-like and <=40 chars, else '?'."""
    return value if isinstance(value, str) and _LABEL.match(value) else "?"


def type_ok(value, t):
    if t == "any":
        return True
    if t == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, _PY[t])


def check_fields(rec, spec):
    """Return list of problem strings (field names only) for one record."""
    problems = []
    for f, t in spec["req"].items():
        if f not in rec:
            problems.append("missing:" + f)
    for f, t in {**spec["opt"], **spec["req"]}.items():
        if f in rec and rec[f] is not None and not type_ok(rec[f], t):
            problems.append("type:" + f)
    return problems


def classify(rec):
    """Return (kind, label, problems). kind in known|unknown|invalid."""
    if not isinstance(rec, dict):
        return "invalid", "not-an-object", []
    t = rec.get("type")
    if not isinstance(t, str):
        return "invalid", "no-type", []
    lab = label(t)
    if t not in ENTRY:
        return "unknown", lab, []
    problems = check_fields(rec, ENTRY[t])
    if t == "attachment" and isinstance(rec.get("attachment"), dict):
        at = rec["attachment"].get("type")
        if at in ATTACH:
            problems += ["attachment." + p for p in check_fields(rec["attachment"], ATTACH[at])]
    if t == "system" and rec.get("subtype") in SYSTEM:
        problems += check_fields(rec, SYSTEM[rec["subtype"]])
    return "known", lab, problems


def scan(lines):
    """Scan an iterable of JSONL lines. Returns a summary dict (counts only)."""
    types = Counter()
    unknown = Counter()
    unknown_attach = Counter()
    unknown_system = Counter()
    problems = Counter()
    total = bad_json = invalid = 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        total += 1
        try:
            rec = json.loads(line)
        except ValueError:
            bad_json += 1
            continue
        kind, lab, probs = classify(rec)
        if kind == "invalid":
            invalid += 1
        elif kind == "unknown":
            unknown[lab] += 1
        else:
            types[lab] += 1
            for p in probs:
                problems[lab + ":" + p] += 1
            if lab == "attachment":
                a = rec.get("attachment")
                at = a.get("type") if isinstance(a, dict) else None
                if at not in ATTACH:
                    unknown_attach[label(at)] += 1
            if lab == "system" and "subtype" in rec and rec["subtype"] not in SYSTEM:
                unknown_system[label(rec["subtype"])] += 1
    return {
        "lines": total, "bad_json": bad_json, "invalid": invalid,
        "known": dict(types), "unknown_types": dict(unknown),
        "unknown_attachment_types": dict(unknown_attach),
        "unknown_system_subtypes": dict(unknown_system),
        "field_problems": dict(problems),
    }


def unknown_share(summary):
    n = summary["lines"]
    u = sum(summary["unknown_types"].values())
    return u / n if n else 0.0


def is_clean(summary):
    return not (summary["bad_json"] or summary["invalid"] or summary["unknown_types"]
                or summary["unknown_attachment_types"] or summary["field_problems"])
