#!/usr/bin/env python3
"""Emit the deck-aligned build plan as markdown. Every figure is computed."""
import sys, pathlib
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import model as M

O = []
def w(s=''): O.append(s)
def pct(new, base): return f"{(new/base-1)*100:+.1f}%"

EFF   = M.milestone_effort()
SEATS = M.milestone_seats()
RLS   = M.milestone_roles()
MSBY  = {m[0]: m for m in M.MILESTONES}
CH    = {'CH1': [m for m in M.MILESTONES if m[2]=='CH1'],
         'CH2': [m for m in M.MILESTONES if m[2]=='CH2']}

def chapter_seat_totals(ch):
    d = defaultdict(float)
    for m in CH[ch]:
        for s, v in SEATS[m[0]].items(): d[s] += v
    return d

def chapter_effort(ch, held_pl=True):
    """Total person-weeks. Program Lead carried at the deck's stated hours."""
    d = chapter_seat_totals(ch)
    t = sum(v for s, v in d.items() if s not in M.DECK_HELD)
    if held_pl:
        t += M.DECK_SEAT_HOURS[ch].get('PL', 0)/M.HOURS_PER_PW
    else:
        t += d.get('PL', 0)
    return t

C1, C2 = chapter_effort('CH1'), chapter_effort('CH2')

# ---------------------------------------------------------------- 1
w('# Deck-aligned build plan')
w()
w('**Chapter 1 and Chapter 2 resourcing, milestone by milestone, recomposed to match the '
  'structures printed in the proposal deck.**')
w()
w('Source deck: `Adobe_Ch12Proposal_Consolidated_v22_20260815.pptx`, 76 slides. '
  'Source effort model: `proposal_work/staffing/ledger.json`, 60 work packages, 226.3 person-weeks.')
w()
w('## What this document changes, and what it does not')
w()
w('Neither source is modified. The deck is untouched. `staffing-analysis.html` and the ledger it '
  'reads are untouched. This document is a third artifact that takes the ledger\'s work packages '
  'and re-composes them into milestones that map onto what the deck already tells Adobe.')
w()
w('The ledger organised its eight milestones around technical readiness — what each one makes '
  'possible. The deck organises Chapter 1 around four calendar phases and Chapter 2 around three '
  'pattern stages running in three work streams. Those two structures do not line up: measured '
  'against the deck as printed, only two of the ledger\'s eight milestones sat whole inside a '
  'single chapter. This document adopts the deck\'s structure and moves the packages to fit it.')
w()
w('Three consequences follow, and all three are recorded rather than absorbed. Some packages split '
  'across the new boundary (Appendix D). Some do not survive the deck\'s assumptions and are marked '
  'defunct (Appendix B). Some things the deck promises had no package at all, and those are newly '
  'created with a stated derivation (Appendix C).')
w()

# ---------------------------------------------------------------- notation
w('## Notation')
w()
w('| Term | What it means |')
w('|---|---|')
w('| **A1–A4** | The four Chapter 1 milestones in this plan, one per phase column on slide 17. |')
w('| **B0–B4** | The five Chapter 2 milestones in this plan, drawn from the pattern stages on slide 30 and the lane segments on slide 31. |')
w('| **M0–M7** | The **original** ledger milestones in `staffing-analysis.html`. Referenced only in Appendix A, which traces where each one went. |')
w('| **WP-1.2c** | A work package: one unit of work with an owner, an effort figure and a place in the dependency order. The number after WP is the deliverable it belongs to. |')
w('| **WP-N1** | A work package created by this document because the deck promises something the ledger does not cover. Derivation in Appendix C. |')
w('| **person-week** | One person working one five-day week, taken as 40 hours. This conversion is not an assumption: the deck\'s own $495,000 ÷ 1,800 hours = $275 exactly, matching its stated blended rate. |')
w('| **RTM** | Route to market. Adobe has five: SMB, X-RTM, CORP, EDU and Channel. |')
w('| **the live bar** | Adobe\'s four-part acceptance standard: at least 95% accuracy, under 8 seconds at the 95th percentile, at least 5 of 8 non-technical users succeeding unassisted, and zero access-control violations. Slide 34. |')
w('| **pathfinder** | The one route taken end to end through acceptance first, so the rest are configuration rather than rebuilds. Slides 30 and 32. |')
w('| **defunct** | An activity that does not survive the deck\'s stated assumptions. It is recorded with the reason, not deleted. |')
w()
w('Two roles are carried in the roster but never placed on the duration clock: security and '
  'governance, and platform engineering. Their effort is counted and their tasks are named; they '
  'are given unlimited capacity so they can never gate a package or set a finish date. Adobe-owned '
  'approval time is removed on the same principle, and slide 37 already states that position to '
  'Adobe: "Approval timing shifts pilots, never the build."')
w()

# ---------------------------------------------------------------- structures
w('## The deck structures this plan aligns to')
w()
w('**Chapter 1, slide 17** prints four phase columns with inclusive week bounds. Slide 16 prints '
  'three stage gates against them.')
w()
w('| Phase on slide 17 | Weeks | Becomes |')
w('|---|---|---|')
for m in CH['CH1']:
    a,b,d = M.window_weeks(m)
    w(f'| {m[6].split(", phase ")[-1].replace(", weeks "," · weeks ").rstrip(".")} | {int(a)}–{int(b)} | **{m[0]} · {m[1]}** |')
w()
w('Stage gates, slide 16: week 4 baseline and scope confirmed; week 12 foundation validated and '
  'implementation backlog confirmed; week 16 Chapter 2 scoped, staffed and priced on Chapter 1 '
  'evidence. These are Ruvu-controlled and are kept.')
w()
w('**Chapter 2, slide 30** prints three pattern stages; **slide 31** prints three work-stream lanes '
  'with build, pilot and scale segments; **slide 32** prints the four rollout waves.')
w()
w('| Deck structure | Becomes |')
w('|---|---|')
w('| Slide 31, lane 2.3 landing first — "2.3 lands first because the 2.1 pilots stand on its routing" | **B0 · Single entry point live** |')
w('| Slide 30, stage 01 · BUILD THE PATTERN ONCE, M5–7 | **B1 · Agent layer built once** |')
w('| Slide 30, stage 02 · PROVE IT IN THE PATHFINDER RTM, M7–8 | **B2 · Pathfinder route proven on the live bar** |')
w('| Slide 33, stream 2.3 observability, guardrails, lifecycle and registry | **B3 · Governed operations** |')
w('| Slide 30, stage 03 · CONFIGURE THE PATTERN PER RTM, M8+; slide 32 waves 02–04 | **B4 · Configured across all five routes** |')
w()
w('B1 is the milestone the deck argues hardest for and the ledger did not have. Slide 30 states the '
  'case it exists to win: four capabilities across five routes is "4 × 5 = 20 builds, 20 acceptance '
  'cycles" if built the wrong way. B1 is the pattern built one time, so that the other four routes '
  'are configuration. In the ledger those activities were scattered across three milestones with no '
  'single named state to reach.')
w()

# ---------------------------------------------------------------- milestones
w('## The nine milestones')
w()
for m in M.MILESTONES:
    mid, name, ch, _a, _b = m[0], m[1], m[2], m[3], m[4]
    why, anchor, exitc, _wps = m[5], m[6], m[7], m[8]
    aw, bw, dur = M.window_weeks(m)
    e = EFF[mid]
    rows = M.composition()[mid]
    w(f'### {mid} · {name}')
    w()
    label = (f'weeks {int(_a)}–{int(_b)}' if ch=='CH1' else f'months {_a:g}–{_b:g}')
    w(f'**{ch.replace("CH","Chapter ")} · {label} · {M.fmt_weeks(dur)} · '
      f'{e:.2f} person-weeks · {e*M.HOURS_PER_PW:.0f} hours · {len(rows)} packages**')
    w()
    w(why)
    w()
    w(f'*Where it comes from in the deck.* {anchor}')
    w()
    w(f'*Finished when.* {exitc}')
    w()
    w('| Package | What the work is | Person-weeks | Roles |')
    w('|---|---|---|---|')
    for i, f in sorted(rows, key=lambda x: -M.pw_of(x[0])*x[1]):
        nm = M.NEW[i][2] if i in M.NEW else M.NAME[i]
        wt = M.NEW[i][3] if i in M.NEW else M.WHAT_OVERRIDE.get(i, M.WHAT[i])
        share = '' if f == 1.0 else f' ({f:.0%} of it)'
        rr = ', '.join(f'{r} {v*f:.2f}' for r, v in sorted(M.roles_of(i).items()))
        w(f'| **{nm}** · {i}{share} | {wt} | {M.pw_of(i)*f:.2f} | {rr} |')
    w()
    d = SEATS[mid]
    w('Seat allocation across the window: ' +
      ', '.join(f'{M.SEATNAME[s]} {d[s]/dur:.2f} FTE' for s in M.SEAT_ORDER if d.get(s, 0) > 0) + '.')
    w()

# ---------------------------------------------------------------- resources
for ch, human, hrs_anchor in (('CH1','Chapter 1', 1800), ('CH2','Chapter 2', 2700)):
    w(f'## {human} — resource count by seat and allocation')
    w()
    tot = chapter_seat_totals(ch)
    span = 16.0 if ch=='CH1' else (9.0-5.0)*M.WEEKS_PER_MONTH
    deck = M.DECK_SEAT_HOURS[ch]
    w('| Seat | Person-weeks | Hours | Mean FTE over the chapter | Deck states | Deviation |')
    w('|---|---|---|---|---|---|')
    for s in M.SEAT_ORDER:
        v = tot.get(s, 0)
        if not v and s not in deck: continue
        dh = deck.get(s)
        if s in M.DECK_HELD:
            hv = dh/M.HOURS_PER_PW
            w(f'| {M.SEATNAME[s]} | {hv:.2f} | {dh:.0f} | {hv/span:.2f} | {dh:.0f} | held as stated |')
            continue
        dev = pct(v*M.HOURS_PER_PW, dh) if dh else 'no deck figure'
        w(f'| {M.SEATNAME[s]} | {v:.2f} | {v*M.HOURS_PER_PW:.0f} | {v/span:.2f} | {dh if dh else "—"} | **{dev}** |')
    T = C1 if ch=='CH1' else C2
    w(f'| **Total** | **{T:.2f}** | **{T*M.HOURS_PER_PW:.0f}** | **{T/span:.2f}** | **{sum(deck.values()):,}** | **{pct(T*M.HOURS_PER_PW, sum(deck.values()))}** |')
    w()
    w(f'Program Lead is carried at the deck\'s stated {deck["PL"]} hours rather than derived. The '
      'ledger models no management, steering or commercial overhead — its delivery-coordination role '
      'is 2.3 person-weeks across the whole programme and is marked uncosted — so a derived figure '
      'would understate the seat rather than measure it.')
    w()
    w('Allocation by milestone, in FTE across each milestone\'s own window:')
    w()
    w('| Seat | ' + ' | '.join(m[0] for m in CH[ch]) + ' |')
    w('|---|' + '---|'*len(CH[ch]))
    for s in M.SEAT_ORDER:
        if not any(SEATS[m[0]].get(s,0) for m in CH[ch]): continue
        cells = []
        for m in CH[ch]:
            _a,_b,dur = M.window_weeks(m)
            v = SEATS[m[0]].get(s,0)
            cells.append(f'{v/dur:.2f}' if v else '—')
        w(f'| {M.SEATNAME[s]} | ' + ' | '.join(cells) + ' |')
    w()
pathlib.Path('deck-aligned-build-plan.md').write_text('\n'.join(O))
print('sections written:', len(O), 'lines')
