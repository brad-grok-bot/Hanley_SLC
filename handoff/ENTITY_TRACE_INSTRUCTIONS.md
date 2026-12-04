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
