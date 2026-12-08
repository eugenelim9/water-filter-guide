#!/usr/bin/env python3
"""Checks the built site against the hard rules. Exit 1 on any failure."""
import re, json, pathlib, sys
H = pathlib.Path(__file__).parent
BAN = "Research-based: compiled from manufacturer specs and NSF listings; we did not test these products."
DIS = "This site does not currently earn commissions: it has no affiliate links, and no affiliate program has approved us yet. If that changes, links will be labeled and this page updated. Our picks are based on published specifications and certifications, not hands-on testing."
pages = sorted(H.glob("*.html")); fails = []
def f(m): fails.append(m); print("FAIL", m)
if not 8 <= len(pages) <= 10: f(f"page count {len(pages)}")
for p in pages:
    t = p.read_text(encoding="utf-8"); n = p.name
    body = re.sub(r"<script.*?</script>", "", t, flags=re.S)
    if BAN not in t.split("<main>")[0]: f(f"{n}: banner missing at top")
    if DIS.replace("'", "&#x27;") not in t and DIS not in t: f(f"{n}: disclosure missing")
    if t.find("class=\"disclosure\"") > t.find("<main>"): f(f"{n}: disclosure not above content")
    if f'rel="canonical"' not in t: f(f"{n}: canonical missing")
    if re.search(r"we tested|we tried|in our lab|our testing|our tests|hands-on test(ed)? (these|the)", body, re.I): f(f"{n}: forbidden 'we tested' phrasing")
    if re.search(r"aggregateRating|\"Review\"|\"Product\"|ratingValue", t): f(f"{n}: forbidden schema")
    types = set()
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, flags=re.S):
        try: j = json.loads(blk)
        except Exception as e: f(f"{n}: bad JSON-LD {e}"); continue
        types.add(j["@type"])
    if not types <= {"Article","FAQPage","BreadcrumbList"}: f(f"{n}: schema types {types}")
    if "BreadcrumbList" not in types: f(f"{n}: no breadcrumb")
    main_only = body.split('<section id="sources">')[0]
    if "$" in main_only and "as of 2026-12-08" not in main_only: f(f"{n}: $ without as-of date")
    # every cite ref resolves to a source with URL + retrieved
    refs = set(re.findall(r'href="#(s-\w+)"', body)); ids = set(re.findall(r'<li id="(s-\w+)"', body))
    if refs - ids: f(f"{n}: unresolved cites {refs-ids}")
    if ids and len(re.findall(r"Retrieved 2026-12-08", body)) != len(ids): f(f"{n}: source missing retrieval date")
    for m in re.finditer(r'<a href="([^"#:]+\.html)"', body):
        if not (H / m.group(1)).exists(): f(f"{n}: broken link {m.group(1)}")
    for m in re.finditer(r'<a [^>]*rel="sponsored[^>]*>', t):
        if "nofollow" not in m.group(0): f(f"{n}: sponsored w/o nofollow")
    if n == "about.html" and "AI assistance" not in t: f("about: AI note missing")
    if n != "affiliate-disclosure.html" and n != "about.html" and n != "faq.html" and n != "index.html" and "Sources" not in t: f(f"{n}: no sources list")
    # spec-ish cells (GPD|GPM|NSF/ANSI) need a cite in the same <td>
    for td in re.findall(r"<td>(.*?)</td>", body, flags=re.S):
        if len(re.sub("<[^>]+>","",td))>25 and re.search(r"\d+ ?(GPD|GPM|gpm|gal)|NSF/ANSI \d", td) and 'class="cite"' not in td: f(f"{n}: uncited table cell: {re.sub('<[^>]+>','',td)[:60]}")
sm = (H/"sitemap.xml").read_text(); 
if sm.count("<loc>") != len(pages): f("sitemap count")
if "Sitemap:" not in (H/"robots.txt").read_text(): f("robots sitemap")
aff = json.loads((H/"AFFILIATE-LINKS.json").read_text())
if not aff or any(v["affiliate_url"] for v in aff.values()) : print("note: some affiliate_url set")
# ---- structural + regression checks (interrogator t_7a3b2a3b)
allt = {q.name: q.read_text(encoding="utf-8") for q in list(H.glob("*.html")) + [H/"sitemap.xml", H/"robots.txt"]}
for n, t in allt.items():
    if "YOUR-GITHUB-USER" in t: f(f"{n}: placeholder base URL YOUR-GITHUB-USER left in output")
    if re.search(r"(maker|AquaTru)[^.<]{0,60}(certified|states)[^.<]{0,80}P473", t): f(f"{n}: AquaTru P473 claim attributed to maker")
    for bad in ("25-80 psi", "20-100 psi", "1-3 bathrooms", "2,000-2,500 gal;"):
        if bad in t and not n.endswith(".xml"): f(f"{n}: removed/unsupported claim back: {bad}")
if "about.html" in allt and "pending" not in allt["about.html"]: print("note: about.html no longer says human check is pending (flip only after interrogator re-check passes)")
for n in ("compare.html", "cost-5-year.html"):
    for k, w in (("ROES-50", "sold out on 2026-12-08"), ("Frizzlife", "unavailable on 2026-12-08")):
        if w not in allt.get(n, ""): f(f"{n}: missing availability note '{w}'")

# ---- live source check: fetch each cited URL, assert the quoted figure/phrase appears.
# (phrases, soft). soft=True means the page is JS-rendered/blocked for plain fetch; a miss is only a warning.
CHECKS = {
 "hm_maker": (["once a year or 3,000 gallons", "Water Waste Pure Water Ratio 1:1"], False),
 "apec": (["$230.99", "50 GPD"], False),
 "frizz": (["$399.99", "Unavailable", "42&53&58"], False),
 "springwell": (["9–20 GPM sizing", "1M gallons or 10-year media life", "every 6–9 months"], False),
 "ww_springwell": (["$1,160", "9 GPM"], False),
 "ctf_aquatru": (["P473", "42, 53, 58, 401", "$259.65"], False),
 "aquatru": (["certified by IAPMO to NSF standards to reduce 84 contaminants", "$79.88", "$127.84"], True),
 "waterdrop": (["$466.99", "$566.99", "$439"], True),
 "pwh_eq": (["no longer lists the EQ-600"], False),
 "epa_ccr": (["by July 1"], False),
 "twd_rcc7ak": (["$234.99"], False), "buyorbypass": (["$399.99"], False),
 "waterratings_apec": (["lead-free materials"], False), "ispring_store": (["241.99"], False),
 "nsf_rcc7ak": (["21.04"], False), "twd_frizz": (["$399.99"], False),
 "techgearlab": (["$90", "$110"], False), "pwh_cost": (["$441", "$300"], False),
 "hwl": (["$35", "$73.98"], False), "dwf_hm": (["$392.78"], False), "fp_hm": (["$56"], False),
 "wfi": (["P473"], False), "ispring_rcc7ak": (["75 GPD"], False),
}
warns = []
def live():
    import urllib.request, html as _h
    sys.path.insert(0, str(H)); import build
    for k, (phrases, soft) in CHECKS.items():
        u = build.S[k]["url"]
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}), timeout=25)
            raw = r.read().decode("utf-8", "ignore")
        except Exception as e:
            warns.append(f"{k}: fetch failed ({str(e)[:50]}); not verified"); continue
        txt = re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style).*?</>", "", raw, flags=re.S)))).lower()
        for ph in phrases:
            if ph.lower() not in txt:
                (warns if soft else fails).append(f"{k}: '{ph}' not found at {u}" + (" (JS-rendered; confirm in a browser)" if soft else ""))
                if not soft: print("FAIL", fails[-1])
if "--offline" not in sys.argv: live()
for w in warns: print("WARN", w)
print(f"{len(pages)} pages checked, {len(fails)} failures, {len(warns)} warnings"); sys.exit(1 if fails else 0)
