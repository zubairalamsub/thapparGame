# Deploying the TOEFL Prep site

This folder is a complete static website. There is no build step and no backend:

| Page | What it is |
|---|---|
| `index.html` | The guide reader — renders the `.md` guides in the browser |
| `drill.html` | The Complete the Words drill — runs entirely in the browser |
| `assets/` | Styles, the reader script, and the C-test engine (`ctest.js`) |
| `texts/` | Passages the drill uses |
| `*.md` | The guides themselves, fetched by the reader |

Visitors' miss logs are stored in **their own browser** (`localStorage`). Nothing is sent
anywhere, so there is nothing to host but files.

---

## Option 1 — Cloudflare Pages (recommended)

This matches how `3d-technology-bd` is already deployed, and Wrangler is already installed
on this machine.

**First time:**

```powershell
npx wrangler login
```

That opens your browser to approve access to your Cloudflare account. Then, from this
folder:

```powershell
npx wrangler pages project create toefl-prep --production-branch main
npx wrangler pages deploy
```

`wrangler.toml` in this folder supplies the project name and tells Wrangler to publish this
folder as-is.

**Live site: https://toefl-prep-5s2.pages.dev** — the project is already created, so you only
need the update command below. (`toefl-prep.pages.dev` was taken, so Cloudflare added the
`-5s2` suffix.)

**Every update after that:**

```powershell
npx wrangler pages deploy
```

> A Wrangler deploy uploads **everything in this folder**, committed or not. That's why
> the command-line drill keeps its miss log in your home folder
> (`~/.toefl-prep/miss-log.csv`) instead of here. If you export drills with
> `python ctest.py html`, the `ctest-*.html` files land in this folder and will be
> published too — harmless, but delete them if you don't want them online.

---

## Option 2 — Vercel

Vercel deploys from GitHub, so **commit and push this folder first** — only committed
files are published.

1. Go to **vercel.com → Add New → Project** and import the `thapparGame` repository.
2. Set **Root Directory** to `toefl-prep`.
3. Set **Framework Preset** to **Other**. Leave the build command empty.
4. Deploy.

`vercel.json` in this folder pins the framework to "none". After the first deploy, every
push to `main` redeploys automatically.

---

## Previewing locally

Browsers block the reader's `fetch()` on `file://` pages, so opening `index.html` by
double-clicking will show an error. Serve the folder instead:

```powershell
python -m http.server 8777
```

Then open http://localhost:8777. (In the Claude desktop app this is also the
`toefl-ctest` preview server.)

---

## Things to know before you publish

- **The site is public.** Anyone with the URL can read the guides and use the drill.
  That's the point, but it means nothing personal should live in this folder.
- **The guide reader loads one script from a CDN** — `marked` from jsDelivr, to render
  Markdown. Everything else is served from your own deployment.
- **Each visitor's miss log stays on their device.** It can be exported as CSV from the
  drill page, and cleared there too. Clearing site data in the browser also deletes it.
