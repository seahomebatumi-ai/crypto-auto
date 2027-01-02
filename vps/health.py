#!/usr/bin/env python3
"""Which units of this host stand still, told to the owner by what he loses with them (TZ-109, map §10).

    python3 vps/health.py [--dry-run]

A watcher, a recorder or the scorecard that stopped was known by its silence alone. Every hour this asks systemd for
every unit of vps/units: one the manifest lists stands still where it is not active, or came back LOOP times since the
last read; a service a timer or a path starts, where its last run failed. A unit that stood still at the read before
too is told, once a day; one read alone is told to nobody, for a source that did not answer once is asked again by the
program's own next start. Nothing is restarted. The reading is health.json, and the run's usage record carries it to
main. No model, no credential.

--dry-run reads and prints the same, writes nothing and tells nobody. Exit 0 read, 1 systemd did not answer.
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

UNITS = os.path.join(common.VPS_DIR, "units")
MANIFEST = os.path.join(common.VPS_DIR, "manifest")
FIELDS = ("Id", "ActiveState", "Result", "NRestarts")
LOOP = 6                                   # restarts between two hourly reads: a source's bad minute makes one or two
SHOW_S = 60
# The three whose failure their own programs tell him by its cause.
TOLD = ("crypto-run.service", "crypto-login.service", "crypto-stop.service")
# TZ-112: recorded and never told here: the next start mends a lost push, and a day log that never reached main is told
# once, by S16.
QUIET = ("crypto-push.service",)
# What he loses with each, by the unit's name without its kind. The selftest asks a word for every unit.
LOSS = {
    "crypto-alarm": "\u0434\u043e\u0437\u043e\u0440 \u0437\u0430 \u0432\u0437\u043b\u043e\u043c\u0430\u043c\u0438 \u0438 \u043e\u0441\u0442\u0430\u043d\u043e\u0432\u043a\u0430\u043c\u0438",
    "crypto-announce": "\u043e\u0431\u044a\u044f\u0432\u043b\u0435\u043d\u0438\u044f Binance",
    "crypto-bot": "\u0431\u043e\u0442 \u0430\u043d\u0430\u043b\u0438\u0437\u0430",
    "crypto-cleanup": "\u0443\u0431\u043e\u0440\u043a\u0430 \u0434\u0438\u0441\u043a\u0430",
    "crypto-deploy": "\u043e\u0431\u043d\u043e\u0432\u043b\u0435\u043d\u0438\u0435 \u0441\u0435\u0440\u0432\u0435\u0440\u0430",
    "crypto-etf": "\u043f\u043e\u0442\u043e\u043a\u0438 ETF",
    "crypto-exchange": "\u043b\u0438\u0441\u0442\u0438\u043d\u0433\u0438 \u0438 \u0434\u0435\u043b\u0438\u0441\u0442\u0438\u043d\u0433\u0438 \u0444\u044c\u044e\u0447\u0435\u0440\u0441\u043e\u0432",
    "crypto-health": "\u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u0441\u0435\u0440\u0432\u0435\u0440\u0430",
    "crypto-liq": "\u043b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u0438",
    "crypto-login": "\u043a\u043e\u043c\u0430\u043d\u0434\u0430 \u0412\u0425\u041e\u0414",
    "crypto-login-check": "\u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u0432\u0445\u043e\u0434\u0430 Claude",
    "crypto-paper": "\u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f",
    "crypto-push": "\u0437\u0430\u043f\u0438\u0441\u044c \u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u0432 \u0440\u0435\u043f\u043e\u0437\u0438\u0442\u043e\u0440\u0438\u0439",
    "crypto-run": "\u043a\u043d\u043e\u043f\u043a\u0430 \u0430\u043d\u0430\u043b\u0438\u0437\u0430",
    "crypto-score": "\u0441\u0447\u0451\u0442 \u0441\u0434\u0435\u043b\u043e\u043a \u0438 \u0443\u0442\u0440\u0435\u043d\u043d\u0438\u0439 \u0441\u0438\u0433\u043d\u0430\u043b",
    "crypto-score-forming": "\u0432\u0435\u0447\u0435\u0440\u043d\u0438\u0439 \u0432\u0437\u0433\u043b\u044f\u0434 \u043d\u0430 \u0441\u0438\u0433\u043d\u0430\u043b\u044b",
    "crypto-states": "\u0432\u0445\u043e\u0434\u044b \u0441\u0438\u0441\u0442\u0435\u043c\u044b \u0432 \u043a\u0430\u043b\u044c\u043a\u0443\u043b\u044f\u0442\u043e\u0440\u0435",
    "crypto-stop": "\u043a\u043e\u043c\u0430\u043d\u0434\u0430 \u0421\u0422\u041e\u041f",
    "crypto-whales": "\u043b\u0435\u043d\u0442\u0430 \u043a\u0438\u0442\u043e\u0432",
}


def listed():
    with open(MANIFEST, encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]


def ask(units):
    """{unit: {field: value}} as systemd holds them now."""
    out = subprocess.run(["systemctl", "show", "--property=" + ",".join(FIELDS)] + units, check=True,
                         capture_output=True, text=True, timeout=SHOW_S).stdout
    seen = [dict(line.split("=", 1) for line in block.splitlines() if "=" in line) for block in out.split("\n\n")]
    return {one["Id"]: one for one in seen if one.get("Id")}


def restarts(one):
    return int(one["NRestarts"]) if (one.get("NRestarts") or "").isdigit() else 0


def why_still(unit, one, enabled, before):
    """One word for what holds a unit, or None where it works. before is its restarts at the last read."""
    state = one.get("ActiveState")
    if unit in enabled:
        if state != "active":
            return state or "absent"
        return "restarts" if before is not None and restarts(one) - before >= LOOP else None
    return "failed" if state == "failed" else None


def read(seen, enabled, was, today, now):
    """(the new record, the units to tell). was is the last record: a unit in both reads is told once a day."""
    held, told = was.get("still") or {}, {u: d for u, d in (was.get("told") or {}).items() if d == today}
    before, still = was.get("restarts") or {}, {}
    for unit in sorted(seen):
        why = None if unit in TOLD else why_still(unit, seen[unit], enabled, before.get(unit))
        if why:
            still[unit] = {"why": why, "since": (held.get(unit) or {}).get("since", now)}
    tell = [unit for unit in still if unit in held and unit not in told and unit not in QUIET]
    told.update((unit, today) for unit in tell)
    return {"v": 1, "k": "health", "ts": now, "units": len(seen), "still": still, "told": told,
            "restarts": {u: restarts(seen[u]) for u in seen if u in enabled and u.endswith(".service")}}, tell


def words(units):
    """What he loses with these units, each once."""
    return ", ".join(dict.fromkeys(LOSS.get(u.rsplit(".", 1)[0], u) for u in units))


def main(argv=None):
    parser = argparse.ArgumentParser(description="which units of this host stand still")
    parser.add_argument("--dry-run", action="store_true", help="read and print, write nothing")
    dry = parser.parse_args(argv).dry_run
    names, enabled = sorted(os.listdir(UNITS)), listed()
    try:
        seen = ask(names)
    except (OSError, subprocess.SubprocessError) as exc:
        common.log("health: systemd not read, %s" % exc.__class__.__name__)
        return 1
    seen = {unit: seen.get(unit) or {} for unit in names}
    now = common.utc_now()
    doc, tell = read(seen, enabled, common.read_json(common.HEALTH_JSON), now.strftime("%Y-%m-%d"),
                     now.strftime("%Y-%m-%dT%H:%M:%SZ"))
    common.log("health: units=%d still=%s told=%s" % (
        len(seen), ",".join("%s:%s" % (u, doc["still"][u]["why"]) for u in doc["still"]) or "-", ",".join(tell) or "-"))
    if dry:
        return 0
    common.atomic_write(common.HEALTH_JSON, doc, mode=0o644)
    if tell:
        common.write_outbox("notice", common.S32.format(what=words(tell)),
                            common.COPY_OUTBOX if "crypto-bot.service" in doc["still"] else None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
