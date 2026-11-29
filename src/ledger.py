"""Evidence ledger for whole-machine replacements: pure accounting.

Input rows are plain dicts built by the caller from its own snapshot
and log files. Nothing here reads the disk, and nothing here invents
precision the evidence does not have.
"""
from statistics import median

def count_replacements(boot_ids_in_order):
    """Count replacements from an ordered series of boot ids.

    The first observation is the baseline, never a replacement.
    A replacement is a change to a boot id never seen as the previous
    value; returning to an earlier id still counts as a change of
    machine state and is counted, but flagged separately by callers
    if they need that distinction.
    """
    if len(boot_ids_in_order) < 2:
        return 0
    return sum(1 for a, b in zip(boot_ids_in_order, boot_ids_in_order[1:]) if a != b)

def interruption_upper_bound(last_healthy_ts, first_recovered_ts):
    """The only honest duration: recovery happened somewhere inside
    this window, so the window is an upper bound, never an exact RTO.
    Returns None when either endpoint is missing (a gap in evidence
    is reported as a gap, not filled in)."""
    if last_healthy_ts is None or first_recovered_ts is None:
        return None
    return first_recovered_ts - last_healthy_ts

def cross_check(snapshot_ids, log_ids, report_ids):
    """Three-source agreement for one replacement event: which of the
    independent records actually contain it. An event missing from a
    source is negative evidence and is listed, never smoothed over."""
    snap, log, rep = set(snapshot_ids), set(log_ids), set(report_ids)
    all_ids = snap | log | rep
    return {
        eid: {"snapshot": eid in snap, "log": eid in log, "report": eid in rep}
        for eid in sorted(all_ids)
    }

def summarize_bounds(bounds):
    """Median of the known upper bounds; unknown ones are counted as
    gaps, not dropped silently."""
    known = [b for b in bounds if b is not None]
    return {
        "events": len(bounds),
        "with_bound": len(known),
        "gaps": len(bounds) - len(known),
        "median_upper_bound": median(known) if known else None,
    }

def event_verdict(row):
    """One ledger row -> verdict. Recovery counts only when detection,
    relaunch and post-check health are all evidenced; anything less is
    stated as what it is."""
    if not row.get("detected"):
        return "not_detected"
    if not row.get("relaunched"):
        return "detected_not_relaunched"
    if not row.get("healthy_after"):
        return "relaunched_unverified"
    return "recovered"
