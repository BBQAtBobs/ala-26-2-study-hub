"""Phone + desktop layout check for the Study Hub. Run before every push.

    python3 build/ui_check.py            # all screens, all sizes
    python3 build/ui_check.py --quick    # one phone size, dark only

It serves the site locally, opens every screen at common phone widths (and one
desktop size) in both themes, saves screenshots to build/ui/, and fails if it
finds layout problems a person would notice on a phone:

  * the page scrolls sideways
  * text or buttons cut off at the screen edge (outside a scrolling strip)
  * a label clipped inside its own box (scrollWidth > clientWidth)
  * header pieces or nav buttons overlapping each other
  * a one-line control whose label wrapped onto two lines
  * labels jammed against their button edge, nav labels packed together
  * tap targets smaller than 32 px (warning only; listed, doesn't fail)
  * JavaScript errors
  * a quiz that won't start, or can't be played to the results screen (plays every
    quiz, then Review my misses, then the Missing step drill)
  * the header not being a solid, full-width bar pinned to the top (iOS 26 fades
    the top of the home-screen app without it)
  * the app not opening with no signal after one visit

Exit code 1 when anything is found. Always look at the screenshots too: this
catches the mechanical problems, not whether it looks good.
"""
import asyncio, json, os, subprocess, sys, time
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "ui")
PORT = 8791
QUICK = "--quick" in sys.argv

PHONES = [(360, 780), (375, 812), (393, 852), (430, 932)]
DESKTOP = [(1440, 900)]
if QUICK:
    PHONES = [(393, 852)]; DESKTOP = []

# (name, how to get there)
SCREENS = [
    ("map", {"hash": ""}),
    ("study", {"tab": "study"}),
    ("skills", {"hash": "#skills"}),
    ("skill-sheet", {"hash": "#skills/8-3"}),
    ("skill-timer", {"hash": "#skills/1-4", "click": ".sktmb", "wait": 1200}),  # stopwatch running
    ("directory", {"hash": "#directory"}),
    ("files", {"hash": "#files"}),
    ("drive", {"page": "drive.html"}),
    ("drive-demo", {"page": "drive.html", "click": "#demoBtn", "wait": 6000}),  # the live driving map, not just the start screen
]

SEED = {"pin:73": {"r": 0, "d": 1}, "fleet:truck": {"r": 1, "d": 1}, "area:campbell|0": {"r": 0, "d": 1}, "sk:8-3#1": {"r": 0, "d": 1}}
SCREENS += [
    ("quiz", {"tab": "study", "click": "[data-stab=quiz]"}),
    ("quiz-setup", {"tab": "study", "clicks": ["[data-stab=quiz]", "[data-game=pin]"]}),
    ("quiz-review", {"tab": "study", "clicks": ["[data-stab=quiz]", "[data-act=review]"]}),
    ("station", {"hash": "#station-73"}),
]

PROBE = r"""
() => {
  const W = innerWidth, out = [];
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05 && r.bottom > 0 && r.top < innerHeight; };
  const scrollsX = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const s = getComputedStyle(p); if (/(auto|scroll)/.test(s.overflowX) && p.scrollWidth > p.clientWidth + 1) return true;
      if (s.position === 'fixed' && /(hidden|clip)/.test(s.overflowX)) return false; } return false; };
  const inHiddenOverflow = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const s = getComputedStyle(p); if (/(hidden|clip)/.test(s.overflowX)) { const r = p.getBoundingClientRect(), e = el.getBoundingClientRect();
        if (e.right > r.right + 1 || e.left < r.left - 1) return p; } } return null; };
  const name = el => { let n = el.tagName.toLowerCase(); if (el.id) n += '#' + el.id; const c = (el.className && el.className.baseVal === undefined) ? String(el.className).trim().split(/\s+/).slice(0,2).join('.') : '';
    if (c) n += '.' + c; const t = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g,' ').slice(0, 40); return t ? `${n} "${t}"` : n; };

  if (document.documentElement.scrollWidth > W + 1) out.push({k: 'page-scrolls-sideways', m: `page is ${document.documentElement.scrollWidth}px wide on a ${W}px screen`});

  const ctrls = [...document.querySelectorAll('button, a, input, select, [role=button], [role=tab]')].filter(vis);
  const texty = [...document.querySelectorAll('body *')].filter(el => vis(el) && [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()));

  for (const el of new Set([...ctrls, ...texty])) {
    if (el.closest('#map, .leaflet-pane, .tiles, svg, [aria-hidden=true], .sr, .attr')) continue;
    const r = el.getBoundingClientRect();
    if ((r.right > W + 1 || r.left < -1) && !scrollsX(el)) out.push({k: 'off-screen', m: `${name(el)} runs off the ${r.left < -1 ? 'left' : 'right'} edge (${Math.round(r.left)}..${Math.round(r.right)} of ${W})`});
    else { const p = inHiddenOverflow(el); if (p && !scrollsX(el)) out.push({k: 'cut-off', m: `${name(el)} is cut off by ${name(p).split(' ')[0]}`}); }
    const s = getComputedStyle(el);
    if (s.textOverflow !== 'ellipsis' && /(hidden|clip)/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 2 && el.tagName !== 'INPUT')
      out.push({k: 'clipped-label', m: `${name(el)} text is wider than its box (${el.scrollWidth} > ${el.clientWidth})`});
  }

  // one-line controls that wrapped, and labels jammed against their button edges
  const lines = el => { const s = getComputedStyle(el); const lh = parseFloat(s.lineHeight) || parseFloat(s.fontSize) * 1.25;
    const inner = el.clientHeight - parseFloat(s.paddingTop) - parseFloat(s.paddingBottom); return Math.max(1, Math.round(inner / lh)); };
  const textBox = el => { const r = document.createRange(); r.selectNodeContents(el); const rs = [...r.getClientRects()].filter(x => x.width > 1);
    if (!rs.length) return null; return {l: Math.min(...rs.map(x => x.left)), r: Math.max(...rs.map(x => x.right)), t: Math.min(...rs.map(x => x.top)), b: Math.max(...rs.map(x => x.bottom))}; };
  for (const el of ctrls) {
    if (!el.matches('button, [role=tab]') || el.closest('.sklist, .skit, .drow, .tile, .card, .opt, .choice, #map')) continue;
    const txt = (el.innerText || '').trim(); if (!txt || txt.length > 28) continue;
    const s = getComputedStyle(el), lh = parseFloat(s.lineHeight) || parseFloat(s.fontSize) * 1.25;
    const tb = textBox(el); if (!tb) continue;
    if (tb.b - tb.t > lh * 1.7 && !/\n/.test(txt)) out.push({k: 'wrapped-label', m: `${name(el)} label wraps onto two or more lines`});
    const r = el.getBoundingClientRect();
    if (r.width > 24 && (tb.l - r.left < 5 || r.right - tb.r < 5) && parseFloat(s.borderRadius) >= 0 && s.backgroundColor !== 'rgba(0, 0, 0, 0)')
      out.push({k: 'cramped', m: `${name(el)} label is jammed against its edge (${Math.round(tb.l - r.left)}px / ${Math.round(r.right - tb.r)}px)`});
  }
  // header: everything on one tidy line per element, nothing cramped
  for (const el of [...document.querySelectorAll('.bar *')].filter(vis)) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const s = getComputedStyle(el), lh = parseFloat(s.lineHeight) || parseFloat(s.fontSize) * 1.25, tb = textBox(el);
    if (tb && tb.b - tb.t > lh * 1.7) out.push({k: 'wrapped-label', m: `header text ${name(el)} wraps onto two or more lines`});
  }
  { const tabs = [...document.querySelectorAll('#tabs button')].filter(vis);
    for (let i = 1; i < tabs.length; i++) { const a = textBox(tabs[i-1]), b = textBox(tabs[i]);
      if (a && b && b.l - a.r < 14) out.push({k: 'cramped', m: `nav labels "${tabs[i-1].innerText.trim()}" and "${tabs[i].innerText.trim()}" are only ${Math.round(b.l - a.r)}px apart`}); } }

  // header + nav overlap
  const groups = [document.querySelectorAll('.bar > *, .bar .brand > *, .bar .tools > *'), document.querySelectorAll('#tabs button')];
  for (const g of groups) { const els = [...g].filter(vis);
    for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) {
      if (els[i].contains(els[j]) || els[j].contains(els[i])) continue;
      const a = els[i].getBoundingClientRect(), b = els[j].getBoundingClientRect();
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ox > 1 && oy > 1) out.push({k: 'overlap', m: `${name(els[i])} overlaps ${name(els[j])}`});
    } }

  // tap targets
  if (matchMedia('(pointer:coarse)').matches) for (const el of ctrls) {
    if (el.closest('p, li p, .txt, .sksrc, .dnote, .attr, .leaflet-control-attribution')) continue;
    const r = el.getBoundingClientRect(); if (el.tagName === 'A' && getComputedStyle(el).display === 'inline') continue;
    if (r.width < 32 || r.height < 32) out.push({k: 'small-tap', m: `${name(el)} is ${Math.round(r.width)}x${Math.round(r.height)}px`});
  }
  const seen = new Set(); return out.filter(x => { const key = x.k + x.m; if (seen.has(key)) return false; seen.add(key); return true; });
}
"""

async def answer(pg):
    """One question: answer it (first choice, a tap on the map, or Check), then Next."""
    if await pg.query_selector("[data-ch]:not([disabled])"): await pg.click("[data-ch='0']")
    elif await pg.query_selector("#fchk"): await pg.click("#fchk")
    else: await pg.touchscreen.tap(180, 330)
    await pg.wait_for_selector("[data-act=next]", timeout=4000); await pg.wait_for_timeout(250)
    await pg.click("[data-act=next]"); await pg.wait_for_timeout(450)

async def play(b, errs):
    ctx = await b.new_context(viewport={"width": 393, "height": 852}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers="block")
    await ctx.route("**/*posthog.com/**", lambda r: r.abort())
    pg = await ctx.new_page(); where = ["start"]
    pg.on("pageerror", lambda e: errs.append(f"playing {where[0]}: {e}"))
    base = f"http://localhost:{PORT}/index.html"
    await pg.goto(base + "#study"); await pg.wait_for_selector("[data-stab=quiz]")
    await pg.click("[data-stab=quiz]"); await pg.wait_for_timeout(300)
    games = await pg.eval_on_selector_all("[data-game]", "els => els.map(e => e.dataset.game)")
    if len(games) < 7: errs.append(f"only {len(games)} quizzes on the Quiz tab")
    for g in games:
        where[0] = g
        try:
            await pg.click(f"[data-game={g}]"); await pg.click("[data-count='5']"); await pg.click("[data-act=start]"); await pg.wait_for_timeout(600)
            for _ in range(5): await answer(pg)
            await pg.wait_for_selector("[data-act=again]", timeout=3000)
            if g == games[0]: await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(OUT, "393_dark_quiz-done.png"))
            await pg.click("[data-act=studyhome]"); await pg.wait_for_timeout(300)
        except Exception as e:
            errs.append(f"quiz '{g}' can't be played: {str(e).splitlines()[0]}")
            await pg.goto(base + "?r=" + g + "#study"); await pg.wait_for_selector(f"[data-game]")
    where[0] = "review"
    try:
        n0 = await pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('fa-review')||'{}')).length")
        if not n0: errs.append("wrong answers aren't landing on the review list")
        await pg.click("[data-act=review]"); await pg.wait_for_timeout(600)
        for _ in range(12):
            if await pg.query_selector(".final"): break
            await answer(pg)
        await pg.wait_for_selector(".final", timeout=3000); await pg.wait_for_timeout(900)
        await pg.screenshot(path=os.path.join(OUT, "393_dark_review-done.png"))
    except Exception as e: errs.append(f"Review my misses can't be played: {str(e).splitlines()[0]}")
    where[0] = "missing step"
    try:
        await pg.goto(base + "?s=1#skills/8-3"); await pg.click("[data-skv=drill]")
        for _ in range(4):
            await pg.click("[data-skd='0']"); await pg.wait_for_selector("[data-sk=dnext]", timeout=3000); await pg.click("[data-sk=dnext]")
        await pg.click("[data-skd='1']"); await pg.wait_for_timeout(700)
        await pg.screenshot(path=os.path.join(OUT, "393_dark_drill-done.png"))
        if await pg.query_selector("[data-sk=drev]"): await pg.click("[data-sk=drev]"); await pg.wait_for_selector("[data-skd]:not([disabled])", timeout=3000)
        else: errs.append("missed skill steps aren't landing on the review list")
    except Exception as e: errs.append(f"Missing step drill can't be played: {str(e).splitlines()[0]}")
    top = await pg.evaluate("""() => {let e=document.elementFromPoint(innerWidth/2,4);while(e&&!/fixed|sticky/.test(getComputedStyle(e).position))e=e.parentElement;
      if(!e)return 'nothing pinned at the top';const s=getComputedStyle(e),r=e.getBoundingClientRect();
      return r.width<innerWidth-1?'top bar is not full width':/rgba\\(.*, 0(\\.\\d+)?\\)/.test(s.backgroundColor)?'top bar is see-through':s.backdropFilter&&s.backdropFilter!=='none'?'top bar has a backdrop-filter':''}""")
    if top: errs.append("iPhone home-screen header: " + top)
    await ctx.close()

async def offline(b, errs):
    ctx = await b.new_context(viewport={"width": 393, "height": 852}, is_mobile=True, has_touch=True)
    pg = await ctx.new_page(); await pg.goto(f"http://localhost:{PORT}/index.html"); await pg.wait_for_timeout(9000)
    await pg.close(); await ctx.set_offline(True); pg = await ctx.new_page()
    for h, sel in [("", ".ovh, [data-pt]"), ("#town-campbell", ".facts"), ("#skills/8-3", ".skst")]:
        try: await pg.goto(f"http://localhost:{PORT}/index.html?o={len(h)}{h}"); await pg.wait_for_selector(sel, timeout=8000)
        except Exception as e: errs.append(f"offline: '{h or 'map'}' didn't open: {str(e).splitlines()[0]}")
    n = await pg.evaluate("""async()=>{let n=0;for(const k of await caches.keys())for(const r of await (await caches.open(k)).keys())if(/images\\/stations/.test(r.url))n++;return n}""")
    if n < 10: errs.append(f"offline: only {n} station photos saved")
    await ctx.close()

async def main():
    os.makedirs(OUT, exist_ok=True)
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT)], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    report, errs = {}, []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
            for (w, h) in PHONES + DESKTOP:
                phone = w < 761
                for theme in (["dark"] if QUICK else ["dark", "light"]):
                    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                              is_mobile=phone, has_touch=phone, service_workers="block")
                    await ctx.add_init_script(f"try{{localStorage.setItem('fa-theme','{theme}');localStorage.setItem('fa-seen-study','1');localStorage.setItem('fa-review',{json.dumps(json.dumps(SEED))})}}catch(e){{}}")
                    for scr, how in SCREENS:
                        pg = await ctx.new_page()
                        pg.on("pageerror", lambda e, s=scr: errs.append(f"{s}: {e}"))
                        url = f"http://localhost:{PORT}/{how.get('page', 'index.html')}{how.get('hash', '')}"
                        await pg.goto(url); await pg.wait_for_timeout(1400)
                        if "tab" in how:
                            await pg.click(f"#tabs button[data-mode={how['tab']}]"); await pg.wait_for_timeout(700)
                        for c in how.get("clicks", []):
                            await pg.click(c); await pg.wait_for_timeout(800)
                        if "click" in how:
                            await pg.click(how["click"]); await pg.wait_for_timeout(how.get("wait", 700))
                        found = await pg.evaluate(PROBE)
                        if not phone: found = [f for f in found if f["k"] != "small-tap"]
                        key = f"{w}x{h} {theme} {scr}"
                        if found: report[key] = found
                        await pg.screenshot(path=os.path.join(OUT, f"{w}_{theme}_{scr}.png"))
                        await pg.close()
                    await ctx.close()
            await play(b, errs)
            await offline(b, errs)
            await b.close()
    finally:
        srv.terminate()

    with open(os.path.join(OUT, "report.json"), "w") as f: json.dump({"issues": report, "errors": errs}, f, indent=1)
    blocking = {k: [x for x in v if x["k"] != "small-tap"] for k, v in report.items()}
    blocking = {k: v for k, v in blocking.items() if v}
    warn = sorted({x['m'] for v in report.values() for x in v if x['k'] == 'small-tap'})
    for k, v in blocking.items():
        print(f"\n== {k}")
        for x in v: print(f"  [{x['k']}] {x['m']}")
    if warn: print("\nSmall tap targets (warning, fix if it's a real button):\n  " + "\n  ".join(warn))
    if errs: print("\nJS errors:\n  " + "\n  ".join(sorted(set(errs))))
    n = sum(len(v) for v in blocking.values())
    print(f"\n{'FAIL' if (n or errs) else 'PASS'}: {n} layout problems, {len(report)} screen/size combos flagged, {len(set(errs))} JS errors. Screenshots in build/ui/")
    sys.exit(1 if (n or errs) else 0)

asyncio.run(main())
