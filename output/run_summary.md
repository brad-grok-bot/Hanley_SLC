# Run summary: HCG SLC Multifamily Head of AM target list, v1.a (locked 2026-12-04)

**Totals.** 122 firms: Tier 1 68, Tier 2 9, Tier 3 25, Adjacent 20. 56 are Verified and 66 Partial.
- 58 people at 34 firms: 29 firms have a named Head or one-down; 5 have stand-ins only. The other 88 firms show "None published".
- 220 Leads: unconfirmed firms, single-asset Tier 3 owners and notable rejects.
- 45 Source Log rows.

**Hours.** About 6.1 hours of agent time: 15:38–21:45 MST on Dec 3. That excludes the pause for checkpoint review.

**Checkpoint rulings applied to every firm.**
1. Public and nonprofit affordable owners moved to Adjacent.
2. Develop-to-sell developers stay in tier.
3. Tier 3 now needs 2+ Utah multifamily assets. This moved 34 firms to Leads; 4 came back when a second asset turned up (Great Lakes, Starwood, Kennedy-Wilson, ColRich).
4. Pure third-party property managers are Adjacent.
5. Utah-HQ firms that invest out of state stay Tier 1.

**Sources that paid off.**
- **S1 Building Salt Lake.** Mined the full archive of 1,272 posts. This seeded about 60 firms.
- **S2 REBusinessOnline.** The Utah deal feed (2021 onward) gave about 30 buyers and sellers.
- **S4 Utah Housing Corp LIHTC awards (2021–27).** Gave the affordable sponsors.
- **S5 SEC Form D bulk data (2021–26).** I grouped Utah real estate issuers by shared office address. That surfaced syndicators that don't appear in the press: Millburn, NorthRock, Helu, Blue Field, Mercatus, RealSource.
- **S5 web searches rotated by city.** The best single channel late in the run: Triago, CJM, ICO, Gardner, Mill Creek, Alliance, Restore Utah, Blue Diamond and others.
- **S9 Salt Lake County assessor (170 large apartment parcels).** Confirmed holdings, re-promoted Kennedy-Wilson and Starwood, and added Oakmont and Property Reserve.
- **Firm-website crawl.** Produced most of the People tab.

**Blocked (not worked around).**
- Bot walls: Multi-Housing News, Connect CRE, citybiz, ULI Utah, nals.com, crenews, Indeed.
- IPA's site and several firm team pages render only in JavaScript.
- Tribune, KSL, Standard-Examiner and Daily Herald have no open feed.
- The Utah business entity search is JavaScript-only, so about 70 parcel-owner LLCs are untraced. They are listed in `data/s9_slco_apartment_parcel_owners.json`.

**Low yield.**
- HUD LIHTC data: the public file has no owner field.
- Kem Gardner reports: aggregate data only.
- NAIOP, IREM and CCIM: no Utah lists online.
- S10 bios: past employers were mostly national firms or banks.
- Planning-commission agendas: a 40-hit sample only. Reviewing every agenda was not feasible.

**Saturation.** S7 met the rule. The S1/S2/S5 search channels met it on the final sweeps: 10 straight queries with no new firm. The long tail was still giving about 1 new firm per 3–5 queries just before that, so expect a few more firms in v2.

**Judgment calls to review.**
- Bridge is Tier 2 per spec 4.1.
- Mountain States Properties is Tier 3 (HQ South Logan, outside the 5 counties).
- Merges: JF Capital into J. Fisher Companies, CW Urban into Cole West, BCG Holdings into Blaser Ventures.
- Kennedy-Wilson's 4 "KW" parcel LLCs are matched by name plus its 10-K.
- Catalyst Opportunity Funds has a 2025 default and foreclosure on a non-multifamily asset. It is also hiring a VP of Real Estate Asset Management.
- Church and housing-authority entities are on the list but probably not search targets.

**Suggestions for v2.**
1. **Claude in Chrome (or a renderer)** for JavaScript team pages (Cottonwood, Millburn, Wasatch, Boyer, Greystar, Weidner). That is the biggest gap on the People tab.
2. **Firecrawl** would have helped in three places:
   - bot-walled trade press (MHN and Connect CRE deal archives),
   - the JavaScript Utah entity search, to trace the 70 parcel LLCs,
   - bulk scraping of Public Notice agendas for S3.
   It would not have helped with sources already mined in bulk (Form D, assessor, the WordPress APIs).
3. Extend S9 to Utah, Davis and Weber counties.
4. Run v1.b against the CRM and Hanley's list to measure recall.
5. Re-check Partial rows, mainly HQ cities taken from search snippets.
