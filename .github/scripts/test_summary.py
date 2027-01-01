"""Summarize aggregate JUnit times and require both real storage checks."""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


def summarize(report: Path) -> str:
    required = {
        ("test_quarantine_copy", "test_real_distinct_filesystem_copy"),
        (
            "test_migrate",
            "test_cross_filesystem_coordinator_preserves_source_and_reports_no_reclamation",
        ),
    }
    observed = Counter()
    passed = set()
    times: Counter[str] = Counter()
    skipped = total = 0
    for case in ET.parse(report).iter("testcase"):
        module = case.attrib["classname"].split(".")[-1]
        if not re.fullmatch(r"test_[a-z0-9_]+", module):
            module = "other"
        key = module, case.attrib["name"]
        observed[key] += 1
        total += 1
        times[module] += float(case.attrib["time"])
        if case.find("skipped") is not None:
            skipped += 1
        elif case.find("error") is None and case.find("failure") is None:
            passed.add(key)

    if any(key not in passed or observed[key] != 1 for key in required):
        raise ValueError("both real cross-filesystem tests must pass exactly once")

    rows = [
        "### Test timing",
        f"{total} cases, {skipped} skipped. Both cross-filesystem tests passed.",
        "",
        "| Slowest modules | Seconds including setup and teardown |",
        "| --- | ---: |",
    ]
    rows.extend(
        f"| `{name}` | {seconds:.1f} |" for name, seconds in times.most_common(8)
    )
    return "\n".join(rows)


if __name__ == "__main__":
    print(summarize(Path(sys.argv[1])))
