"""Per-activity timing inside each milestone's deck window.

The ledger's schedule.json times activities against the ORIGINAL eight-milestone
structure, which this plan replaces, so those timings cannot be carried. These are
derived: within a milestone, each activity runs for its effort divided by the
concurrency ceiling the ledger records on it, placed as early as its predecessors
allow, clamped to the milestone's own window. Marked derived wherever shown.
"""
import model as M

def conc_of(wp):
    return M.W[wp]['conc'] if wp in M.W else 2

def duration_weeks(wp, share=1.0):
    return M.pw_of(wp)*share / conc_of(wp)

def schedule():
    """{milestone: [(wp, share, start_week, finish_week)]} — weeks from chapter start."""
    comp = M.composition()
    out, finish_of = {}, {}
    for m in M.MILESTONES:
        mid = m[0]
        w0, w1, dur = M.window_weeks(m)
        origin = 0.0 if m[2] == 'CH1' else 0.0
        start_w = (w0-1.0) if m[2] == 'CH1' else w0
        rows = comp[mid]
        # order: predecessors first, then longest activity first
        placed, pending = [], list(rows)
        guard = 0
        while pending and guard < 500:
            guard += 1
            ready = [r for r in pending
                     if all(p in finish_of or p not in [x for x, _ in sum(comp.values(), [])]
                            for p in M.preds_of(r[0]))]
            if not ready:
                ready = sorted(pending, key=lambda r: -M.pw_of(r[0])*r[1])[:1]
            ready.sort(key=lambda r: -M.pw_of(r[0])*r[1])
            r = ready[0]; pending.remove(r)
            wp, share = r
            est = start_w
            for p in M.preds_of(wp):
                if p in finish_of:
                    est = max(est, finish_of[p])
            est = max(est, start_w)
            d = duration_weeks(wp, share)
            if est + d > start_w + dur:          # clamp into the deck's own window
                est = max(start_w, start_w + dur - d)
            fin = est + d
            finish_of[wp] = max(finish_of.get(wp, 0), fin)
            placed.append((wp, share, est, fin))
        placed.sort(key=lambda x: (x[2], -M.pw_of(x[0])*x[1]))
        out[mid] = placed
    return out

def chapter_span(ch):
    if ch == 'CH1':
        return 16.0
    return (9.0-5.0)*M.WEEKS_PER_MONTH
