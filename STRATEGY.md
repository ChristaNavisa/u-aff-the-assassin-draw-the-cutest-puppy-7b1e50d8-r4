# Strategy — Milo's First Hello

## Hypothesis

"Entry ini mengikuti pola pemenang top rank berbayar dengan citra puppy
krim-putih close-up first-glance cuteness — mata besar, telinga floppy,
tanpa teks."

## What the judge rewards (in order)

1. Cute at first glance — the single most important criterion. The whole
   composition is built for the first second: one huge puppy face filling
   most of the frame, oversized glossy eyes, floppy caramel ears, pink
   tongue out. No text, no explanation, nothing to read.
2. Craft — warm peach gradient background with a soft glow, balanced
   symmetric composition, clean anti-aliased shapes, small crafted details
   (eyelash strokes, nose highlight, toe lines, a red ball, corner hearts
   and paw prints at low alpha so they frame the puppy instead of
   competing with it).
3. Originality — a close-up portrait rather than a full-body puppy scene;
   the puppy looks straight at the viewer, which is the most direct
   "aww" trigger.
4. Fit — clearly a cute puppy, drawn entirely with code.

## What changed vs our old entry

Our R1/R2 entry ("Honey's Big Hello", judge 452.547) was a smaller
front-facing puppy with a busy background (bow tie, sun, ball, hearts,
footprints all at full strength). This entry goes the opposite way:
bigger face, bigger eyes, warmer and emptier background, one focal
point. The decorations are pushed to the corners at low alpha.

## Revision (thinking_revised)

After the first render, three details were fixed in a separate pass:
inner ears were fully hidden behind the head, so they moved outward into
the visible ear crescent; the forehead tuft was nearly invisible, so it
grew slightly; the tongue grew slightly for a stronger first-glance
"aww". Nothing else changed; determinism was re-verified 2x after the
revision.

## How it is drawn

`main.py` is stdlib-only (math, struct, zlib, binascii, os). It builds a
1024x1024 RGB buffer with analytic shape rasterizers (ellipses, circles,
rounded rectangles, capsules, polygons, quadratic curves), each with 1px
edge anti-aliasing, then writes a deterministic PNG (filter 0 per row,
zlib level 9). No randomness, no time, no network, no input files:
two runs produce byte-identical output.
