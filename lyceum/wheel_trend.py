"""Wheel of Life trend series (GATE-14, Law 10). Pure: rows in, points out.

Three defects, one cause -- the graph charted ROWS, not DATES.

1. Every press of "Save snapshot" inserts a row; there is no uniqueness on
   ``snapshot_date``. The schema comment promises "one row per dated
   self-assessment snapshot", but nothing enforced it. The owner's live data
   held 17 rows across 11 dates, including byte-identical pairs 14 seconds
   apart -- a double-click, not a decision.
2. The trend read returned all of them.
3. The graph spaced points by INDEX, so a day with three saves occupied three
   times the width of a day with one, and an eleven-day stretch with no
   snapshot took the same horizontal space as a single afternoon.

Together those invert the feature's meaning: it is sold as "watch the wheel
get rounder over time" and it actually plotted how often he pressed the
button. The same mistake as the Time Log summing check-ins times an interval
(GATE-18), which is why it is a law and not a patch:

    LAW 10 -- a duration must be MEASURED, never assumed. Any axis labelled
    in units of time must derive from timestamps, not from a count of events.

Deliberately NOT done: deduplicating the stored rows. 2026-08-08 carries three
snapshots with DIFFERENT scores -- genuine re-scores within one day, not
accidents. Discarding rows to make the graph tidy would destroy real history.
The last snapshot of a day is the day's considered answer, and that is what
the trend plots; everything stays on disk.
"""
from __future__ import annotations

from datetime import date, datetime


def _parse_day(s):
    try:
        return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def spoke_average(spokes):
    """Mean of the spokes that were actually rated.

    ``None`` entries are SKIPPED, not counted as zero and not defaulted to a
    middle value. The eighth spoke (Physical Environment) is NULL on every
    snapshot taken before it existed, and treating an unasked question as an
    answer would bend the owner's whole history (Law 5). Returns None when
    nothing was rated.
    """
    vals = [float(v) for v in spokes if v is not None]
    if not vals:
        return None
    return sum(vals) / len(vals)


def daily_series(rows):
    """[(date, average), …] -- ONE point per date, oldest first.

    ``rows``: (snapshot_date, *spokes), any order. Later rows for the same
    date win, so the day's final self-assessment is the one plotted.
    """
    by_day = {}
    for r in rows:
        d = _parse_day(r[0])
        if d is None:
            continue
        avg = spoke_average(r[1:])
        if avg is not None:
            by_day[d] = avg              # later row for a day replaces earlier
    return [(d, by_day[d]) for d in sorted(by_day)]


def x_positions(days, x0, x1):
    """Pixel x for each date, spaced by ELAPSED TIME, not by list position.

    A gap of three weeks must look like three weeks. With one point, or with
    every point on the same day, the series collapses to the left edge rather
    than dividing by zero.
    """
    if not days:
        return []
    if len(days) == 1:
        return [float(x0)]
    first, last = days[0], days[-1]
    span = (last - first).days
    if span <= 0:
        return [float(x0) for _ in days]
    return [x0 + ((d - first).days / span) * (x1 - x0) for d in days]


def duplicate_dates(rows):
    """Dates carrying more than one snapshot, for an honest caption."""
    seen = {}
    for r in rows:
        d = _parse_day(r[0])
        if d is not None:
            seen[d] = seen.get(d, 0) + 1
    return sorted(d for d, n in seen.items() if n > 1)


def caption(rows):
    """One line stating what the graph is showing, including what it merged."""
    pts = daily_series(rows)
    if not pts:
        return "No snapshots yet — save one to start the trend."
    dupes = duplicate_dates(rows)
    span = (pts[-1][0] - pts[0][0]).days
    base = (f"{len(pts)} snapshot day(s) over {span} day(s), "
            "spaced by date.")
    if dupes:
        base += (f" {len(dupes)} day(s) had more than one save; the last of "
                 "each day is plotted.")
    return base
