# Deployment guide: GitHub + Cloudflare Pages

Reference: https://developers.cloudflare.com/pages/get-started/git-integration/ (checked 27 Nov 2026; Cloudflare's dashboard changes, so confirm labels as you go).

Nothing in this guide has been carried out. No accounts, domains or DNS were touched in Phase 1.

## Decision to make before connecting

Per Cloudflare's docs, a Pages project created through Git integration **cannot be switched to Direct Upload later**. For delivery work we use Git integration deliberately (auto-deploys, preview deployments). Do not pick it by accident for a throwaway test you might want to upload manually.

## 1. GitHub repository

1. Create a **private** repository (suggested name `demo-plumbing-co`) under the account or organisation that will own it for this test.
2. From this folder: `git remote add origin <repo-url>` then `git push -u origin main`. The local repo is already initialised on `main` with one commit.
3. Confirm `.env`, secrets and `tools/qa/output/` are not in the repo (they are git-ignored).

## 2. Cloudflare Pages (Git integration)

Dashboard: **Workers & Pages** > **Create application** > **Pages** > **Connect to Git**.

| Setting | Value |
|---|---|
| Repository | `demo-plumbing-co` |
| Production branch | `main` (you must have pushed it first) |
| Framework preset | None |
| Build command | *(leave blank; no framework)* |
| Build output directory | `/` (project root contains the site). Confirm against Cloudflare's "Static HTML" guide when you get there |
| Root directory | *(leave default)* |
| Environment variables | None |

Then **Save and Deploy**. You get a `*.pages.dev` URL.

Cloudflare's sidebar also links a "Migrate to Workers" guide. If the dashboard steers you to Workers static assets instead of Pages, stop and decide deliberately; the rest of this guide assumes Pages.

## 3. Preview deployments

Every non-production branch gets its own preview URL. Workflow for client revisions: branch (`revision-1`) > push > open pull request > review the preview > merge to `main` > production redeploys.

Preview URLs are public by default. Cloudflare Access policies can restrict them. For real clients, decide this before sharing links.

## 4. Demo safeguards (keep until go-live)

- `noindex, nofollow` meta tag on every page and `Disallow: /` in `robots.txt`, so the demo is not indexed.
- Remove both, plus the demo bar, when launching a real client site. Then add a sitemap and a real `robots.txt`.

## 5. Headers

`_headers` sets a strict Content-Security-Policy (`default-src 'self'`, no inline scripts or styles) and long caching for fonts. When the form submission service is added, update `form-action` and `connect-src` in that policy to allow it, or the browser will block the request.

## 6. Contact form

**Current state: frontend-only.** `assets/js/main.js` validates the fields and, if valid, shows a message saying nothing was sent. There is no endpoint, no storage and no email. The page also carries a visible "Demo form" note above the form.

Later phase options (decide then, do not build now): a Cloudflare Pages Function plus an email API, or a hosted form service. Whichever is chosen: add spam protection, a real success message that only appears after a confirmed server response, an error state, and a privacy notice naming who receives the data.

## 7. Not in Phase 1 (do not start)

Custom domain, DNS changes, HTTPS verification on a custom domain, ownership transfer.
