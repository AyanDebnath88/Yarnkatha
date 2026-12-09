# Your next steps — website & marketing

Everything below is on you — none of it can be done by me (needs your bank/ID details, your phone for OTP, or a judgment call only you can make). Grouped by urgency.

## 1. Fix the dead buttons first (`src/consts.ts`)

Every one of these is still a literal placeholder, which means the WhatsApp "Buy Now" fallback and three public pages (Privacy, Terms, FAQ) are currently showing fake text to real visitors:

```
legalName: "PLACEHOLDER LEGAL NAME (e.g. Jane Doe, proprietor)"
address: "PLACEHOLDER ADDRESS, City, State, PIN"
whatsappNumber: "91PLACEHOLDER10DIGIT"
grievanceContact: "PLACEHOLDER NAME — hello@yarnkatha.com"
instagramHandle: "PLACEHOLDER_INSTAGRAM_HANDLE"
```

Open `src/consts.ts`, fill these five in with the real values, and tell me — I'll wire the Instagram handle into the footer link and double check nothing else references the placeholders.

Also: `src/pages/terms.astro` has a `[TODO: your city/state]` line for the legal jurisdiction clause — fill in once you've decided `address`.

## 2. Razorpay — get the checkout actually live

The code is done (dynamic checkout, falls back to WhatsApp until keys exist). What's left:

1. Sign up at [razorpay.com](https://razorpay.com) with your business email.
2. Complete KYC — PAN, bank account, "Individual/Proprietorship" business type (not Pvt Ltd).
3. Generate **Test Mode** keys first (Settings → API Keys) — no approval needed for these.
4. Paste into `.env` in the project root:
   ```
   RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxxxx
   RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxx
   ```
   Restart the dev server, click Buy Now on any product — it should open the real modal. Test card: `4111 1111 1111 1111`, any future expiry/CVV.
5. Once KYC clears, swap in Live keys (`rzp_live_...`).
6. Add the **same two keys** to Cloudflare Pages → your project → Settings → Environment variables (`.env` alone isn't read in production).

## 3. Instagram — launch the account

Full UGC content package (1 lead Reel + 2 backups + 1 photo + 5 ready-to-post captions + hashtags + a 2-week posting cadence) was already delivered to you as files earlier in this session — re-check your downloads if you've lost track of them.

1. Install Instagram, sign up with a dedicated email (ideally `hello@yarnkatha.com`, once step 4 below is done).
2. Settings → Account type and tools → Switch to **Professional Account → Business** (not Creator).
3. Link a Facebook Page when prompted — create a minimal Yarnkatha Page if you don't have one; it just needs to exist and be linked, doesn't need to be active.
4. Bio: name `Yarnkatha`, bio `Handmade crochet, one piece at a time 🧶`, link `https://yarnkatha.com`, category "Clothing (Brand)" or "Craft Store."
5. Post the first Reel using the captions already written for you.
6. Once the handle is real, tell me so I can swap it into `src/consts.ts` and the footer.
7. **Decide:** do you want me to connect it for direct posting (full OAuth — I draft, you approve each post before it goes live), or `manual_link` (stats-only, you post yourself)? Either way nothing publishes without your explicit go-ahead on that specific post.

## 4. Cloudflare & other accounts (from `CHECKLIST.md`, unchanged by anything this session)

- [ ] Cloudflare Pages — connect the GitHub repo (build cmd `npm run build`, output `dist`), point `yarnkatha.com`'s DNS at it.
- [ ] Cloudflare Email Routing (free) — `hello@yarnkatha.com` → your real inbox.
- [ ] Shiprocket — signup (Lite plan), add pickup address, creds into `.env`.
- [ ] Google Sheet — create with Orders + Listings tabs, deploy the Apps Script, URL into `.env`.
- [ ] GA4 property + Meta Business/Pixel — create, hand me the IDs.
- [ ] Google Business Profile — service-area listing + verification.
- [ ] Optional: Udyam/MSME registration (free, helps banking/credibility).

## 5. Loose ends from the catalog

- `sunflower-kids-dress` — still waiting on details from you.
- The poncho photo found in an old batch (`Image_generation_prompt_instruct…`) — new catalog item, or was it test output? Still unanswered.

## 6. Not legal advice

`/privacy` and `/terms` were drafted against DPDP Act 2023 + the Consumer Protection (E-Commerce) Rules 2020, but neither has had an actual lawyer review them. Worth a quick check once you're taking real payments, not before you've even got Razorpay live.
