"""Read-only check of independently annotated claim ledgers.

This checks annotations and anchors, not the truth or completeness of the
annotations. A matching ledger still requires human/agent semantic review.
"""
import argparse
import json
import re
import sys
from pathlib import Path

if __package__:
    from .review_signals import series, signals
    from .academic_fact_gate import read_document
else:
    from review_signals import series, signals
    from academic_fact_gate import read_document

# These fields belong to the same claim, not merely to the same paragraph.
FIELDS = ("actor", "relation", "outcome", "scope", "direction", "certainty",
          "stage", "evidence", "statistics")
STAGES = {"observed", "inferred", "hypothesized", "planned", "recommended",
          "reported", "not_applicable", "unknown"}

OPTIONAL = ("method", "task", "speech_act", "qualifies", "source_role")


def check_binding(row, paragraph):
    """An optional value locator for a single ordered list in a paragraph."""
    binding = row.get("binding")
    if "binding" not in row:
        return []
    if not isinstance(binding, dict):
        return ["invalid_binding"]
    field = binding.get("statistic")
    label = binding.get("variable")
    source = binding.get("source")
    pos = binding.get("position")
    stats = row.get("statistics")
    if (not all(isinstance(x, str) and x.strip() for x in (label, source, field))
            or type(pos) is not int or pos < 1 or not isinstance(stats, dict)
            or field not in stats):
        return ["invalid_binding"]
    issues = []
    if source not in paragraph:
        issues.append("source_not_found")
    if label not in row["quote"]:
        issues.append("variable_not_found")
    lists = series(row["quote"])
    if len(lists) != 1 or pos > len(lists[0]):
        issues.append("ambiguous_series")
    elif lists[0][pos-1] != stats[field]:
        issues.append("value_position_mismatch")
    return issues


def inspect(doc, rows):
    if not isinstance(rows, list):
        raise ValueError("ledger must be a JSON array")
    indexed, problems = {}, []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each ledger row must be an object")
        key = row.get("id")
        if not isinstance(key, str) or not key or key in indexed:
            raise ValueError("claim IDs must be unique nonempty strings")
        indexed[key] = row
        for field in FIELDS:
            if field not in row or row[field] in ("", None):
                problems.append({"claim": key, "field": field, "issue": "missing_or_unknown"})
            elif field != "statistics" and not isinstance(row[field], str):
                problems.append({"claim": key, "field": field, "issue": "use_canonical_string"})
            elif row[field] == "unknown" or (
                field == "statistics" and isinstance(row[field], dict)
                and any(v == "unknown" for v in row[field].values())
            ):
                problems.append({"claim": key, "field": field, "issue": "missing_or_unknown"})
        if not isinstance(row.get("stage"), str) or row["stage"] not in STAGES:
            problems.append({"claim": key, "field": "stage", "issue": "invalid_stage"})
        if not isinstance(row.get("statistics"), dict):
            problems.append({"claim": key, "field": "statistics", "issue": "must_be_object"})
        else:
            for k, v in row["statistics"].items():
                if not isinstance(k, str) or not isinstance(v, str) or not v:
                    problems.append({"claim": key, "field": "statistics", "issue": "use_exact_strings"})
        para, quote = row.get("paragraph"), row.get("quote")
        if (type(para) is not int or not 1 <= para <= len(doc)
            or not isinstance(quote, str) or not quote.strip()
            or quote not in doc[para-1]):
            problems.append({"claim": key, "field": "quote", "issue": "anchor_not_found"})
        else:
            if doc[para-1].count(quote) > 1:
                problems.append({"claim": key, "field": "quote", "issue": "ambiguous_anchor"})
            for issue in check_binding(row, doc[para-1]):
                problems.append({"claim": key, "field": "binding", "issue": issue})
            stats = row.get("statistics")
            if isinstance(stats, dict):
                for k, value in stats.items():
                    if isinstance(value, str) and re.fullmatch(r"[+−-]?(?:\d+(?:\.\d+)?|\.\d+)%?", value):
                        if not re.search(r"(?<![\d.+−-])" + re.escape(value) + r"(?!\d|\.\d|%)", quote):
                            problems.append({"claim": key, "field": k, "issue": "value_not_in_quote"})
        for field in OPTIONAL:
            if field in row and (not isinstance(row[field], str) or row[field].strip() in ("", "unknown")):
                problems.append({"claim": key, "field": field, "issue": "missing_or_unknown"})
    return indexed, problems

def compare_claims(before_doc, after_doc, before_rows, after_rows):
    b, bp = inspect(before_doc, before_rows)
    a, ap = inspect(after_doc, after_rows)
    changes = []
    flags = []
    for key in sorted(b.keys() | a.keys()):
        if key not in b or key not in a:
            changes.append({"claim": key, "issue": "claim_added" if key not in b else "claim_missing"})
            continue
        left, right = b[key].get("quote"), a[key].get("quote")
        if isinstance(left, str) and isinstance(right, str):
            rules = signals(left, right)
            if rules:
                flags.append({"claim": key, "rules": rules})
        if ("binding" in b[key]) != ("binding" in a[key]):
            flags.append({"claim": key, "rules": ["binding_coverage"]})
        elif isinstance(b[key].get("binding"), dict) and isinstance(a[key].get("binding"), dict):
            for field in ("variable", "statistic", "source", "position"):
                if b[key]["binding"].get(field) != a[key]["binding"].get(field):
                    flags.append({"claim": key, "rules": ["binding_" + field]})
        for k in FIELDS + OPTIONAL:
            if b[key].get(k) != a[key].get(k):
                changes.append({"claim": key, "field": k, "before": b[key].get(k), "after": a[key].get(k)})
    status = "ANNOTATION_DELTA" if changes else (
        "REVIEW_REQUIRED" if bp or ap or flags or not b else "ANNOTATIONS_MATCH")
    return {"status": status, "changes": changes, "review_flags": flags,
            "before_annotation_issues": bp, "after_annotation_issues": ap,
            "claims_before": len(b), "claims_after": len(a),
            "scope": "Checks supplied fields, anchors, numeric bindings and local review cues; independent annotation completeness, meaning, evidence and factual truth still require review."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("before_ledger", type=Path)
    p.add_argument("after_ledger", type=Path)
    args = p.parse_args()
    try:
        b, bt = read_document(args.before)
        a, at = read_document(args.after)
        if bt != at:
            raise ValueError("Compare like document types")
        bl = json.loads(args.before_ledger.read_text(encoding="utf-8-sig"))
        al = json.loads(args.after_ledger.read_text(encoding="utf-8-sig"))
        report = compare_claims(b, a, bl, al)
    except Exception as err:
        print(json.dumps({"status": "INPUT_ERROR", "error": str(err)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return {"ANNOTATIONS_MATCH": 0, "ANNOTATION_DELTA": 1, "REVIEW_REQUIRED": 3}[report["status"]]

if __name__ == "__main__":
    sys.exit(main())
