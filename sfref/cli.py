"""sfref: validate / census Claude Code session JSONL. Prints counts only."""
import argparse
import json
import sys

from . import __version__
from .validate import scan, is_clean, unknown_share


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sfref", description=__doc__)
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("files", nargs="+", help="session .jsonl files (use - for stdin)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 on unknown types or field problems (default: only on unparsable lines)")
    a = ap.parse_args(argv)
    lines = []
    for p in a.files:
        if p == "-":
            lines.extend(sys.stdin)
        else:
            with open(p, encoding="utf-8", errors="replace") as f:
                lines.extend(f)
    s = scan(lines)
    s["unknown_share"] = round(unknown_share(s), 4)
    if a.json:
        print(json.dumps(s, indent=2, sort_keys=True))
    else:
        print("lines: %d  unknown share: %.1f%%  bad json: %d  invalid: %d" % (
            s["lines"], 100 * s["unknown_share"], s["bad_json"], s["invalid"]))
        for title, key in (("known", "known"), ("UNKNOWN types", "unknown_types"),
                           ("unknown attachment types", "unknown_attachment_types"),
                           ("unknown system subtypes", "unknown_system_subtypes"),
                           ("field problems", "field_problems")):
            d = s[key]
            if d:
                print(title + ":")
                for k, v in sorted(d.items(), key=lambda kv: -kv[1]):
                    print("  %-32s %d" % (k, v))
    bad = s["bad_json"] or s["invalid"]
    if a.strict:
        bad = not is_clean(s)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
