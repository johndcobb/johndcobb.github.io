"""Write the Actions summary from Lychee's JSON report."""

import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


def report(stats):
    if not stats["total"]:
        raise SystemExit("Lychee found no links in the built website.")

    broken = []
    unverified = []
    for results in (stats["error_map"], stats["timeout_map"]):
        for source, links in sorted(results.items()):
            for link in links:
                url = link["url"]
                status = link["status"]
                external = urlsplit(url).scheme in {"http", "https"}
                missing = status.get("code") in {404, 410}
                entries = unverified if external and not missing else broken
                line = link.get("span", {}).get("line")
                location = f"{source}:{line}" if line else source
                entries.append(f"- `{location}` — <{url}> — {status['text']}")

    print("# Link check\n")
    print(f"Checked {stats['total']} link occurrences ({stats['unique']} unique).")
    for title, entries in (("Broken links", broken), ("External links needing review", unverified)):
        if entries:
            print(f"\n## {title} ({len(entries)})\n")
            print("\n".join(entries))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(report(json.loads(Path(sys.argv[1]).read_text())))
