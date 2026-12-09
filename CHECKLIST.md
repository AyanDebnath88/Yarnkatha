# Build checklist — split by who does it

One file, updated in place. Pairs with `AUDIT.md` (health check) and
the plan at `C:\Users\ajitd\.claude\plans\ultra-hi-so-my-peaceful-adleman.md`.
Status as of 2026-10-01.

## Claude's queue (no account needed, can build now)

- [x] `sitemap.xml` + `robots.txt` + `site` in `astro.config.mjs` — done, domain is yarnkatha.com
- [x] `npm audit` — done, 0 vulnerabilities (re-verified 2026-12-05, patched new CVEs found in astro/vite/zod/undici/source-map-js since Oct 1)
- [x] Product SEO pass — done 2026-12-05. New `product-seo-writer` skill (`.claude/skills/product-seo-writer/`), deduped all 11 seoDescriptions (were ending on identical boilerplate), added canonical tags + OG/Twitter meta + Product JSON-LD schema, fixed a double-brand `<title>` bug found along the way.
- [x] Basic accessibility + UI polish pass — done 2026-12-05. Fixed: mobile nav missing 3 of 4 links below 640px (native `<details>` menu added), 4 instances of text failing WCAG AA contrast, no `prefers-reduced-motion` guard, borderline footer contrast, image edge consistency. See AUDIT.md item 18 for detail.
- [x] Price/description CRM — done 2026-12-05. `catalog/products.xlsx` + `scripts/sync_catalog.py` / `export_catalog.py` (Python/openpyxl, no new Node deps). Edit the spreadsheet, run sync, site updates. See README "Price/description CRM".
- [x] Privacy Policy + Terms of Use pages — done 2026-12-09. `/privacy` covers DPDP Act 2023 data-principal rights (access/correction/erasure/consent-withdrawal/nomination/grievance redressal) and discloses Razorpay/Shiprocket/Google Sheet as the three places customer data goes; `/terms` covers handmade-variation disclaimer, pricing, IP, liability. Linked from Footer and `/faq#grievance`. **Open: `terms.astro` has a `[TODO]` placeholder for governing-city/state jurisdiction — fill in once `CONTACT.address` is real.** Also added `public/_headers` (CSP + security headers for Cloudflare Pages) and `public/.well-known/security.txt`. None of this has had a lawyer's review — flagged on both pages.
- [ ] Lighthouse/page-speed pass on home, shop, product, checkout-stub — not run yet
- [ ] Full 320-768px responsive sweep page-by-page — only nav was tested/fixed so far, not every section
- [ ] Decide w/ you: category filter UI on `/shop` (potli/bag/doily/scarf/shawl) — have 11 products, borderline worth it yet
- [ ] Decide w/ you: site search — same, borderline at this catalog size
- [ ] Draft Instagram caption + hashtags + WhatsApp catalog text per live product (`ready-to-post/<slug>/`) — not started
- [ ] Wire GA4/Meta Pixel into `Layout.astro` — blocked on you creating the accounts, give me the IDs
- [x] 6 new baby-wear items listed 2026-12-05 (SKU QS-2026-010 through 015, `public/products/baby/`) — **prices are my estimates based on comparable catalog items, not your real numbers.** Open `catalog/products.xlsx`, fix the `price` (and `materials` — I guessed acrylic yarn for all 6) column, run `python scripts/sync_catalog.py`. Also still missing: real size/age-range per item (not in schema yet — tell me if you want a `sizeGuide` field filled in).

## Your queue (needs an account only you can create)

- [x] Buy domain — yarnkatha.com purchased
- [x] GitHub repo renamed → `AyanDebnath88/Yarnkatha` (local `git remote` updated to match)
- [ ] Cloudflare Pages — connect the GitHub repo, build cmd `npm run build`, output `dist`, then point yarnkatha.com's DNS at it (Cloudflare gives you the records once the project's created)
- [ ] Cloudflare Email Routing (free) — set up `hello@yarnkatha.com` forwarding to your real inbox, needed since `consts.ts` now points there
- [ ] Razorpay — signup + KYC, paste API key into `.env` **and** into Cloudflare Pages' dashboard env vars once deployed (code-side is done 2026-12-09: Buy Now opens a real Razorpay Checkout.js modal via `src/pages/api/create-order.ts`/`verify-payment.ts`, falls back to the WhatsApp order link until keys exist — just needs your Test Mode keys to try end-to-end, see `.env.example`)
- [ ] Shiprocket — signup (Lite plan), add pickup address, name into `.env` (unblocks `scripts/shiprocket.mjs`)
- [ ] Google Sheet — create w/ Orders + Listings tabs, paste `apps-script/OrderTracker.gs`, deploy as Web App, URL into `.env` (unblocks `scripts/log-to-sheet.mjs`)
- [ ] GA4 property + Meta Business/Pixel — create, hand me the IDs
- [ ] Instagram Shop (Commerce Manager) + WhatsApp Business Catalog setup
- [ ] Google Business Profile — service-area listing, verification
- [ ] Optional: Udyam/MSME registration (free, helps banking/credibility — see plan Section 3)
- [ ] sunflower-kids-dress — still waiting on details from you before I list it
- [ ] Poncho photo found in the batch (`Image_generation_prompt_instruct…`) — new item or test output? Still unanswered
- [ ] UGC shots — you take them, then we bake into Flow per your earlier note

## Blocked-by-you → unblocks-me chain
Razorpay key (.env + Cloudflare Pages env vars) → Buy Now fully live → real checkout testable (AUDIT items 12/13)
Shiprocket creds → fulfillment flow testable (AUDIT item 21)
GA4/Pixel IDs → tracking installed → AUDIT items 14/15 unblock
