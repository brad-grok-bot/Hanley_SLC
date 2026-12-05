# Run summary: HCG SLC Multifamily Head of AM, v1c FINAL (locked 2026-12-05)

**Locked deliverable:** `output/HCG_SLC_Multifamily_AM_Firms_v1c_FINAL_2026-12-05.xlsx` (+ `.json`).
- Built from public sources only: no CRM, LinkedIn or paid data.
- This is the baseline for the v1.b CRM comparison. Do not edit it; later changes go in a new version.
- `output/HCG_SLC_Multifamily_AM_Firms_v1a_2026-12-04.*` remains the original locked v1.a.

## Counts (v1.a → v1c FINAL)
| | v1.a | v1c FINAL |
|---|---|---|
| Firms | 122 | **144** |
| Tier 1 / Tier 2 / Tier 3 / Adjacent | 68 / 9 / 25 / 20 | **79 / 10 / 33 / 22** |
| Verified / Partial | 56 / 66 | **91 / 53** |
| People rows (Head / Stand-in / One down) | 58 | **64** (31 / 10 / 23) |
| Firms with a named person | 34 | 40 |
| Leads | 220 | 244 (84 unconfirmed, 30 unidentified, 44 single-asset, 86 closed or parked) |

v1.a counts are taken from the locked v1.a JSON.

## What v1.c added
1. **Partial → Verified:** 32 firms, HQ confirmed on each firm's own site.
2. **Planning agendas** (state public-notice search, 2023–26): Overland, Wright, Flagship (Tier 1); Lake Union back to Tier 3; Edge Homes (Adjacent); 21 leads.
3. **Entity registry trace** (Chrome, manual, runs 1 and 2, 90 rows):
   - Artemis and MAXX back to Tier 3; NALS (Tier 3) and Kimball Investment (Tier 1) added.
   - ~22 firms gained confirmed Utah assets.
   - Policy: targeted use only (CAPTCHA every visit).
4. **SEC adviser roster:** the unnamed "Logan group" (5 assets, ~$400M) is The Wasatch Group; Prosper RED named.
5. **Leads triage:** 13 promotions (Triton, URE, Millstream, Lionel, OZ, Garn, Red Gate, Bronstein, Ball Ventures, Lincoln Avenue, Endeavor, Ivory Innovations); 36 closed, 25 parked.
6. **Job-posting sweep:** Silver Lands Management (= the "168-series" syndicator); AM hiring signals (Lotus, Preserve, Bridge, Restore Utah).

## Lock decisions
- Wasatch Group: **Tier 1** (residential HQ in West Valley City; corporate HQ in Logan).
- Bridge Investment Group: Tier 2 with presence HQ (acquired by Apollo; local team remains), per spec.
- Tier 3 bar: 2+ Utah multifamily assets.

## Known gaps
- **53 Partial rows.** The usual reasons:
  - HQ from directories or snippets only
  - firm pages bot-walled
  - Utah assets evidenced by the registry, not press
- **People:** about 28% of firms have a named Head or stand-in. Most firms publish no AM titles. LinkedIn Recruiter against this list is the intended People step.
- **Blocked sources:** national trade press, ULI, conference speaker pages and listing sites were not used. Estimated miss: 5–15 firms, mostly Tier 3.
- **Not covered:** Weber County parcels (interactive only); entity trace Priority B (22 parcels, $47–62M).

## Process docs
- `docs/SOURCE_MEMORY_HANDOFF.md`: every source and its result; checklist for a new metro.
- `docs/HCG_Target_Firm_List_Playbook_DRAFT.md`: the process. It will be locked as v1.0 after the CRM comparison.
