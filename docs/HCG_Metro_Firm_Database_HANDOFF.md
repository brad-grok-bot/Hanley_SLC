# HCG Metro Firm Database: process handoff (v1.1, 2026-12-16; v1.0 locked 2026-12-11)

**Purpose:** build and refresh one searchable database of real estate investment firms, their people, and dated news "signals", metro by metro (SLC done; OC, Austin, etc. next). Hanley calls on it when a search starts, filtering by role, asset class, business model, size and local presence instead of commissioning a new list.

**How to use this doc:** this is the process of record. The skill `.claude/skills/hcg-metro-firm-database/SKILL.md` is the step-by-step runbook for an agent. `docs/SOURCE_MEMORY_HANDOFF.md` holds source-by-source results. `docs/HCG_Firm_Database_v2_Notes.md` records the SLC pilot. Hanley will send further feedback. Fold it in as v1.1, v1.2 and so on, recorded in the changelog at the bottom. Don't edit history.

---

## 1. What Hanley wants (his words, Dec 2026)
1. **Talent.** Target firms in any location, plus the people at them by position: asset management, acquisitions, C-suite. A large list of names to source from. Public sources come first; Hanley augments in his own LinkedIn Recruiter.
2. **Business development.** Track the companies for BD: firms that just raised capital, grew fast, lost a senior leader, or merged. Any news that gets him in front of decision makers.
3. **Format.** Not a feed that "arrives". A database he calls on when a new search starts.
4. **CRM.** Do not write to it. Hanley maintains it by hand.

His practice areas, which the role templates cover: CFO and FP&A, asset management, capital markets, acquisitions, and RIA/wealth distribution.

## 2. Hard rules (carry into every metro)
- **Public sources only.**
  - No LinkedIn of any kind: no pages, no snippets stored, no URLs.
  - No paid or banned sources: CoStar, Yardi Matrix, MSCI/RCA, Preqin, PitchBook, Glassdoor, Firecrawl, Apollo or other B2B data tools.
  - Paywalled pages: use only the free headline and summary.
- **Blocks are final.** A bot wall (403/429, "Just a moment", human check) stops that site: log it and move on, never evade it. Respect a robots.txt that disallows AI agents; in SLC that meant Utah Business, Bisnow and Park Record.
- **Nothing made up.** Every firm needs a source URL that was actually opened, and every signal needs its own source URL. Unknown fields stay blank.
- **No contact details.** No emails, phones or home addresses for people. People rows hold name, title, function, seniority, office city (if published) and source page. Form D related-person street addresses are never stored.
- **No writes** to the CRM, email, posts or any other system. A CRM read-only comparison needs explicit approval each time.
- **SEC requests** use the generic UA `research-client contact@example.com`. Never put the user's email or name in an external request.
- **People data and git.** A permission check blocked pushing named individuals to GitHub, so `db/people.json` and the workbooks (which carry a People tab) are gitignored. Deliver them to Hanley as files until he decides otherwise.
- **Locked files are never edited:** v1a/v1c FINAL outputs, playbook v1.0, this doc's v1.0 text. Create new versions instead.

## 3. Data model (`db/`, managed by `scripts/hcg.py`)
**Firms:**
- One row per firm across all metros.
- **Presence** is per metro: `firm.metros = {CODE: {presence, locations, local_team}}`.
  - `presence` ∈ `HQ` / `Office` / `Portfolio only`. No entry means no presence.
  - A firm can be HQ in one metro and Portfolio-only in three others.
- `hq_metro` is derived from the HQ city and the metro city lists. An Irvine-HQ firm found in the SLC build is automatically an OC HQ firm when OC starts.
- **Controlled vocabularies** (enforced on upsert):
  - **Business model:** Owner-Operator, Developer, Fund Manager / PE, Syndicator, Non-traded REIT / DST, Public REIT, Lender / Debt Fund, Family Office, Institutional Investor, Property Manager, Homebuilder, Public / Nonprofit.
  - **Asset classes:** Multifamily, Affordable, Student, Senior, SFR / BTR, Manufactured, For-sale residential, Office, Industrial, Retail, Hospitality, Mixed-use, Medical office, Self-storage, Data center, Land / Master-planned, Net lease, RE debt, Diversified.
- **Other fields:** size band and source, functions seen, on Hanley list, verification (Verified / Partial), source_url and other_sources, found_by (channel tag), notes, last_checked.
- **Safety rules in the engine:**
  - An alias match never renames a firm.
  - Presence and HQ of an existing firm never change silently; pass `_override` to change them.

**People:**
- Fields: firm_id, name, title, function (C-suite, Asset Management, Acquisitions, Capital Markets / IR, Finance / Accounting, Portfolio / Fund Mgmt), seniority, office, source.
- The engine rejects contact fields and LinkedIn sources.

**Signals:**
- Fields: firm_id, type, date, headline, amount, source_url, found_by.
- Types: Capital raise, Growth, Exit / Sale, New project, M&A, Leadership change, Hiring.
- Dedupe key: firm + type + date + URL.

**Sources:** one log row per channel run: what was pulled, the yield, and verdict notes.

## 4. Inclusion rules for a metro
| Presence | Rule | Use for |
|---|---|---|
| HQ | Firm HQ in the metro's counties (city list in `metros/CODE.json`) and it invests in, develops or lends on real estate, any asset class | Talent + BD |
| Office | A national or regional firm with a staffed office in the metro, confirmed on its own site or a primary source (e.g., TruAmerica's SLC regional HQ) | Talent + BD |
| Portfolio only | No local staff, but at least one material metro deal since 2 years before the build: ≥$20M, ≥100 units or ≥100k SF; or 2+ assets | BD only |

**Out of scope** (keep as notes, not firms):
- brokers, contractors, architects
- pure third-party property managers
- owner-users and public agencies
- land sellers with no hold
- single-family homebuilders

**Include when Hanley asks:** public/nonprofit housing owners and property managers. Tag them `Public / Nonprofit` or `Property Manager`.

## 5. Build process per metro (typical effort: 1 working day of agent time)
| # | Step | Tool | SLC yield / note |
|---|---|---|---|
| 0 | **Config and seed.** Copy `metros/_TEMPLATE.json` → `metros/CODE.json` with cities, state, REB search terms and filter regex. Load Hanley's list for the metro and any existing firms whose `hq_metro` = CODE. Do the first-30-minutes scouting from SOURCE_MEMORY_HANDOFF §3. | edit + `hcg.py stats` | |
| 1 | **Trade-press deal archive.** Run `reb_pull.py CODE`, read `reb_review.txt`, and curate firms into `scripts/metros/CODE/add_reb_firms.py` (model on `scripts/v2/add_reb_firms.py`). | rebusinessonline WordPress API (robots allows) | **Strongest source:** 355 posts → 50 firms, all asset classes |
| 2 | **SEC Form D.** Run `formd_pull.py CODE`, read `formd_clusters.txt`, then tie address clusters to sponsors (firm sites, adviser roster) in `metros/CODE_formd_map.json`. Add unmapped real-estate sponsors as firms. | SEC data sets | 7 new sponsors and 135 raise signals |
| 3 | **SEC adviser roster.** Run `adviser_roster.py CODE MMDDYY`: real-estate-fund advisers with a main office in the metro, matched against the database, with gross private-fund assets as a size proxy. | sec.gov monthly IA/ERA files | 4 new; AUM for size |
| 4 | **Local news archive, agendas, parcels, LIHTC awards** (the metro module). Test each local site's `/wp-json/wp/v2/posts` first. | per SOURCE_MEMORY | SLC v1: Building Salt Lake was the top residential source |
| 5 | **Office check** on Portfolio-only firms. Run `office_check.py CODE` and upgrade by hand. Also check national lists (NMHC Top 50, NAREIT) for "<firm> <city> office". | firm sites | TruAmerica, Vecino upgraded |
| 6 | **People.** Run `team_pages.py CODE` (renders local firms, parses names and titles), then `formd_signals.py CODE --people` for thin sponsors. | headless Chromium; SEC | 64 → 421; thin below VP |
| 7 | **Signals.** Run `reb_signals.py CODE` and review Growth/Exit roles; put fixes in `metros/CODE_signal_fixes.json`. Then run `formd_signals.py CODE`. Finally, do targeted searches for leadership changes and M&A, opening free pages only. | | 198 signals |
| 8 | **QA** (section 7), then the workbook: `build_workbook.py CODE DATE` + recalc. | openpyxl + xlsx skill recalc | 0 formula errors |
| 9 | **Deliver and log.** Send the workbook to the user, update SOURCE_MEMORY_HANDOFF with the metro's source verdicts, and commit everything except the people data. | | |

## 6. Refresh cadence (once a metro exists)
| What | How often |
|---|---|
| New Form D quarter, new REB posts (`--after` last run), firm-news searches for active BD targets | Monthly |
| Re-render team pages for local firms and diff against the People table: dropped names become `Leadership change` (departure), new senior names become `Leadership change` (arrival) | Quarterly |
| Rerun the job-posting search with each posting URL stored as a `Hiring` signal; re-check Portfolio-only firms for new offices | Quarterly |

## 7. QA checklist (before delivery)
- [ ] `hcg.py stats CODE` matches the counts reported to the user.
- [ ] Every firm has a `source_url`. No LinkedIn or CoStar URL appears anywhere (grep `db/`).
- [ ] Spot-check 20 people rows. Name and title align, no degree or bio lines, no contact fields.
- [ ] Spot-check every Growth/Exit signal from the REB step for buyer vs. seller. Generic one-word firm names (e.g., "Wasatch", "Gardner") are excluded from matching.
- [ ] Each HQ/Office upgrade has its evidence URL in `other_sources` and a note.
- [ ] The workbook recalculates with 0 errors. The Search Recipes counts are not zero for the main role rows.
- [ ] Blocked sites are listed in the notes and the Sources tab.

## 8. Lessons from SLC (why the process looks like this)
- **The first build was too narrow.** It was a multifamily market map built around one role. Hanley's own list was a talent map: national and out-of-market operators, SFR, and institutional capital. The database now includes all asset classes and every presence type, so the role becomes a filter.
- **The biggest misses were large local employers outside the role's asset class** (Extra Space, Fort Street) and **national firms with quiet local offices** (TruAmerica). Steps 1, 3 and 5 exist to catch them.
- **The Utah corporate-registry entity trace needed CAPTCHAs and manual work.** Use it only for targeted resolution: ≤15 rows, after address matching.
- **The CRM keyword search is unreliable,** and about 95% of company records have no location. Don't use the CRM as a discovery source.
- **Building the role into the scope was the wrong place for it.** Role-specific ranking belongs in the Search Recipes tab and in kickoff questions. It does not belong in the build scope.

## 9. Open items and decisions waiting on Hanley
1. **Hanley's feedback** on the SLC workbook: format, columns, the role templates he wants.
2. **People data in git:** approve pushing `db/people.json` and the workbooks to the private repo, or keep delivering them as files.
3. **National feeder layer:** whether to build a cross-metro list of out-of-market operators (his 19 national MF operators) as its own "metro" (code `NAT`).
4. **Order of the next metros:** OC and Austin configs are drafted (cities, REB terms). Their local sources are untested.
5. **Size coverage:** about 70% of firms have no size. A next pass would take AUM from the adviser roster and unit counts from firm sites.

## 10. File map
| Path | What |
|---|---|
| `metros/CODE.json`, `metros/_TEMPLATE.json` | Metro configs: cities, state, REB terms, Form D quarters, local sources, do-not-crawl list |
| `metros/CODE_formd_map.json`, `metros/CODE_signal_fixes.json` | Curated Form D sponsor map; manual signal-role fixes |
| `scripts/hcg.py` | Store, CLI, vocabularies, safety rules |
| `scripts/pipeline/*.py` | Metro-generic steps: `reb_pull`, `formd_pull`, `adviser_roster`, `office_check`, `team_pages` (+ `people_parse`), `reb_signals`, `formd_signals`, `build_workbook` (shared helpers in `common.py`) |
| `scripts/pw_team.js` | Headless team-page renderer (stops on bot walls) |
| `scripts/v2/`, `scripts/migrate_*.py` | SLC pilot record (curated adds, news items); the model to copy for a new metro |
| `db/` | The database (`people.json` gitignored) |
| `work/` | Downloads, corpora and renders (gitignored; rebuildable) |
| `output/HCG_CODE_Firm_Database_DATE.xlsx` | Reader workbook. Tabs: Start Here, Firms, Search Recipes, People, Signals, Sources. Gitignored. |

## 11. Hanley feedback, v1.1 (call, Dec 2026): what changed and why
**Firms tab**
- **Asset class dropdown.** A new `primary_asset_class` field holds one value per firm. A stored value wins; otherwise the rule in `hcg.primary_asset()` applies: multifamily-primary firms get Multifamily, with affordable rolled into Multifamily; anything else gets its first listed class. This gives a clean filter dropdown (about 17 values instead of 69 combinations). The remaining classes sit in "Also invests in".
- **Asset-class tabs.** Multifamily, Industrial, Office & Medical, Retail & Hospitality and Other assets. A firm appears on every tab whose classes it invests in. Each tab is generated from the same rows, so tabs never drift from the Firms tab.
- **Third-party managers.** These are firms that manage but don't invest (`hcg.manages_only()`; 2 in SLC). They are flagged "Manages only (no investing)", sorted to the bottom, and left out of the Search Recipes counts. They stay on the list. The inclusion rules (§4) already keep pure property managers out of new metros.
- **Column order.**
  - **First, after the firm name:** People found, Functions found and Website, the columns Hanley uses.
  - **Far right, collapsed (click + to show):** Verification, Firm ID and Last checked. He doesn't use them but asked to keep them.

**People tab**
- **Contact type** (`hcg.contact_type()`):
  - **BD core:** owners, founders, principals, managing partners, CEO/President, COO, and Form D executive officers.
  - **Key:** Head of AM (director level or above), CFO, CIO and Head of Acquisitions. These are BD contacts at smaller firms and also candidate pools.
  - **Other:** everyone else.
- **Cut from the workbook** (kept in `db/`): legal, counsel, compliance, HR/people, marketing, technology, construction and design titles (18 in SLC). The tab sorts BD core first.
- **Firm context on each person row:** firm primary asset class, size and HQ. "CFOs at multifamily firms" is now two filters on one tab. For OC/LA, build those metros and filter the same way.
- **More COOs and owners.** `scripts/pipeline/people_core_pass.py` runs a second pass over saved team pages for core titles only, with a ±3-line name/title window, and retitles Form D "Executive Officer" names where the firm's own site gives a title.
  - **Manual review is required:** 43 candidates in SLC, 22 kept, plus 2 found by a COO text search.
  - **Result:** 4 more COOs (22 → 26) and 20 more owners/CEOs. COO coverage stays limited by what firm sites publish. Hanley's LinkedIn Recruiter fills the rest.
- **Head of AM and CFO:** all kept, tagged Key.

**Left as is (Hanley's call)**
- **Geography:** the broad net stays the default. Out-of-market firms (CO, NV, CA and so on) that own or build locally stay in as "Owns/builds in <metro> only". A combined regional workbook (e.g., Utah + Denver + Las Vegas) is an option once those metros exist; confirm with Hanley.
- **Firm mix:** small and outside-the-box firms are the goal.

## 12. v1.2 addendum: first large metro (Los Angeles County, Dec 2026)
Added after the LA build; the v1.0 and v1.1 text above is unchanged.
- **Metro code and regions.** LA is `LAC` (the code `LA` collides with Louisiana in `presence_metro`; the config has `short: "LA"` for labels). A large metro gets `regions` in its config: `hcg.region()` resolves stored region, then HQ ZIP (`zip_regions`), then HQ city, then `region_default`. The workbook adds a Region column to Firms, People and Signals, region counts on Start Here and one "Local bench in <region>" recipe per region. Metros without `regions` (SLC) build exactly as before.
- **Build in regions.** The trade-press candidates were split into HQ and deal lists per region (`reb_candidates_*_<region>.txt`) and curated one region at a time. This kept each review pass to about 150 names.
- **New must-run steps.**
  - **EDGAR business addresses** (SIC 6798/65xx, state CA, then filtered to metro cities). These caught Douglas Emmett and Peakstone, which the press pass missed, and Public Storage's move to Frisco TX.
  - **Census geocoder** (Counties layer) for border mailing cities. "Westlake Village" addresses on Townsgate Rd are in Ventura County.
  - **`site_find.py`** finds and validates firm websites before team pages run. It checks robots for AI agents, rejects parked domains and requires a name match. Every hit still needs hand review.
  - **`verify_sites.py --promote`** sets Verified where the HQ was confirmed on the firm site or an EDGAR address.
- **Form D lesson.** Mega-managers (Ares, Oaktree) file dozens of credit and PE funds from the same address. Limit their map rows with a `name` regex to real estate fund names, or Form D signals get swamped. `formd_signals.py` now replaces its own metro rows on rerun.
- **Signals.** `CODE_signal_fixes.json` accepts `"DROP"` for mismatched rows. Add generic words to `reb_signals.GENERIC` when a short firm name matches ordinary words.
- **CRM pull-in, last** (with Hanley's approval each time):
  - **Read:** list CRM companies read-only.
  - **Match:** match by normalized name and check the matches by hand, because short names collide (the CRM's "Lowe Property Group" is the SLC firm, not LA's Lowe).
  - **Flag:** store only `on_hanley_list` = "In CRM" (or "Yes; In CRM").
  - **Add:** add an unmatched CRM firm only after a public source confirms an LA HQ or office. The CRM list stays out of the repo.
  - **Workbook:** shows an "In Recruit CRM" count.
- **People hygiene.** Team-page parsing picks up headings ("Recent Posts", "Transaction Value") and board directors of public REITs. Drop them in the 20-row spot check.
- **Every list stands alone (Hanley, 2026-12-16).** Each metro list is built separately and must be complete on its own. Never leave a firm, person, signal or CRM flag off a list because another metro's list already has it.
  - **Re-check every firm already in the db** for presence in the new metro: run `office_check.py --all`, then search the national firms without websites ("<firm> <metro> office") and open the page before recording anything. LA re-check: Wood Partners, Mill Creek and PGIM added as LA offices; Richman Group as LA owner. Not confirmed: Greystar, Clarion (address only on LoopNet, a CoStar site), Stos, Alliance Residential.
  - **Shared firms appear in full on each list** with their own presence, region, people and signals.
  - **The CRM flag is applied to every list:** match the CRM company list against all firms in the db, not just the new metro.
- **Don't guess a neighborhood.** A firm whose HQ city is the metro's core city but has no address shows as `region_unconfirmed` ("LA city, area not confirmed"), not the default region. Place it only from an EDGAR address, the firm's site (rendered) or a press "<neighborhood>-based" mention (`independence_pass.py`).
- **Thin submarkets (LA, 2026-12-16).** A big metro's outer submarkets (Gateway, SGV east, Santa Clarita / Antelope Valley, interior SFV) hold few institutional HQs. Cover them with local outlets that allow AI agents (open the articles, the excerpts rarely name firms), firm-site address checks, targeted "<city>-based developer" searches and Form D issuers by city; most of the capital there is out-of-area owners, recorded as Portfolio only. Rerun `scripts/metros/LAC/people_hygiene.py` after every `team_pages.py` run: the parser re-creates heading and board rows from saved renders.

## 13. v1.3 addendum: Orange County (Dec 2026)
Added after the OC build; the v1.0 to v1.2 text above is unchanged.
- **Neighbouring metros share firms.** Firms first created by another metro's build carry that build's `hq_metro` (for example 'CA-other'), and the engine never overwrites it. Run a placement pass (`scripts/metros/OC/placement_pass.py`) after the add scripts, so an HQ city in the new metro sets `hq_metro`. A firm sourced only as "<county>-based" gets the metro with a blank city and the "area not confirmed" region, rather than a guessed city.
- **Moving a firm between metros.** North Palisade Partners' site lists Orange County as headquarters, so it became an OC HQ and its LA presence an Office (Burbank). When a firm's own site contradicts an earlier metro's HQ call, change both metros in the same script and say so in the delivery note.
- **Local WordPress archives.** Where the regional trade outlet allows AI agents and exposes `/wp-json/wp/v2/posts` (The Registry SoCal in OC), pull titles and excerpts into `work/CODE/` and drive both firm adds and headline signals from it. The subject firm must lead the headline; record sellers, lenders and cancelled deals only for the right party; rewrite headlines that name individuals.
- **Rebuild order.** A script that rebuilds its own `found_by` rows (`add_local_signals`) wipes rows that later scripts added under the same channel. Run the CRM script last, and keep its signals under the same channel so that a full rerun reproduces the same counts.
- **CRM pull-in for a second metro.** Reuse the earlier metro's site checks (`work/LAC/site_candidates_extra.json`), then grep candidate sites (robots-checked homepage plus contact page) for the new metro's city names. In OC this added 9 firms; the CRM list itself is still not stored.

## 14. v1.3a addendum: "a mix of MF and commercial" (Hanley, Dec 2026)
Hanley asked that every metro list cover both multifamily and commercial owners, including firms that do both. Asset classes had come mostly from deals, so a firm seen in one apartment trade was tagged MF only even when its own site lists office and retail.
- **Completeness pass per metro** (`scripts/metros/CODE/add_mix_firms.py`, `found_by` MIX-CODE). Check known mixed, MF and commercial operators against the db. Add the ones missing, with the HQ or office read off their own site. Upgrade national firms with a local office page to Office. Run it after `add_crm_firms.py`, because `add_local_signals.py` rebuilds its own channel's rows.
- **Asset-class enrichment from own sites** (`scripts/pipeline/asset_mix.py CODE [--apply]`). Scans saved renders of local firms (`work/CODE/pw`), skipping team, bio and news pages. Adds a class only on two or more strict phrase hits, never removes one, and skips lender-only firms. Always do a dry run first and read each hit in context. Put false hits (executive bios, a hotel inside a mall, tenant news, services pages) in `metros/CODE_asset_mix_reject.json`.
- **Workbook** (`build_workbook.py`): a new **MF / Commercial** column after "Also invests in", with values MF + Commercial, MF only, Commercial only, Diversified (not broken out) and Other. People carry the firm's value as "Firm MF / Commercial". Three new Search Recipes (mixed, MF-only, commercial-only operators) and Start Here counts by mix for local firms. MF here means rental housing (incl. affordable, senior, student, SFR/BTR, manufactured); commercial means office, industrial, retail, hotel, medical office, storage, data center, net lease and mixed-use.
- **Results (local firms, HQ or office).** OC: MF + Commercial 20 to 32, MF only 45, Commercial only 76; 289 firms. LA: MF + Commercial 33 to 52, MF only 72, Commercial only 81; 309 firms.

## 15. v1.3b addendum: SLC people rebuild and parser fix (Dec 2026)
- **Why.** The gitignored `db/people.json` had lost most SLC rows (53 left against 421 at v1.0). SLC firms and signals were intact.
- **Parser fix** (`pipeline/people_parse.py`). Headless renders often put a blank line between a name and its title, and some sites print names in ALL CAPS. The parser now reads the next non-blank line, title-cases ALL-CAPS names and titles (keeping CEO/CFO/SVP and similar), and strips trailing colons. This was the main cause of thin people counts in all three metros, not missing pages.
- **SLC rebuild order.** `team_pages.py SLC` (fresh renders in `work/SLC/pw`), then `formd_pull.py SLC` and `formd_signals.py SLC --people` (20 executive officers; signals unchanged), then `people_core_pass.py work/SLC/pw` (13 of 20 candidates kept after review), then the 49 sourced v1 rows in `data/people.json` that were not yet present, then `scripts/metros/SLC/people_hygiene.py`.
- **Hygiene.** New `scripts/metros/SLC/people_hygiene.py`, and the OC and LA hygiene scripts gained page headings, JV/operating-partner principals, event speakers and board members. Rules match on firm + title text, never on personal names.
- **People shown in the workbooks.** SLC 368 (BD core 145, Key 95), OC 424 (was 228), LA 542 (was 331). The SLC regression is now 210 firms, 1,106 db people across all metros and 199 SLC signals; v1.0's 421 included pages from the v1 fetch that are not reproduced.

## 16. v1.4 addendum: San Diego County (Dec 2026)
Added after the SD build; earlier text is unchanged.
- **Config.** `metros/SD.json`: five regions (Central SD & Coronado; La Jolla, UTC, Del Mar & North City; North County; East County; South Bay) with ZIP lists. City of San Diego HQs with no ZIP stay "San Diego city, area not confirmed" until a site or filing gives one.
- **New generic scripts.** `pipeline/wp_pull.py METRO BASE_URL OUTNAME --terms "a|b"` pulls any robots-allowed WordPress archive (titles + excerpts) into `work/METRO/`, so the Registry step is no longer hand-run. `pipeline/placement_pass.py METRO` sets `hq_metro` for firms whose HQ city is in the metro (replaces the OC-only script).
- **Evidence looked up at run time.** `scripts/metros/SD/add_reb_firms.py` cites, for each HQ row, a post saying "<SD city>-based <Firm>" (REB or Registry), and for each portfolio row a post whose title names the firm and an SD place. Firms with no such post are skipped, not guessed. Rerun after any new pull.
- **Script order (SD).** `add_reb_firms` > `add_formd_firms` > `placement_pass` > `verify_sites` > `add_local_firms` > `reb_signals` (+ `SD_signal_fixes.json`) > `add_local_signals` > `add_mix_firms` > `team_pages` > `formd_signals --people` > reviewed core pass > `people_hygiene` > `asset_mix --apply` (+ reject file) > `add_crm_firms` > `build_workbook`.
- **Watch-outs found here.** San Marcos, Texas posts; street-name and broker-surname matches in signals; a generic domain that belonged to a wealth advisor (caught only at people review, so read the people list before trusting a new domain); duplicate Registry posts for one event.
- **Results.** 220 firms (69 HQ, 17 SD office, 132 portfolio only), 324 people shown (BD core 136, Key 84), 334 signals, 62 firms flagged In CRM. Local mix: MF + Commercial 21, MF only 25, Commercial only 34. No local investor was confirmed in East County or South Bay (20 portfolio-only firms there); 22 local firms remain "San Diego city, area not confirmed".

## Changelog
- **v1.0 (2026-12-11):** locked after the SLC v2 pilot. The database moved from SLC-only fields to per-metro presence, and the generic pipeline was regression-tested on SLC: identical counts of 210 firms, 421 people and 198 signals. OC and Austin configs were drafted, and an OC trade-press pull was smoke-tested (118 posts).
- **v1.1 (2026-12-16):** Hanley call feedback, implemented in `hcg.py` (primary_asset, manages_only, contact_type), `pipeline/build_workbook.py` (new column order, asset-class tabs, admin columns collapsed, people tiers and firm context, recipes rebuilt) and the new `pipeline/people_core_pass.py`. SLC rebuild: 210 firms, 424 people shown (BD core 190, Key 95), 199 signals, 0 formula errors.
- **v1.2 (2026-12-16):** LA County build (`LAC`). Added region support (config, `hcg.region`, workbook Region column and recipes), EDGAR, Census geocoder, `site_find.py` (with `--extra`), the `verify_sites.py --promote` step, Form D map name filters, signal DROP fixes, a builder Sources-tab mapping for the newer source schema and the read-only CRM pull-in. LA: 279 firms (193 HQ, 7 office, 79 portfolio only), 245 people shown, 286 signals, 0 formula errors. SLC rebuild unchanged at 210 firms.
- **v1.2a (2026-12-16):** Added Hanley's "every list stands alone" rule and the LA independence pass: region placement with evidence, an "area not confirmed" bucket, an LA re-check of national firms, and the CRM flag applied to all lists. LA: 282 firms; SLC: 210 firms with 29 In CRM.
- **v1.2b (2026-12-16):** LA thin-area pass (`add_thin_area_firms.py`, `people_hygiene.py`): 19 new firms in Gateway/Long Beach, SGV, Santa Clarita/AV and the Valley, CenterCal and Muinzer HQ corrections, 2 of 41 unconfirmed LA-city firms placed. LA: 301 firms (205 HQ, 13 office, 83 portfolio only); SLC unchanged at 210.
- **v1.3 (2026-12-17):** Orange County build (`OC`) with four regions, The Registry SoCal WP archive as a local module, `pipeline/edgar_filers.py`, an OC placement pass and the read-only CRM pull-in last. OC: 282 firms (134 HQ, 20 office, 128 portfolio only), 228 people shown, 414 signals, 69 In CRM, 0 formula errors. North Palisade Partners moved from LA HQ to OC HQ (LA Office). Regressions: SLC 210 firms, LA 301 firms (204 HQ, 14 office, 83 portfolio only), both 0 formula errors.
- **v1.3a (2026-12-17):** Hanley's MF + commercial request: `add_mix_firms.py` for OC (7 new, Avenida to HQ, Related California office) and LA (6 new local, 2 portfolio only, Lincoln Property and Related California offices); `pipeline/asset_mix.py` enrichment (OC 23 firms, LA 37) with reviewed reject files; workbook MF / Commercial column, recipes and Start Here counts. OC 289 firms (140 HQ, 22 office, 127 portfolio only), 234 people shown, 415 signals; LA 309 firms (208 HQ, 17 office, 84 portfolio only), 331 people shown, 391 signals; all 0 formula errors. SLC workbook rebuilds with 0 errors.
- **v1.3b (2026-12-17):** SLC people rebuilt (368 shown) and a people_parse fix (blank-line gaps, ALL-CAPS names) re-run on OC (424 shown) and LA (542 shown), with hygiene rules per metro. All three workbooks 0 formula errors.
- **v1.4 (2026-12-17):** San Diego County build (`SD`) with five regions, `pipeline/wp_pull.py` and `pipeline/placement_pass.py` made generic, run-time evidence lookup in `add_reb_firms.py`, Form D street addresses for HQ placement, MF + commercial pass and the read-only CRM pull-in last. 220 firms, 324 people shown, 334 signals; workbook 0 formula errors.
