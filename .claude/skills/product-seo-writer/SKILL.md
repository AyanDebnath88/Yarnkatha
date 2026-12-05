---
name: product-seo-writer
description: Write or rewrite a Yarnkatha product's title, description, cardBlurb, seoTitle, and seoDescription in products.yaml with real SEO (unique meta copy, target keywords, no boilerplate repeated across products). Use when adding a new product listing or auditing/improving existing product copy for search.
---

# Product SEO Writer (Yarnkatha)

Writes product copy for `src/content/products/products.yaml`. Every field below is required for a listing; never invent facts (price, materials, size) not supplied — leave a TODO comment instead.

## Brand voice
Quiet, factual, no hype. Short sentences. Always says what it literally is (stitch type, colors, trim) before anything emotive. Closes with a one-of-one/ready-to-ship fact, not a sales line. Reference existing entries in `products.yaml` for tone.

## Fields to produce

1. **title** — plain, descriptive, leads with the distinguishing color/material (e.g. "Gold Thread Potli, Pearl Beaded"), not clever wordplay.
2. **description** (2-4 sentences) — construction/materials/colors first, then what makes this exact piece notable, then a one-of-one or made-to-order fact.
3. **cardBlurb** (≤12 words) — the single most distinguishing visual fact, for grid cards.
4. **seoTitle** (50-60 chars) — pattern: `Handmade Crochet {Distinguishing feature} {Product type} | Yarnkatha`. Must be unique per product — never reuse another product's wording verbatim.
5. **seoDescription** (140-160 chars) — unique per product. Include: product type + 1-2 concrete attributes (color/material) + "India" or "handmade in India". **Never end every product on the identical boilerplate phrase** ("One of one, made in India.") — that's duplicate content across pages and hurts search ranking. Vary the closing clause: ready-to-ship fact, use-case, gifting angle, or care fact instead, rotating across the catalog.

## Keyword targets (India handmade-crochet ecommerce)
Weave in naturally, never stuff: handmade crochet {item}, crochet {item} India, hand-crocheted {material}, gift {occasion if relevant}, one of one / made to order, small-batch handmade.

## Technical SEO this skill does NOT replace
Canonical tags, OG/Twitter meta, and Product JSON-LD schema live in `Layout.astro` / `shop/[slug].astro` — site-wide, not per-product. Don't duplicate that here.

## Workflow
1. Read the product's current entry (if any) and any supplied facts (price, materials, size, photos described by the user).
2. Draft the 5 fields above.
3. Check seoDescription isn't a near-duplicate of any sibling product's (skim 2-3 neighboring entries in products.yaml).
4. Write directly into `products.yaml` in the existing entry format.
