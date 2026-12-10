# v1.b2: Hanley's manual list vs. the public build (SLC Multifamily Head of AM)

**Compared:** Hanley's manual list (49 entries, 47 unique; Peak Capital and Asset Living appear twice) against the locked `HCG_SLC_Multifamily_AM_Firms_v1c_FINAL_2026-12-05` (144 firms + 244 leads). Detail by firm: `v1b2_Hanley_list_comparison_2026-12-10.csv`.

## Bottom line
- **The two lists answer different questions.**
  - Ours is "every firm with a multifamily footprint in the 5-county area", as the run spec defined it.
  - Hanley's is a **sourcing list**: about half are out-of-market multifamily operators and capital managers with no Utah portfolio. These are firms whose asset managers are worth recruiting, not firms located in Utah.
- **On Utah-footprint firms the build did well but not perfectly.**
  - Hanley's list has 19 firms with a Utah multifamily footprint. We captured 16 (84%): 13 on the Firms tab and 3 on Leads (the Leads ones were held back by tier rules). Asset Living, the fourth Leads match, is a property manager parked as Adjacent, so it isn't in the 19.
  - **3 were real misses:** Harbour Group International, Avanti Residential and The Calida Group.
- **The public build went much wider locally:**
  - 131 of our 144 firms are not on Hanley's list, including **70 Tier 1 Utah-headquartered firms** and 32 Tier 3 out-of-state owners.
  - Several of those are actively hiring for AM: Lotus (Director of AM), Preserve Partners (VP of AM).

## How Hanley's 47 firms break down
| Bucket | Count | Firms |
|---|---|---|
| On both lists (our Firms tab) | 13 | Larry H. Miller, Bridge, Silver Lands, Peak Capital, Lowe, NorthRock, Restore Utah, Greystar, Six Ridge, Redstone, PEG, Hines, TruAmerica |
| On our Leads (held back by rules) | 4 | LivCor/Blackstone (unconfirmed), Warmington (single asset), PGIM (capital partner, parked), Asset Living (3rd-party PM, parked) |
| **Missed: Utah multifamily footprint** | 3 | **Harbour Group International** (SLC apartments in its 2020 portfolio buy), **Avanti Residential** (Denver; Utah portfolio incl. Farmington Station), **The Calida Group** (Las Vegas; Ely at American Fork, 320u, with Castlewood) |
| Out of our scope by rule: single-family rental | 2 | Progress Residential (500+ SLC homes, Sandy office), Tricon |
| Out of our scope by rule: Utah, not multifamily | 1 | Fort Street Partners (SLC medical office) |
| Out of our scope: capital/global managers | 5 | Ares, Black Creek, DivcoWest, DWS, Brookfield |
| **Out-of-market multifamily operators (talent pools)** | 19 | Cal American, Montgomery Partners, TerraCap, Excelsa, Mosser, Prado, BMC, Baron Equities, Mark-Taylor, Bell Partners, Baceline, FPA, Carmel, Fairfield, Ovation, Blue Lake, RPM Investments, Shea, AIR Communities |

## Where the build did well
- **Local coverage:** 70 Tier 1 Utah firms Hanley's list doesn't have, including:
  - Wasatch Group, ICO (Ivory), Cowboy Partners, Woodbury, Gardner, Boyer
  - Cottonwood Communities, Millburn, Preserve, Lotus, Blue Field, Triton
  - Kimball Investment, Property Reserve, Colmena, J. Fisher, Sundance Bay
- **Out-of-state owners with Utah assets (Tier 3):** 32 firms Hanley's list doesn't have, e.g. Weidner (4 Utah assets), Artemis, NALS, MAXX, Mountain States, Oakmont, Veritas, Lake Washington, DB Capital.
- **Sourced and structured:** every row has a source, a tier, Utah presence and size where published, plus leads and a run log.

## Where the build fell short
1. **No feeder tier for out-of-market talent pools.** 19 of Hanley's 47 (40%) are multifamily operators outside Utah. The run spec limited the pool to firms with a 5-county footprint. A Head of AM search also recruits from strong AM benches elsewhere: West Coast, Mountain West, Sun Belt.
2. **Missed national portfolio owners with Utah assets.** Harbour Group and Avanti, plus Laguna Point from the CRM test. Their Utah deals sit in national trade press and paid data. The owner-portfolio check added in playbook v1.0 targets exactly this.
3. **Single-asset or JV developers.** Calida (one 320-unit project with Castlewood) fell under the 2+ asset bar and was never surfaced. Hanley would include it.
4. **Scope rules stricter than Hanley's:**
   - Single-family rental operators (Progress, Tricon) were outside scope.
   - Capital managers (PGIM, Ares, DWS, Brookfield) were parked as lenders/capital.
   - Non-multifamily Utah real estate firms (Fort Street) were excluded.

   Hanley's list treats their AM teams as candidate sources.

## Recommended changes for the playbook (v1.1, pending Hanley's OK)
| # | Change | Why |
|---|---|---|
| 1 | **Add a Tier 4 "Feeder" (out-of-market talent pool)**: multifamily owner-operators and investors with AM depth in a defined region (e.g., West + Mountain + Sun Belt), with no local footprint required. Sources: NMHC Top 50 owners/managers, regional trade press, firm sites. | 40% of Hanley's list is this bucket. |
| 2 | **Make scope switches explicit in section 0** (asked at kickoff): include SFR/BTR operators? Capital/global managers? Non-MF local real estate firms with AM teams? | All are judgment calls Hanley made differently from the spec's defaults. |
| 3 | **Keep the owner-portfolio check** (v1.0) and also run it on every Tier 4 feeder firm: if a feeder has any local asset, promote it to Tier 3. | That's how Avanti and Harbour would have surfaced. |
| 4 | **Lower the bar for local developers to 1 project when the project is ≥200 units** (or list them as Tier 3-lite). | Would have caught Calida. |
| 5 | **Merge step:** start a production run by loading Hanley's existing list and the CRM, read-only. Then report "new vs. known" for every firm. | This is the assisted mode; it saves Hanley the re-review. |

## Suggested immediate actions for this search
- Add to SLC v1d: Harbour Group International, Avanti Residential and The Calida Group (Tier 3, pending confirmation of current Utah holdings), plus Laguna Point (from the CRM test).
- Give Hanley the 70 Tier 1 + 32 Tier 3 firms that aren't on Hanley's list as an "add to sourcing" short list. Prioritize firms that are hiring or have AM titles (Lotus, Preserve) and the largest operators (Wasatch Group, ICO, Cowboy, Woodbury, Cottonwood, Weidner).
