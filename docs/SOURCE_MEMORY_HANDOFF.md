# Source Memory Handoff: Target-Firm List Builds

**Purpose:** pass to the next agent at the start of any HCG target-firm build. It records every source tried on the first run and what each was worth there.

**Origin:** SLC Multifamily Head of AM (v1.a–v1.c, Dec 2026).

**Rule for new metros:** do not rule anything out because of SLC results.
- Verdicts below are **SLC-specific**.
- A source that was blocked, thin or missing in Utah may be open and strong elsewhere.
- Every new metro will have its own sources. Spend the first 30 minutes of a new metro scouting local equivalents (section 3) before running the list.

---

## 1. SLC results by source

Yield = firms first found by the source. Confirmations = existing firms whose Utah assets or HQ it verified.

### Strong in SLC
| Source | SLC yield | Why it worked | How to reuse elsewhere |
|---|---|---|---|
| Local CRE news archive via WordPress REST API (Building Salt Lake, 1,272 posts) | 63 firms | Whole local deal/development archive in minutes; names developers and owners | Find the metro's equivalent local real estate news site. Test `/wp-json/wp/v2/posts?search=`. Business journals are usually paywalled; independent local sites often aren't. |
| Regional trade feed via WP API (REBusinessOnline, Utah category) | 23 firms | Buyer/seller/lender names; strong for out-of-area owners (Tier 3) | Same site, change the state category. Also check regional equivalents (e.g., Texas Real Estate Business, Western Real Estate Business). |
| SEC Form D bulk data, clustered by issuer street address | 22 firms | Finds syndicators with no press | Download quarterly data sets, filter state/zip, cluster by address, then search the shared address. Works in any state. |
| SEC investment-adviser roster (monthly IA/ERA CSV) | Named 2 unknown sponsors; 2 leads; AUM | Office address + real estate fund flag + gross assets; resolves unnamed groups by address | Filter Main Office State + "Any Real Estate Funds". Run it in Phase 2 of every build. |
| County parcel data (state GIS parcel layers) + assessor owner pages + **owner mailing address** | 3 new, ~30 confirmations | Owner LLC + mailing address usually reveal the sponsor | Coverage varies by county: some give owner + mailing, some only one, some need an interactive search. Check each county's open-data portal or ArcGIS REST first. |
| Firm websites (contact pages/footers), curl + headless browser | 32 Partial→Verified; key to address matching | Authoritative HQ; addresses match registry and filing data | Universal. Render JS-only sites headless; never guess domains. |
| Re-scan of already-downloaded corpora during Leads triage | 13 promotions | Free: reuses data already collected | Always grep stored corpora for every lead before new searching. |

### Moderate in SLC
| Source | SLC yield | Notes for elsewhere |
|---|---|---|
| State public-meeting notice site: planning-commission agendas (utah.gov/pmn search form) | 3 T1, 1 T3, 21 leads | Strong for developers. Many states/cities use different systems (Legistar, Granicus, CivicPlus). Some have searchable APIs that would be faster and stronger than Utah's. |
| State housing-finance agency LIHTC award PDFs + state housing trust fund minutes | 7 firms | Affordable developers. Every state publishes awards; quality varies. |
| Job-posting sweep (SelectLeaders, CareerBuilder, Greenhouse/Lever boards) | 1 firm + hiring signals | Best as a qualification signal (who is building an AM team now). |
| City-rotated web searches (city × theme) | ~1 new firm per 3–5 queries, then saturates | Budget ~40 queries; stop after 10 with nothing new. |
| State entity registry (manager/agent of owner LLCs) | 90 rows → 3 tier changes, ~22 confirmations | In Utah it needed a human CAPTCHA every visit and hours of manual work → **targeted use only** there. **Other states differ.** Some registries are open, have bulk data or APIs (check the state's open-data portal), which would make this a strong bulk channel. Test early. |

### Low in SLC (re-test in new metros)
| Source | SLC result | Why it might differ elsewhere |
|---|---|---|
| Association boards and award winners (apartment association, ULI, NAIOP, IREM) | 3 firms | Larger metros have bigger, open member directories and award lists. |
| SEC 10-K full-text search | 0 new, 2 re-promotions | More useful in REIT-heavy markets for counting assets. |
| Headless render of team pages for People | +6 people | Yield depends on firms publishing AM titles; better in institutional-heavy metros. |
| Business directories (Superpages, MapQuest, Levelset) | Filled 1 of 6 HQs | Fine for HQ checks on small private firms. |
| CMBS prospectuses (EDGAR 424B2) | No Utah MF sponsors named | Markets with large conduit-financed MF loans may name sponsors. |
| Bio/JV snowball from team pages | 0 | Cheap; keep it cheap. |
| LinkedIn via search-engine snippets | ~0 | LinkedIn needs a login, and automating an account breaks its terms. Use Hanley's LinkedIn Recruiter on the final firm list for People. |

### Blocked, paywalled or unavailable in SLC (do not assume the same elsewhere)
| Source | SLC status | Note |
|---|---|---|
| National trade press: Multi-Housing News, Connect CRE, citybiz, GlobeSt | Cloudflare / paywall | The policy decision (accept the gap vs. human browser) is still open. |
| ULI district council pages, conference speaker lists (Bisnow, Informa) | Bot-walled | High value for People if a human pulls them. |
| Apartment listing sites (apartments.com, rentcafe, forrent, apartmentsearch), BBB, Clutch, career.com | 403 / human check | Name owners or managers; could be pulled by a human. |
| Indeed | Login | — |
| Paid tools: CoStar, Yardi Matrix, MSCI/RCA, Preqin, PitchBook, Glassdoor | Excluded by spec | Revisit only if a future spec allows them. |
| HUD LIHTC database | No owner field | Use state award PDFs instead. |
| Weber County parcels | Interactive only | Other counties may have open REST layers. |
| Davis County parcels | Apartment property class sparsely tagged | Check property-class coverage per county. |
| Utah Business CRE awards | Not online | Other metros' business-journal award lists may be public. |

---

## 2. Methods that carried the most weight (metro-agnostic)
1. **Bulk first, search second.** Archives, Form D, the adviser roster and parcel data beat search queries per minute.
2. **Address matching settles unnamed owners.** Keep an address → firm table built from firm-site footers, Form D issuers, adviser offices and county mailing addresses. Match every owner/registry address against it. In SLC this resolved the Logan group (Wasatch), Lowe, Kimball, Bronstein, Hamilton, Millburn, ICO and Silver Lands.
3. **Keep blocked-source evidence as Leads/Partial, never drop it.** Promote on a second opened source.
4. **Tier rules and the Tier 3 bar (2+ assets)** drove most promote/demote decisions. Keep `demoted_tier3.json` so firms can come back.

## 3. First 30 minutes in a new metro: source scouting checklist
- [ ] Local CRE news site(s): WordPress API open? Archive depth?
- [ ] Regional trade feed category for the state
- [ ] County GIS parcel layers: owner + mailing address + property-class coverage, county by county
- [ ] Assessor owner pages: plain HTML vs. interactive
- [ ] **State entity registry: bulk data / API / open-data portal? CAPTCHA?** (Utah's was the bottleneck; others may be easy.)
- [ ] State public-meeting/agenda system (Legistar, Granicus, state notice site): searchable?
- [ ] State housing-finance agency award lists
- [ ] Local apartment association, ULI, NAIOP, IREM: open member/board/award pages?
- [ ] Local business-journal lists ("largest apartment owners/developers"): open or paywalled?
- [ ] City/state open-data portals: building permits with applicant/owner names (not tested in SLC; potentially strong)
- [ ] Run the SEC Form D and adviser-roster filters for the state on day 1

## 3b. CRM comparison (v1.b) lesson
The public build found ~93% of CRM firms with Utah multifamily. The 2 misses (Harbor Group International, Laguna Point) were out-of-state portfolio owners visible only in national trade press and paid data. In every new metro, add the owner-portfolio check: search each NMHC Top 50 owner and each known value-add buyer by name + state.

## 4. Not yet tried anywhere (candidates for the next metro)
- Building-permit open data (applicant/contractor/owner on new MF permits)
- City-level open-data rental registries or rental licensing lists (some cities publish owner names)
- HUD Multifamily Assistance & Section 8 contracts database (owner and management agent; affordable/Adjacent)
- Freddie Mac K-deal offering circulars (sponsor names; may need free registration)
- Local business-journal "largest owners" lists where they aren't paywalled
- Human-in-browser pull of conference speaker lists (People)

## 5. Added in the v2 database pilot (Dec 2026): all asset classes, people and signals
All of these are metro-agnostic and scripted in `scripts/pipeline/`. Process of record: `docs/HCG_Metro_Firm_Database_HANDOFF.md`.

| Source | SLC result | Expect elsewhere |
|---|---|---|
| **rebusinessonline.com WordPress API** (France Media regional titles: Western, Texas, Southeast and others; robots.txt allows all) | **Strongest new source.** 355 Utah deal posts → 50 new firms across industrial, retail, office, self-storage, seniors and hotels, plus 69 deal signals | Same publisher covers OC and Austin. OC smoke test: 118 posts since Jun 2025. |
| **SEC Form D quarterly data sets** (address-clustered) | 7 new sponsors, 135 capital-raise signals, and 37 executive-officer names | Works anywhere. Large states need the metro city filter (`all_cities_in_state: false`). |
| **SEC adviser roster** (IA + ERA monthly files) | 10 SLC advisers with real estate funds; AUM gives a size proxy | Works anywhere |
| **Office check** on out-of-state firms' own contact and locations pages | 1 upgrade (Vecino). The TruAmerica SLC regional HQ came from its homepage plus NYREJ. | Cheap; run it every metro |
| **Team-page re-parse for all functions** (not only AM) | People 64 → 421 | Quality depends on site layout; JS sites need the headless render |
| **Free people-moves pages** (NYREJ, firm press pages, AltsWire, SEC exhibits) | 5 leadership and M&A signals | Low volume; search per target firm |
| Utah Business, Bisnow, Park Record | **Not used:** their robots.txt disallows AI agents | Check robots.txt for every local outlet before use |
| CoStar | **Banned;** one accidental fetch was refused | Never |

## 6. Los Angeles County (LAC), Dec 2026: verdicts by source
Metro code **LAC** (not "LA": that collides with the Louisiana state code in `presence_metro`). LA County only; Orange County is its own metro; Ventura and the Inland Empire are out. Five sub-regions in `metros/LAC.json` (Central LA, Westside, South Bay/Long Beach/Gateway, SFV & North County, SGV & East), resolved from HQ ZIP first, then HQ city.

| Source | LA result | Note for the next large metro |
|---|---|---|
| **rebusinessonline.com WP API** (22 county search terms) | Strongest again: 2,571 posts, 1,355 in LA, ~200 firms; 136 deal signals | Many LA firms surface through out-of-state deals ("Los Angeles-based X"). In-county posts often omit the sponsor's HQ, so ~25 HQ cities were first set from prior knowledge and flagged for site confirmation. |
| **LA Business Journal WP API** (category 36, paywalled: headline + excerpt only) | High value: 347 posts; 16 new local firms, 7 HQ confirmations, 28 signals | Excerpts name the neighborhood ("Sawtelle-based", "Century City-based"). Use them to set the sub-region. |
| **Long Beach Business Journal WP API** | Thin: 22 posts, mostly civic | Low priority |
| **SEC adviser roster** (ia120126) | 45 LA advisers with RE funds; 10 new firms; AUM bands | ZIP from the roster places the region |
| **SEC Form D** (2025Q1–2026Q3, 3,401 LA issuers, 214 clusters) | 9 new sponsors; 111 capital-raise signals | Multi-strategy managers (Ares, Oaktree) need a real estate name regex in the map, or credit/PE funds swamp the signals |
| **EDGAR company list** (`browse-edgar` State=CA + RE SICs → submissions business address) | **New channel.** 18 LA filers; caught **Douglas Emmett** (missed by every other pass), Peakstone, InterGroup; showed Public Storage moved HQ to Frisco TX | Run on day 1 in every metro |
| **US Census geocoder** (county layer) | Moved Artes Capital and Whitman Peterson (Townsgate Rd, "Westlake Village" mailing) to Ventura County; excluded LTC, CCI and PennyMac | Use for any border mailing city |
| **Website finder** (`site_find.py`: name-derived domains + robots check + validation, then hand review) | 97 websites; ~55 HQ addresses/ZIPs read off the sites | Hand review is mandatory: ~30 generic-domain false hits (haven.com, champion.com, eagle.com) |
| Office check (`office_check.py --all`) | 2 LA offices (ACORE, Starwood Capital) + Stotan from its site | National firms in the db mostly lack websites, so yield is low |
| **Skipped: robots.txt disallows AI agents** | Urbanize LA (GPTBot/ChatGPT-User), Connect CRE, Bisnow, Bizjournals, SCNG (Daily News/Daily Breeze), ULI LA; firm sites resmark.com, imtcapital.com, gortikovcapital.com, havenrc.com | Urbanize blocks only OpenAI agents; it was treated as an AI disallow. Decision for Hanley. |
| **Skipped: bot wall / 403 / 429** | The Registry SoCal (429), linchousing.org, hiclp.com (Hankey), canyonpartners.com, brasacapital.com, Hines, Weidner, Extra Space | Never retried |
| The Real Deal | Article pages open (robots blocks only /wp-json/) | Used for single articles only |
| **Thin-area local news** (LB Post, LB Business Journal, The Signal SCV; WP API category pull, then open the articles) | Watson Land-type HQs are rare here; yield was Pacific6, Linc/JPI/CenterCal deal signals in Long Beach and Covington/Intracorp/Intercontinental/New Urban West in Santa Clarita/AV | Excerpts rarely name the firm: open the article. Antelope Valley Press, Hometown Station, SCV News and Daily Breeze disallow AI agents |
| **Firm-site address check for 'area not confirmed' LA firms** (curl + Playwright render of home/contact/about) | 2 of 41 resolved (Redcar to Santa Monica; Muinzer is HQ Indiana with an LA office) | Small LA sponsors rarely publish a street address; leave them in the unconfirmed bucket rather than guess |
| Recruit CRM (read-only, last step) | 442 companies listed; 57 already in the LA build, 16 new LA firms confirmed on their own sites or REB (Rising Realty, Shapell, Nimes, Ocean West, Newport RE Partners, Steerpoint, Miramar, Prism Places, Alliant, IDS; offices for CIRE, Hager Pacific, Northwood, QuadReal; Hunt Capital and Summit Equity from REB) | Run it last, as a gap check: it catches quiet private owners with little press flow. Store only an In CRM flag; check every unmatched name on a public source before adding. `site_find.py --extra names.txt` tests names not in the db |
| Not tried in LA | LA City permit open data (data.lacity.org), CTCAC award lists, LA County assessor | Next refresh candidates |

## 7. Orange County (OC), Dec 2026: verdicts by source
Metro code **OC** (Orange County only; LA County is `LAC`). Four sub-regions in `metros/OC.json`: Irvine, Newport & Airport Area; North OC; West OC & Beach Cities; South OC; plus "OC, area not confirmed" for firms whose source says only "Orange County-based". Curated scripts are in `scripts/metros/OC/`. Rebuild order: `add_reb_firms`, `add_formd_firms`, `add_adviser_firms`, `add_edgar_firms`, `add_local_firms`, `verify_sites`, `add_office_firms`, `add_local_signals`, `placement_pass`, then `add_crm_firms` last. `add_local_signals` rebuilds all REG-OC rows, so the CRM script must run after it.

| Source | OC result | Note for the next metro |
|---|---|---|
| **rebusinessonline.com WP API** | Strongest firm source: 2,968 corpus posts, 714 OC posts, ~140 firms; 68 deal signals after 6 DROP fixes | As in LA, OC firms often surface via out-of-state deals ("Irvine-based X"). Review every Growth/Exit row for buyer vs seller |
| **The Registry SoCal WP API** (`/wp-json/wp/v2/posts`, title + excerpt) | **Best OC-specific feed**: 2,131 posts; ~50 local firms incl. Olson Co, MW Investment Group, Rancho Mission Viejo, Segerstrom, Bixby; 202 dated signals incl. the only leadership-change rows | robots.txt allows all agents and the API returns 200. Article HTML returns 403 to curl, so only the API (headline + excerpt) was used. In the LA build the site returned 429 and was skipped as a bot wall; whether the OC use is acceptable is flagged for Hanley. Rules: the subject firm must lead the headline; drop sellers, lenders and cancelled deals by hand; rewrite headlines without personal names |
| **SEC Form D** (2025Q1–2026Q3, 1,040 OC issuers, 106 map rows) | 10 new sponsors; 33 capital-raise signals; 42 related-person names/titles (`--people`) | PIMCO files dozens of non-RE funds at 650 Newport Center: its map row needs a real estate / mortgage / data-center / housing name regex (80 rows down to 14) |
| **SEC adviser roster** | 11 OC advisers with RE funds; 1 new firm | Small but clean |
| **EDGAR business addresses** (`pipeline/edgar_filers.py`) | 3 OC filers; HQ address confirmations only | Still run it on day 1; low yield in OC |
| **Website finder + `verify_sites.py`** | 105 firms tested, 74 sites found; 53 retried with `--try`, 15 more; 61 HQ/ZIPs read off firm sites; HQ fixes for Greenlaw, Sares Regis, West Hive, TRC Retail | Record an HQ only when it is read off the firm's own site |
| **Office check** (`office_check.py OC --all` + hand checks) | 249 sites; 12 OC offices confirmed (Richman, Bridge IG, Wasatch, Alliance Residential, Lowe, Thorofare, Rexford, Resmark, IDS, New Urban West, Lincoln Property, Greystar); North Palisade moved to OC HQ (its LA presence is now an Office) | OC is an office market for national firms (Irvine/Newport), so the office pass is worth more here than in LA. Not confirmed: Trammell Crow (LoopNet only, not used), Lennar (job page 404) |
| **Placement pass** (`placement_pass.py`) | Fixed firms first created by another metro's build (hq_metro 'CA-other': Greenlaw, Warmington) and 5 "Orange County-based" HQs with no city | Run after every add script in a metro that borders an existing one |
| Recruit CRM (read-only, last step) | 442 companies; 60 OC firms already in the build flagged In CRM; **9 new OC firms**: HQ MBK Real Estate (Irvine), Picerne Group, BCT Development, Bluecore Residential (all Newport Beach); offices Outrigger Industrial (Irvine), Xebec Realty (Seal Beach), Community Preservation Partners (Irvine); Portfolio only Virtú Investments, Westland RE Group. 13 false name matches rejected | Again caught sizable quiet HQs (MBK, Picerne) the public pass missed: always run it. CRM "Bluecrest Residential" redirects to bluecoreresidential.com and is treated as the same firm (to confirm) |
| **Skipped: robots.txt disallows AI agents** | OCBJ (ocbj.com), OC Register / SCNG, Voice of OC, Laguna Beach Indy, newportbeachca.gov, Connect CRE, Bisnow, Bizjournals, Urbanize; firm sites borsteinenterprises.com, caretrustreit.com, spaceip.com, resmark.com, smartstop.com, starboardrealtyadvisors.com, talonvest.com, gid.com | OCBJ is the main OC people/leadership source. Without it, leadership signals rely on The Registry, so expect thin Leadership-change coverage |
| **Skipped: bot walls** | Hines, Weidner, Kayne Anderson, Housing Connect, Edge Homes, Extra Space, Sandlot, Marble, Storm | Never retried |
| **Gaps** | West OC & Beach Cities is thin: 2 local firms (Olson Co in Seal Beach, Xebec office) and 13 Portfolio-only owners. 5 OC HQs have no city ("Orange County-based" in REB) | Next refresh: city planning agendas (Huntington Beach, Costa Mesa), CTCAC awards, Form D by West OC city |

## 8. MF + commercial pass (OC and LA, Dec 2026)
| Source | Result | Verdict |
|---|---|---|
| **Firm sites: property-type menus and portfolio filters** (saved renders, `asset_mix.py`) | OC: 23 firms gained classes; LA: 37 | The best evidence of a mixed book. Bios, news and "services" pages give false hits, so skip those page types and review every hit before `--apply` |
| **Known-operator check** (`add_mix_firms.py`) | OC: Steadfast, Lyon Living, Arnel, Jamboree Housing, Craig Realty, Koll, Dahn added; LA: Watt, Ratkovich, Worthe, Veleta, Abode Communities, Onni (office) added | Owners that trade rarely (long-hold family companies, nonprofits) are missed by deal-driven sources; check a list of known names in every metro |
| **National firms' city office pages** | Lincoln Property (El Segundo), Related California (Newport Beach, West LA) | A firm's own office page is enough for an Office upgrade |
| **Skipped/unreachable** | donahueschriber.com (TLS name mismatch, not bypassed), kor.com (403), tnpre.com (401), a JS-only site, four sites with no connection | Logged in `sources.json` under MIX-OC |

## 9. San Diego County (SD), Dec 2026: verdicts by source
| Source | Result | Verdict |
|---|---|---|
| **REBusiness WP API** (`reb_pull.py SD`) | 816 SD posts of 4,255; 56 HQ + 110 portfolio firms; 151 signals after 20 fixes | Still the backbone. SD names collide with San Marcos, **Texas**, street names (Overland Ave) and broker surnames (Olson, Simon): exclude Texas in the city regex and review every Growth/Exit row |
| **The Registry SoCal WP API** (`wp_pull.py SD https://theregistrysocal.com ...`) | 1,974 posts; HQ evidence ("San Diego-based X"); 80 signals | Best SD feed; the same event often appears in 2-3 posts, so drop duplicates by hand |
| **Form D** (`formd_pull.py SD`) | 912 issuers, 102 clusters, 11 map rows, 4 new sponsors, 8 raises | Thinner than OC; worth it for issuer street addresses (ConAm, Cast, IQHQ) when a site shows none |
| **SEC adviser roster** | 9 RE advisers, 2 new (StepStone Group RE, Mission Driven Finance) | Small, clean |
| **Firm sites** (`site_find.py`, `verify_sites.py`, `office_check.py --all`) | 63 sites, 33 HQ ZIPs, 17 SD offices, 12 portfolio rows | Generic domains are often other businesses (manchesterfinancial.com is a wealth advisor; found only at people review): open the team page before trusting a domain |
| **Targeted search for mixed owners** | Floit, Davisson, Schnitzer (SD office) | Family-owned SD owners rarely trade; search for them directly |
| **CRM (read-only)** | 51 SD matches, 10 CRM firms added from SD posts on disk | Name-match review: Atlas Capital Group is not Atlas Management Group |
| **Blocked** | robots AI-disallow: sdbj.com, sandiegouniontribune.com, timesofsandiego.com, nbcsandiego.com, resmark.com, sunbelt-investment.com, iqhq.com, gid.com, wermers; bot walls: hines.com, weidner.com, kayneanderson.com, extraspace.com, pacificlife.com, commercialsearch.com, canyonpartners.com | Skipped and logged, not bypassed |
| **Not yet mined** | Voice of San Diego, SD Daily Transcript, La Jolla Light, Coast News, city agendas, CTCAC awards (all robots OK) | Next refresh; they should lift East County and South Bay, where no local investor was confirmed |

