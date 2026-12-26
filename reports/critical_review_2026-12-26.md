# Critical review — EthnoAtlas UZ, 26 December 2026

Adversarial audit at the owner's request. Read-only; nothing fixed or pushed.
Scope: live site (180 pages, EN/UZ/RU/KAA) and local repository. Data were
recomputed independently from raw sources (NSC tables, egov CSV, Demoscope
HTML/workbook), not from check_site.py expected values. Findings are
**confirmed** unless marked *suspected* (legal/linguistic judgement).

**Headline:** the arithmetic core is exceptionally clean — every sum
recomputed reconciles exactly, no swapped values, no causal claims. The
serious problems are (1) interactive maps broken in three of four languages,
(2) licence/ethics wording that contradicts itself, and (3) visuals that
outrun the site's own caveats.

Counts: **5 Critical, 26 Major, 14 Minor themes.**

## Critical

### C1. Interactive maps broken in UZ/RU/KAA (72 pages)
Embedded JSON `regions` list is localized (e.g. UZ "Andijon viloyati") but
dataset cells stay keyed by English names ("Andijan Region");
`assets/js/map.js` looks up `cells[region]`, so render() throws.
Server-rendered default view survives; dataset/group/measure switching,
tooltips and ranked-list regeneration do not. Falsifies the README claim
that map JS is localised functionally; check_site.py does not execute JS.
Fix: keep region keys language-invariant, localize only labels; add a
headless-JS smoke test per language to the checker.

### C2. Licence architecture self-contradictory
Root LICENSE: MIT code, data/documentation CC BY 4.0 "TO BE CONFIRMED",
carve-out only for original third-party material — yet the repo contains
derived Demoscope tables (stated not CC BY), egov CC BY-SA data and ODbL
geometry. The site invokes "this site's CC BY claim" (45 EN footers etc.)
but nowhere states a licence for its own text/derived shares/code; in the
footer "above" actually points at NSC's CC BY. Confirm and state the
site-content licence with explicit carve-outs, or drop the phrase.

### C3. "Legally accessible only" is false as written
About/Research/RESEARCH_ETHICS claim only legally accessible statistics are
published, while the same pages state Demoscope terms are undocumented,
permission requested 26 Dec 2026, reply pending, not granted — and bulk
derived tables (733 national rows + 1939 districts) are redistributed as
pages/CSV/JSON. The owner's decision is honestly recorded; the ethics
sentence must be qualified until permission arrives. Attribution is not a
licence. *Legal risk suspected, contradiction confirmed.*

### C4. Quantile choropleth visually falsifies magnitude
Five equal-count classes over 14 units (3/3/3/3/2): shade encodes rank.
Uzbeks 2026 lightest class spans 47.64–84.40% (Karakalpakstan and Tashkent
city same shade) while 94.31 vs 96.10% differ. Karakalpaks darkest class
0.42–35.92%. Legend ranges overlap at endpoints while code assigns boundary
values to the lower class — legend misstates membership. Classes recalc per
selection with no plain "colours not comparable between selections" warning,
so 2021↔2026 switching looks like-for-like. Mini-map title "Where {group}
live" shows share within region, not distribution of the group (Karakalpaks
35.92% inside Karakalpakstan vs ≈91.8% of Karakalpaks living there).
Fix: fixed round shared thresholds or continuous scale, non-overlapping
intervals with class counts, retitle mini-maps.

### C5. Comparative artefacts undercut the non-comparability warnings
Trends "Difference in share (pp)" column (+4.91 Uzbeks…) is the most
citable object on the page despite "arithmetic only" caption.
Fractionalization tabulated in one column k=173→8, regions ranked by F with
2021 alongside, no formula/plain definition of F anywhere. Coverage-break
scale never quantified (+13.0% denominator in five years; Tashkent Region
+26.5%). Identical visual grammar for estimate and census except bar
hatching; map has none.

## Major

Data:
- **M1.** Estonians 1926 falsely "not separately published": source publishes
  «Эсты» 216 (0.0041%); profile label list lacks the period label (unlike
  «Казаки»/«Белоруссы» handling). All 4 languages.
- **M2.** Jewish series definition splice: 1959 94,344 is aggregate incl.
  Central Asian etc.; 1970+ «Евреи» excludes them. Note true for 1970+,
  misleading for 1959. Tatar page discloses the identical problem correctly.

Claims/licences:
- **M3.** "This site publishes three datasets" then lists four+; Research
  table has 9 rows. Define or recount.
- **M4.** "Full category lists" overclaims: 1926 Georgian sub-rows excluded,
  1959 is 88-category aggregate. "Full as ingested, with stated exclusions".
- **M5.** "Licence stated next to every figure" false for headline stats,
  community headlines, region cards; Research "every figure" table omits
  boundary/Aral geometry.
- **M6.** NSC citation imprecision: all views cite tables 2.1/2.3/2.4/2.10
  regardless of table shown; generic stat.uz link, no table URLs.
- **M7.** Stale text: published_aggregates.json provenance says historical
  series "held pending permission" (downloadable, false); website README
  "1939 districts built locally pending push" (live); root README "Phase 1
  in progress"; dead held-pending strings in locale JSONs (published).
- **M8.** Duplication: home H2 repeated as figcaption; coverage table +
  statement repeated home/atlas/research and dumped on Languages; About
  independence sentence ×3; "Data table for the chart above" ×23.
- **M9.** *Suspected:* egov CC BY-SA vs mixed downloads/views — combined
  artefacts (difference column, paired F) are adaptations incorporating
  BY-SA material, none offered under BY-SA; collection-vs-adaptation
  reasoning never stated. Needs a stated position.
- **M10.** ODbL derivative database (region_boundaries.json) publicly served
  with only provenance string, no ODbL offer in file, absent from Research,
  on-page attribution lacks ©/OSM copyright link; HDX/pdlpad/Natural Earth
  attributions unlinked, pdlpad unexpanded.
- **M11.** CC attribution lacks indication-of-changes (recomputed shares,
  classes, F); egov views never attribute NSC as dataset owner;
  published_aggregates.csv has no header block.
- **M12.** Citation blocks not citable: no year/URL/version, "[date]" in
  English on UZ/RU/KAA pages.
- **M13.** About reference gaps: no access date/publisher/ISSN, 1926 original
  bibliographically bare, 1959–89 files unlinked, no NSC/egov/OSM references
  in About, personal Gmail exposed.

I18n:
- **M14.** Uzbek orthography inconsistent despite ÖĞŞÇ claim: Bosh/Boş
  sahifa, taqqoslash/taqqoslaş, mashina/barcha/tegishli old spellings,
  dotless ı in suffixes (174×) vs dotted i elsewhere; "Rasmiy eʼlon emas"
  mistranslates "not an official publication"; Löli singular.
- **M15.** *Suspected:* Karakalpak region/group names partly Uzbek forms
  (Andijan, Qashqadaryo, Belaruslar…); mitigated by pending-review notice
  on all 45 KAA pages (verified).
- **M16.** UZ/RU/KAA map aria-labels keep English number formatting.

UX/repo/methodology:
- **M17.** Map unusable at mobile size: labels ≈5.6px at 360px, Tashkent
  city target 12px diameter, duplicate tab stop (polygon+marker).
- **M18.** No-JS: content complete but every control silently dead; no
  noscript notes. README "fully usable" overstates.
- **M19.** Dynamic updates not announced (map) / catastrophically announced
  (stepper whole table in aria-live, Play 1.6s); stepper ticks equally
  spaced vs linear-time chart; reduced-motion explanation only in title of
  disabled button; latent hardcoded English in trends.js readout.
- **M20.** Pages artifact ships whole website/ tree: build scripts (with
  absolute local paths /home/hatch/…), tests, locale JSONs with stale
  strings, unlinked data JSON. No secrets/raw data found.
- **M21.** Repo docs stale: README, PROJECT_PROGRESS status table,
  website README, CHANGELOG "not pushed" entries, METHODOLOGY stub, live
  workflow not in local tree (only .example).
- **M22.** Public repo contains analysis reports described as local-pending,
  permission-request drafts headed NOT SENT / DO NOT SEND (contradicting
  site's sent statement; third-party email in one draft) — .gitignore
  excludes raw/processed correctly but not these.
- **M23.** Discoverability: no canonical, relative hreflang (likely ignored
  by search engines), no sitemap, no custom 404, no favicon/OG tags.
- **M24.** Small-multiple panels: per-panel auto-scale, no axis ticks, only
  "max" label — slope comparison meaningless; "labelled at top right"
  overstates.
- **M25.** 1939 disclosure reasoning holes (decision itself defensible):
  held subunits are in the public source workbook, so holding is clarity not
  disclosure control; searchable republication amplification unweighed;
  min-denominator argument irrelevant to cell identifiability; no
  sensitivity discussion (e.g. Koreans two years after 1937 deportation);
  † flag draws eye to smallest cells.
- **M26.** Candidate boundaries honestly labelled but visually
  overconfident: no vintage/simplification scale on-page (0.015°≈1.7km only
  in JSON), Aral water fill ≈ choropleth class 3.

## Minor (selection)
1926 F denominator inconsistency vs analysis CSV (0.5286 vs 0.5277);
k includes template zeros (1959/1970/1989); 0.000% share display reads as
zero; Other-page caption promises mother-tongue row it lacks; contrast of
map fills/adjacent classes below 3:1 (text AA passes both schemes);
608 tabindex scroll regions; generic repeated headings; home leads with
controls before findings, home≈atlas duplication; district tables no sticky
column, no print stylesheet; checker count 33,566 includes local-only
checks (CI runs 32,827); CSV comment headers break naive parsers, 14-decimal
shares, attribution-inflated file sizes; inline geometry repeated across 96
pages (home 111KB); mini-map aria-label says ranked table below (it's
top-5); forced-colors untested; RU heading capitalisation; lang="uz" vs
uz-Latn on labels.

## Verified correct (recomputed)
2026 census total/groups/all 112 region×group cells, sex/urban/mother-
tongue splits, extremes (Khorezm 98.694% Uzbek; Karakalpakstan 35.924%
Karakalpak; Tashkent city 9.294% Russian). 2021 estimate all 330 cells,
only two raw-reported zeros shown as 0, inferred date labelled. Historical
denominators/sums/shares exact, label-for-label vs raw; 1926 territory and
«Казаки» handling correct; no denominator splicing; Tatar 1959 aggregate
disclosed; Lyuli/other correctly series-less. Fractionalization values and
28 regional F exact, k shown, truncation caveat stated. 1939 districts:
141 units, 1,385 cells vs workbook, oblast/republic sums exact, residual
correct, 64 small cells flagged, 22 zeros, no blanks-as-zero. All 96
map/mini-map embeds (5,040 cells) and stepper values exact vs source — the
C1 fault is key localisation, not values. Downloads match pages. No causal
language anywhere. No first/only priority claim. Independence labelling on
all 180 pages, no institutional endorsement. Counts: 180 pages, 22
profiles, 14 units, 733/1,385/489 download rows. Dictionary numbers match
EN; negations/warnings survive translation; KAA notice on all 45 pages.
Links: 9,284 internal references, 0 broken; downloads resolve; heading
order/titles/lang/skip-link/table captions/SVG labels clean; text contrast
AA light+dark; no credentials/raw data in artifact; .gitignore excludes
raw/interim/processed.

## Recommended fix order
1. C1 map key bug + JS smoke test in checker (72 pages currently broken).
2. C2/C3 licence + ethics wording before any announcement; M9/M10 positions.
3. M1/M2 data corrections (Estonians 1926, Jewish 1959 note).
4. C4/C5 visual honesty: fixed thresholds, retitle mini-maps, difference
   column/F presentation, F definition.
5. M7/M21/M22 stale text + published-surface trim (artifact allowlist).
6. M14 orthography pass; M3–M6/M8 claim softening/dedup.
7. M17–M19 mobile/a11y; M23 canonical/absolute hreflang/sitemap/404.
8. Minors as convenient.

## Appendix — fix status (26 December 2026, local, not yet pushed)

Fixed: C1 (invariant region keys + region_labels; node JS execution
smoke test website/tests/js_smoke.mjs, 296 executions across
EN/UZ/RU/KAA map/mini-map/stepper/districts, wired into
check_site.py), C2 (per-component licence architecture in LICENSE,
footer, About, Research, downloads README; site-content CC BY 4.0
with carve-outs; egov mixed-artefact position; ODbL offer),
C3 (ethics sentence qualified in About + RESEARCH_ETHICS.md),
C4 (fixed thresholds share 0.5/2/10/50%, count 1k/10k/100k/1M,
non-overlapping legend with class counts, mini-maps retitled
share-within-region), C5 (pp-difference column removed, F plain
definition + formula, +13.0% coverage break quantified).
M1 Estonians 1926 «Эсты» 216; M2 Jewish definition break;
M3 four dataset families; M4 "as ingested, with stated exclusions";
M5 claim softened, geometry in Research sources; M6 partial
(table-specific views already cite their table; generic stat.uz
link retained — no stable per-table URLs verified);
M7 stale provenance/README/locale keys removed; M8 dedup
(Languages coverage table removed, claims trimmed);
M9/M10/M11 licence positions, ODbL offer, indication of changes,
CSV header block; M12 citable blocks (author, year, version, URL);
M13 access date, personal email removed; M14 Uzbek orthography
pass (Boş, taqqoslaş, maşina, barça, tegişli, dotted i, rasmiy naşr
emas, Lölilar); M15 deferred (Karakalpak native review, labelled);
M16 aria number formatting via JS locale + invariant keys;
M17 mobile labels enlarged, Tashkent hit circle r=40, duplicate
tab stop removed; M18 noscript notes + controls hidden without JS;
M19 stepper aria-live scoped to status summary, map status live
region, reduced-motion note visible, trends.js nsp localized;
M20 artifact allowlist prepared in pages.yml.example +
deployment doc (live workflow edit needs Sobir paste — deferred);
M21 docs refreshed; M22 drafts replaced with sent-status records,
personal emails removed; M23 canonical/absolute hreflang/sitemap/
robots/404/favicon/OG; M24 y-axis ticks + gridlines, slope warning;
M25 disclosure reasoning patched in report + on-page;
M26 boundary vintage/simplification on-page, Aral fill distinguished.
Minors: share precision 4dp for tiny shares, CSV share rounding,
print stylesheet, sticky first column, forced-colors map rules,
lang="uz-Latn" in switcher/hreflang. Deferred: M15 native review,
M20 live workflow paste, M6 per-table NSC URLs (unverified),
inline-geometry page weight (accepted), adjacent-class contrast
(legend + table carry exact values).

Verification: check_site.py 33,004 checks, 180 pages, 0 failures
(includes JS smoke); repo tests 32/32.
