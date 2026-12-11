#!/usr/bin/env python3
"""Simulate one scheduled agent job with recovery and a supervisor.

The loop has four parts that most agentic AI software ships in some form:
  1. a scheduler that starts the job every tick and skips a tick while the agent is busy
  2. recovery that retries a failed turn, then forks one fresh attempt with history carried over
  3. a supervisor that checks on a cadence and restarts a stalled run
  4. a run record for every turn, written as JSON lines

Nothing here calls a model. The agent turn is a seeded random draw, so a run is repeatable.

Usage:
  python run_loop.py --ticks 200 --fail-rate 0.25 --stall-rate 0.05
  python run_loop.py --ticks 200 --stall-rate 0.05 --no-supervisor
"""
import argparse
import json
import random
import sys

STALL_TICKS = 6  # how long a stalled run blocks the agent if nobody restarts it


def agent_turn(rng, fail_rate, stall_rate):
    roll = rng.random()
    if roll < stall_rate:
        return "stall"
    if roll < stall_rate + fail_rate:
        return "error"
    return "ok"


def simulate(ticks=200, fail_rate=0.2, stall_rate=0.03, retries=4,
             supervisor_every=10, supervisor=True, seed=7,
             tokens_in=1800, tokens_out=450):
    rng = random.Random(seed)
    records = []
    busy_until = -1
    stalled = False

    def log(tick, kind, status, **extra):
        rec = {"tick": tick, "kind": kind, "status": status}
        if kind in ("turn", "fork"):
            rec["tokens_in"], rec["tokens_out"] = tokens_in, tokens_out
        rec.update(extra)
        records.append(rec)

    for tick in range(ticks):
        if supervisor and tick % supervisor_every == 0 and stalled:
            busy_until, stalled = -1, False
            log(tick, "supervisor", "restarted_run")
        if tick <= busy_until:
            log(tick, "scheduler", "skipped_busy")
            continue
        done = False
        for attempt in range(1, retries + 2):
            status = agent_turn(rng, fail_rate, stall_rate)
            log(tick, "turn", status, attempt=attempt)
            if status == "ok":
                done = True
                break
            if status == "stall":
                busy_until, stalled = tick + STALL_TICKS, True
                break
        else:
            status = agent_turn(rng, fail_rate, stall_rate)
            log(tick, "fork", status, history_carried=True)
            done = status == "ok"
        if done:
            log(tick, "job", "completed")
    return records


def summarize(records, ticks, usd_per_mtok=3.0):
    jobs = sum(1 for r in records if r["kind"] == "job")
    skipped = sum(1 for r in records if r["status"] == "skipped_busy")
    restarts = sum(1 for r in records if r["status"] == "restarted_run")
    tok = sum(r.get("tokens_in", 0) + r.get("tokens_out", 0) for r in records)
    usd = tok / 1_000_000 * usd_per_mtok
    return {
        "ticks": ticks,
        "jobs_completed": jobs,
        "completion_rate": round(jobs / ticks, 3),
        "ticks_skipped_busy": skipped,
        "supervisor_restarts": restarts,
        "tokens": tok,
        "usd": round(usd, 2),
        "usd_per_completed_job": round(usd / jobs, 4) if jobs else None,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ticks", type=int, default=200)
    ap.add_argument("--fail-rate", type=float, default=0.2)
    ap.add_argument("--stall-rate", type=float, default=0.03)
    ap.add_argument("--retries", type=int, default=4)
    ap.add_argument("--supervisor-every", type=int, default=10)
    ap.add_argument("--no-supervisor", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--records", help="write the run records to this JSONL file")
    a = ap.parse_args(argv)
    recs = simulate(a.ticks, a.fail_rate, a.stall_rate, a.retries,
                    a.supervisor_every, not a.no_supervisor, a.seed)
    if a.records:
        with open(a.records, "w", encoding="utf-8") as fh:
            for r in recs:
                fh.write(json.dumps(r) + "\n")
    print(json.dumps(summarize(recs, a.ticks), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
