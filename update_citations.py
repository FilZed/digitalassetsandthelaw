#!/usr/bin/env python3
"""Refresh the citation counts of the book in src/citations.json.

OpenAlex and Semantic Scholar are read from their open APIs. Scopus needs a licence key, so its
count is checked by hand. A source that does not answer, or gives an implausible number, keeps
its last valid count and date; the script then ends with exit code 1.
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

FILE = Path(__file__).parent / "src" / "citations.json"
OPENALEX = "https://api.openalex.org/works/W4390004955?select=cited_by_count,counts_by_year"
SEMANTIC = ("https://api.semanticscholar.org/graph/v1/paper/"
            "DOI:10.4324/9781003258261?fields=citationCount")
FIRST_YEAR = 2024


def get(url, tries=5):
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "citation-count/1.0"})
            with urllib.request.urlopen(request, timeout=30) as answer:
                return json.load(answer)
        except (OSError, ValueError):
            if attempt == tries - 1:
                raise
            time.sleep(5 * 2 ** attempt)


def plausible(new, old):
    """Counts move slowly: refuse a large drop or a sudden jump."""
    return type(new) is int and 0.7 * old <= new <= 2 * old + 10


def refresh(data, today, fetch=get):
    """Update data in place and return the list of problems."""
    problems = []
    sources = {s["name"]: s for s in data["sources"]}

    def update(name, url, key):
        try:
            answer = fetch(url)
            count = answer[key]
        except Exception as error:
            problems.append(f"{name}: no valid answer ({error!r})")
            return None
        if not plausible(count, sources[name]["count"]):
            problems.append(f"{name}: implausible count {count!r}, was {sources[name]['count']}")
            return None
        sources[name].update(count=count, checked=today.isoformat())
        return answer

    openalex = update("OpenAlex", OPENALEX, "cited_by_count")
    if openalex:
        try:
            found = {int(y["year"]): int(y["cited_by_count"]) for y in openalex["counts_by_year"]}
            if not found:
                raise ValueError("no years")
            # A new year appears with its first citation.
            data["by_year"]["years"] = [
                [str(y), found.get(y, 0)] for y in range(FIRST_YEAR, max(found) + 1)][-6:]
        except (KeyError, TypeError, ValueError) as error:
            problems.append(f"OpenAlex: counts by year not valid ({error!r})")
    update("Semantic Scholar", SEMANTIC, "citationCount")
    return problems


def main():
    data = json.loads(FILE.read_text(encoding="utf-8"))
    problems = refresh(data, datetime.now(timezone.utc).date())
    FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for s in data["sources"]:
        print(s["name"], s["count"], s["checked"])
    for p in problems:
        print("PROBLEM", p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
