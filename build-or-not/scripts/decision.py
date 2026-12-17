#!/usr/bin/env python3
"""Load and check a decision.json file. Standard library only.

The JSON file is the saved state of a build-or-not run: Claude writes it, render.py turns it into the page.
check() returns a list of problems; an empty list means the file is fine to render.

Usage:
  python decision.py path/to/decision.json      print problems, exit 1 if any
"""
import json
import sys

LEVELS = ("feature", "epic", "product")
CALLS = ("build", "build-smaller", "not-yet", "dont-build")
CONFIDENCE = ("low", "medium", "high")
RISKS = ("value", "usability", "feasibility", "viability")
RATINGS = ("low", "medium", "high")
STATUSES = ("draft", "final")
STRENGTHS = {
    0: "Assumption",
    1: "Opinion",
    2: "Anecdote",
    3: "Data",
    4: "Tested",
}
# Evidence a level needs before a "build" call is well supported (PLAN section 5).
KEY_RISKS = {"feature": ("value",), "epic": ("value",), "product": ("value", "viability")}
BUILD_BAR = {"feature": 2, "epic": 3, "product": 3}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _need(d, key, where, problems, kind=str):
    v = d.get(key)
    if v is None or (kind is str and not str(v).strip()):
        problems.append(f"{where}.{key} is missing")
        return None
    if not isinstance(v, kind):
        problems.append(f"{where}.{key} should be {kind.__name__}")
        return None
    return v


def _enum(value, allowed, where, problems):
    if value is not None and value not in allowed:
        problems.append(f"{where} is {value!r}; use one of {', '.join(allowed)}")


def evidence_index(d):
    return {e.get("id"): e for e in d.get("evidence", []) if isinstance(e, dict)}


def strongest(d, ids):
    """The strongest evidence level among the cited ids, or 0 (assumption) when nothing is cited."""
    idx = evidence_index(d)
    levels = [idx[i].get("strength", 0) for i in ids or [] if i in idx]
    return max(levels) if levels else 0


def check(d):
    p = []
    if not isinstance(d, dict):
        return ["the file should hold one JSON object"]
    for key in ("title", "question", "date"):
        _need(d, key, "decision", p)
    _enum(d.get("level"), LEVELS, "decision.level", p)
    if d.get("level") is None:
        p.append("decision.level is missing")
    _enum(d.get("status", "draft"), STATUSES, "decision.status", p)

    v = _need(d, "verdict", "decision", p, dict) or {}
    _enum(v.get("call"), CALLS, "verdict.call", p)
    _enum(v.get("confidence"), CONFIDENCE, "verdict.confidence", p)
    for key in ("call", "confidence", "summary"):
        if not v.get(key):
            p.append(f"verdict.{key} is missing")

    reasons = d.get("reasons") or []
    if not 1 <= len(reasons) <= 5:
        p.append("reasons: give 1 to 5 key reasons")

    ids = set()
    for i, e in enumerate(d.get("evidence", [])):
        where = f"evidence[{i}]"
        eid = _need(e, "id", where, p)
        if eid in ids:
            p.append(f"{where}.id {eid!r} is used twice")
        ids.add(eid)
        _need(e, "claim", where, p)
        _need(e, "source", where, p)
        s = e.get("strength")
        if s not in STRENGTHS:
            p.append(f"{where}.strength should be 0-4 (0 assumption, 1 opinion, 2 anecdote, 3 data, 4 tested)")

    def cited(obj, where):
        for ref in obj.get("evidence", []) or []:
            if ref not in ids:
                p.append(f"{where} cites {ref!r}, which is not in the evidence list")

    seen = set()
    for i, r in enumerate(d.get("risks", [])):
        where = f"risks[{i}]"
        _enum(r.get("risk"), RISKS, f"{where}.risk", p)
        _enum(r.get("rating"), RATINGS, f"{where}.rating", p)
        _need(r, "summary", where, p)
        seen.add(r.get("risk"))
        cited(r, where)
        for j, a in enumerate(r.get("by_audience") or []):
            w = f"{where}.by_audience[{j}]"
            _need(a, "audience", w, p)
            _enum(a.get("rating"), RATINGS, f"{w}.rating", p)
            _need(a, "summary", w, p)
            cited(a, w)
    missing = [r for r in RISKS if r not in seen]
    if missing:
        p.append(f"risks: rate all four risks; missing {', '.join(missing)}")

    for key in ("problem", "fit", "cost"):
        if isinstance(d.get(key), dict):
            cited(d[key], key)
    for i, r in enumerate(d.get("reasons", [])):
        if isinstance(r, dict):
            cited(r, f"reasons[{i}]")

    for i, ev in enumerate(d.get("evidence", [])):
        claim = str(ev.get("claim", "")).strip().lower()
        if claim.startswith(("no ", "none ", "there is no", "we have no", "nobody ")):
            p.append(f"evidence[{i}] describes something missing ({ev.get('claim')!r}); put it in gaps, not evidence")
    if d.get("gaps") is not None and not isinstance(d.get("gaps"), list):
        p.append("gaps should be a list of strings")

    _enum(d.get("audience", "external"), ("internal", "external", "both"), "decision.audience", p)
    dif = d.get("differentiator")
    if dif is not None:
        if not isinstance(dif, dict) or not dif.get("text"):
            p.append("differentiator needs a text")
        elif dif.get("risk") is not None:
            _enum(dif.get("risk"), RISKS, "differentiator.risk", p)
    for key in d.get("skipped") or []:
        if d.get(key) not in (None, "", []):
            p.append(f"{key} was skipped by the user but has a value ({d.get(key)!r}); leave it out instead of guessing")

    call = v.get("call")
    if call == "not-yet" and not d.get("flip_facts"):
        p.append("a 'not-yet' verdict must list the flip_facts that would decide it")
    if call in ("build", "build-smaller") and not (d.get("next") or {}).get("metrics"):
        p.append("next.metrics: a build call needs at least one success metric")
    if call in ("build", "build-smaller") and not (d.get("next") or {}).get("kill_criteria"):
        p.append("next.kill_criteria: a build call needs at least one kill criterion")
    return p


def auto_warnings(d):
    """Warnings the page always shows, whatever Claude wrote (D11: product build with an untested key risk)."""
    out = []
    level, call = d.get("level"), (d.get("verdict") or {}).get("call")
    if call not in ("build", "build-smaller"):
        return out
    by_risk = {r.get("risk"): r for r in d.get("risks", [])}
    for risk in KEY_RISKS.get(level, ()):
        s = strongest(d, (by_risk.get(risk) or {}).get("evidence"))
        if level == "product" and call == "build" and s < 4:
            out.append(f"The {risk} risk has not been tested yet (strongest evidence: {STRENGTHS[s].lower()}). "
                       f"Test it with a pilot or experiment before committing the full product budget.")
        elif s < BUILD_BAR.get(level, 2):
            out.append(f"The {risk} rating is based on {STRENGTHS[s].lower()}-level evidence only. "
                       f"A {level} decision usually needs {STRENGTHS[BUILD_BAR[level]].lower()} or better here.")
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    problems = check(load(argv[1]))
    for prob in problems:
        print("-", prob)
    if not problems:
        print("OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))


SENSITIVE = [
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "an email address"),
    (r"\+?\d[\d ()-]{8,}\d", "a phone number"),
    (r"\b(between us|off the record|in confidence|confidential|don'?t tell|not for sharing|rumou?r)\b", "something said in confidence"),
    (r"\b(salary|salaries|performance review|sick leave|fired|firing|lay ?offs?|redundanc\w*)\b", "people data"),
]


def sharing_flags(d):
    """Text on the page that may not be meant for its readers. A prompt for the sharing check, not a verdict."""
    import re as _re
    out = []

    def scan(value, where):
        if isinstance(value, str):
            for pat, kind in SENSITIVE:
                m = _re.search(pat, value, _re.I)
                if m:
                    out.append(f"{where} has {kind} ({m.group(0)!r}): ask before sharing")
        elif isinstance(value, dict):
            for k, v in value.items():
                if k not in ("skipped", "date", "decide_by", "level", "status", "lang", "schema_version"):
                    scan(v, f"{where}.{k}" if where else k)
        elif isinstance(value, list):
            for i, v in enumerate(value):
                scan(v, f"{where}[{i}]")
    scan(d, "")
    return out
