# Phase 1 report: Demo Plumbing Co.

Status: Phase 1 complete. Nothing deployed, purchased, registered or connected. No other projects touched.

## 1. Files created

```
demo-plumbing-co/
├── index.html  services.html  about.html  areas.html  contact.html  404.html
├── assets/
│   ├── css/styles.css
│   ├── js/main.js
│   ├── img/pipework.svg  favicon.svg
│   └── fonts/  (3 woff2 files + 2 OFL licence texts)
├── tools/qa/check.py
├── _headers  robots.txt  .gitignore
├── README.md  DEPLOYMENT_GUIDE.md  CLIENT_HANDOVER_DRAFT.md  PROJECT_CHECKLIST.md  PHASE_1_REPORT.md
```

A local git repository exists on `main` with one commit (placeholder author identity; no remote).
Total site weight is about 232 KB including fonts; the largest page is under 6 KB of HTML.

## 2. Website features

- Five pages plus a 404, consistent header and footer, skip link, current-page marker in the nav.
- Mobile menu (button, `aria-expanded`, closes on Escape). Works without JavaScript (menu stays visible).
- Prominent phone actions: header button (desktop), sticky call bar (mobile), hero job card, closing call-to-action bands.
- Services page with six services; a visible template note that gas work may only be listed with a real Gas Safe registration.
- Areas page with an illustrative town list.
- Contact form with name, email, telephone, service required and message; inline error messages, focus moves to the first error.
- Honest placeholders instead of fake proof: the reviews section and qualifications box say plainly that nothing is claimed.
- Demo safeguards: site-wide demo bar, `noindex` on every page, `robots.txt` disallow.
- Design: navy and signal-yellow trade-van palette, Bricolage Grotesque headings with Atkinson Hyperlegible body text (designed for legibility), a pipework illustration, yellow offset-shadow job card as the one memorable element. Motion is limited to one headline entrance, disabled for reduced-motion users.

## 3. Technology choices

| Choice | Reason |
|---|---|
| Plain HTML, CSS and JavaScript | No build step, no dependencies, trivial to hand over and host on Cloudflare Pages |
| Self-hosted fonts (SIL OFL) | No third-party requests, privacy-friendly, fast |
| SVG illustration, no photos | Tiny and sharp at any size. Real client photography replaces it later |
| Repeated header/footer | Avoids a templating tool. Cost: edits touch six files |
| Strict CSP in `_headers` | No inline scripts or styles in the site, so a tight policy is possible |
| Form validation in JS only | Matches the frontend-only requirement; no data leaves the browser |

## 4. Responsive verification results

Run with `python3 tools/qa/check.py` (headless Chromium via Playwright, local server) on all six pages at 320, 360, 375, 390, 430 and 1280px. **Result: PASS, zero failures.**

| Check | Result |
|---|---|
| Horizontal overflow (6 pages x 6 widths) | None |
| Images load (no broken images) | Pass |
| Interactive targets at least 44px high | Pass |
| Mobile menu opens, `aria-expanded` updates, Escape closes (below 768px) | Pass |
| Desktop navigation visible (1280px) | Pass |
| Form: empty submit flags all 5 fields, focus moves to first error | Pass |
| Form: bad email, bad UK phone, short message each flagged | Pass |
| Form: valid input shows "nothing was sent"; no success/"thank you"/"we'll be in touch" wording | Pass |
| Console errors or warnings; HTTP 4xx/5xx on assets | None |
| Internal links and `#anchors` resolve | Pass |
| One `h1` per page, `lang="en-GB"`, alt on images, label on every form control, `main` and skip link | Pass |

I also viewed the 320px and 1280px home page screenshots; layout looked correct. One defect was found and fixed during checking (duplicate call button in the mobile header).

**Not verified (be aware):**
- Only Chromium was tested. No Safari/WebKit, Firefox or real devices.
- No screen reader testing. Colour contrast was reasoned from the palette, not measured with a tool.
- `_headers` is applied by Cloudflare, not by the local test server, so the Content-Security-Policy has not been exercised in a browser. Check the console on the first preview deployment.
- 404 page checked only for layout/loading, not for Cloudflare's own serving behaviour.

## 5. Remaining work

- Owner review of design and copy; revise as needed.
- Real-device and screen-reader checks.
- Contact form back end (later phase). Until then it is frontend-only and says so.
- Real photography, reviews, credentials and legal details apply to real clients only.
- Optional: a short privacy notice page and a sitemap for the real-client template.

## 6. Exact steps required for Phase 2 (GitHub + Cloudflare Pages preview)

Assumption: Phase 2 covers the GitHub repository and Cloudflare Pages Git integration, stopping before custom domain and DNS. Confirm that split.

1. Decide which GitHub account or organisation will own the demo repo, and which Cloudflare account will host it. Confirm that you are happy to use Git integration (Cloudflare says it cannot be switched to Direct Upload later).
2. Create an empty **private** GitHub repository, for example `demo-plumbing-co`. Do not add a README or licence on creation.
3. In this folder run `git remote add origin <repo-url>` and `git push -u origin main`. If you want your own identity on the first commit, run `git commit --amend --reset-author` first (set `user.name` and `user.email`).
4. In Cloudflare: Workers & Pages > Create application > Pages > Connect to Git. Authorise GitHub for this one repository only.
5. Set production branch `main`, framework preset None, build command blank, build output directory `/`, no environment variables. Save and Deploy.
6. Open the `*.pages.dev` URL. Confirm all six pages load, fonts and illustration load, and the browser console shows no CSP violations.
7. Re-run the checks against the live URL by pointing `BASE` in `tools/qa/check.py` at it (or tell me and I will adapt the script).
8. Test preview deployments: create branch `revision-test`, change one headline, push, open a pull request, confirm a preview URL appears and shows the change, then merge and confirm production updates.
9. Confirm the demo is not indexable (view source for `noindex`, load `/robots.txt`).
10. Update `PROJECT_CHECKLIST.md` and stop. Do not add a custom domain, change DNS or implement the form in this phase.

Information I will need from you for Phase 2: the GitHub account/organisation name, whether you want me to prepare commands only or walk through each dashboard screen with you, and which Cloudflare account to use. I will not ask for passwords or tokens.
