"""Run locally with python3 scripts/update_codex_activity.py and a signed-in Codex CLI.

Only relative activity levels, the date range and the active-day count leave memory.
Source: https://learn.chatgpt.com/docs/app-server (account/usage/read)
"""

import json
import subprocess
import sys
from bisect import bisect_left
from datetime import date, timedelta
from math import ceil
from pathlib import Path
from threading import Timer

ASSETS = Path(__file__).resolve().parents[1] / "assets"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DAY = timedelta(days=1)


def read_usage():
    """Use the official stdio client. Never log replies, credentials or server errors."""
    with subprocess.Popen(
        ["codex", "app-server", "--listen", "stdio://"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    ) as app:
        def send(message):
            app.stdin.write(json.dumps(message) + "\n")
            app.stdin.flush()

        def receive(request_id):
            for line in app.stdout:
                reply = json.loads(line)
                if reply.get("id") == request_id and "method" not in reply:
                    if "result" not in reply:
                        break
                    return reply["result"]
            raise ValueError("Codex request failed")

        timeout = Timer(45, app.kill)
        timeout.start()
        try:
            client = {"name": "profile_activity", "version": "1.0"}
            send({"id": 1, "method": "initialize", "params": {"clientInfo": client}})
            receive(1)
            send({"method": "initialized", "params": {}})
            send({"id": 2, "method": "account/usage/read"})
            return receive(2)
        finally:
            timeout.cancel()
            app.stdin.close()
            try:
                app.wait(timeout=2)
            except subprocess.TimeoutExpired:
                app.kill()


def activity(result):
    """Preserve source dates. Count only positive days and shade them by quartile."""
    daily = {}
    for bucket in result["dailyUsageBuckets"]:
        day = date.fromisoformat(bucket["startDate"])
        tokens = bucket["tokens"]
        if day in daily or type(tokens) is not int or tokens < 0:
            raise ValueError("Invalid daily bucket")
        daily[day] = tokens

    # Stop on incomplete snapshots instead of silently replacing the previous chart.
    total = result["summary"].get("lifetimeTokens")
    if total is not None and sum(daily.values()) != total:
        raise ValueError("Usage totals disagree")
    first = max(daily) - 364 * DAY
    recent = {day: n for day, n in daily.items() if day >= first}
    values = sorted(n for n in recent.values() if n)
    if not values:
        raise ValueError("No activity")
    cuts = [values[ceil(len(values) * q / 4) - 1] for q in (1, 2, 3)]
    return {d: 1 + bisect_left(cuts, n) if n else 0 for d, n in recent.items()}


def date_range(start, end):
    def fmt(day):
        return f"{MONTHS[day.month - 1]} {day.day}"

    left = fmt(start) + (f", {start.year}" if start.year != end.year else "")
    return f"{left} – {fmt(end)}, {end.year}"


def render(levels, mobile):
    start, end = min(levels), max(levels)
    active = sum(bool(level) for level in levels.values())
    dates = date_range(start, end)
    sunday = start - ((start.weekday() + 1) % 7) * DAY
    weeks = (end - sunday).days // 7 + 1
    panels = ceil(weeks / 19) if mobile else 1
    cols = ceil(weeks / panels)
    width, left, row, font = (340, 30, 16, 12) if mobile else (800, 38, 19, 14)
    step = min((width - left) / cols, 25)
    gap = 3 if mobile else 4
    panel_height = 7 * row + 27
    height = 30 + panels * panel_height + 26
    display_width = 400 if mobile else 850
    label = "Codex token activity"
    missing = "No record" if all(levels.values()) else "None reported"
    light = ["#1f2328", "#59636e", "#e9eef0", "#b2e2dd", "#73c1ba", "#378f8c", "#146563"]
    dark = ["#e6edf3", "#9aa7b4", "#1b242d", "#164b4c", "#216f70", "#389b98", "#72d1c7"]
    classes = ("title", "muted", "q0", "q1", "q2", "q3", "q4")

    def colors(palette):
        return "".join(f".{name}{{fill:{color}}}" for name, color in zip(classes, palette))

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{display_width}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{label} · {active} active days · {dates}</title>',
        '<desc id="desc">Daily Codex token use in four relative levels, Sunday to Saturday. '
        'Gray means no positive usage was reported. Dates follow the source calendar.</desc>',
        '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}'
        + colors(light) + '@media (prefers-color-scheme: dark){' + colors(dark) + '}</style>',
    ]

    def text(x, y, value, bold=False, right=False):
        attrs = 'class="title" font-weight="600"' if bold else 'class="muted"'
        anchor = 'end' if right else 'start'
        svg.append(f'<text x="{x:g}" y="{y}" font-size="{font + int(bold)}" '
                   f'text-anchor="{anchor}" {attrs}>{value}</text>')

    def square(x, y, level, w, h):
        svg.append(f'<rect x="{x:g}" y="{y}" width="{w:g}" height="{h}" '
                   f'rx="2.5" class="q{level}"/>')

    text(1, 17, label, bold=True)
    text(width - gap, 17, dates, right=True)
    for panel in range(panels):
        top = 53 + panel * panel_height
        for index, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            text(1, top + index * row + row - 5, name)
        last_label = -100
        for col in range(cols):
            week = sunday + 7 * (panel * cols + col) * DAY
            x = left + round(col * step, 1)
            for i in range(7):
                day = week + i * DAY
                if not start <= day <= end:
                    continue
                if day == start or day.day == 1:
                    pos = min(x, width - font * 2.2)
                    if pos - last_label > font * 2.5:
                        text(pos, top - 8, MONTHS[day.month - 1])
                        last_label = pos
                square(x, top + i * row, levels.get(day, 0), round(step - gap, 1), row - gap)

    y = height - 6
    text(1, y, f"{active} active days", bold=True)
    unit = font + 2
    key = width - 7 * unit
    square(key - 9 * unit, y - font + 1, 0, font - 1, font - 1)
    text(key - 7.8 * unit, y, missing)
    text(key - 6, y, "Less", right=True)
    for level in range(1, 5):
        square(key + (level - 1) * unit, y - font + 1, level, font - 1, font - 1)
    text(width - gap, y, "More", right=True)
    return "\n".join(svg + ["</svg>", ""])


if __name__ == "__main__":
    try:
        levels = activity(read_usage())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        sys.exit("No verified daily data. Check the Codex CLI sign-in and usage report. Files unchanged.")
    for suffix in ("", "-mobile"):
        path = ASSETS / f"codex-activity{suffix}.svg"
        path.write_text(render(levels, mobile=bool(suffix)), encoding="utf-8")
    print(date_range(min(levels), max(levels)), "·", sum(map(bool, levels.values())), "active days")
