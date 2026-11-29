#!/usr/bin/env python3
"""TZ-89's reading of a liquidation record: read, never written. Per venue its state, its spans, its buckets' stamps
against those spans, its strays where the record carries them, and the record's own h24; every age in hours from the
record's own `ts`, negative before it.

    python3 -I TZ-89-liq-stamp-check-reading.py PATH
"""
import json
import sys
from datetime import datetime, timezone

HOUR_MS, MINUTE_MS = 3_600_000, 60_000


def age(ms, ts):
    return "-" if ms is None else "%+.2f h" % ((ms - ts) / HOUR_MS)


def main(path):
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    ts = int(datetime.strptime(doc["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() * 1000)
    print("reading: %s | ts %s | v %s | symbol %s" % (path, doc["ts"], doc.get("v"), doc.get("symbol")))
    venues = doc.get("venues") or {}
    for name in sorted(venues):
        v = venues[name]
        spans = [(int(a), int(b)) for a, b in v.get("spans") or []]
        rows = [(int(r[0]), int(r[3])) for r in v.get("buckets") or []]
        outside = sum(1 for m, _ in rows if not any(a < m + MINUTE_MS and m < b for a, b in spans))
        strays = v.get("strays")
        if strays is None:
            stray_text = "strays not in this record"
        else:
            offs = [x for r in strays for x in (int(r[2]), int(r[3]))]
            stray_text = "strays %d in %d minute(s)%s" % (sum(int(r[1]) for r in strays), len(strays), (
                ", arrival less stamp %.1f to %.1f s" % (min(offs) / 1000.0, max(offs) / 1000.0) if offs else ""))
        h = v.get("h24") or {}
        print("reading: %s | state %s | status %s | error %s | connects %s | spans %d, %.2f h, %s to %s | buckets %d, "
              "events %d, stamped %s to %s, outside every span %d | %s | h24 long %s short %s n %s covered %s h" % (
                  name, v.get("state"), v.get("status"), v.get("error"), v.get("connects"), len(spans),
                  sum(b - a for a, b in spans) / HOUR_MS, age(min((a for a, _ in spans), default=None), ts),
                  age(max((b for _, b in spans), default=None), ts), len(rows), sum(n for _, n in rows),
                  age(min((m for m, _ in rows), default=None), ts), age(max((m for m, _ in rows), default=None), ts),
                  outside, stray_text, h.get("long"), h.get("short"), h.get("n"), h.get("covered_h")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
