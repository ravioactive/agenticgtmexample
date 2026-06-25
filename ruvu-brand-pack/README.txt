ru/vu — brand pack
generated 2026-05-01

Filename convention
-------------------
  ruvu-{logo|mark}-{light|dark}-{size}.{ext}
    logo  = wordmark + tagline ("ship the motion")
    mark  = wordmark only (no tagline)
    light = dark foreground, intended for light backgrounds
    dark  = cream foreground, intended for dark backgrounds

Folders
-------
  logo-light/   wordmark + tagline, dark-on-cream
  logo-dark/    wordmark + tagline, cream-on-warm-brown
  mark-light/   wordmark only, dark-on-cream
  mark-dark/    wordmark only, cream-on-warm-brown
  favicon.ico   multi-size icon (16/32/48/64) derived from the mark

Format guide
------------
  .svg   master vector. Infinite scale. Fonts already outlined — no font deps.
  .pdf   true vector PDF. Use for print, decks, partner kits.
  .png   transparent raster. Use for screens, slides, web.
         Sizes: 256, 512, 1024, 2048, 4096 px wide.
  .jpg   raster with the brand background baked in. Use where transparency
         isn't supported (some social previews, email clients).
         Sizes: 1024, 2048, 4096 px wide.
  .webp  modern transparent raster. Lighter than PNG for web.
         Sizes: 512, 1024, 2048 px wide.
  .ico   browser tab / desktop shortcut favicon.

Brand colors
------------
  Foreground / wordmark on light    #1F1A14
  Foreground / wordmark on dark     #F4EFE1
  Slash (only the slash)            #F48F0B
  Background — cream (light)        #F4EFE1
  Background — warm brown (dark)    #28221A

Rules
-----
  - The slash is a skewed parallelogram (-20°) in #F48F0B. Do not replace
    it with a regular forward-slash glyph.
  - The wordmark is foreground-only (dark on light, cream on dark). Only the
    slash is orange.
  - The only tagline is "ship the motion". Do not pair it with anything else.
  - Give the lockup ~22° of clear space below before stacking other content.

More
----
  Full brand playbook: https://ruvu.ai/brand
