"""Builds the standalone export: scope-and-roles.html.

Same page function as the one inside staffing-analysis.html, so the two cannot drift.
This file is a single page meant to be sent to someone outside the delivery team, so it
carries no sidebar and no page switching — there is nowhere to navigate to. It keeps the
house typography, colours and light/dark behaviour, and it prints without a stylesheet
change.
"""
import pathlib

import pages_b
import pages_e

HERE = pathlib.Path(__file__).resolve().parent
BODY_PX = 15

CSS = f"""
:root {{
  --bg:#0F1318; --panel:#171C24; --line:#2A3242; --ink:#E6EAF2; --dim:#9AA6BC;
  --amber:#F5A623; --grn:#22C08A; --red:#F26D6D; --ind:#8B93F8; --blue:#5AA9E6; --teal:#3FA7A0;
  --fs:{BODY_PX}px;
}}
@media (prefers-color-scheme: light) {{
  :root {{ --bg:#FBFCFE; --panel:#FFFFFF; --line:#DFE5EF; --ink:#141922; --dim:#5C6880;
           --amber:#946008; --grn:#0B7150; --red:#A8322F; --ind:#3A42B4; --blue:#1F5C8E; --teal:#1B6E68; }}
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
  font:var(--fs)/1.55 -apple-system,Segoe UI,Roboto,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:34px 34px 80px}}
main p,main ul,main ol{{max-width:74ch}}
.mscard .msleft p,.ndesc{{max-width:none}}
h1{{font-size:27px;margin:0 0 6px;letter-spacing:-.01em}}
h2{{font-size:19px;margin:32px 0 10px;letter-spacing:-.01em}}
h3{{font-size:15.5px;margin:0 0 5px}}
.lede{{color:var(--dim);max-width:74ch;margin:0 0 18px}}
.cap{{color:var(--dim);font-size:13px;max-width:74ch}}
.sm{{font-size:12.5px;color:var(--dim)}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px}}
.num{{text-align:right;font-variant-numeric:tabular-nums;font-family:ui-monospace,Menlo,monospace}}
table.t{{width:100%;border-collapse:collapse;margin:10px 0 6px;font-size:13.5px;
  max-width:1080px}}
table.t th{{text-align:left;font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--dim);border-bottom:1px solid var(--line);padding:7px 9px;font-weight:600}}
table.t td{{border-bottom:1px solid var(--line);padding:8px 9px;vertical-align:top}}
.notation{{background:var(--panel);border:1px solid var(--line);border-radius:8px;
  padding:12px 15px;margin:14px 0 18px;max-width:1080px}}
.notation > b{{font-size:11px;letter-spacing:.11em;text-transform:uppercase;color:var(--dim)}}
table.t.nt{{margin:6px 0 0}}
table.t.nt td{{border-bottom:1px solid var(--line);padding:7px 8px}}
table.t.nt tr:last-child td{{border-bottom:none}}
.nterm{{width:190px;font-weight:600;font-size:13px}}
.ndesc{{font-size:13px;color:var(--dim)}}
.rl{{font-family:ui-monospace,Menlo,monospace;font-size:10.5px;padding:1px 5px;
  border-radius:3px;border:1px solid var(--line);white-space:nowrap}}
.rl.DE{{border-color:var(--blue);color:var(--blue)}}
.rl.AIE{{border-color:var(--grn);color:var(--grn)}}
.rl.AN{{border-color:var(--amber);color:var(--amber)}}
.rl.SA{{border-color:var(--ind);color:var(--ind)}}
.rl.SEC{{border-color:var(--red);color:var(--red)}}
.rl.DVO{{border-color:var(--teal);color:var(--teal)}}
.msid{{font-family:ui-monospace,Menlo,monospace;font-size:11px;font-weight:700;
  padding:1px 6px;border-radius:3px;background:var(--line);color:var(--ink)}}
.scrollx{{overflow-x:auto;max-width:100%}}
.legend{{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:4px 0 14px;
  font-size:12.5px;color:var(--dim)}}
.legend b{{font-weight:600;color:var(--ink);font-size:12.5px}}
.lg{{display:inline-flex;align-items:center;gap:6px}}
i.sw{{width:12px;height:12px;border-radius:3px;display:inline-block;flex:0 0 auto;
  border:1px solid transparent}}
.foot{{margin-top:34px;padding-top:14px;border-top:1px solid var(--line);
  font-size:12.5px;color:var(--dim);max-width:1080px}}
@media print {{
  :root {{ --bg:#fff; --panel:#fff; --line:#ccd3e0; --ink:#111; --dim:#555; }}
  main {{ padding:0 }}
  .mscard {{ break-inside:avoid }}
}}
""" + pages_b.CSS + pages_e.CSS


def main():
    body = pages_e.page_shareable(standalone=True)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Adobe GTM Agentic Insights · scope and roles</title>
<style>{CSS}</style></head><body>
<main>{body}
<div class="foot">Adobe GTM Agentic Insights, Deliverables 1 and 2 &middot; prepared by
Ruvu &middot; scope and role view. Schedule, effort and cost are held in the full
staffing analysis and are deliberately absent here.</div>
</main></body></html>"""
    out = HERE / 'scope-and-roles.html'
    out.write_text(doc)
    print(f'wrote {out.name} · {len(doc) // 1024} KB')
    for bad in ('person-week', 'weeks 1', ' pw<', 'wk</'):
        n = doc.count(bad)
        print(f'  contains "{bad}": {n}')


if __name__ == '__main__':
    main()
