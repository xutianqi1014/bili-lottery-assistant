"""Keep run summary counters aligned with the current run-item states."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from backend.db.models.run import RunItem

_BLOCKED_STATES = frozenset({"blocked", "waiting_user"})
_TERMINAL_STATES = frozenset({"completed", "skipped"})


def reconcile_run_item_stats(
    stats: Mapping[str, Any],
    items: Iterable[RunItem],
) -> dict[str, Any]:
    """Overlay live outcome counters while preserving immutable plan-scope totals.

    ``plannedActivities`` describes how many items entered the confirmed plan and
    therefore remains unchanged.  Outcome counters are derived from current item
    states so completed and historical runs cannot expose stale skip/block totals.
    """

    total = skipped = blocked = waiting = terminal = inspected = 0
    for row in items:
        total += 1
        skipped += row.state == "skipped"
        blocked += row.state in _BLOCKED_STATES
        waiting += row.state == "waiting_user"
        terminal += row.state in _TERMINAL_STATES
        inspected += row.runtime_inspected_at is not None

    return {
        **stats,
        "totalActivities": total,
        "skippedActivities": skipped,
        "blockedActivities": blocked,
        "waitingUserActivities": waiting,
        "terminalActivities": terminal,
        "runtimeInspectedActivities": inspected,
        "runtimeUncheckedActivities": total - inspected,
    }
