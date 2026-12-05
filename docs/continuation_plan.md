# SLC v1.a → v1.c continuation plan

Ordered by expected value per hour. Each step names the method and the permission it needs.

| # | Step | Method | Expected gain | Needs from Hanley |
|---|---|---|---|---|
| 1 | **People pass on JavaScript team pages.** 88 firms show "None published"; 53 of them are Tier 1. | Headless Playwright (preinstalled; tested OK on millburncompany.com) to render team pages. Re-run the title parser. Use Claude in Chrome only for pages behind a click or modal. | +20–40 firms with a Head or one-down | Nothing (the spec allows rendering) |
| 2 | **Trace about 70 untraced parcel-owner LLCs** (SL County) and 8 Form D clusters (TRC, "168", Prosper RED, DPG, Lionel, WRE, SCG, PCCP/JSP). | Utah Division of Corporations entity search: registered agent and principal address → sponsor. It is an interactive JavaScript form; my headless attempt was refused by the sandbox, so this needs Claude in Chrome or explicit approval. | +5–15 firms; ~20 Tier 3 confirmations | Approve the method (Claude in Chrome, or allow headless) |
| 3 | **Extend S9 to Utah, Davis and Weber counties.** | UGRC LIR parcels (apartment class) + county assessor or land-records owner pages. Utah County land records serve plain HTML. | +5–10 firms, more Tier 3 confirmations | Nothing |
| 4 | **Triage the 220 Leads.** | Look for a second opened source for the highest-value leads: NALS (3 assets), Forum/Hen-Dev, Holland, Hill Street, Blackstone (BREIT), RedHill/AIG, Streamline Capital, Millstream, Prospera, IPG, and the single-asset Tier 3 owners. | +10 firms | Confirm the Tier 3 bar stays at 2+ |
| 5 | **Upgrade 66 Partial rows to Verified.** | Firm contact pages for HQ city; replace snippet-based fields. | Accuracy, not count | Nothing |
| 6 | **S3 done properly.** | Bulk-pull 2023–26 planning-commission agenda PDFs from utah.gov/pmn for the 16 priority cities; regex for apartment/multifamily applicants; trace to sponsors. | +5–10 developers | Nothing |
| 7 | **Blocked trade press** (MHN, Connect CRE, citybiz deal archives; ULI Utah sponsors). | Option A: keep blocked, accept the gap. Option B: Claude in Chrome in Hanley's own browser, one human-paced page at a time. Option C: allow a paid scraper (Firecrawl) in v2. | +5–15 firms | **Policy decision**: the v1.a spec forbids getting around blocks |
| 8 | **v1.b CRM comparison.** | Compare against Recruit CRM and Hanley's own list to measure recall by channel. | The real test of the process | A separate run spec |

**Recommended order:**
1. Steps 1, 3, 5 and 6. These need no new permissions; about 3–4 hours.
2. Step 2 once the browser method is approved.
3. Step 4.
4. Decide on step 7.
5. Run v1.b, then lock the playbook.

## Status (2026-12-04, end of v1.c step 3)

| # | Status | Result |
|---|---|---|
| 1 | Done | Headless People pass: 71 firms rendered, +6 people (most firms publish no AM title). |
| 2 | Run 1 (rows 1–40) and run 2 Priority A (50 rows) done and imported | Run 1: Artemis back to Tier 3, 9 confirmations; Logan group = Wasatch Group (via SEC adviser data). Run 2: Kimball Investment (Tier 1), MAXX back to Tier 3, 13 confirmations. Priority B (22 rows, $47–62M) not run; expected yield low. |
| 3 | Done (SL, Utah, Davis); Weber blocked (interactive) | Utah County mailing-address method tied several LLCs to known sponsors. |
| 4 | Open | Leads triage (238 rows). |
| 5 | Done | 32 of 66 Partial rows upgraded; 34 Partial remain where the firm site doesn't show HQ. |
| 6 | Done | PMN agenda search 2023–26: Overland Group, Wright Development Group, The Flagship Companies (Tier 1); Lake Union back to Tier 3; Edge Homes Adjacent; 21 leads. |
| 7 | Open | Policy decision on blocked trade press. |
| 8 | Open | v1.b CRM comparison. |
