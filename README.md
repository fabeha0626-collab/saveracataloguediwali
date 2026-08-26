# Savera Handicrafts — New Gifting Range Catalogue

Handoff doc. Read this fully before touching code — it has the state,
the rules, and exactly what's left to do.

## What this is

A PDF product catalogue (SKU NR-001–NR-045) built with ReportLab,
matching Savera Handicrafts' existing dark brand system. Built
iteratively in Claude chat; continuing here because the image-mapping
corrections need careful file-by-file work.

## Run it

```
pip install -r requirements.txt
python3 build_new_range.py
```

Currently **`build_new_range.py` still points at a path
(`/home/claude/compressed/...`) that no longer exists in this
project** — that's step 1 below, not a bug to be puzzled over.

## Folder layout

```
build_new_range.py     — main build script (PRODUCTS list = source of truth for SKU data)
assets/fonts/           — Poppins TTFs (Regular/Bold/SemiBold/Italic)
assets/logo/            — Savera logo + cover badges, pre-extracted with alpha channel
                          (img_213.png = header logo used on every product page,
                           img_23.png = big cover logo, img_29/35.png = cover badges)
images/source/           — original uploaded product photos, UNTOUCHED (40 files)
images/final/            — corrected/cropped photos, ready to use (36 files, named NR-XXX.jpg)
data/*.json              — raw per-batch data as originally captured (audit trail only —
                          build_new_range.py's PRODUCTS list is the corrected, current version)
output/                  — put the built PDF here
```

## THE ONE THING LEFT TO DO

`build_new_range.py`'s `PRODUCTS` list has an `img=` path for each
SKU. Right now those paths look like:
`f"/home/claude/compressed/<original-filename>.jpg"` — that folder
doesn't exist in this project. Fix:

- For any SKU with a file in `images/final/NR-XXX.jpg` → point `img=`
  at that file. This is most SKUs with photos — the crop already
  removed the problem (see "Image corrections already made" below).
- **NR-011, NR-012, NR-013** were verified clean already — no
  `images/final/` version exists for them on purpose. Point these at
  their original file in `images/source/` (see mapping below).
- **NR-002, NR-006, NR-017, NR-030, NR-031, NR-038** → `img=None`
  (no clean photo available — see reasons below). The build script's
  `product_page()` function already renders a "Reference photo not
  on file" placeholder box for `img=None`, so this is handled, not
  broken.

### NR-011 / NR-012 / NR-013 → images/source/ mapping
- NR-011: `795cfce4-d5a5-443c-af17-5e990b00cba3.jpeg`
- NR-012: `439263b5-84c8-4c4b-9bfc-70d430b8b9f9.jpeg`
- NR-013: `ca9aa97f-b121-4d78-a4fc-7b1924841827.jpeg`

### Why these 6 SKUs have no image
- **NR-002** — the photo Zen referenced for this product was never
  actually present among the uploaded files.
- **NR-006** — the only other photo from that batch was a duplicate
  shot of NR-001's product (same item), not a distinct photo of this one.
- **NR-017** — the only candidate photo showed the item sitting on a
  competitor's branded box ("Ganga") in a cluttered scene — excluded
  as unusable for a professional catalogue, not just uncropped clutter.
- **NR-030, NR-031** — Zen never sent a photo for these two.
- **NR-038** — the only candidate photo was actually a phone
  screenshot of an unrelated jewelry item with WhatsApp UI chrome
  visible (header, Reply button) — wrong subject, not fixable by cropping.

## Image corrections already made (in images/final/)

Zen's instruction: **"don't attach images with text"** — this meant
three different problems found across the source photos, all now
fixed by cropping in `images/final/`:

1. **Hand-drawn annotations** — Zen had scrawled red numbers/arrows/
   circles on several reference photos for his own bookkeeping
   (e.g. NR-001, NR-004, NR-005, NR-007, NR-008, NR-009). Cropped out.
2. **Phone screenshot chrome** — a few images were raw screenshots
   with status bars, "Reply" buttons, or thumbnail strips still
   visible (NR-040, NR-041, NR-042, NR-043, NR-044). Cropped to just
   the photo content.
3. **Third-party UI/branding** — one image had an e-commerce "View
   Similar" button baked in (NR-037); another had the giant "SAVERA"
   logo mirror + a person's reflection dominating the frame (NR-032,
   also reused for NR-045). Cropped to isolate the product.

**Two real product/image mismatches were also caught and fixed**
(not just cropping issues):
- NR-003 was pointing at a duplicate bulk-shot of a *different*
  product (sunflower votive) instead of its own leaf-shaped item —
  now points at the correct photo.
- NR-016 / NR-018 were pointing at a cluttered photo of the wrong
  item (sitting on that same competitor "Ganga" box) — swapped for
  the correct, clean photos.

If you re-crop anything, always crop from `images/source/` (the
untouched originals), not from `images/final/` (already-cropped).

## Brand design system (do not deviate without asking)

- Landscape 1440×810pt page size
- Cover page: pure black `#000000` background
- All interior pages: charcoal `#171717` background
- Text: off-white `#DBDBDB` / near-white `#F5F5F5` for headings
- Fonts: Poppins (body/headings) — already in `assets/fonts/`
- Logo must **never be stretched** — always fit-within-box using its
  native aspect ratio (see `draw_asset()` in the script — it already
  handles this correctly, don't bypass it)
- Every table stretches exactly margin-to-margin (`CONTENT_MARGIN =
  38pt` both sides) with full vertical column-divider grid lines, not
  just outer borders
- **One product number per page.** A single SKU may span multiple
  pages (e.g. if it has size variants), but never two different SKUs
  sharing one page — unless explicitly told otherwise for a specific
  product
- MOQ shown as a flat "50-100 pcs" for this catalogue (no tiered
  pricing table like the earlier PP-series catalogue)

## Known pending business issues (flagged to Zen, not yet resolved)

- **NR-001 through NR-006** are priced at *manufacturing cost only* —
  Zen gave these as raw manufacturing rate, not final sale price, and
  never supplied margin/packaging numbers for them. Each of those
  pages currently renders an amber warning banner:
  "MANUFACTURING COST ONLY — do not quote to customers." Leave that
  warning in place until Zen gives real pricing.
- **NR-011 vs NR-012** — identical spec and price, only box colour
  differs (teal vs red). Possibly one product with a colour choice,
  not two SKUs. Unconfirmed.
- **NR-032 vs NR-045** — same reference photo, different price given
  on different days (₹150/pc vs ₹200/pc) for what may be the same
  item. Unconfirmed.
- Several batch-3 SKUs (NR-015, NR-016, NR-017, NR-018) had their
  image assigned by *position in Zen's message* rather than explicit
  numbering, because his product list numbering wasn't sequential
  that day. Worth a visual confirmation pass with Zen before this
  ships.

## Full SKU reference

The complete size/material/price database for all 45 SKUs, in Claude's
persistent memory (not a file in this repo): ask Claude chat to read
`/areas/new-gifting-range-catalogue.md` if you need to cross-check
anything against what Zen actually said, batch by batch.

## Policy + contact info (already in the build script's final pages)

- 70% advance on order confirmation; 7–10 day production; video call
  before dispatch; remaining 30% before dispatch; 5% GST; shipping
  charges declared after packing
- Contact: 9654860712, 7817973637
- Referral: friend orders → 1 free product; 10 lucky winners; follow
  on Instagram/YouTube/Threads/Facebook
