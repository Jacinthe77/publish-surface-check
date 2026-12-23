import argparse
import json
import sys
from dataclasses import asdict

from .core import check, load_entries, stale_entries, validate_entries


def _print_entry(e):
    mark = {"supported": "YES ", "unsupported": "NO  ",
            "partial": "PART", "unknown": "?   "}[e.status]
    print(f"[{mark}] {e.platform} / {e.surface} / {e.feature}")
    if e.how:
        print(f"       how: {e.how}")
    if e.notes:
        print(f"       note: {e.notes}")
    print(f"       verified {e.verified_at} ({e.confidence}) — {e.source}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="publish-surface-check",
        description="Before you publish: does this feature exist on this surface?")
    ap.add_argument("--data", help="path to surfaces.json (default: bundled dataset)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="look up a feature across surfaces")
    c.add_argument("--platform", required=True)
    c.add_argument("--feature", required=True)
    c.add_argument("--surface", help="narrow to one surface")
    c.add_argument("--json", action="store_true")

    sub.add_parser("list", help="list every entry")
    sub.add_parser("validate", help="validate the dataset (CI gate)")
    s = sub.add_parser("stale", help="entries past their re-verification age")
    s.add_argument("--days", type=int, default=90)

    args = ap.parse_args(argv)
    entries = load_entries(args.data)

    if args.cmd == "validate":
        errors = validate_entries(entries)
        for e in errors:
            print("FAIL", e)
        print(f"{len(entries)} entries checked, {len(errors)} errors")
        return 1 if errors else 0
    if args.cmd == "list":
        for e in entries:
            _print_entry(e)
        return 0
    if args.cmd == "stale":
        stale = stale_entries(entries, args.days)
        for e in stale:
            _print_entry(e)
        print(f"{len(stale)} entries older than {args.days} days need re-verification")
        return 0

    found = check(entries, args.platform, args.feature, args.surface)
    if args.json:
        print(json.dumps([asdict(e) for e in found], ensure_ascii=False, indent=2))
    elif not found:
        print("No verified entry. That means unknown — verify on the exact "
              "surface before asking anyone to sign in, scan or take over.")
    else:
        for e in found:
            _print_entry(e)
    # Exit 2 when the exact surface asked about cannot do it, so agents and
    # CI can gate on it. Unknown (no entry) is exit 3, never a silent pass.
    if not found:
        return 3
    if args.surface and all(e.status == "unsupported" for e in found):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
