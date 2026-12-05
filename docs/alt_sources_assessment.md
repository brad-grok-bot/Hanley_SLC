# Alternative public sources: tested Dec 2026

Each source was tested against the SLC multifamily Head of AM build. Verdicts are relative to what v1.c already had.

| Source | Access | What it gives | Result in this test | Verdict |
|---|---|---|---|---|
| **SEC adviser roster** (monthly IA/ERA CSV, sec.gov) | Free bulk download | Every registered or exempt adviser: main-office address, real estate fund flag and count, gross private-fund assets | 12 Utah real estate fund managers; named the "Logan group" (Wasatch Investment Fund Manager, same suite as Wasatch Group HQ) and the Prosper RED syndicator; 2 new leads (Cynosure, Sandlot); AUM for Bridge, Taylor Derrick, Blue Field, Mercatus | **High value. Add as a standard channel.** Match trace and Form D addresses against adviser offices. |
| **LinkedIn via search-engine snippets** | The search tool barely honors `site:linkedin.com` | Occasional company or profile snippet | Near zero: 1 off-target profile and no company pages, in 3 test queries | **Low value from here.** LinkedIn itself is behind a login wall. Automating a logged-in account breaks LinkedIn's user agreement and can get it restricted. Best use is Hanley's own LinkedIn Recruiter run against the finished firm list. |
| **Job boards via search** (SelectLeaders, CareerBuilder, Greenhouse/Lever, Teal, Jooble) | Open, except career.com (human check) | Current AM postings by firm | Full sweep (6 queries, ~110 results). Hiring now: Lotus (Director, Senior Director and Manager of AM), Preserve (VP of AM; ~$845M AUM), Bridge, Restore Utah. New: Silver Lands Management (Tier 1, which also identified the 168-series Form D sponsor), plus leads Eephus Capital and Kettler | **Medium.** Mostly a hiring signal for firms already on the list, plus 1 firm. |
| **CMBS prospectuses** (EDGAR 424B2 full-text search) | Free | Loan pools with property names | 76 filings mention SLC multifamily, but Utah MF loans are small and no sponsor is named below the top-15 loans | **Low.** Multifamily is agency-financed. Freddie K-deal circulars (which name sponsors) are not on EDGAR. |
| **Conference speaker lists** (Bisnow SLC Multifamily, Informa Multifamily Mountain States) | Bot-walled (Cloudflare) | Senior MF people with titles | Blocked, stopped | **Would be high value for People; needs a human browser.** |
| **Directory profiles** (Superpages, MapQuest, Levelset, Clutch; BBB 403) | Mixed | HQ, founding year, self-described size | Confirmed Triton; HQ sweep of 6 firms with missing HQ filled 1 (Clearwater Homes) | **Low–medium.** Small developers have thin directory footprints. |
| **County parcel + mailing address** (already in v1.c) | Open (SL, Utah); interactive (Weber) | Owner LLC + mailing address | Main source of sponsor identification | Keep. |
| **State entity registry** (human-run in Chrome) | Cloudflare per visit | Managers and agents of LLCs | Rows 1–40 done | Keep; human step. |

## Recommended additions to the playbook
1. Pull the SEC adviser roster at the start of every run and filter to the target state with the real estate fund flag set.
2. Keep an address → firm table built from adviser offices, Form D issuers and firm-site footers, and match every trace row against it.
3. LinkedIn: no automated use. Hanley runs LinkedIn Recruiter against the final Firms tab (company filter + AM titles). That's the People step this build can't do from public pages.
