#!/usr/bin/env python3
"""Update the dataset, task and model counts shown on the homepage.

index.html marks each count with data-stat="datasets|tasks|models". This
script counts what the site lists and writes "<count - 1>+" into each marked
element. The number with a plus stays true as the library grows, so the
homepage never claims more than the site actually lists.

Counts:
  datasets  entries in data/datasets.json without an "anchor" (one per card)
  tasks     entries in data/tasks.json
  models    model cards in models.html

    python scripts/update_home_stats.py          # rewrite index.html
    python scripts/update_home_stats.py --check  # exit 1 if index.html is stale
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# An element whose text is a count, e.g. <span data-stat="tasks">199+</span>.
STAT = re.compile(r'(<(\w+)\b[^>]*\bdata-stat="(\w+)"[^>]*>)[^<]*(</\2>)')


def counts(root):
    with open(os.path.join(root, "data", "datasets.json")) as f:
        datasets = json.load(f)
    with open(os.path.join(root, "data", "tasks.json")) as f:
        tasks = json.load(f)
    with open(os.path.join(root, "models.html")) as f:
        models = re.findall(r'class="model-card"', f.read())
    return {
        "datasets": sum(1 for d in datasets.values() if not d.get("anchor")),
        "tasks": len(tasks),
        "models": len(models),
    }


def label(n):
    return f"{max(n - 1, 0)}+"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="report stale counts instead of writing")
    args = parser.parse_args()

    found = counts(ROOT)
    path = os.path.join(ROOT, "index.html")
    with open(path) as f:
        html = f.read()

    unknown = set()

    def fill(m):
        key = m.group(3)
        if key not in found:
            unknown.add(key)
            return m.group(0)
        return m.group(1) + label(found[key]) + m.group(4)

    updated, n = STAT.subn(fill, html)
    if unknown:
        sys.exit(f"index.html: unknown data-stat value(s): {sorted(unknown)}")
    if n == 0:
        sys.exit("index.html: no data-stat elements found")

    summary = ", ".join(f"{k} {label(v)} ({v})" for k, v in found.items())
    if updated == html:
        print(f"Homepage counts up to date: {summary}")
    elif args.check:
        sys.exit(f"Homepage counts are stale; run scripts/update_home_stats.py. "
                 f"Expected: {summary}")
    else:
        with open(path, "w") as f:
            f.write(updated)
        print(f"Updated homepage counts: {summary}")


if __name__ == "__main__":
    main()
