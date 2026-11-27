#!/usr/bin/env python3
"""Local QA checks. Usage: python3 tools/qa/check.py   (needs: pip install playwright && playwright install chromium)
Serves the site on localhost, then checks overflow, console errors, images, links, nav, form validation and basic a11y.
Screenshots go to tools/qa/output/ (git-ignored)."""
import http.server, threading, functools, os, re, sys, json
from urllib.parse import urlparse, urljoin
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "tools", "qa", "output"); os.makedirs(OUT, exist_ok=True)
PAGES = ["index.html", "services.html", "about.html", "areas.html", "contact.html", "404.html"]
WIDTHS = [320, 360, 375, 390, 430, 1280]
fails = []; notes = []
def fail(m): fails.append(m); print("FAIL", m)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_port}/"

with sync_playwright() as p:
    b = p.chromium.launch()
    for w in WIDTHS:
        ctx = b.new_context(viewport={"width": w, "height": 800}); pg = ctx.new_page()
        errs = []; bad = []
        pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        for f in PAGES:
            pg.goto(BASE + f, wait_until="networkidle")
            sw = pg.evaluate("document.documentElement.scrollWidth")
            if sw > w: fail(f"{w}px {f}: horizontal overflow (scrollWidth {sw})")
            if f != "404.html" or True:
                imgs = pg.evaluate("[...document.images].filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.src)")
                if imgs: fail(f"{w}px {f}: images failed {imgs}")
            small = pg.evaluate("""[...document.querySelectorAll('a.btn,button,input,select,textarea,.nav a')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<44).map(e=>e.outerHTML.slice(0,60))""")
            if small: fail(f"{w}px {f}: tap targets under 44px high: {small[:3]}")
            if w in (320, 1280): pg.screenshot(path=f"{OUT}/{f[:-5]}-{w}.png", full_page=True)
        # mobile nav toggle
        if w < 768:
            pg.goto(BASE + "index.html"); btn = pg.locator(".nav-btn")
            if pg.locator("#site-nav").is_visible(): fail(f"{w}px: nav should start closed")
            btn.click()
            if not pg.locator("#site-nav").is_visible() or btn.get_attribute("aria-expanded") != "true": fail(f"{w}px: nav did not open")
            pg.keyboard.press("Escape")
            if pg.locator("#site-nav").is_visible(): fail(f"{w}px: Escape did not close nav")
        else:
            pg.goto(BASE + "index.html")
            if not pg.locator("#site-nav").is_visible(): fail(f"{w}px: desktop nav hidden")
        # form
        pg.goto(BASE + "contact.html")
        pg.click("button[type=submit]")
        n = pg.locator(".field.bad").count()
        if n != 5: fail(f"{w}px: empty submit should flag 5 fields, got {n}")
        if pg.evaluate("document.activeElement.id") != "name": fail(f"{w}px: focus should move to first invalid field")
        if pg.locator("#form-result").is_visible(): fail(f"{w}px: result shown on invalid form")
        pg.fill("#name", "Test User"); pg.fill("#email", "nope"); pg.fill("#phone", "12345"); pg.select_option("#service", index=1); pg.fill("#message", "Short")
        pg.click("button[type=submit]")
        if pg.locator(".field.bad").count() != 3: fail(f"{w}px: bad email/phone/message should flag 3, got {pg.locator('.field.bad').count()}")
        pg.fill("#email", "a@b.co.uk"); pg.fill("#phone", "+44 1632 960123"); pg.fill("#message", "Dripping tap in the kitchen")
        pg.click("button[type=submit]")
        if pg.locator(".field.bad").count() != 0: fail(f"{w}px: valid data still flagged")
        txt = pg.locator("#form-result").inner_text() if pg.locator("#form-result").is_visible() else ""
        if "nothing was sent" not in txt.lower(): fail(f"{w}px: honest not-sent message missing")
        if re.search(r"thank|received|we.ll be in touch|sent successfully", txt, re.I): fail(f"{w}px: misleading success wording: {txt}")
        errs = [e for e in errs if "404" not in e or True]
        if errs: fail(f"{w}px: console problems {sorted(set(errs))}")
        bad = [x for x in bad if "404.html" not in x]
        if bad: fail(f"{w}px: HTTP errors {sorted(set(bad))}")
        ctx.close()
    # links + a11y (once, at 390)
    ctx = b.new_context(viewport={"width": 390, "height": 800}); pg = ctx.new_page(); seen = set()
    for f in PAGES[:-1]:
        pg.goto(BASE + f)
        h1 = pg.locator("h1").count()
        if h1 != 1: fail(f"{f}: expected 1 h1, got {h1}")
        if pg.get_attribute("html", "lang") != "en-GB": fail(f"{f}: html lang missing")
        if pg.evaluate("[...document.images].some(i=>!i.hasAttribute('alt'))"): fail(f"{f}: image without alt")
        if pg.evaluate("[...document.querySelectorAll('input,select,textarea')].some(e=>!document.querySelector(`label[for='${e.id}']`))"): fail(f"{f}: form control without label")
        if not pg.locator("main#main").count() or not pg.locator("a.skip").count(): fail(f"{f}: missing main/skip link")
        ids = set(pg.evaluate("[...document.querySelectorAll('[id]')].map(e=>e.id)"))
        for href in pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))"):
            if href.startswith(("tel:", "mailto:")): continue
            u = urlparse(urljoin(BASE + f, href)); key = (u.path, u.fragment)
            if key in seen: continue
            seen.add(key)
            if not os.path.isfile(os.path.join(ROOT, u.path.lstrip("/"))): fail(f"{f}: broken link {href}"); continue
            if u.fragment:
                pg2 = ctx.new_page(); pg2.goto(BASE + u.path.lstrip("/"))
                if not pg2.locator(f"[id='{u.fragment}']").count(): fail(f"{f}: missing anchor {href}")
                pg2.close()
    b.close()
print("\nWidths checked:", WIDTHS, "| pages:", PAGES)
print("RESULT:", "PASS" if not fails else f"{len(fails)} FAIL(S)")
sys.exit(1 if fails else 0)
