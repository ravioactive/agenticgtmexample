#!/usr/bin/env python3
"""Build the image deck: one full-bleed page render per slide.

Run `render_mockups.py --scale 4` first -- 6400 x 3600 per page, which is
480 DPI on a 16:9 slide. Pixel-exact to the HTML and safe in any viewer.
For editable shapes instead of pictures, use build_native_deck.py.
"""
import json, pathlib
from pptx import Presentation
from pptx.util import Inches, Emu

DIR = pathlib.Path(__file__).resolve().parent
pages = json.loads((DIR/'deck-manifest.json').read_text())
M = {1:'Mockup 1 · Foundation blueprint', 2:'Mockup 2 · Context curation and privacy',
     3:'Mockup 3 · Evaluation and acceptance', 4:'Mockup 4 · The single front door',
     5:'Mockup 5 · Domain hubs', 6:'Mockup 6 · Observability and guardrails'}

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)   # 16:9, matches 3200x1800
blank = prs.slide_layouts[6]

for i, p in enumerate(pages, 1):
    img = DIR/'png'/f"{p['f']}.png"
    assert img.exists(), f"missing {img}"
    s = prs.slides.add_slide(blank)
    s.shapes.add_picture(str(img), 0, 0, width=prs.slide_width, height=prs.slide_height)
    notes = "\n".join(x for x in [
        f"Slide {i} of {len(pages)} — {M[p['m']]}",
        f"Page: {p['title']}",
        f"Deliverable: {p['d']}",
        f"Eyebrow: {p['eyebrow']}" if p['eyebrow'] else None,
        f"Header note: {p['sub']}" if p['sub'] else None,
        f"Architecture locator: {p['loc']}" if p['loc'] else None,
        f"Footer: {p['foot']}" if p['foot'] else None,
        f"Source: adobe-gtm-mockups.html #{p['f']}",
    ] if x)
    s.notes_slide.notes_text_frame.text = notes

cp = prs.core_properties
cp.title = 'Adobe GTM Agentic Insights — mockups'
cp.author = 'Ruvu'; cp.subject = 'Agent conversation and architecture mockups'

out = DIR/'Adobe-GTM-Agentic-Insights-Mockups.pptx'
prs.save(str(out))
print('wrote', out, '·', len(pages), 'slides')
