# Entity-trace handoff (step for Claude in Chrome)

**Why this exists.** The Utah Division of Corporations entity search (businessregistration.utah.gov) puts a Cloudflare bot check in front of the headless browser in the cloud sandbox. We treat that as a block. The step therefore runs in a real browser: Claude in Chrome on Hanley's machine, or Hanley by hand.

**Input:** `handoff/entity_trace_queue.csv`. It holds the owner LLCs of large apartment parcels in Salt Lake and Utah counties, plus representative issuers from the untraced Form D clusters. Rows are sorted by property value, highest first. Rows 132–141 (added in v1.c) are applicant LLCs from planning agendas: there `parcel_url` links the agenda notice, not a parcel.

**Goal:** for each LLC, find the firm (sponsor) behind it. Work in priority order; the top ~40 rows carry most of the value.

## Steps per row (human pace: one search at a time, no bulk automation)
1. Go to https://businessregistration.utah.gov/EntitySearch/OnlineEntitySearch and search the `entity_name`. Drop "LLC", "ET AL" and punctuation if no match. If the entity isn't registered in Utah (often a Delaware LLC), it may show as a foreign registration; use that record.
2. Open the entity detail page and record:
   - `RESULT_entity_status`: Active, Expired, etc.
   - `RESULT_registered_agent_entity`: the agent **only if it is a company** (e.g., a law firm or "XYZ Management LLC"). If the agent is an individual, write `individual`; **do not record the person's name or address.**
   - `RESULT_manager_or_member_entities`: **company** managers or members only (e.g., "Millburn GP LLC"). Skip individuals.
   - `RESULT_principal_business_address`: the principal office address **only if it is clearly a business address** (suite, office park). Never record a residential address.
3. Decide `RESULT_sponsor_firm`:
   - Use the manager entity name, the principal address, or `owner_mailing_address` (Utah County rows).
   - Match against the firm list (`data/firms.json`), or name a new sponsor brand.
   - A quick web search of the manager entity or the address is allowed. LinkedIn is not.
4. `RESULT_notes`: anything useful (e.g., "manager = ABC Residential LLC, 2nd UT asset", "agent is a law firm, no sponsor clue").

## Rules carried over from the run spec
- No LinkedIn and no paid data tools.
- **No personal contact details or home addresses.**
- If the site shows a bot check, solve it only as a normal human visitor would. Don't script around it.
- Put the filled CSV back at `handoff/entity_trace_results.csv` (same columns), then run:
  `python3 scripts/import_entity_trace.py handoff/entity_trace_results.csv`
  The script proposes matches to existing firms and new firm candidates. An agent then confirms each one with an opened source (a firm site, or the entity record plus a firm page) before it goes on the Firms tab.

## Time estimate
About 2–3 minutes per entity, so roughly 2 hours for the top 40 and 5 hours for all.

---

## Run 2 (after rows 1–40)

**Input:** `handoff/entity_trace_run2.csv`, already in working order (`run2_order`). Same columns as before, plus a `run2_priority_why` column. Return it as `handoff/entity_trace_results_run2.csv`.

- **Priority A, 50 rows** (about 2–2.5 hours):
  - 32 parcels worth $63–76M (queue rows 42–75)
  - 9 Form D syndicator entities (rows 122–131)
  - 9 planning-agenda applicant LLCs (rows 132–140)
- **Priority B, 22 rows:** parcels worth $47–62M. Only if time allows.

**Skipped on purpose (already attributed or a duplicate of another row):**
- 41 and 55: West Quarter, which is The Ritchie Group.
- 58: Utopia (dbURBAN).
- 81: Brickyard31 (Woodbury/Cottonwood block).
- 85: Rivulet (the Logan group).
- 94: 210 Rio (dbURBAN/Hamilton).
- 101: 6th & Main (Lowe).
- 78, 83, 87 and 103: pair duplicates of South Station, Vista, FIC Brighton and Gladstone.
- 106–121: Utah County parcels under $31M, mostly Provo student housing.
- 126: Lionel, already named.
- 141: Raven One (Silverado/Cumming).

**Known office addresses.** If a registry record shows one of these, write the firm in `RESULT_sponsor_firm`:

| Office address | Firm |
|---|---|
| 15 W South Temple Ste 640, SLC | Millburn & Company |
| 300 Park Blvd Ste 201, Itasca IL | Hamilton Partners |
| 3401 N Center St, Lehi | ICO Companies (Ivory) |
| 2733 E Parleys Way Ste 300, SLC | Woodbury Corporation |
| 1245 Brickyard Rd, SLC | Cottonwood Communities |
| 9757 NE Juanita Dr, Kirkland WA | Weidner |
| 5404 Wisconsin Ave Ste 1000, Chevy Chase MD | Artemis Real Estate Partners |
| 920 Garden St, Santa Barbara CA | NALS |
| 595 S Riverwoods Pkwy Ste 400, Logan | The Wasatch Group (resolved: corporate HQ) |
| 620 S State St, SLC | Wasatch Residential Group (a separate firm) |
| 3200 Club House Dr, Lehi | My Prosper Team / Prosper RED |
| 500 N Marketplace Dr Ste 101, Centerville | Centerville group (unnamed) |

Same privacy rules as run 1: record individuals only as `individual`, and never record a home address.
