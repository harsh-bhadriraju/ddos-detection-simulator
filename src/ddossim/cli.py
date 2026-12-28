"""Command line interface."""
from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path

from .chart import render
from .detect import detect, score
from .simulate import SCENARIOS, generate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ddossim", description="Simulate request floods in memory and score the detector")
    parser.add_argument("scenario", nargs="?", choices=[*SCENARIOS, "all"], default="all")
    parser.add_argument("--per-source", type=int, default=50, help="requests allowed per address in 5 seconds (default 50)")
    parser.add_argument("--factor", type=float, default=4, help="alarm when traffic is this many times the usual (default 4)")
    parser.add_argument("--seed", type=int, default=7, help="change the random traffic (default 7)")
    parser.add_argument("--charts", type=Path, metavar="FOLDER", help="save one SVG chart per scenario")
    args = parser.parse_args(argv)
    if args.per_source < 1 or args.factor <= 1:
        parser.error("--per-source must be at least 1 and --factor must be above 1")
    names = list(SCENARIOS) if args.scenario == "all" else [args.scenario]
    print(f"{'SCENARIO':<13}{'REQUESTS':>9}{'BLOCKED':>12}{'WRONGLY':>9}{'ALARM':>9}{'FALSE ALARM':>13}")
    for name in names:
        scenario = replace(SCENARIOS[name], seed=args.seed)
        requests = generate(scenario)
        found = detect(requests, scenario.duration, args.per_source, factor=args.factor)
        s = score(requests, found)
        delay = "none" if s.delay is None else f"{s.delay}s"
        print(f"{name:<13}{len(requests):>9,}{f'{s.caught}/{s.attackers}':>12}{s.wrongly_blocked:>9}{delay:>9}{s.false_alarm_seconds:>12}s")
        if args.charts:
            try:
                args.charts.mkdir(parents=True, exist_ok=True)
                chart = render(requests, scenario.duration, found.flood_seconds, name)
                (args.charts / f"{name}.svg").write_text(chart, encoding="utf-8")
            except OSError as exc:
                print(f"Error: {exc}", file=sys.stderr)
                return 1
    print("\nBLOCKED: attacking addresses blocked by the per-address limit.")
    print("ALARM: seconds from the start of the attack to the first total-traffic alarm.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
