---
name: hcg-metro-firm-database
description: Build or refresh Huntley Consulting Group's metro target-firm database (real estate investment firms, their people by function, and dated BD signals) for any market such as Salt Lake City, Orange County or Austin, and produce the filterable reader workbook Hanley uses when a search starts. Use when asked to "build the list/database for <metro>", "add a new market", "refresh SLC", "update signals", "who just raised / hired / merged in <metro>", or to start target-firm sourcing for a new search.
---

# HCG metro firm database

The process of record is `docs/HCG_Metro_Firm_Database_HANDOFF.md`; read it first. Source verdicts by channel are in `docs/SOURCE_MEMORY_HANDOFF.md`. The SLC pilot is the worked example: `scripts/v2/`, `metros/SLC*.json`, `docs/HCG_Firm_Database_v2_Notes.md`.

## Goal (from Hanley)
Hanley wants one database, filtered per search, rather than a new list each time:
1. **Talent:** every real estate investment firm with people in the metro, plus named people by function (asset management, acquisitions, C-suite, finance, capital markets).
2. **Business development:** dated signals. These are capital raises, growth, exits, new projects, M&A, leadership changes and hiring.

## Non-negotiables (stop and ask if a step would break one)
- **Sources.** Public sources only. Never use LinkedIn (no pages, snippets or URLs), CoStar, Yardi, RCA, Preqin, PitchBook, Glassdoor, Firecrawl, Apollo or any B2B data tool. For paywalled pages, use the visible headline and summary only.
- **Blocks.** A bot wall or a robots.txt that disallows AI agents means skip and log; never work around it.
- **Evidence.** Every firm and signal needs a source URL you actually opened. Unknown fields stay blank; don't guess an HQ city.
- **People.** Store names and titles only. No emails, phones or home addresses; never store Form D related-person street addresses.
- **No writes** to the CRM or any other system. SEC requests use `research-client contact@example.com`. Never put the user's details in external requests.
- **Locked files.** Don't edit v1a/v1c FINAL outputs, playbook v1.0 or the handoff's v1.0 text; add versions instead.
- **People data and git.** `db/people.json` and the workbooks are gitignored. A permission check blocked pushing named individuals. Deliver them as files and don't route around this.

## Runbook for a new metro (CODE such as OC or AUS)
Run the pipeline scripts from `scripts/pipeline/`. Work files go to `work/CODE/`.

0. **Config.**
   - `metros/CODE.json`: copy `_TEMPLATE.json`. OC and AUS drafts exist; check the city list against the counties.
   - Seed firms already in the database whose `hq_metro` is CODE: `python3 scripts/hcg.py stats` and filter `db/firms.json`.
   - Load Hanley's list for the market if he gives one.
   - Do the 30-minute local-source scouting in SOURCE_MEMORY_HANDOFF §3: local news WordPress API, planning agendas, assessor, affordable housing awards.
1. **Trade-press archive.**
   - Run `python3 reb_pull.py CODE`.
   - Read `work/CODE/reb_review.txt`.
   - Write a curated `scripts/metros/CODE/add_reb_firms.py`, modelled on `scripts/v2/add_reb_firms.py`. Record each buyer, seller, developer or sponsor with presence, business model and asset classes from the controlled vocab in `scripts/hcg.py`.
   - Exclude brokers, lenders-only, contractors, owner-users and agencies.
2. **Form D.**
   - Run `python3 formd_pull.py CODE`.
   - Read `formd_clusters.txt` and tie each address cluster to a sponsor using the firm's site or the adviser roster.
   - Write `metros/CODE_formd_map.json` as `[{"address": regex, "name": regex|null, "firm": exact name}]`.
   - Add unknown sponsors as firms, with the EDGAR filing URL as the source.
3. **Adviser roster.** Run `python3 adviser_roster.py CODE MMDDYY` (latest monthly file). Add "NEW?" rows after checking the firm's site, and use gross private-fund assets for size.
4. **Local module.** Run the metro's own sources from step 0, using `scripts/fetch.py URL --grep PATTERN` for single pages.
5. **Office check.**
   - Run `python3 office_check.py CODE`, then upgrade real offices: `python3 scripts/hcg.py firm '{"firm_name":"X","metro":"CODE","presence":"Office","_override":true,"other_sources":"<url>","notes":"..."}'`.
   - Also search "<national firm> <city> office" for NMHC Top 50 owners and big fund managers.
6. **People.**
   - Run `python3 team_pages.py CODE` (headless render plus parse), then `python3 formd_signals.py CODE --people` for thin sponsors.
   - Run `python3 people_core_pass.py work/CODE/pw` for the COO/owner second pass. Review every candidate; in SLC about half were page headings. Apply only reviewed rows with `hcg.upsert_person`.
   - Spot-check 20 rows.
7. **Signals.**
   - Run `python3 reb_signals.py CODE`. Review every Growth and Exit row for buyer vs. seller, and put fixes in `metros/CODE_signal_fixes.json` as `{"Firm|YYYY-MM-DD": "Growth"}`.
   - Run `python3 formd_signals.py CODE`.
   - Run targeted web searches for leadership changes and M&A at the top 30 firms. Open free pages only and add rows with `hcg.py signal`.
8. **Workbook.**
   - Run `python3 build_workbook.py CODE YYYY-MM-DD`.
   - Recalculate with the xlsx skill's `scripts/recalc.py`. It must report 0 errors, and the Search Recipes counts must not be zero.
9. **Deliver.**
   - Send the workbook to the user.
   - Add the metro's source verdicts to SOURCE_MEMORY_HANDOFF.
   - Log runs with `hcg.py src`.
   - Commit everything except the gitignored people data.

**Upserts.** Add firms with `hcg.py firm` or `hcg.upsert_firm(...)` using keys `metro`, `presence` (`HQ` / `Office` / `Portfolio only`) and `locations`. Inclusion rules for each presence level are in handoff §4.

## Refresh an existing metro
| How often | What to run |
|---|---|
| Monthly | `reb_pull.py CODE --after <last run>`, then `reb_signals.py`; the new Form D quarter (add it to the config), then `formd_pull.py` and `formd_signals.py` |
| Quarterly | Re-render team pages into a fresh folder and diff names against the People table. Departures and new senior arrivals become `Leadership change` signals with both page URLs. Also rerun the job-posting search, storing each posting URL as a `Hiring` signal. |

## Workbook layout (Hanley v1.1; don't undo without his say)
- **Firms:** Firm, presence, Use for, Primary asset class (clean dropdown), Also invests in, People found, Functions found, Website, and so on. Verification, Firm ID and Last checked sit at the far right, collapsed.
- **Asset-class tabs:** Multifamily, Industrial, Office & Medical, Retail & Hospitality, Other assets.
- **Third-party managers** that don't invest are flagged, put last, and left out of recipe counts.
- **People:** each row has a Contact type (BD core: owners/CEO/COO; Key: Head of AM/CFO/CIO/Head of Acquisitions; Other) plus firm asset class, size and HQ. Legal, HR, marketing, tech and construction titles are cut.
- **Manual overrides:** set `primary_asset_class` on a firm when the rule picks the wrong main class.

## Engine facts that prevent mistakes
- **Presence is per metro**: `firm['metros'][CODE]['presence']`. Read it with `hcg.presence(f, CODE)` and `hcg.is_local(f, CODE)`.
- **Matching:** an alias match never renames a firm. HQ and presence of existing firms change only with `_override`.
- **Ambiguous names:** generic one-word names ("Wasatch", "Gardner", "Pacific") are excluded from signal matching. Add new ones to `GENERIC` in `reb_signals.py`.
- **REB numbering:** `reb_review.txt` index `[i]` is the index into `work/CODE/reb_metro.json` (date-desc), which is how the curated add script cites URLs.
- **SLC regression:** expect 210 firms, 421 people and 198 signals (2026-12-11). Rerun it after engine changes.

## When finished, tell the user
- Counts by presence.
- New notable firms.
- People and signal counts.
- Blocked sites.
- Gaps.
- Any decision needed, such as people data in git or the next metro.
