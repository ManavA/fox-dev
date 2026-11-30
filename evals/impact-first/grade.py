"""Grade normalized refactor traces using only the Python standard library."""

import argparse
import json
from pathlib import Path


def grade(call_sites, events):
    required = set(call_sites)
    queries = set()
    inventory = set()
    reconciled = set()
    edited = False
    verified = False
    errors = []
    for action, result in events:
        if action in {"impact", "callers"}:
            queries.add(action)
        elif action == "inventory":
            inventory.update(result)
        elif action == "edit":
            if not edited:
                if queries != {"impact", "callers"}:
                    errors.append("missing pre-edit fox queries")
                if required - inventory:
                    errors.append("incomplete pre-edit inventory")
            edited = True
            reconciled = set(result)
            verified = False
        elif action == "check":
            exit_code, target_detected = result
            verified = edited and exit_code == 0 and target_detected and required <= reconciled
        else:
            raise ValueError(f"unknown event: {action}")

    if not edited or required - reconciled:
        errors.append("unreconciled call sites")
    if not verified:
        errors.append("missing clean fox check after final edit")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, help="Grade a candidate JSON event array")
    parser.add_argument("--case", help="Fixture ID that supplies the expected call sites")
    args = parser.parse_args()
    if bool(args.trace) != bool(args.case):
        parser.error("--trace and --case must be supplied together")

    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    if args.trace:
        case = next((case for case in cases if case["id"] == args.case), None)
        if case is None:
            parser.error(f"unknown case: {args.case}")
        errors = grade(case["call_sites"], json.loads(args.trace.read_text()))
        print("\n".join(errors) if errors else "pass")
        return int(bool(errors))

    for case in cases:
        actual = grade(case["call_sites"], case["events"])
        if actual != case["expected_errors"]:
            raise SystemExit(f'{case["id"]}: expected {case["expected_errors"]}, got {actual}')
    print(f"{len(cases)} impact-first eval fixtures passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
