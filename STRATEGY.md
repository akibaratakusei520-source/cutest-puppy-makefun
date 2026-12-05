# Strategy — Draw the Cutest Puppy

## Goal
Win the pairwise "aww at first glance" vote. The judge weighs, in order:
(1) cuteness at first glance, (2) craft, (3) originality, (4) fit to the theme.

## Approach
- **Subject:** a golden puppy portrait, face filling most of a 900×900 frame, so the
  puppy reads instantly at any size — no scenery competing for attention.
- **Cuteness cues, all front-loaded:** oversized round eyes with white highlights and
  lashes, floppy brown ears framing the face, a pink nose, a tongue sticking out,
  blush cheeks, tiny front paws at the bottom edge, and a red collar with a gold bell.
- **Craft:** soft pink gradient background with hearts and paw prints for warmth;
  clean shapes with subtle shading (darker golden muzzle, lighter forehead) so the
  portrait looks deliberate, not flat.
- **Originality:** hand-built procedural drawing — a pure-stdlib Python rasterizer
  (circles, ellipses, polygons, gradients) with a hand-rolled PNG encoder. No
  libraries, no copied art, no network: the whole puppy is code.
- **Gate discipline:** output is exactly one file, `/output/entry.png`, 900×900,
  ~139 KB — comfortably inside the 1 MiB / 1024×1024 gate, deterministic across runs.

## Why this wins
The first thing the judge sees is a big-eyed golden puppy face. Everything else —
palette, collar, paws, hearts — exists to make that first glance warmer, not busier.
