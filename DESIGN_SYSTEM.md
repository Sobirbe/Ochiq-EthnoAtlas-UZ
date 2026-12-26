# EthnoAtlas UZ — design system (Phase 2.2, 2026-12-26)

One stylesheet (`website/assets/css/site.css`), CSS custom properties,
zero dependencies, no webfonts, no JavaScript required for layout or
navigation. The system applies to every page type (home, atlas,
community/region profiles, analysis, trends, districts, research,
about) in all four languages. `website/tests/check_site.py` audits the
palette values and contrast ratios below; changing a colour without
re-auditing fails the checker.

## Colour

| Token | Value | Role | Contrast |
|---|---|---|---|
| `--navy` | `#102A43` | Headings, masthead, footer ground accents, darkest map/bar step | 13.88:1 on `--bg`, 14.64:1 on white |
| `--teal` | `#006D77` | Links, primary buttons, chart bars | 5.76:1 on `--bg`, 6.08:1 on white; white on teal 6.08:1 |
| `--turquoise` | `#159E9C` | Decorative accents only (rules, card top borders, map mid-step) — **never text** | 3.11:1 on `--bg` (non-text only) |
| `--bg` | `#F7F9FC` | Page background | — |
| `--surface` | `#FFFFFF` | Cards, tables, chart panels, header/footer | — |
| `--text` | `#172B4D` | Body text | 13.37:1 on `--bg` |
| `--muted` | `#526581` | Secondary text, form-control borders | 5.63:1 on `--bg`; ≥3:1 as control border |
| `--border` | `#E2E8F0` | Decorative hairlines only (never the sole boundary of a control) | 1.17:1 (decorative) |
| `--gold` | `#B88942` | Historical accent, large/decorative only (timeline rule, era markers) | 2.97:1 on `--bg` — fails AA text, see below |
| `--gold-text` | `#8A5A24` | Historical accent where it carries text or small marks (darkened from `#B88942` for AA) | 5.58:1 on `--bg`, 5.88:1 on white |
| `--focus` | `#8A5A24` | Focus outline (light scheme) | 5.58:1 on `--bg` |
| `--notice-bg` | `#EAF2F5` | Notice panels | text 12.44:1, muted 5.24:1 |
| `--warn-bg` / `--warn-border` | `#FDF3E3` / `#8A5A24` | Warning panels | text 12.83:1, muted 5.40:1 |

Dark scheme (`prefers-color-scheme: dark`) is derived from the same
navy/teal family: `--bg #0D1B2A`, `--surface #12283D`,
`--text #E8EEF5` (14.89:1 on bg), `--muted #A9BCD2` (8.95:1),
`--accent #5EC8C4` (8.73:1), `--focus #F0B429` (9.33:1),
`--gold-text #D9A85C` (8.04:1). Chart and map panels stay fixed-light in
both schemes so sequential shading and labels keep identical, verifiable
contrast.

Data colour rules (unchanged integrity constraints): one sequential
teal→navy scale encodes value only
(`#E6F2F2 #BFE0DE #7FBFBF #2E8B8B #006D77` fills, darker strokes);
**no colour is assigned to any ethnic group**; no stereotypical group
colours; the 2021 estimate is hatched as well as coloured; missing is
labelled text, never a colour that could read as zero; no dot-density.

## Typography

System sans stack, no downloads (offline-feasible, zero page weight):

```
--font: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue",
        Arial, "Noto Sans", "DejaVu Sans", sans-serif;
```

Coverage requirement: English, Russian Cyrillic, Uzbek Latin latest
orthography (Ö Ğ Ş Ç) and Karakalpak (á ǵ ń ó ú ı). Verified
2026-12-26 against locally installed Noto Sans / DejaVu Sans /
Liberation Sans character maps: all ten test glyphs present in each.
Segoe UI, Roboto and Arial likewise cover Latin Extended-A + Cyrillic
on their platforms. Headings use the same stack (weight 700, navy):
the previous Georgia serif stack does not guarantee ǵ/ń coverage, so
Karakalpak headings mixed faces. A locally hosted subset font was
rejected: it would add weight and a licence to track for no coverage
gain over the system stack.

Scale: body 1rem/1.6; h1 clamp(1.6rem, 4vw, 2.3rem); h2 1.35rem;
h3 1.1rem; lede 1.08rem; small/source 0.86rem. Headings are centred
(owner rule) except card/table headings, which are left-aligned for
scanning. All numerals use `font-variant-numeric: tabular-nums` in
tables, statistics, legends and timelines so columns align.

## Spacing, layout, components

- Spacing scale `--space-1..6`: 0.25 / 0.5 / 0.75 / 1 / 1.5 / 2.5 rem.
- Content width `--max: 68rem`; prose measure 46rem.
- Radius `--radius: 10px` cards/panels, 6px controls; hairline
  `--border`, card shadow only on hover-capable pointers.
- Header: logo mark + title/subtitle, search, language switcher on one
  row; six-item navigation (Home / Explore Atlas / Communities /
  Analysis / Research & Data / About) in a single row on desktop in all
  four languages, with Explore Atlas grouping Regions, Trends,
  Historical districts 1939 and Languages in a dropdown (hover +
  focus-within, links always in the DOM). On mobile a labelled "Menu"
  checkbox toggle (works without JavaScript) opens the same list
  vertically; search stays visible.
- Logo: original inline SVG mark — three ascending arcs over a horizon
  line in navy/teal/turquoise, suggesting layered peoples/territory
  without assigning colours to groups. Also the favicon.
- Map controls: one row at every width (owner rule), proportional
  flex, labels truncate rather than wrap.
- Tables: full-width, sticky first column in scroll regions, numeric
  columns right-aligned tabular, caption carries the meaning (no
  duplicated headings).
- Buttons: primary teal fill/white text, secondary white/navy border;
  minimum height 2.75rem (44px).
- Key-statistics strip, discover cards, timeline (census = filled navy
  marker, administrative estimate = hollow gold marker, always
  labelled), findings cards: white surface, hairline border,
  turquoise or gold top rule.
- Footer: navy ground, white/muted-light text, author + ORCID,
  methodology/citation/licence/corrections/GitHub links, last-verified
  date. The independence notice appears once, in the footer.

## Motion and accessibility

- `prefers-reduced-motion: reduce` disables smooth scrolling and all
  transitions.
- Visible `:focus-visible` outline (3px `--focus`) on every interactive
  element; skip link first; landmarks header/nav/main/footer.
- `forced-colors: active` keeps borders and map strokes on system
  colours.
- Print: navigation, search, filters and map controls hidden; tables
  and charts unclipped.
- No-JS fallback: server-rendered map, legend, ranked table, charts,
  tables, navigation (including dropdown links and mobile menu) and
  language switcher all work; only search, map re-shading and the
  census stepper need JavaScript, each with a stated fallback.

## Phase 2.4–2.6 components (2026-12-26)

- Advanced map (home + Explore Atlas; mini-maps keep share/count
  plus the extended classifications): single-row controls
  (dataset / indicator M01–M08 / group / classification),
  collapsible "Map options" (region search, legend/labels/
  exact-values toggles, CSV/SVG/PNG download), zoom buttons +
  drag pan + ctrl-wheel/pinch + reset + fullscreen (zero-dependency
  SVG viewBox manipulation), Tashkent/Fergana callout, proportional
  circles for counts, diverging palette only for location quotient
  (`#C98A3D #E8DCC0 #E6F2F2 #2E8B8B #102A43`), outer-boundary-only
  region outlines (internal candidate-district rings never drawn).
  Unsupported modes M09–M12 are disabled options with the reason.
- Region panel: side panel on desktop, fixed bottom sheet on
  mobile; facts grid, leading communities, national urban/sex
  context, historical availability, compact source line, full
  profile (with return-to-map state) and compare actions.
- Comparison workspace (`/compare/`): 2–4 regions, one dataset,
  summary cards, grouped bars (region shades from the sequential
  scale, never group colours), composition/diversity/LQ tables,
  national urban/sex context, CSV download, shareable URL.

## Phase 2.10–2.14 components (2026-12-26)

- Language switcher wraps at 320px (never forces horizontal
  scroll) and carries compatible URL state (dataset/group/mode/
  classification/region(s)/year/comparable/rank indicators)
  across languages via `site.js`; parameter values are stable ids,
  identical in every language.
- Key-stats grid uses `minmax(0,1fr)` (two columns under 26rem)
  so values cannot overflow at 320–390px.
- Search results are grouped (regions, communities, indicators,
  1939 districts, census years, publications, pages), ranked
  exact-before-partial, keyboard navigable, minimum 44px rows.
- Research centre: dataset catalogue table, correspondence and
  revision registers, citation generator controls (44px targets,
  full-width output), print stylesheet hides controls and expands
  external URLs.
- Standalone table links and checkboxes meet the WCAG 2.2 AA
  24px target minimum; inline prose links keep the inline
  exception. Map region shapes below that size (Tashkent city)
  have the callout, ranked table and region search as equivalent
  routes.
