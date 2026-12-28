"""Generate made-up request records. This module never opens a connection."""
from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    time: float
    src: str
    attack: bool  # the true answer, used only to score the detector


@dataclass(frozen=True)
class Scenario:
    duration: int = 120
    clients: int = 40
    client_rate: float = 0.5  # requests per second for each normal client
    attack_start: int = 60
    attack_end: int = 90
    bots: int = 0
    bot_rate: float = 0.0
    crowd: bool = False  # many real visitors arrive at once
    seed: int = 7


SCENARIOS = {
    "normal": Scenario(),
    "flood": Scenario(bots=5, bot_rate=60),
    "distributed": Scenario(bots=400, bot_rate=2),
    "crowd": Scenario(crowd=True),
}


def _arrivals(rng: random.Random, start: float, end: float, rate: float) -> list[float]:
    """Random arrival times with the given average rate (a Poisson process)."""
    times, now = [], start
    while rate > 0 and (now := now + rng.expovariate(rate)) < end:
        times.append(now)
    return times


def generate(s: Scenario) -> list[Request]:
    rng = random.Random(s.seed)  # noqa: S311 (simulation, not security)
    # 198.51.100.0/24 and 203.0.113.0/24 are reserved for documentation, and
    # 198.18.0.0/15 for test networks, so no address belongs to a real visitor.
    requests = [
        Request(t, f"198.51.100.{i % 250 + 1}", False)
        for i in range(s.clients) for t in _arrivals(rng, 0, s.duration, s.client_rate)
    ]
    for i in range(s.bots):
        src = f"198.18.{i // 250}.{i % 250 + 1}"
        requests += [Request(t, src, True) for t in _arrivals(rng, s.attack_start, s.attack_end, s.bot_rate)]
    if s.crowd:
        for i in range(200):
            start = rng.uniform(s.attack_start, s.attack_end)
            requests += [Request(t, f"203.0.113.{i + 1}", False) for t in _arrivals(rng, start, s.duration, 0.3)]
    return sorted(requests, key=lambda r: r.time)
