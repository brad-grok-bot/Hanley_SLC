# v1.b: CRM comparison, SLC Multifamily Head of AM (2026-12-05)

**What was compared:** the locked public-source list (`HCG_SLC_Multifamily_AM_Firms_v1c_FINAL_2026-12-05`: 144 firms + 244 leads) against Recruit CRM.
- CRM size: 436 companies (434 unique), 163 contacts.
- Access was **read-only**: nothing was written to the CRM.
- No CRM contact details are stored here. The company-level match table is `v1b_CRM_company_match_2026-12-05.csv`.

## Bottom line
- **Recall is high.** Of the ~30 CRM companies with evidence of Utah multifamily ownership or development, the public build found **28 (≈93%)**. 18 are on the Firms tab and 10 are on Leads (single-asset or unconfirmed, held back by the Tier 3 bar).
- **Likely misses: 2.** Harbor Group International and Laguna Point Properties are out-of-state portfolio owners with Utah apartments. Two more are possible (Ovation Co, Tangram Group).
- **The build found far more than the CRM holds for this market:**
  - **126 of 144 firms are not in the CRM**, including **69 of 79 Tier 1** Utah-headquartered firms.
  - Only **10 Tier 1 firms** were already in the CRM: Preserve, Restore Utah, NorthRock, Peak Capital, Blue Field, Property Reserve, Larry H. Miller RE, Lowe, Silver Lands and Six Ridge.
- **The CRM is not a good test set for a geography.**
  - 95%+ of company records have no location.
  - Keyword search for "Utah" returned 0 companies and 0 contacts, although 6 contacts are located in Utah.
  - The CRM skews toward California and national institutions (industrial, REITs, wealth managers), so most of it (384 companies) has no Utah multifamily footprint at all.

## How the test set was built
Option (a) was "CRM companies with a Utah location." It gave an almost empty set because locations are blank, so the test set was rebuilt as:
1. every CRM company name matched against the Firms list and Leads (exact and core-name matching, then hand-checked; false hits removed, e.g. Realty Income vs. Blue Field, Oakmont Industrial vs. Oakmont Properties, Cottonwood Group (LA) vs. Cottonwood Communities);
2. every unmatched CRM company searched in the downloaded Utah press corpus (5,082 posts + agendas), with the Utah context read by hand;
3. CRM contacts located in Utah;
4. web checks on a batch of Utah-related companies added to the CRM together in March 2026.

## Results
| Bucket | Count | Firms |
|---|---|---|
| On Firms tab | 18 | Tier 1 (10): Preserve, Restore Utah, NorthRock, Peak Capital, Blue Field, Property Reserve, Larry H. Miller RE, Lowe, Silver Lands, Six Ridge · Tier 2 (2): Bridge, Greystar · Tier 3 (5): TruAmerica, Artemis, Lincoln Avenue, Gelt, Clear Capital · Adjacent (1): Kayne Anderson |
| On Leads, Utah MF | 10 | Marble, Ethos, Trammell Crow Residential, TPG Angelo Gordon, Warmington, Community Preservation Partners, Forum, Cherry Tree, LivCor/Blackstone, Nuveen/TIAA |
| On Leads, closed or parked | 9 | KBS and Buchanan (exited Utah), Hunt Capital ×2 (LIHTC), Asset Living (PM), PGIM / New York Life / PCCP (capital partners), 1031 Crowdfunding |
| **Not found by the build** | 4 | **Harbor Group International** (likely), **Laguna Point Properties** (likely), Ovation Co (possible), Tangram Group (possible) |
| Utah link but not multifamily | 9 | e.g., Fort Street Partners (SLC medical office), Clarion / Invesco / GEM (Utah industrial), Brixton (retail), Walker & Dunlop (lender) |
| No Utah multifamily evidence | 384 | — |

**Which sources found the 18 overlapping firms first:**
- REBusinessOnline: 7
- Building Salt Lake: 6
- SEC Form D: 4
- County parcels: 1

v1.c work mattered here:
- Silver Lands was named only in v1.c (job-posting sweep + Form D suite match).
- Artemis and Lincoln Avenue were re-promoted in v1.c.

## Why the misses were missed
- **Harbor Group, Laguna Point:** large out-of-state portfolio buyers whose Utah deals appear in national trade press and paid databases, not in local press or Form D. That matches the gap predicted in the run summary (blocked trade press costs about 5–15 Tier 3 firms).
- **Parcel and registry tracing did not catch them** because portfolio owners use asset-level LLCs; their Utah parcels sit in the untraced long tail.
- **Fix for future runs:** add an "owner portfolio" check. For each large national multifamily owner/operator (NMHC Top 50 + known value-add buyers), search "<firm> Utah apartments", plus a human pass on blocked trade-press deal archives when allowed.

## People
- CRM contacts at firms on the list (counts only): Six Ridge 2, Lowe 2, Preserve 1, Bridge 1 (a talent-acquisition contact).
- The People tab overlaps 1 of these 5. The CRM has additional senior names at Six Ridge and Preserve; the public build has names the CRM lacks at Lowe and Preserve.
- 6 CRM contacts are located in Utah (Six Ridge, Lowe, Pacific Industrial, Tangram).

## Recommendations
1. **Use the v1c FINAL list as the BD/sourcing map for SLC.** 126 firms, including 69 Tier 1, are not yet in the CRM.
2. **Add Harbor Group International and Laguna Point Properties** to the next version (v1d) after confirming their current Utah holdings.
3. **CRM hygiene:**
   - Location is blank on 95%+ of companies and keyword search is unreliable.
   - When importing firms from this list, set city/state and add a "SLC MF" hotlist, so future geographic searches work.
4. **Playbook:** add the "owner portfolio" check (above) as a standard step for out-of-area owners (Tier 3).
