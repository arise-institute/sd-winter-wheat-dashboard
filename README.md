# SD Winter Wheat Dashboard (website)

A static, client-side dashboard over the SDSU winter wheat CPT trial
data, in the spirit of
[the Winter Wheat Innovation Lab](https://swaskaushal.github.io/winter-wheat-innovation-lab/),
extended with a pick-your-own-years selector (any combination of years,
not just a trailing window) and maturity (heading-date) based selection.

## Layout

A sidebar (brand, page nav, Region/Years controls) on desktop, since it
keeps every control visible alongside the content instead of competing
for space in a top bar. Below 900px wide it collapses into a slide-out
drawer behind a hamburger button (top-left) with a tap-outside-to-close
backdrop, tested down to phone width (375px): stat tiles reflow to 2
columns, the leaderboard bars and Compare page stack appropriately, and
the Varieties table scrolls horizontally with the Variety column pinned
so you always know which row you're looking at.

The Overview page's hero banner (`images/hero.jpg`) is a field photo of
the CPT trial plots, with an SDSU-blue gradient ribbon overlay (gold
eyebrow text, white title) carrying the region/year heading. To swap in
a different photo, replace `images/hero.jpg` (any reasonably wide/short
aspect ratio works; `background-position` in `styles.css`'s `.hero` rule
controls the crop, with a mobile-specific override lower in the file for
narrower images).

## Running it

No build step, no server-side code. Any static file server works:

```bash
cd website
python3 -m http.server 8000
# open http://localhost:8000
```

To deploy (e.g. GitHub Pages): copy everything in this directory to the
repo/branch Pages serves from -- `index.html`, `styles.css`, `app.js`,
`site_data.json` and the other data `*.json` files, `manifest.json`,
`sw.js`, `icons/`, `robots.txt`, and `llms.txt`.

## Regenerating the data

`site_data.json` is generated, not hand-edited:

```bash
Rscript ../analysis/R/07_export_website_data.R
```

This re-reads the database and re-runs `fit_trial()` for every
(region/state &times; non-empty subset of years) combination, the same
engine used by `analysis/R/03_run_all.R` and the report generator. With 4
years loaded that's 2<sup>4</sup>-1 = 15 year-combinations per scope;
re-run it after loading new data (a new year, more locations, or
heading-date/maturity records) or after any change to
`analysis/R/01_fit_models.R`.

## Offline / installable app (PWA)

The dashboard is a Progressive Web App so producers without reliable
connectivity in the field can still use it. There is no separate
Android/iOS app or app-store listing -- same one codebase, same free
GitHub Pages hosting, no developer accounts or app review.

- `manifest.json` + `icons/` make it installable: on Android/desktop
  Chrome a banner offers "Install app" (wired up in `app.js`'s
  `wireInstallPrompt`/`showInstallHint`, triggered by the
  `beforeinstallprompt` event); on iOS Safari (which never fires that
  event) the same banner instead explains the manual Share -> Add to
  Home Screen steps. Either way it then opens full-screen, with its own
  home-screen icon, independent of the browser.
- `sw.js` is the service worker: on install it precaches the app shell
  and every data `*.json` file; at runtime it's network-first with a
  cache fallback, so the installed app keeps working (with whatever data
  was last fetched while online) when there's no signal, and always
  prefers a fresh fetch the moment connectivity returns.
- **Yearly updates reach installed devices automatically** -- bump
  `CACHE_VERSION` in `sw.js` (and keep its two versioned `PRECACHE_URLS`
  entries in sync with whatever `?v=` is currently in `index.html`) the
  same way `?v=` already gets bumped for every app.js/styles.css change.
  The next time an installed copy opens with a connection, the new
  service worker installs in the background and `app.js` shows an
  "Update now" banner (`showUpdateBanner`); tapping it reloads onto the
  new version. There's no separate app-store release process to repeat
  each year.
- Known limitation: the Leaflet map tiles (Market page) and the Yahoo
  Finance futures quote are third-party and not cached for offline use --
  everything else (trial data, variety tools, management guides, disease
  ID) works offline once it's been opened at least once while online.

## AI-assistant accessibility (ChatGPT / Gemini / Claude)

This site is intentionally left out of regular search engines
(`robots.txt`'s default `Disallow: /`), since SDSU Extension already
publishes the underlying guidance and this is a companion tool, not a
page meant to show up in ordinary web search. `robots.txt` separately
allows the specific crawlers OpenAI, Google, Anthropic, and Perplexity
use for their assistants (GPTBot, ChatGPT-User, Google-Extended,
ClaudeBot, PerplexityBot, etc.), so a producer who asks one of those
assistants a winter-wheat question directly can still get an answer
that cites this dashboard.

Those crawlers mostly don't execute JavaScript, so the live app's
client-rendered pages aren't actually readable to them even once
allowed -- `llms.txt` at the site root is the thing they can read: a
plain-text summary of what the dashboard covers and the primary sources
behind it. It deliberately excludes current-year specifics (which
variety is leading, today's bid price) since those change and would go
stale in a static file; update it only when a whole page/tool is
added, removed, or materially changes scope, not for routine data
refreshes.

## Pages

- **Overview** &mdash; an editorial-style summary (trial average yield,
  leading variety, experimental CV, environments combined), a trial-network
  map of all 15 sites (click a pin to drill into that location -- dimmed
  pins are outside the current Region/Location selection), a yield
  leaderboard, an LSD "difference needed to matter" callout, and a
  yield-vs-protein scatter, all for the current Region / Location / Years
  selection. The map is a self-contained SVG: the state outline is a
  29-point simplification of the real South Dakota boundary (US Census
  cartographic boundary data, not hand-drawn -- recognizable, including
  the Big Sioux River jag and the Missouri River bulge, but not
  survey-accurate at the county level), plus the Missouri, James, and
  Cheyenne Rivers and I-90 as orientation landmarks (simplified from
  Natural Earth line data) -- with town-center coordinates (not
  exact field GPS) from the `locations` table -- no map tiles or external
  libraries, consistent with the rest of the site having no runtime
  dependencies. Hovering a pin (desktop) enlarges it and shows the
  location name in a labeled callout; the same outline, projection, and
  hover behavior are shared with the Compare page's Yield Map. The
  yield-vs-protein scatter includes a dashed OLS
  trendline with its equation, fit client-side over whatever varieties are
  currently in view and labeled as a whole-selection tendency, not a claim
  about any one variety.
- **Varieties** &mdash; the full sortable table (click any column header),
  search box, maturity (heading-date) range filter, and a "% of trial
  average" toggle that appends each value's percentage of the scope's
  grand mean (wheattrials.com's relative-performance convention). The
  currently-sorted column highlights only the cells statistically tied
  for the top performance group -- within one LSD of the best value,
  direction-aware (lower is better for lodging/heading date) -- not a
  fixed trait, not a/b/c/d letters, and not a whole-row shade. A **Grain
  Protein Deviation (GPD)** column sits next to Protein: following
  [Haley & Stromberger's CSU Wheat Program method](https://agsci.colostate.edu/wheat/wp-content/uploads/sites/85/2019/12/Grain-Protein-Deviation-5-19.pdf),
  protein is regressed on yield separately *within each environment*
  (across every variety tested there, using the same per-environment
  plot-level means as `env_yield`/`env_protein`) -- not pooled across
  already-combined multi-environment means, which would mix
  between-environment variation into what's supposed to be a
  same-environment yield/protein trade-off. A variety's GPD is the average
  of its per-environment deviations across every environment (with enough
  varieties to fit a line) in the current selection -- separating "more
  protein" from "just lower-yielding." Computed in `compute_gpd()`
  (`analysis/R/07_export_website_data.R`), not a separate replicated-plot
  model, so it carries no LSD/CV of its own; the statline above the table
  explains the method instead when GPD is the sorted column.
- **Compare** &mdash; select 2 to 5 varieties from the current selection.
  Exactly 2 adds a Head-to-Head Summary scorecard at the top first --
  variety names, current scope/years context, shared-environment count,
  and a win-rate bar per trait (Grain Yield / Test Weight / Grain
  Protein: "X has had higher Y than Z in n/N shared trials (pct%)"),
  computed from the raw per-environment matrices (`env_yield`,
  `env_test_weight`, `env_protein` in `site_data.json`) -- the same
  "win count out of shared trials" convention as wheattrials.com's
  Head-to-Head Summary, with each trait's own denominator since not
  every environment has every trait recorded (protein in particular).
  Below that, the rich side-by-side view: an LSD-based "is this
  difference real" callout, and a per-location grain yield bar chart (in
  the style of wheattrials.com's head-to-head page) showing every
  environment where both varieties were actually tested together --
  plot-level arithmetic means, not the model-adjusted means used
  elsewhere, exported alongside each cell's summary stats as `env_yield`
  (and, for test weight, `env_test_weight`) in `site_data.json`. 3-5
  varieties switch to a trait-rows &times; variety-columns table with the
  best value in each row highlighted, matching wheattrials.com's
  multi-variety "Table Display."

  For exactly 2 varieties, a collapsed "More head-to-head views" panel
  (View/Hide buttons, matching wheattrials.com's own pattern) adds three
  more comparisons, all computed client-side from the raw per-environment
  trait matrices -- no extra data beyond what's already in
  `site_data.json`:
  - **Grain Yield / Test Weight Regression Plot** -- a Finlay-Wilkinson
    stability regression: each variety's value at an environment plotted
    against that environment's mean across *every* variety tested there
    (not just the two compared), with a fitted OLS line and equation per
    variety. A slope above 1 means the variety gains more than average in
    favorable environments and loses more in poor ones.
  - **Yield Map** -- an SD trial-map pin per location where both varieties
    were actually tested together, colored by which one averaged higher
    yield there and by how much (4 margin tiers per direction: <2, 2-5,
    5-8, 8+ bu/a), sized by how many years of shared data back it up.
- **Recommend** &mdash; a weighted-priority shortlist (yield / test weight /
  protein / earliness sliders), client-side min-max scoring -- a decision
  aid, not agronomic advice. A "Buy seed" link on any shortlisted variety
  that has one jumps to the Buy Seed tab, pre-filtered.
- **Buy Seed** &mdash; the SD Crop Improvement Association's certified-seed
  grower directory (Hard Red Winter Wheat section, Fall 2026/Spring 2027,
  sdcrop.org), so a producer can go from "this variety does well for me"
  straight to "who do I call for certified seed": grower, town/county, and
  a tap-to-call phone number, filterable by variety or by county/town/
  grower text search. Directory variety names are matched to our own
  trial germplasm by normalized key where possible (`dashboard_variety` in
  `meta.seed_directory`); a directory variety we don't trial (e.g. a
  Montana forage release) is still listed, just with no trial-performance
  link. Loaded from the PDF once into `etl/data/seed_directory_hrw_2026_27.json`
  by `etl/load_seed_directory.py` into the `seed_producers` /
  `seed_producer_varieties` tables -- not part of the yearly CSV pipeline,
  so it only needs re-loading when SDCIA publishes a new directory.
- **Management** &mdash; an interactive, mobile-first "one-stop shop" so a
  producer doesn't have to leave the dashboard or dig through PDFs in the
  field. Sub-tabs: Planting, Fertility, Weeds, Disease ID, Fungicides,
  Pest, Crop Budget. Weeds, Fungicides, and
  Pest are sourced from the **2026** SDSU Pest Management Guide -- Wheat
  (S-0041-04-26) -- the 2024 edition (S-0041-04-24) was used for the first
  build and fully superseded once the 2026 edition was confirmed to exist;
  no 2025 edition was ever published (checked three plausible URL patterns,
  all 404).
  - **Planting**: a TKW-based seeding rate calculator. Enter (or speak) a
    thousand kernel weight (TKW), germination % and purity % from your own
    seed lot's test, and pick a planting window -- Early (Sept 10-25,
    target 1.2 million seeds/ac, matching the 1.1-1.2 million/ac SDSU says
    seasoned SD producers typically plant), Medium (Sept 26-Oct 10, 1.3
    million) or Late (Oct 10-20, 1.5 million -- SDSU's own iGrow Wheat
    "Late Seeded" target of 35 pure live seeds/sq ft, Ch. 8) -- to get a
    real lbs/ac drill rate, not just a flat population number. Computes
    pure live seed (PLS = germination % x purity %) so the rate accounts
    for seed that won't establish, per SDSU's own seed-testing formula
    (Ch. 8), not a simplified approximation. A "Dates to know for South
    Dakota" card surfaces the SD-specific context a flat rate table
    misses: the statewide Sept 10-Oct 10 window (north leans earlier,
    south later), Hessian fly fly-safe dates (after Sept 30 north / Oct 7
    south -- earlier planting = higher Hessian fly risk), the Oct 15
    federal crop-insurance final planting date, and a per-variety Hessian
    fly resistance note (Winner: low, SD Pheasant: moderate) from the SDSU
    winter wheat breeding program's own observations, shown when that
    variety is selected. A variety dropdown pre-fills an example TKW for 9
    varieties (SD Andes, SD Midland, SD Pheasant, SD Vivian, SD Sundog,
    Winner, Draper, Expedition, APClair) as a starting point -- the
    producer's own seed lot's measured TKW always overrides it, and more
    varieties' real trial-measured TKW will be added as that data becomes
    available. Sources: SDSU Extension's *Winter Wheat Planting
    Considerations*, *Winter Wheat Decisions*, and *Hessian Fly: Winter
    Wheat Planting Date Considerations* (dates, risk, crop insurance), and
    *Wheat Seed Testing, Pure Live Seed, and Seeding Rates* / iGrow Wheat
    BMP Chapter 8 (PLS formula and the three published seeding-rate
    targets: firm seedbed, soft seedbed, late seeded) -- into
    `etl/data/planting_guide.json`.
  - **Fertility**: an interactive N-P-K rate calculator, not just a static
    PDF table. Enter (or speak) a yield goal, soil test nitrate-N, an
    optional deep (2-4 ft) nitrate-N test, previous crop (for a guided
    legume-credit lookup instead of asking the producer to find Table 2
    themselves), no-till status, and soil test P/K -- it runs SDSU
    Extension's own Wheat & Rye NFR/PFR/KFR equations live, then lets the
    producer pick an actual fertilizer source (Urea/UAN-28/UAN-32/AMS for
    N, MAP/DAP for P, muriate of potash for K) and converts the nutrient
    rate into a real lbs/ac or gal/ac product rate -- including netting
    the nitrogen a phosphorus source (MAP/DAP) also supplies out of the
    separately-calculated N requirement, which a flat table can't do.
    Calculator logic was checked against SDSU's own two worked examples
    (EC750 p.3) before shipping. Source: SDSU Extension's *Fertilizer
    Recommendations Guide* (EC750/P-00039, rev. 2019), page 12, plus
    narrative/context from *Winter Wheat and Nitrogen: Decisions for the
    2027 Growing Season* -- into `etl/data/fertility_guide.json`. Dry-
    fertilizer analyses (Urea 46-0-0, MAP 11-52-0, DAP 18-46-0, potash
    0-0-60, AMS 21-0-0-24S) are standard industry-wide guaranteed-analysis
    percentages; liquid UAN/ATS densities (lbs/gallon) were cross-checked
    against multiple university Extension sources rather than assumed from
    memory, since getting those wrong would misstate an actual field rate.
  - **Weeds** (formerly "Herbicide"): tap a growth stage and/or one of the
    11 weeds with their own column in the SDSU weed-response table, or
    type/speak a product, weed, or active-ingredient name. Shows the
    weed's herbicide-control + wheat-crop-response ratings (direct table
    lookup) plus matching winter-wheat-labeled products (rate, timing,
    restrictions, cost), filtered to winter wheat only. Extracted into
    `etl/data/herbicide_guide_2026.json`. The source's weed-response table
    has a column-header layout bug in the original text extraction (values
    are correct, but column labels get rotated) -- this was caught and
    fixed on the first (2024) extraction by visually cross-checking rows
    against the rendered PDF pages, and independently re-verified the same
    way on the 2026 re-extraction (same bug present in this edition too,
    same fix applied, same resulting column order) -- see that file's
    `weed_response_table.legend.column_order_note`. Product count moved
    89&rarr;90 vs. 2024 (added Irongate, Tolvera, Vios FX; dropped Fallow
    Star, confirmed absent from the 2026 text); a new "CoAXium Wheat" Beyond
    entry was added alongside the existing Clearfield-Wheat Beyond entry
    (two different trait platforms, not a duplicate). Expanded beyond a
    lookup table into a broader weed-management tool, framed around
    [GROW IWM](https://growiwm.org/weed-management-toolbox/)'s integrated
    weed management model: an IWM primer (prevention / cultural /
    chemical tactics, herbicides as one tool among several -- mechanical
    and biological tactics are omitted since SD winter wheat guidance
    doesn't encourage tillage); a herbicide site-of-action (SOA) diversity check that
    reads each matching product's real `site_of_action_group` field
    (including premix combos like "2 + 4") and warns when fewer than two
    distinct SOA groups are represented for the selected weed, to support
    resistance management; a Kochia ALS-resistance warning surfaced from
    `weed_response_table.legend.footnotes`, which already existed in the
    source data but wasn't shown anywhere in the UI before; identification
    photos for each weed (in the weed filter chips and on the ratings
    card), sourced from Wikimedia Commons at a standard hotlink-safe
    thumbnail width with verified license + author shown for each, in
    `weed_images.json`; and a spray/tank-mix calculator that lets a
    producer add one or more matched products, enter the rate they're
    actually using (read manually off the displayed label text -- the
    tool never parses or guesses a rate from the label string, since a
    misread herbicide rate is a real-world risk, not a cosmetic bug) plus
    acres, carrier volume, and optional sprayer tank size, and computes
    the per-tank-load and whole-field product totals.
  - **Fungicides**: tap one of the 11 diseases in the SDSU disease-efficacy
    table, or type/speak a product/active-ingredient/disease name. Shows
    which products protect against the selected disease (direct table
    lookup, matched back to full product cards by trade name) plus a
    static spray-timing guidance panel (Feekes-stage windows, including the
    flowering-only application window for Fusarium head blight/scab) and a
    link to the SD Mesonet Small Grains disease-forecasting tool. Extracted
    into `etl/data/fungicide_guide_2026.json`; its disease-efficacy table
    was visually verified against the rendered PDF the same way as the
    herbicide table (no rotation bug found this time).
  - **Pest** (insects): tap a pest or type/speak a pest/product name. Shows
    which active ingredients are labeled for that pest (direct table
    lookup) plus matching foliar and seed-treatment insecticide product
    cards (rate, REI/PHI, restrictions). Extracted into
    `etl/data/pest_guide_2026.json` from the Foliar Insecticides and
    Insecticide Seed Treatments chapters. The source is a product-label
    reference, not a scouting guide -- it has no per-pest biology,
    scouting-threshold, or economic-threshold content, so that field is
    left `null` rather than fabricated (see the file's own
    `data_gap_note`); SDSU's iGrow pest alerts would be the right source
    to fill that gap later.
  - **Disease ID**: tap the plant part showing symptoms (leaf / head /
    stem / root) or type/speak a disease name or symptom, for ID +
    management cards (pathogen, disease period, occurrence, yield impact,
    symptoms, management). Merged from two SDSU guides -- the 2026 Grass
    Diseases ID Guide (current, used as primary for overlapping diseases)
    and the 2018 Wheat Diseases Identification Pocket Guide (used for
    wheat-only diseases the 2026 guide doesn't cover: Tan Spot, root rots,
    Fusarium Head Blight, Loose Smut, Common Bunt, WSMV) -- into
    `etl/data/disease_id_guide.json`.
  - Reference photos: 13 of 17 diseases and 11 of 14 insect pests have a
    verified photo so a producer can visually confirm an ID, sourced from
    Wikimedia Commons under CC0/Public-Domain/CC-BY/CC-BY-SA licenses only
    (`website/images/diseases/`, `website/images/pests/`, attribution +
    source link shown under each photo). Every image was checked against
    two risks specific to this kind of sourcing: (1) that it's genuinely
    the stated host -- several near-miss candidates were rejected because
    their own Commons caption named a different host (e.g. a "Russian
    wheat aphid on a susceptible **barley** leaf" photo, an ergot photo
    explicitly captioned as **rye** ergot) rather than silently substituted;
    (2) that it's the correct species/disease and a single clear,
    farmer-usable shot, not a blurry microscope-eyepiece photo or an old
    multi-species line drawing. Where no photo cleared both bars (common
    root rot, Fusarium foot/crown rot, loose smut, powdery mildew; English
    grain aphid, Russian wheat aphid, brown wheat mite), the entry is left
    without one rather than filled with a wrong or misleading image -- see
    each entry's `image: null` and the sourcing fork's own notes.
  - Voice input: all six tools have a mic button (Web Speech API) so a
    producer can speak a weed, disease, pest, symptom, or product name, or
    a soil-test/yield-goal number for the Fertility calculator, or a
    TKW/germination/purity number for the Planting calculator, instead of
    typing one-handed from a cab; silently disables itself in browsers
    without speech-recognition support rather than erroring. The Fertility
    and Planting tools' mics parse both digits ("125") and spoken number
    words ("one hundred twenty five") since Web Speech returns plain text.
  - The 2018 NCERA-184 fungicide-efficacy table bundled in
    `disease_id_guide.json`'s `fungicide_efficacy_table_2018` remains
    unused by the UI (still marked `superseded_by_2024_guide`) now that
    Fungicides has its own 2026-sourced disease-efficacy table.
  - **Crop Budget**: a winter-wheat per-acre budget calculator (`crop_budget_2026.json`),
    faithfully reproducing SDSU Extension's 2026 Crop Production Budgets
    (P-00138-2026) formulas: gross revenue, itemized direct costs (seed,
    fertilizer, pesticides/herbicides, crop insurance, fuel & oil, repairs,
    custom hire, drying, operating interest), total cost before a land
    charge, return to land, and breakeven price/yield. Pick one of SDSU's
    three 2026 production zones (East & Central High/Mid, Central & West
    Low) for defaults, then override any line item &ndash; most producers
    will only touch expected yield and price, with the full itemized cost
    breakdown tucked behind an "Itemized costs (advanced)" `<details>`.
    Verified line-for-line against the source spreadsheet's own computed
    values for all three zones before shipping. Source: SDSU Extension's
    [Crop Budgets](https://extension.sdstate.edu/crop-budgets) page
    (Sarah Sellars; originally developed by Jack Davis).
- **Market** &mdash; a Kansas City HRW wheat futures quote at the top, today's
  USDA-reported HRW/HRS wheat bid tables by region, and a Leaflet/OpenStreetMap
  map of every SD PUC-licensed grain buyer/warehouse. Search or use
  geolocation to find elevators near you; clicking a pin shows the current
  bid range for its nearest USDA reporting region.
  - **No free per-elevator cash bid data exists**, so bids are regional, not
    elevator-specific &mdash; every pin within ~85 miles of a region is
    labeled with that region's bid as an approximation; elevators too far
    from all 5 regions (e.g. West River, around Rapid City) say so instead
    of guessing. Region assignment is this dashboard's own nearest-anchor
    approximation (USDA doesn't publish a county-level crosswalk for its 5
    named regions), not an official boundary.
  - The futures quote is fetched server-side from Yahoo Finance's public
    chart API (`KE=F`, front-month continuous KC HRW wheat futures) into
    `kc_wheat_futures.json` by `scripts/fetch_kc_wheat_futures.py`, on the
    same GitHub Actions schedule as the grain bids. TradingView's free
    ticker-tape embed was tried first but can't resolve CBOT/NYMEX/COMEX
    futures symbols at all in the anonymous embed (confirmed by testing
    `CBOT:KE1!`, `CBOT:ZW1!`, `NYMEX:CL1!`, `COMEX:GC1!` side by side with a
    working ETF/forex symbol -- every futures symbol showed a permanent
    error icon, since that data needs a signed-in TradingView account), so
    it was dropped in favor of this static fetch-and-display.
  - Data: `grain_bids.json` (USDA AMS / SD Dept. of Ag Market News, report
    [AMS_3186](https://www.ams.usda.gov/mnreports/AMS_3186.pdf), parsed by
    `scripts/parse_grain_bids.py`) and `kc_wheat_futures.json` refresh
    automatically on a GitHub Actions schedule
    (`.github/workflows/update-grain-bids.yml`, ~7-8am Central most weekday
    mornings, not DST-adjusted). `sd_elevators.json` (SD PUC licensed grain
    buyer/warehouse list, geocoded) is static and updated manually as
    needed.
- **Data Source** &mdash; the full citation list for every source/guide used
  in the app (variety trials, seed directory, management guides, disease
  ID, crop budget, market data, map tiles), plus a Contact Us card with a
  `mailto:` link to the dashboard maintainer.

## Controls

- **Region**: Eastern / Central / Western / Statewide.
- **Location** (drill into one site): every individual trial location,
  grouped by region in the dropdown -- the single-location counterpart to
  wheattrials.com's separate Single-Location Trial Data page, using the
  exact same `fit_trial()` engine and JSON cell shape as the combined
  scopes (a location is just another `scope` in `site_data.json`, keyed
  by location name instead of region). Picking a Region button resets
  this back to "All locations"; picking a location overrides the Region
  selection for everything else on the page.
- **Years**: tap any year present in the data (2023-2026 as of the last
  export) to toggle it on/off -- pick just one (e.g. 2026 alone) or any
  combination (e.g. 2024+2025+2026, or even a non-consecutive 2023+2026).
  At least one year must stay selected. Selecting more than one year
  restricts the analysis to varieties evaluated in every one of the
  selected years, the same rule used throughout this pipeline.

## Known gaps vs. wheattrials.com

Left out because the underlying data doesn't exist in the loaded source
files (not a display limitation):

- Variety characteristics / disease-resistance ratings (market class,
  origin, pedigree, 1-9 agronomic/disease scores). The database has
  `germplasm.origin` / `pedigree` / `market_class` columns ready for this,
  but they're NULL -- no such data was in the 2023-2026 source CSVs.
- Historical depth back to 1974 -- only 2023-2026 is loaded.
- The "regions most similar to yours" correlation-based location
  suggestion on wheattrials.com's Multiple Location Trial Summary page --
  not yet attempted.

## Data notes carried over from `analysis/README.md`

- Variety means come from the additive (variety + environment) model;
  variety&times;environment is a separate GxE diagnostic, not what the
  displayed means come from (see `analysis/README.md` for why).
- Heading date stands in for "maturity" -- no direct physiological
  maturity-date measurement exists in the 2023-2026 source files.
  Coverage is partial (Brookings, Hayes, Onida, Selby, Winner only, and
  not every year) -- see `etl/load_heading_date.py`.
- Brookings-Fungicide is a full member of the Eastern region in every
  combined view here (as well as its own location in the Excel reports),
  by explicit decision -- this is why Eastern-region numbers differ from
  the public SDSU Extension regional summary PDFs. See
  `analysis/README.md`'s "Validated against the live SDSU Extension
  website" section for the full comparison.
- Three data corrections applied directly to `db/sdsu_wheat.db` (2026-12-06):
  `NHH19668` was the experimental-line designation under which the variety
  later released as `NE DUNBAR CLP` was entered at several 2026 sites --
  merged into one germplasm record (`NE DUNBAR CLP`) so it now shows its
  full combined environment count instead of being split in two; the
  `Mount Vernon` location was renamed to `Mt Vernon` (both spellings were
  already the same site via `location_aliases` -- this just fixes the
  canonical display name, kept consistent for future loads via
  `etl/config.py`'s `LOCATION_CODE_OVERRIDES`); and the `Surgis2025`
  typo in `studies.study_name` was corrected to `Sturgis2025` (cosmetic
  only -- that study's location had already resolved correctly to Sturgis
  via the ETL's location-code override, so no numbers changed).
- Two more location coordinates corrected (2026-12-10): `Winner` and
  `Vivian` were off by 58 km and 44 km respectively (both specifically in
  longitude), found by cross-checking all 15 locations against Wikipedia's
  coordinates -- every other location matched within ~3 km, so these were
  data-entry errors, not map-rendering bugs. This is why the trial-network
  map used to show Winner sitting right on/near the Missouri River and
  looking implausibly close to Platte.
- Seven germplasm display names corrected to match their official release
  spelling (2026-12-10): the experimental code `SD22D122-5` is the variety
  released as `SD Sundog` (not `SD Sunbird` -- an earlier pass here briefly
  used the wrong name before this was corrected); `SDAndes`, `SDMidland`,
  `SDPheasant`, `APSunbird`/`AP SUNBIRD`, and `AP TANGO` were run-together
  or all-caps raw spellings, now shown as `SD Andes`, `SD Midland`,
  `SD Pheasant`, `AP Sunbird`, and `AP Tango`; and `SD VIVIAN` is now
  `SD Vivian`. Every historical raw spelling (including `SDVIVIAN`, which
  only appears in the heading-date field-book files) is preserved in
  `germplasm_aliases` so future CSV loads keep resolving to the same
  germplasm record. This also fixed a real bug it surfaced: the Variety
  tab's heading-date range slider had no `step` attribute, so the browser
  silently clamped its default max to the nearest whole-number step from
  the minimum -- hiding `SD Andes` (and any other variety at the extreme
  late end of the heading-date range) from the table by default.
- Eleven LCS-brand germplasm display names given proper spacing
  (2026-12-11): `LCSChrome`, `LCSHelixAX`, `LCSRunner`, `LCSSteelAX`,
  `LCSJulep`, `LCSJet`, `LCSMissile`, `LCSWarbirdAX`, `LCSAries`,
  `LCSMojo`, and `LCSRadar` are now `LCS Chrome`, `LCS Helix AX`,
  `LCS Runner`, `LCS Steel AX`, `LCS Julep`, `LCS Jet`, `LCS Missile`,
  `LCS Warbird AX`, `LCS Aries`, `LCS Mojo`, and `LCS Radar` -- matching
  the spacing already used for these varieties in some of the raw field
  files. `LCS ATOMIC AX` already had proper spacing and was left as is.
  All raw run-together/all-caps spellings remain in `germplasm_aliases`.
