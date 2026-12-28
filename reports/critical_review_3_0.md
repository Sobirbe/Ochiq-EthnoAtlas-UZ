# EthnoAtlas UZ 3.0 — fresh critical review (Milestone 5, P15)

Date: 2026-12-28. Reviewer: Muse (same agent family that built
3.0 M1–M4 — **not independent**; scored against evidence gathered
in this QA pass, with weaknesses stated plainly). State reviewed:
local build, 240 pages (48 routes × EN / UZ-Latn / UZ-Cyrl / RU /
KAA), **not pushed, not live**. Nothing here claims live status.

## Score: 84 / 100

| Criterion | Weight | Score | Basis (evidence below) |
|---|---:|---:|---|
| UX | 20 | 16.5 | 8-item nav, map-first home, tabs, typo search; header tall on mobile, dense Analysis |
| Cartography | 15 | 12 | 8 honest modes, classifications, keyboard; Fergana label collisions, candidate boundaries |
| Credibility | 15 | 13.5 | About accordion, per-census source links, ORCID; unnamed Demoscope licence, no DOI |
| Integrity | 15 | 14 | Missing≠zero, truncation, no interpolation, manifest hashes; residual still charted as a slice |
| Design | 10 | 8 | Coherent navy/teal system, dark mode; chart panels fixed-light in dark, some density |
| Analytics | 10 | 8.5 | F/H/effective/HHI/CR/LQ/D/similarity/JSD, validated constants; sophistication may outrun audience |
| Mobile | 5 | 4 | Zero overflow 320–1920; map partly below fold, menu overlap found+fixed in this pass |
| Performance | 5 | 3.5 | No framework/webfont; Analysis HTML 261 KB, home 152 KB, search index 108 KB lazy |
| Accessibility | 5 | 4 | AA contrast both schemes, keyboard, labels; no screen-reader test, 19px select found+fixed |
| **Total** | **100** | **84** | |

## Evidence gathered in this pass (2026-12-28)

- **Browser matrix:** 94 headless-Chromium loads (18 representative
  pages at 360/1440px; 8 pages swept 320/360/390/412/768/1024/
  1440/1920; dark scheme 4 pages × 390/1440; landscape 844×390).
  Horizontal overflow **0px in all 94**; console errors/warnings
  **0**; failed requests **0**; one `<h1>` per page; CLS 0 in 91
  loads, max **0.0128** (Communities at 768px, cards shifting),
  0.0064 (RU home 768px), 0.0036 (Communities 1920px) — all far
  below the 0.1 "good" threshold, but not the literal zero
  claimed in Phase 2 lab notes.
- **Defects found and fixed in this pass** (all CSS, checker-
  guarded): (1) mobile "☰ Menu" label absolutely positioned over
  the M4 language/theme controls at every width ≤52rem — visible
  overlap in screenshot, invisible to overflow checks; now in
  flow below the masthead. (2) Language dropdown clipped off the
  left edge at 844px landscape (list at x=−79 when opened); now
  anchored to `.header-tools`, on-screen at 320–1440px.
  (3) Classification select in Map settings rendered 19px tall
  (below WCAG 2.2 §2.5.8 24px minimum) on home/atlas; now the
  44px map-control style. Re-measured after fixes: select 44px,
  dropdown x=30–206 at 844px, menu label static below masthead.
- **Accessibility audit:** computed contrast (WCAG relative
  luminance) for every text/background token pair in both
  schemes — all ≥4.5:1 (light muted-on-bg 5.63, link-on-bg 5.76,
  gold-text 5.58, footer-muted 7.54; dark muted 8.95, accent
  8.73, blue 9.10). Turquoise #159E9C (3.11) and gold #B88942
  (2.97) remain decorative-only. In-page checks on 8 pages:
  0 images without alt, 0 unlabelled controls, 0 empty
  buttons/links, 0 positive tabindex, 0 heading-level skips,
  0 broken aria references, 0 duplicate ids, skip link +
  landmarks present, every SVG roled/titled. Keyboard walk:
  skip link → brand → search → language → theme → nav (dropdown
  sub-links reachable via :focus-within), 3px focus outline
  throughout; map regions are links with full aria-labels
  ("Republic of Karakalpakstan: Uzbeks 47.64% (1,024,236 of
  2,149,932) — 2026 census"). **Not tested:** real screen
  readers (NVDA/VoiceOver), 200%/400% zoom reflow, forced-colors
  rendering beyond CSS presence. AA claim is therefore
  "audited", not certified.
- **Performance (lab only — no Lighthouse run, no field CWV):**
  home HTML 151,985 B (40.5 KB gzip), Analysis 260,981 B
  (43.8 KB gzip — largest page), CSS 39,692 B (9.5 gzip),
  map.js 69,790 B (18.8 gzip), total JS 166,068 B across 10
  files (per-page subset only), search index 108,578 B
  (17.8 gzip, lazy). Localhost headless navigation medians
  (3 runs, warm cache, this VM — indicative only): home ~0.6s,
  Analysis ~1.1s, Compare ~0.8s, Explorer ~0.4s, About ~0.5s;
  variance was large (home runs 208/586/3517ms) so these are
  not publishable timings. Analysis tab switch ~19ms.
  Districts-1939 first load was slowest in the matrix
  (2.5s nav at 360px, 141-row table parse).
- **Checks:** check_site **99,906 checks, 240 pages, 0 failures**
  (99,903 + 3 new M5 guards; JS smoke inside it 1,365/0);
  repo tests **32/32**. Downloads: 475 download references in
  HTML, **0 missing**; manifest.csv 63 rows, **all SHA-256
  hashes match**; 64 download files, 3.22 MB.
- **Screenshots:** `~/workspace/your_files/ethnoatlas-3-0/m5/`
  (12 after-fix shots; before state in m1–m4 folders).

## Honest weaknesses

1. **Karakalpak is machine-assisted and unreviewed** (labelled,
   but the label does not make it correct); Uzbek Cyrillic is a
   mechanical transliteration of the Latin text, not an edited
   Cyrillic version. Two of five languages carry quality risk a
   native reader will spot immediately.
2. **The 2026 census publishes only seven named groups + Other.**
   Every 2026 diversity figure is a lower bound; the residual is
   still drawn as a composition slice (labelled aggregated), and
   15 communities have no 2026 figure at all. The site is honest
   about this everywhere, but a casual reader comparing the 2021
   and 2026 bars will still read a trend that is partly a
   classification break.
3. **No modern district geography.** Ethnicity below region level
   exists only for 1939 (table, no verified geometry). Candidate
   research boundaries are not official; the map's precision
   visually exceeds the boundary data's authority.
4. **Map labels collide in the Fergana valley / Tashkent cluster
   on mobile** despite the callout box; at 390px several labels
   overlap the zoom controls' column.
5. **Mobile header is tall** (brand + language/theme + search +
   menu row ≈ 190px at 320px): the map the homepage is built
   around starts below the fold on small phones.
6. **Page weight is HTML-heavy** because everything is
   server-rendered in five languages: Analysis 261 KB, home
   152 KB before CSS/JS. Fine on broadband, slow on the
   connections much of the intended audience actually has.
   No service worker, no image optimisation question (no photos),
   no field performance data at all.
7. **Analytics sophistication may outrun the audience.**
   Jensen–Shannon divergence, dissimilarity D and overlap-index
   "related communities" are correctly computed and caveated,
   but each is one screenshot away from being quoted without its
   caveat; D in particular will be misread as segregation
   despite the explicit denial.
8. **Credibility ceiling:** single-maintainer personal project,
   no DOI/Zenodo deposit yet, Demoscope licence is an editor's
   email confirmation with no named licence, boundary licence
   chain (ODbL derivative) is asserted by the project itself.
   None of this is hidden; all of it limits citation by others.
9. **Historical explorer "play"** steps discretely and is
   reduced-motion safe, but motion across censuses still invites
   the interpolation reading the text forbids.
10. **QA is self-review.** check_site's 99,906 checks largely
    assert what the builder intended; the three defects above
    survived M1–M4 precisely because no check looked at overlap,
    opened-dropdown position, or rendered control height. A
    native-speaker pass and an external accessibility pass
    remain the highest-value missing reviews.

## Backlog (priority order)

1. Karakalpak native review; Uzbek Cyrillic editorial pass.
2. Push + live verification (parent batches with Sobir present);
   then a live-site smoke at the same widths.
3. Fergana/Tashkent label collision fix on mobile (leader lines
   or smaller label set under 40rem).
4. Compress Analysis/home HTML (defer below-fold panels'
   markup or split Analysis tabs into routes) — target <150 KB.
5. Screen-reader pass (NVDA + VoiceOver) on home map, Analysis
   tabs, explorer; 400% zoom reflow check.
6. Zenodo deposit + DOI once pushed; dataset version bump note.
7. NSC district-level 2026 release watch (planned by 1 Jul 2027);
   full 2026 group list if ever published.
8. Field performance: one real-device test on a mid-range
   Android over 4G before claiming anything about speed.
