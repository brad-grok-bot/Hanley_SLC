# HCG Target-Firm List Build: Agent Playbook (v1.0, locked 2026-12-05)

Status: **v1.0, locked 2026-12-05.** Written from the SLC Multifamily Head of AM run (v1.a → v1c FINAL) and validated against Recruit CRM (v1.b: ~93% recall of CRM firms with Utah multifamily). Later changes go in v1.1+ with a changelog line.

Read first: `docs/SOURCE_MEMORY_HANDOFF.md`. It has source-by-source results and the checklist for scouting sources in a new metro.

This playbook turns a search brief into a complete, sourced firm list, plus the people at each firm. It is written for an autonomous agent with a shell, web search, page fetch and a headless browser.

---

## 0. Inputs to fix before starting

Ask once, up front, and record the answers in the Run Log. Each item is one of the SLC checkpoint rulings, now turned into a parameter.

| Parameter | SLC v1.a value | Why it matters |
|---|---|---|
| Role, asset class, geography (counties + city list) | Head of AM, multifamily, SL/Utah/Davis/Weber/Summit | Drives every query |
| Tier 3 bar | 2+ assets held or in development in the area | One-asset owners flood Tier 3 otherwise (34 were demoted) |
| Public/nonprofit owners | Adjacent (kept, not a focus) | 9+ housing authorities and nonprofits |
| Develop-to-sell developers | Stay in tier | Merchant builders are close to the target |
| Pure third-party property managers | Adjacent; vertically integrated managers go in Tier 1/2 | |
| Local-HQ firms investing out of area | Tier 1 | Syndicators (Millburn, NorthRock) |
| Edge HQs just outside the area | Include and note it (e.g., Logan → Tier 3) | |

Keep the checkpoint after Phase 1 even with these defaults set; Hanley may adjust.

## 1. Hard rules (unchanged from the spec)

- No internal data (CRM, Gmail, Drive, Calendar, Zoom, past chats) unless the run is a CRM-comparison (v1.b) run.
- No LinkedIn. No paid or B2B data tools. No Firecrawl unless the run spec allows it.
- No contact details stored.
- **Blocked means stop.** A Cloudflare, "verifying your connection" or 403 bot wall is a block. Log it and move on. Do not point a headless browser at a page that has blocked you. (The sandbox also refuses this.)
- **A headless browser is allowed only to render pages that load but need JavaScript.** Examples: firm team pages, and the IPA deal pages.
- **Nothing made up.** A firm needs an opened URL showing multifamily plus the area link. Snippet-only evidence goes to Leads, or the row is marked Partial with the snippet named in notes.
- Never put the user's name or email in outbound requests. For SEC, use a generic User-Agent with a contact address at example.com.

## 2. Tooling (in repo `scripts/`)

| Script | Use | Lesson |
|---|---|---|
| `db.py` | JSON store: `firm`, `lead`, `src`, `run`, `promote`, `stats` | Exact-name match wins before alias match; a new firm requires both `tier` and `source_url`. Both guards exist because alias matching once renamed a firm, and update calls once created stub rows. |
| `fetch.py` | curl + cache + text/grep/links | Fast. Fails on JavaScript pages: use the headless browser for those. |
| `wpcorpus.py` | WordPress REST corpus (`/wp-json/wp/v2/posts/?search=`) | Gives full-archive coverage of local news sites in minutes. |
| `extract_bsl.py`, `ctx.py` | Parse an archive, then pull firm-name contexts by regex | Seeded 60+ firms. |
| Form D pipeline (see section 4) | SEC quarterly data sets → filter state/zip/industry → cluster by street address | Best way to find syndicators that never appear in the press. |
| Parcel pipeline (see section 4) | UGRC LIR parcels (apartment class, ≥100k sf) → county assessor owner page | Owner LLC names confirm holdings. |
| Site crawl | Home page plus team/about/portfolio links, then common team paths | Feeds verification, size/AUM and People. |
| `build_xlsx.py` | Workbook (Read Me counts as formulas) + master JSON | Run `recalc.py` after building. |
| `pw_team.js` + `people_parse.py` | Headless Chromium render of team pages, then name/title parsing (handles UPPER-CASE names and title-above-name layouts) | v1.c: 71 firms rendered, only +6 people. Most small firms publish no AM title, so JavaScript was not the main blocker. Stops at the first 403 or bot wall. |
| County parcel owner lookup | SL County assessor page (owner); Utah County land-records abstract (owner + **mailing address**); Davis public parcel layer (mailing address only) | **The owner's mailing address identifies the sponsor.** Match it to firm-site footers and Form D issuer addresses (e.g., 3401 N Center St Lehi = ICO; 2733 E Parleys Way = Woodbury fund; 4101 Innovator Dr Sacramento = Oakmont). Weber needs an interactive search. |

## 3. Phase plan and time budget (about 6 hours for 120 firms)

1. **Setup (10 min).** Create the store and record the parameters.
2. **Seed, S1+S2 (2 h).**
   - Bulk-mine local press archives first (WordPress APIs, sitemaps).
   - Then the trade-press deal feed.
   - Then broker/lender pages.
   - Then a city-rotated search.
   - Write the checkpoint and stop.
3. **Structured sources (1.5 h).** S4 awards PDFs, S5 Form D, S8 EDGAR full-text search, S9 parcels.
   - These beat web search per minute, so run them before S3, S6 and S7.
4. **Web-search sweeps to saturation (45 min).** Rotate cities × themes until 10 straight queries add no new firm. Themes: sold/acquired, developer/project, syndicator/fund, national firm with a local office.
5. **Snowball and People crawl (45 min).** One crawl of every firm site serves both. Use the headless browser where text is empty.
6. **Verify (45 min).**
   - Websites and HQ come from the firm's own pages.
   - Resolve every TBD tier.
   - Merge parent/subsidiary rows that share one team.
   - Size and AUM only where the firm publishes them.
7. **QA and lock (20 min).** Run the checks in section 7, build the deliverables, write the summary.

## 4. Channel yield (SLC v1.a) and how to run each

New firms per channel, by the channel that found each firm first:

| Channel | New firms | Verdict |
|---|---|---|
| S1 local press archive (Building Salt Lake, 1,272 posts) | 63 | Best seed. Mine the full archive programmatically. |
| S2 REBusinessOnline Utah deal feed (WP API) | 23 | Buyer and seller names; strong for Tier 3. |
| S5 Form D bulk + city-rotated sponsor searches | 22 | Finds syndicators missing from the press. Cluster issuers by street address, then search the shared address or a related-person entity (e.g., "GP Millburn 2025" → Millburn & Company). |
| S4 state housing-finance awards (UHC PDFs) + OWHLF board packets | 7 + mapping | Applicant LLC → developer; OWHLF minutes name the developer for each LLC. |
| S9 county parcel owners (170 parcels) | 3 new, ~30 confirmations | Strong confirmation tool. ~40% of owner LLCs are untraceable without entity search. |
| S6 associations (RHA board, Ivory-Boyer board) | 3 | Board HTML hides firm names in modals: parse the raw HTML. |
| S7 hiring signals | 1 | Low discovery, high qualification value (who is hiring AMs now). |
| S8 EDGAR FTS 10-Ks (city + "apartment") | 0 new, 2 re-promotions | Use it to count REIT assets per market. |
| S3 planning agendas (v1.a sample; v1.c full PMN agenda search, see 4a) | 0 in v1.a; v1.c: 3 Tier 1 + 1 Tier 3 re-promotion + 1 Adjacent, 21 leads | Strong for **developers and merchant builders** (applicants named in agendas) and for confirming known firms (~30 named). Weak for pure owners/syndicators. Run it after S1/S2 as a developer sweep; about 1 hour in the background. |
| ADV: SEC adviser roster (monthly IA/ERA CSV; filter state + "Any Real Estate Funds") | 2 leads; resolved 2 unnamed sponsors (Logan group = Wasatch Group; Prosper RED) | High value per minute. Run in Phase 2 with Form D; use its office addresses in the address → firm table. |
| S10 bio and JV snowball | 0 | Past employers are mostly national firms and banks. Keep it cheap. |

Saturation pattern: search sweeps produced roughly 1 new firm per 3–5 queries for a long time, then stopped. Budget about 40 sweep queries.

## 4b. Entity trace (state registry): what the first 40 rows taught

**Policy (Hanley, Dec 2026): use sparingly.** It is manual: a human solves a CAPTCHA on every visit, and 90 rows took several hours for 2 tier changes. Use it only for targeted resolution:
- (a) deciding a specific tier (e.g., proving a 2nd Utah asset for the Tier 3 bar), or
- (b) the few largest untraced parcels (above $75M) after cheaper matching has failed.

Always run the address match first: SEC adviser roster, Form D issuer addresses, firm-site footers and county mailing addresses. Keep batches to 15 rows or fewer.

- Run it in a real browser (Claude in Chrome). Cloudflare checkbox challenges recur; a person clicks them, every time. Budget about 2–3 minutes per row.
- Yield on the top 40 parcels by value:
  - About 25% confirmed firms already on the list.
  - About 10% added a Utah asset that changed a tier (Artemis 1 → 3 assets).
  - About 25% returned only individuals (no company layer).
  - The rest gave unnamed or address-only sponsors.
- **Match office addresses, not just names.** The registry often lists only an agent office, and the address does the work:
  - 15 W South Temple Ste 640 → Millburn
  - 300 Park Blvd Ste 201 Itasca → Hamilton
  - 3401 N Center St Lehi → ICO
  - 2733 E Parleys Way → Woodbury
  
  Keep a running address → firm table (build it from Form D issuer addresses and firm-site footers) and check every trace row against it.
- **Repeat offices with only individuals behind them** (e.g., one Logan suite tied to 5 assets) are high-value Leads. Name them through a county recorder or by asking the client; don't guess.
- On import, blank out residential principal addresses for individual-only rows, and remove individuals' names the operator recorded.
- Run 2 (50 rows, parcels $63–76M plus Form D and agenda entities): about 30% confirmed firms already on the list, 2 changed tiers (Kimball new, MAXX re-promoted), about 30% individual-only, and 12% not in the Utah registry (Delaware SPVs). Diminishing returns below about $60M per parcel.
- After each run, check every principal office address against firm-site contact pages. That's how Lowe (2170 S McClelland), Kimball (1000 S Main) and Bronstein were resolved.

## 5. Tier and field rules learned

- **Mark HQ unknown as TBD early, then resolve from the firm site footer or contact page.** A zip code on the site is usually the HQ. A Form D address is a good proxy.
- **"Office in area" evidence:**
  - The firm's own office page (Wood Partners, VanTrust, Lincoln).
  - A press release announcing an office (Mill Creek, Alliance).
  - Local job postings at the firm, not at a property.
- **Promote a lead only on a second opened source.** Keep `data/demoted_tier3.json` so demoted firms can be re-promoted.
- **People:**
  - Head = the most senior title with "asset" or "portfolio management" in it.
  - Stand-in only when a bio says the person oversees asset management.
  - Tier 2 firms: list the regional head if one is published, otherwise the national head (noted as national).

## 6. Known failure modes

- **People yield is capped by what firms publish.** Expect about 35% of firms to have a named AM head or stand-in. Rendering adds only a little. Bios behind click-to-open modals and individual bio pages are the next lever.
- **County data:** the apartment property class is reliable in SL and Utah counties, sparse in Davis, and absent in Weber.

- Domain guessing gives false positives (e.g., manifest.com, crisco.com). Accept a guessed domain only when the page title or text names the firm.
- Many small sites are JavaScript-only or Wix with blank text. Render them headless; don't guess.
- Trade-press bot walls (MHN, Connect CRE, citybiz), ULI, some firm sites: log and move on.
- Indeed needs a login. Aggregators repeat the same listings.
- The HUD LIHTC public file has no owner field. Use state agency award PDFs instead.
- The state entity search is a JavaScript form. Do not automate it unless the run allows it and the site permits it; this needs a human-approved browser step.
- Partial rows: most were Partial only because HQ came from a search snippet. One pass over each firm's contact or footer page upgraded 32 of 66. Do this inside the Verify phase, not after.

## 4a. S3 planning agendas: how to run it (Utah Public Notice Website)

- Public-body pages (`/pmn/sitemap/publicbody/<id>.html`) and `/pmn/list/notices.html?id=&page=` show **only the last 6 months**. Don't crawl them for history.
- Use the site's own search form instead:
  1. GET `https://www.utah.gov/pmn/search.html` with a cookie jar and read the `_csrf` hidden field.
  2. POST the same URL with `agenda=<keyword>`, `startDate`, `endDate`, `startingRow=0,25,50…` (25 rows per page). `searchresult.html` returns nothing; page through `search.html`.
  3. Keywords: `apartment`, `multi-family`, `multifamily`. Quarterly windows, 2023 → today. Results are statewide: filter the Entity column to municipalities and counties in the target counties.
- Each notice page carries the agenda text inline. Applicants appear as "X LLC is requesting…", "Name of Firm", "received a request from Firm". There's no need to open PDFs for most items.
- Pace: about 20 s per search page on their side; add a 1.5 s sleep. A full 2023–26 sweep is about 150 requests (about 1 hour in the background).
- Notice pages contain staff emails and phone numbers: mask them before storing any text. Never store applicant individuals' names.
- Expect mostly confirmations of known developers. Architects, builders and zoning codes dominate the raw name list; filter by hand.

## 7. QA checklist (all automated)

- Required fields are present: source_url, website (or "no site found" in notes), tier, firm_type, utah_presence, last_checked.
- Tier and presence agree: Tier 1 = HQ, Tier 2 = Office, Tier 3 = Portfolio only.
- 0 LinkedIn URLs, 0 emails or phone numbers. Regex-scan every JSON file.
- No duplicate names, websites or aliases. No lead that is also a firm.
- Strip `other_sources` links from blocked sites that were never opened.
- Re-open a random 10% of firm sources and check the firm is named on the page.
- Read Me counts are formulas. Run `recalc.py` and confirm 0 errors.

## 8. Deliverables

Workbook (Read Me, Firms, People, Leads, Source Log, Run Log), master JSON, checkpoint sample, and a one-page run summary.

## 9. Validation (v1.b CRM comparison) and what it changed

Lock criteria met:
- headless People pass run;
- entity trace approved, for targeted use only;
- Salt Lake, Utah and Davis county parcels done; Weber is interactive only;
- CRM comparison done.

**v1.b result (SLC):**
- The public build found 28 of ~30 CRM firms with Utah multifamily (18 on Firms, 10 on Leads).
- It missed 2: Harbor Group International and Laguna Point, both out-of-state portfolio owners.
- 126 of 144 listed firms (69 of 79 Tier 1) were not in the CRM.
- Full report: `output/v1b_CRM_comparison_2026-12-05.md`.

**Process changes from v1.b:**
1. **Owner-portfolio check (new standard step, Phase 4).** Large national owners buy through asset-level LLCs and appear mainly in national trade press or paid data, which the build couldn't use. For each NMHC Top 50 owner/operator and each known value-add buyer, search "<firm> <state> apartments", and record any hit as a Lead or Tier 3. Run a human browser pass on blocked deal archives if the spec allows.
2. **Don't use the CRM as a geographic test set without checking its data.** In SLC, 95%+ of CRM companies had no location, and CRM keyword search for "Utah" returned 0 although Utah contacts existed. Pull all companies and contacts and match locally.
3. **When importing a finished list into the CRM, set city/state and a market hotlist**, so the next comparison can filter by geography.

## Changelog
- v0.9 (2026-12-04): draft from v1.a.
- v1.0 (2026-12-05): added sections 4a (agendas), 4b (entity trace, targeted use), the SEC adviser roster channel, address matching, and the v1.b validation and owner-portfolio check. Source results are in `docs/SOURCE_MEMORY_HANDOFF.md`.
