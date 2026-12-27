# Cyberstorm007 | github.com/Cyberstorm007
"""Compare two CSV exports and flag changes that could break an import."""
import argparse
import csv
import json
from collections import Counter
from decimal import Decimal, InvalidOperation


def profile(stream):
    rows = csv.reader(stream, strict=True)
    names = next(rows, [])
    if not names or len(set(names)) != len(names) or not all(n.strip() for n in names):
        raise ValueError("expected unique nonempty headers")
    counts = {name: Counter() for name in names}
    for row in rows:
        if len(row) != len(names):
            raise ValueError(f"wrong number of columns at line {rows.line_num}")
        for name, raw in zip(names, row):
            value = raw.strip()
            try:
                numeric = Decimal(value).is_finite() if value else False
            except InvalidOperation:
                numeric = False
            counts[name]["blank" if not value else "number" if numeric else "text"] += 1
    if not counts[names[0]]:
        raise ValueError("no data rows")
    return counts


def compare(old, new, blank_jump=None):
    common = old.keys() & new.keys()
    risks = {}
    for name in sorted(common):
        changes = sorted(new[name].keys() - old[name].keys())
        if changes:
            risks[name] = changes
    removed = sorted(old.keys() - new.keys())
    result = dict(added=sorted(new.keys() - old.keys()), removed=removed,
                new_value_types=risks, review=bool(removed or risks))
    if blank_jump is not None:
        if not 0 <= blank_jump <= 100:
            raise ValueError("choose 0 to 100 percentage points")
        spikes = {}
        for col in sorted(common):
            before = old[col]["blank"] / sum(old[col].values())
            after = new[col]["blank"] / sum(new[col].values())
            jump = round((after - before) * 100, 8)
            if jump > 0 and jump >= blank_jump:
                spikes[col] = jump
        result["blank_increase_pp"] = spikes
        result["review"] |= bool(spikes)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--blank-jump", type=float, metavar="POINTS")
    args = parser.parse_args()
    try:
        def read(path):
            with open(path, encoding="utf-8-sig", newline="") as stream:
                return profile(stream)
        report = compare(read(args.before), read(args.after), args.blank_jump)
        print(json.dumps(report, indent=2))
        raise SystemExit(int(report["review"]))
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
