#!/usr/bin/env python3
"""Scale diagram type up by 20%. Runs after the deck is generated.

Scope: every text run in a non-table shape below the header block (the title,
kicker and subtitle sit above 1.30in and are left alone), plus the footer, plus
the small annotation tables that belong to a figure — the arrow legend and the
per-subsystem technology strip. Data tables are not touched: they are already
fitted to their slides.
"""
import sys, pathlib
from pptx import Presentation
from pptx.util import Emu, Pt

SCALE = 1.20
HEADER_BOTTOM = 1.30          # inches; anything above this is title furniture
ANNOTATION_MAX_PT = 7.9       # a table this small is a figure legend, not data
LABEL_MAX_PT = 14.0           # above this it is a headline or a stat, not a label

def scale_run(r, seen):
    if r.font.size is None:
        return 0
    pt = r.font.size.pt
    if pt > LABEL_MAX_PT:
        return 0                                  # headlines and stat figures stay put
    r.font.size = Pt(round(pt * SCALE, 1))
    seen.append(pt)
    return 1

def main(path):
    p = Presentation(path)
    n_shape = n_tbl = 0
    sizes = []
    for s in p.slides:
        for sh in s.shapes:
            if sh.has_table:
                pts = [r.font.size.pt for row in sh.table.rows for c in row.cells
                       for para in c.text_frame.paragraphs for r in para.runs
                       if r.font.size is not None]
                if not pts or max(pts) > ANNOTATION_MAX_PT:
                    continue                      # a data table — leave it fitted
                for row in sh.table.rows:
                    for c in row.cells:
                        for para in c.text_frame.paragraphs:
                            for r in para.runs:
                                n_tbl += scale_run(r, sizes)
                continue
            if not sh.has_text_frame or sh.top is None:
                continue
            if Emu(sh.top).inches < HEADER_BOTTOM:
                continue                          # title, kicker, subtitle
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    n_shape += scale_run(r, sizes)
    p.save(path)
    print(f'scaled {n_shape} shape runs and {n_tbl} legend-table runs by {int((SCALE-1)*100)}%')
    print(f'  smallest before {min(sizes):.1f}pt -> {min(sizes)*SCALE:.1f}pt | '
          f'largest before {max(sizes):.1f}pt -> {max(sizes)*SCALE:.1f}pt')

main(sys.argv[1] if len(sys.argv) > 1 else 'agent-architecture-and-build.pptx')
