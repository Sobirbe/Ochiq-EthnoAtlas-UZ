# Deploying EthnoAtlas UZ to GitHub Pages — guide for Sobir

> **Update (2026-12-28):** the site is deployed and live; the
> pre-deploy gate below is historical. Demoscope Weekly editor
> Kirill Vladimirovich Reshetnikov confirmed on 2026-12-28 that
> the historical tables are published under an open licence and
> republication is welcome with links to the source pages (no
> specific licence name stated). See
> `reports/demoscope_permission_granted_2026-12-28.md`.

Repository: https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ
Site source: `website/` (zero-dependency static HTML/CSS, generated HTML
committed, relative links throughout — see `website/README.md`).
Expected URL once deployed:
**https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/**
(the path is the repository name, case included).

Nothing here has been deployed yet. Deployment is your decision and, for
the workflow file, your click: the Muse GitHub App cannot create or edit
files under `.github/workflows/`.

## Pre-deploy gate — decide this first

The current skeleton publishes a small set of **cited 1926/1939 national
shares** derived from Demoscope Weekly tables (shares + denominators only,
no counts, no bulk tables; `website/README.md` data policy). Bulk
Demoscope republication is not documented as permitted and a permission
request is drafted but not sent
(`reports/demoscope_permission_request_draft.md`). Deploying makes those
cited shares public. Before deploying, choose one:

- **(a)** deploy as-is, treating the handful of attributed shares as
  ordinary scholarly citation; or
- **(b)** wait for Demoscope's reply; or
- **(c)** deploy with the 1926/1939 shares stripped (site rebuild needed —
  ask Muse, do not hand-edit generated HTML).

NSC 2026 figures on the site are CC BY 4.0 with attribution + link to
www.stat.uz (`DATA_SOURCES.md` tranche 9) — keep that attribution intact.

## Why the obvious route does not work

GitHub Pages "Deploy from a branch" can serve only two folders: the
repository root `/` or `/docs`. There is no option to serve an arbitrary
subfolder, so **`website/` cannot be selected directly**. The feasible
routes:

| Route | How | Verdict |
|---|---|---|
| **1. GitHub Actions workflow (recommended)** | A workflow uploads `website/` as the Pages artifact and deploys it. | Least friction long-term: no duplicated copy, deploys automatically on every push touching `website/`, serves exactly the committed HTML. One-time cost: you paste the workflow file yourself (App limitation). |
| 2. Copy site into `docs/` | Duplicate `website/` contents into `docs/`, Settings → Pages → branch `main`, folder `/docs`. | Works without a workflow, but creates a second copy that drifts from `website/` on every rebuild, and `docs/` already holds project documents (`data_dictionary.md`, `website_information_architecture.md`) that would be published too. Not recommended. |
| 3. `gh-pages` branch | A separate branch whose root is the contents of `website/`; Settings → Pages → branch `gh-pages`, folder `/`. | Works, no workflow, but every site update needs a manual/scripted sync of that branch — same drift risk as route 2, plus an extra branch to keep straight. Fallback only. |
| 4. Move site to repository root | `index.html` etc. at top level, serve `/`. | Pollutes the research repository root and mixes site files with project documents. Not recommended. |

Route 1 also bypasses Jekyll entirely (the artifact is served as-is), so
no `.nojekyll` file is needed. Routes 2–3 run Jekyll unless an empty
`.nojekyll` file sits in the served folder.

Note: route 1 uploads everything under `website/`, including `scripts/`,
`tests/`, `locales/` and `README.md`. These become publicly downloadable
(they are already in the public repository, so nothing new is exposed),
but say the word if you want the artifact trimmed to publishable files
only.

## Route 1 step by step (recommended)

### Step 1 — set the Pages source (your clicks, ~1 minute)

1. Open https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ → **Settings**
   (top tab of the repository).
2. Left sidebar, under "Code and automation": **Pages**.
3. Under "Build and deployment" → **Source**: choose **GitHub Actions**.
   (Do not choose "Deploy from a branch" — see the folder restriction
   above.)
4. Leave "Custom domain" empty for now (see below).

Do this before step 2, otherwise the first workflow run fails at the
deploy step because Pages is not yet configured for Actions (fixable by
re-running the workflow after setting the source, but avoid the noise).

### Step 2 — create the workflow file (your clicks, ~2 minutes)

The exact content is committed in the repository as
`.github/workflows/pages.yml.example` (the `.example` suffix keeps it
inert). Create the real file from it:

1. In the repository, **Add file → Create new file**.
2. In the filename box type `.github/workflows/pages.yml` (typing the
   slashes creates the folders).
3. Paste the YAML below (identical to `pages.yml.example`).
4. **Commit changes…** → commit directly to `main` with a message like
   `Add GitHub Pages deployment workflow`.

Alternatively, from a local clone: `cp .github/workflows/pages.yml.example
.github/workflows/pages.yml`, commit, push. Either way it must be you —
the Muse GitHub App is blocked from workflow files.

```yaml
name: Deploy EthnoAtlas UZ website to GitHub Pages

on:
  push:
    branches: [main]
    paths:
      - "website/**"
      - ".github/workflows/pages.yml"
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Check out repository
        uses: actions/checkout@v4

      - name: Run site checks
        run: python3 website/tests/check_site.py

      - name: Configure GitHub Pages
        uses: actions/configure-pages@v5

      - name: Upload website/ as the Pages artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: website

      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

What it does, and deliberate choices:

- Triggers on pushes to `main` that touch `website/**` (plus manual
  **Run workflow** via `workflow_dispatch` in the Actions tab). Unrelated
  commits do not redeploy.
- **No build step.** Generated HTML is committed, so CI deploys exactly
  what was reviewed. (`website/scripts/build.py` can rebuild from the
  committed `data/published_aggregates.json`, but running it in CI would
  add a failure mode for no benefit.)
- Runs `website/tests/check_site.py` first (current count printed by the checker; includes a node JS execution smoke test);
  if checks fail, nothing deploys.
- `permissions` are the minimum Pages deployment needs; `concurrency`
  prevents two deploys racing.

### Step 3 — watch the first deploy

1. Repository → **Actions** tab → the "Deploy EthnoAtlas UZ website to
   GitHub Pages" run started by your workflow commit.
2. Wait for the green tick (typically 1–2 minutes). The run summary shows
   the deployed URL.
3. Settings → Pages now shows "Your site is live at
   https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/".

A merged commit is not a live site: always confirm the Actions run
succeeded and then open the live URL (the verification checklist below).

## Custom domain (optional, not authorised to buy)

No domain purchase is authorised; the `github.io` URL is fine for launch.
If you later own a domain: Settings → Pages → **Custom domain** → enter
it → **Save**; at your DNS provider add a `CNAME` record pointing the
subdomain (e.g. `www` or `ethnoatlas`) to `sobirbe.github.io`; wait for
the DNS check to pass, then tick **Enforce HTTPS** once the certificate
is issued. Note the site uses relative links, so it works unchanged under
a custom domain root or the `github.io` sub-path.

## Post-deploy verification checklist

Open the live site (not the repository files) and check:

- [ ] Home page loads at https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/
      and shows the 2026 headline, coverage notice and independence
      labelling.
- [ ] Every section loads: `/atlas/`, `/communities/` + a group profile,
      `/regions/` + a region profile, `/trends/`, `/languages/`,
      `/research/`, `/about/` — no 404s, CSS applied, charts render.
- [ ] Sub-path links work (navigation from a nested page, e.g.
      `/regions/{unit}/` back to home) — relative links should make this
      automatic; verify on the live host, not only locally.
- [ ] Attribution intact: NSC 2026 figures credited with link to
      www.stat.uz (CC BY 4.0); 1926/1939 shares carry their Demoscope
      Weekly source line, denominator and territory warning.
- [ ] **No bulk Demoscope data**: no republic/district count tables, no
      downloadable derived CSVs beyond the published-aggregates bundle
      already in `website/downloads/`; the only Demoscope-derived numbers
      are the cited shares covered by the pre-deploy gate decision above.
- [ ] Missing groups read as "not separately published", never as zero;
      Tatars/Koreans in 2026 shown as inside "Other" (truncation), not 0.
- [ ] Language line shows Uzbek/Russian as not yet available and renders
      no unreviewed stub text; no Karakalpak text invented.
- [ ] Mobile viewport: navigation, tables and charts usable; light/dark
      both legible.
- [ ] Download bundle from `/research/` downloads and matches the figures
      on the pages.
- [ ] Actions run for the deployed commit is green; note the commit SHA
      that is live.

## Rollback / taking the site down

- **Bad content deployed:** revert the offending commit on `main`
  (GitHub: open the commit → **Revert**, or `git revert` locally and
  push). The revert touches `website/**`, so the workflow redeploys the
  previous state automatically. Verify the new Actions run and the live
  URL afterwards.
- **Deploy failing:** the previous deployment stays live; read the failed
  step in the Actions log (site checks failing means fix `website/`, not
  the workflow). Re-run via Actions → the workflow → **Run workflow**
  once fixed.
- **Take the site offline entirely:** Settings → Pages → **Unpublish
  site**. Deleting the workflow file alone does **not** unpublish — it
  only stops future deploys. Republishing afterwards means re-setting
  Source to GitHub Actions and re-running the workflow.
- **Stop auto-deploys but keep the site up:** delete or disable the
  workflow (Actions tab → workflow → `…` → **Disable workflow**).

## After launch

- Every later push to `main` touching `website/**` redeploys; Muse
  batches such pushes and reports the live URL + commit only after the
  Actions run succeeds and the live page is checked.
- Demoscope open licence confirmed 2026-12-28 (see update note at
  the top): derived tables go through the normal build/check
  pipeline with attribution and links to the source pages.

## Critical-review update (26 December 2026)

The live workflow (`.github/workflows/pages.yml`, created by Sobir)
still uploads the whole `website/` tree, including build scripts,
tests and locale dictionaries. The updated
`.github/workflows/pages.yml.example` stages a publishable allowlist
(HTML + assets/data/downloads + sitemap/robots/404) into `_site/`
and uploads that instead. Applying it requires Sobir to paste the
two changed steps into the live workflow file (the Muse GitHub App
cannot edit workflow files): replace the "Upload website/ as the
Pages artifact" step with the "Stage publishable allowlist" step
plus "Upload staged site as the Pages artifact" step from the
example, keeping everything else unchanged.
