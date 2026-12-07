"""Validate an analyst's evidence record. Run python audit.py RECORD.json."""
import argparse
import json
from pathlib import Path

CHECKS = ("support", "context", "meaning", "figures", "scope", "citation", "conflicts")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def decide(record):
    require(isinstance(record, dict), "Expected an audit object.")
    for key in ("question", "answer", "reviewer", "version"):
        require(filled(record.get(key)), f"Missing {key}.")
    passages = record.get("passages")
    require(isinstance(passages, dict), "Supply passages indexed by source ID.")
    require(all(filled(k) and filled(v) for k, v in passages.items()),
            "Each passage needs an ID and text.")
    claims = record.get("claims")
    require(isinstance(claims, list) and claims, "List all answer claims.")
    require(record.get("coverage_confirmed") is True,
            "Review the entire answer and confirm claim coverage.")
    require(type(record.get("question_answered")) is bool,
            "Record whether the answer addresses the question.")
    needs_revision = not record["question_answered"]
    rejected = False
    for index, claim in enumerate(claims, 1):
        require(isinstance(claim, dict), f"Invalid claim {index}.")
        location = f"Claim {index}"
        require(filled(claim.get("text")) and filled(claim.get("reason")),
                f"{location} needs claim text and reasoning.")
        checks = claim.get("checks")
        require(isinstance(checks, dict) and set(checks) == set(CHECKS),
                f"{location} needs all seven check ratings.")
        require(all(v in ("pass", "fix", "block") for v in checks.values()),
                f"{location} has an unknown rating.")
        evidence = claim.get("evidence")
        require(isinstance(evidence, list), f"{location} needs an evidence list.")
        for item in evidence:
            require(isinstance(item, dict), f"{location} has an invalid citation.")
            source, quote = item.get("source"), item.get("quote")
            require(filled(source) and source in passages and filled(quote)
                    and quote in passages[source], f"{location} citation cannot be traced.")
        failed = any(v != "pass" for v in checks.values())
        require(failed or evidence, f"{location} needs quoted support.")
        if failed:
            require(filled(claim.get("action")), f"{location} needs a corrective action.")
        rejected |= "block" in checks.values()
        needs_revision |= failed
    if rejected:
        return "REJECT"
    return "REVISE" if needs_revision else "ACCEPT"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        record = json.loads(args.record.read_text(encoding="utf-8-sig"))
        print(decide(record))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Incomplete or invalid audit: {exc}\n")


if __name__ == "__main__":
    main()
