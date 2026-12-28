"""Rate-based flood detection.

Rule 1: one address sends more than `per_source` requests in the sliding window.
Rule 2: total traffic in one second is `factor` times the usual level.
Rule 2 catches distributed floods, where every single address stays slow.
"""
from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field

from .simulate import Request


@dataclass
class Detection:
    blocked: set[str] = field(default_factory=set)
    flood_seconds: list[int] = field(default_factory=list)


def detect(
    requests: list[Request], duration: int, per_source: int = 50, window: float = 5,
    factor: float = 4, warmup: int = 10,
) -> Detection:
    result = Detection()
    recent: defaultdict[str, deque[float]] = defaultdict(deque)
    for request in requests:
        times = recent[request.src]
        times.append(request.time)
        while request.time - times[0] > window:
            times.popleft()
        if len(times) > per_source:
            result.blocked.add(request.src)

    totals = Counter(int(request.time) for request in requests)
    usual = 0.0
    for second in range(duration):
        count = totals[second]
        if second >= warmup and count > factor * max(usual, 5):
            result.flood_seconds.append(second)  # a flood must not become "usual"
            continue
        # Plain average while learning, then a slowly moving one
        usual += (count - usual) * (1 / (second + 1) if second < warmup else 0.1)
    return result


@dataclass(frozen=True)
class Score:
    attackers: int
    caught: int  # attacking addresses that were blocked
    wrongly_blocked: int  # normal addresses that were blocked
    delay: int | None  # seconds from the start of the flood to the first flood alarm
    false_alarm_seconds: int  # alarms at times without an attack


def score(requests: list[Request], result: Detection) -> Score:
    attackers = {r.src for r in requests if r.attack}
    attack_seconds = {int(r.time) for r in requests if r.attack}
    hits = [second for second in result.flood_seconds if second in attack_seconds]
    return Score(
        attackers=len(attackers),
        caught=len(attackers & result.blocked),
        wrongly_blocked=len(result.blocked - attackers),
        delay=hits[0] - min(attack_seconds) if hits else None,
        false_alarm_seconds=len(result.flood_seconds) - len(hits),
    )
