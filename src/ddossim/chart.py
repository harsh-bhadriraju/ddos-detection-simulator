"""Draw requests per second as an SVG file, without extra libraries."""
from __future__ import annotations

from collections import Counter

from .simulate import Request

WIDTH, HEIGHT, LEFT, BOTTOM, TOP = 860, 320, 60, 40, 50


def render(requests: list[Request], duration: int, flood_seconds: list[int], title: str) -> str:
    totals = Counter(int(r.time) for r in requests)
    peak = max(totals.values(), default=1)
    plot_width, plot_height = WIDTH - LEFT - 20, HEIGHT - BOTTOM - TOP
    step = plot_width / duration
    floods = set(flood_seconds)
    bars = []
    for second in range(duration):
        size = totals[second] / peak * plot_height
        color = "#e5786d" if second in floods else "#5fa8a0"
        bars.append(f'<rect x="{LEFT + second * step:.1f}" y="{HEIGHT - BOTTOM - size:.1f}" '
                    f'width="{step * 0.8:.1f}" height="{size:.1f}" fill="{color}"/>')
    ticks = [f'<text x="{LEFT + s * step:.0f}" y="{HEIGHT - 18}">{s}s</text>' for s in range(0, duration, 20)]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" font-family="sans-serif" '
        f'font-size="13" fill="#c9d1d9"><rect width="{WIDTH}" height="{HEIGHT}" fill="#11161b"/>'
        f'<text x="{LEFT}" y="22" font-size="16">{title}: requests per second</text>'
        f'<rect x="{WIDTH - 170}" y="12" width="12" height="12" fill="#e5786d"/>'
        f'<text x="{WIDTH - 152}" y="23">Flood alarm raised</text>'
        f'<text x="{LEFT - 8}" y="{TOP + 5}" text-anchor="end">{peak}</text>'
        f'<text x="{LEFT - 8}" y="{HEIGHT - BOTTOM}" text-anchor="end">0</text>'
        + "".join(bars) + "".join(ticks) + "</svg>\n"
    )
