# HCG Firm Database v2: SLC pilot build notes (2026-12-10)

## Bottom line
- **What changed.** The SLC list is now a searchable database rather than a one-off list. It has three linked tables:
  - **Firms:** 210, across all asset classes.
  - **People:** 421, names and titles only.
  - **Signals:** 198 dated news items for business development.
- **How it is meant to be used.** It is called on when a new search starts. Filters stand in for separate lists: role, asset class, business model, size, and local presence.
- **What is locked.** v1c FINAL and the `data/` store are untouched. Everything here lives in `db/` and `scripts/v2/`.

## How v2 differs from v1c
| | v1c FINAL | v2 database |
|---|---|---|
| Scope | Multifamily, Head of AM, tiered | Every real estate investment firm tied to SLC, any asset class |
| Inclusion | Tier 1/2/3 plus Adjacent; Tier 3 needed 2+ Utah assets | **SLC presence** (HQ / SLC office / HQ elsewhere in Utah / owns or builds in SLC only). Out-of-state firms come in on one material deal since 2024 (≥$20M, ≥100 units or ≥100k SF), or on a local office. |
| Ranking | Tier | "Use for" (Talent + BD where there is a local team; BD only otherwise), Signals (24 mo), Size |
| People | Asset management only, 64 | C-suite, AM, acquisitions, finance, capital markets/IR: 421 |
| Business development | none | Signals table: capital raise, growth, exit, new project, M&A, leadership change, hiring |

## Firm counts by SLC presence
| SLC presence | Firms |
|---|---|
| HQ in SLC area | 121 |
| SLC office | 12 |
| HQ elsewhere in Utah | 2 |
| Owns/builds in SLC only | 75 |

21 of these firms are on Hanley's list.

Firms that newly qualify under the wider scope include:
- **Large SLC employers outside multifamily:** Extra Space Storage, Fort Street Partners, Reef Capital, The Cynosure Group, Sandlot, Ninigret, Novva, Havenpark, Stack.
- **Out-of-state firms with local teams:**
  - TruAmerica: a regional HQ in SLC, with its Western acquisitions team there.
  - Vecino Group: an SLC office.
  - Progress Residential: a Draper market office.

## Sources added in v2 (all free; nothing paid or blocked was used)
| Channel | What | Yield | Verdict |
|---|---|---|---|
| V2-REB | Western Real Estate Business (rebusinessonline.com) WordPress API, Utah posts 2021–26; robots.txt allows all | 355 Utah deal posts → 50 new firms plus 69 deal signals | **Strongest new source.** Covers every asset class and names buyers, sellers and developers. Reuse it in every metro. |
| V2-FORMD | SEC Form D quarterly data sets 2025Q1–2026Q3, filtered to Utah primary issuers | 7 new sponsors and 135 capital-raise signals; SPVs matched to sponsors by street address | **Strong.** Best automated "just raised" feed. Reuse it in every metro. |
| V2-FORMD people | Related persons ("Executive Officer") on each sponsor's latest Form D | 37 names at 13 thin firms | Good for small sponsors with no team page. Names only; addresses are never stored. |
| V2 site parse | Re-parse of saved v1 team/about pages, plus fresh headless render for new firms | +319 names | Good for C-suite, thin below VP. Several sites block automated access and were skipped (Extra Space, Fort Street, Sandlot, Weidner, Kayne Anderson, TWG). |
| V2-NEWS | Targeted web searches for leadership changes and M&A; only free pages were opened | 5 signals, 2 presence upgrades | Low volume; it works best per firm at refresh time. |
| V2-OFFICECHECK | Contact and locations pages of out-of-state firms, checked for an SLC office address | 1 upgrade (Vecino) | Cheap to run; add it to the standard process. |

**Not used:**
- **Utah Business:** its robots.txt disallows Anthropic/AI agents. We did not crawl it; it can be used through search-engine snippets only.
- **CoStar:** on the banned list. One attempt to open a CoStar URL was refused, and CoStar is now excluded from fetch lists.
- **Bisnow:** robots.txt disallows ClaudeBot, so free alternatives were used instead (SEC exhibits, AltsWire, NYREJ).

## Refresh process (per metro)
1. **National layer (once, reused):**
   - SEC adviser roster
   - SEC Form D data sets, quarterly
   - Western/regional RE Business archives
   - NMHC Top 50 owner check
2. **Metro module:**
   - local news archive (for SLC: Building Salt Lake)
   - planning agendas
   - parcel owners
   - the office check on out-of-state firms
3. **Signals refresh, monthly:**
   - new Form D quarter
   - new REB posts (the `after=` date filter)
   - firm-news searches for Hanley's active BD targets
4. **Leadership changes.** Compare the People table against a fresh render of each team page. Departures are names that disappear; arrivals are new C-suite or AM names. Each refresh logs a `Leadership change` signal with both page dates.
5. **Hiring.** Rerun the job-posting sweep and store each posting URL as a `Hiring` signal. In v1 the URLs were not stored, so only 1 converted.

## Known gaps
- **People below VP** are thin. That is by design: public sources first, then Hanley's LinkedIn Recruiter.
- **Size** is still mostly blank (about 70%). The next pass should take AUM from the SEC adviser roster and unit counts from firm sites.
- **HQ city is blank for 22 firms** (5 from v1; 17 new, for example Ceifa, Surge, Arete, Novva, Warmington and Laguna Point). The articles said only "Utah-based" or gave no HQ.
- **Shamrock Communities HQ conflict:** the 2025 article says SLC; v1 said Plainfield IN.
- **Hanley's 19 out-of-market multifamily operators** are not in this SLC file. They belong in the national feeder layer, to be built when the second metro starts.

## Scripts
| File | Purpose |
|---|---|
| `scripts/hcg.py` | Store and CLI. Controlled vocabularies, upsert rules (an alias match never renames a firm or silently changes its presence), and a contact-field guard on people. |
| `scripts/migrate_v2.py` | One-time v1c → v2 migration |
| `scripts/v2/add_reb_firms.py`, `reb_signals.py` | REB firms and deal signals (the buyer/seller role check is in `role()`) |
| `scripts/v2/formd.py`, `formd_people.py` | Form D sponsors, raises and executive officers |
| `scripts/v2/people2.py` | Team-page parser (precision rules: name/title adjacency, rejection of degree lines, duplicate unique titles dropped) |
| `scripts/v2/news_signals.py` | Leadership, M&A and office-check items |
| `scripts/v2/build_db_xlsx.py` | Reader workbook. Tabs: Start Here, Firms, Search Recipes (live counts), People, Signals, Sources |
