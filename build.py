#!/usr/bin/env python3
"""Static-site generator for the research-based water-filter buyer guide.
Usage:  python build.py [--base https://USER.github.io/REPO]
Writes the HTML/CSS/sitemap/robots files into this folder. No dependencies."""
import argparse, html, json, re, datetime, pathlib

HERE = pathlib.Path(__file__).parent
RET = "2026-12-08"           # retrieval date for every source below
SITE = "Plain Water Guide"
BANNER = "Research-based: compiled from manufacturer specs and NSF listings; we did not test these products."
DISCLOSURE = ("This site does not currently earn commissions: it has no affiliate links, and no affiliate program has approved us yet. If that changes, links will be labeled and this page updated. "
              "Our picks are based on published specifications and certifications, not hands-on testing.")

# ---------------------------------------------------------------- sources
S = {}
def src(k, title, url, note=""):
    S[k] = dict(title=title, url=url, note=note)

src("nsf_rcc7ak", "NSF listing, NSF/ANSI 58, iSpring RCC7AK family", "https://info.nsf.org/Certified/DWTU/Listings.asp?Standard=058&TradeName=RCC7AK", "Listing shows base RCC7AK claim = TDS Reduction at 21.04 gpd; -BLK/-BN variants list more claims.")
src("ispring_rcc7ak", "iSpring RCC7AK product page (manufacturer)", "https://www.ispringwatersystems.com/product/ispring-6-stage-reverse-osmosis-under-sink-water-filter-system-with-alkaline-remineralization-filter/")
src("ispring_store", "iSpring store listing, RCC7AK and replacement filters", "https://www.ispringfilter.com/index.php?rt=product/product&product_id=%20213", "Shows system $241.99; single cartridges $18.99-$24.99.")
src("twd_rcc7ak", "TapWaterData, iSpring RCC7AK (third party)", "https://www.tapwaterdata.com/filters/brand/ispring/rcc7ak", "Page states price $234.99 as of 2026-08-30.")
src("clearove", "Clearove, RCC7AK filter replacement guide (third party)", "https://clearove.com/ispring-rcc7ak-filter-replacement-guide-2026-schedule-costs-how-to/", "Estimates $80-$100/yr routine cartridges; membrane every 2-3 years.")
src("apec", "APEC ROES-50 product page (manufacturer)", "https://www.apecwater.com/products/roes-50", "Sale price $230.99 listed; 50 GPD at 60 psi, 30 GPD at 50 psi; 4-gal tank; 40-85 psi feed.")
src("waterratings_apec", "WaterRatings, APEC ROES-50 (third party)", "https://waterratings.org/systems/apec-roes-50", "States WQA NSF/ANSI 58 (TDS reduction only) and NSF/ANSI/CAN 372 (lead-free materials).")
src("hd_apec", "Home Depot, APEC ROES-50 listing", "https://www.homedepot.com/p/APEC-Water-Systems-Essence-Premium-Quality-5-Stage-Under-Sink-Reverse-Osmosis-Drinking-Water-Filter-System-ROES-50/206275647", "Dedicated faucet, 4 gal tank, 26 lb.")
src("wellandtap_apec", "Well and Tap, APEC ROES-50 (third party)", "https://wellandtap.com/filters/apec-roes-50/", "Needs a drain: yes; needs power: no.")
src("techgearlab", "TechGearLab, Waterdrop G3P600 review incl. APEC filter costs (third party)", "https://www.techgearlab.com/reviews/kitchen/water-filter/waterdrop-g3p600-reverse-osmosis-system", "Waterdrop: 1-yr filter set (no membrane) $90, RO membrane $110; APEC full filter set $85, stages 1-3 set $30.")
src("waterdrop", "Waterdrop G3P600 product page (manufacturer)", "https://www.waterdropfilter.com/products/remineralization-ro-system-g3p600", "Lists $466.99 (was $566.99) and $439.00 in compare box (sale price; varies) (browser read 2026-12-08); states IAPMO R&T NSF/ANSI 58 (TDS reduction) + 372 (lead-free materials).")
src("hd_waterdrop", "Home Depot, Waterdrop G3P600 bundle listing", "https://www.homedepot.com/p/Waterdrop-G3P600-8-Stage-NSF-Certified-Reverse-Osmosis-Water-Filtration-System-Under-Sink-Water-Filter-Extra-CF-Filter-B-WD-G3P600-CFSET/325393553", "Lists $481.99; 2:1 pure-to-drain; tankless; 600 GPD.")
src("frizz", "Frizzlife PD600-TAM3 product page (manufacturer)", "https://www.frizzlife.com/products/pd600tam3", "Maker wording: 'Testing performed under NSF/ANSI standards 42&53&58'; SGS-tested.")
src("wits", "WitsEngineer, best RO systems (third party)", "https://www.witsengineer.com/water-systems/reviews/best-reverse-osmosis-systems/", "States lab-tested by SGS; no NSF, IAPMO or WQA performance listing found.")
src("filtercost", "FilterCost, Frizzlife PD600-TAM3 (third party)", "https://filtercost.com/ro-systems/frizzlife-pd600", "States 'Not Listed in NSF/WQA/IAPMO Directories'; live price $599.99 on Amazon.")
src("buyorbypass", "BuyOrBypass, Frizzlife review (third party)", "https://buyorbypass.com/frizzlife-review/", "States PD600-TAM3 $399.99 on 2026-12-06; ~$107/yr filters.")
src("twd_frizz", "TapWaterData, Frizzlife PD600-TAM3 (third party)", "https://www.tapwaterdata.com/filters/brand/frizzlife/pd600", "Price $399.99 as of 2026-09-15; filter items $33.99, $85.99 (24 mo), $29.99.")
src("wfp_hm", "WaterFilterPortal, Home Master TMAFC-ERP (third party)", "https://waterfilterportal.com/water-filter/reviews/home-master-tmafc-erp-artesian-reverse-osmosis-review/", "States no system-level NSF/WQA/IAPMO listing; component listings only; list price $419.90; filter set $79.95 (14 Nov 2026).")
src("dwf_hm", "DrinkingWaterFilter, Home Master TMAFC (third party)", "https://www.drinkingwaterfilter.com/reviews/home-master-tmafc/", "States price $392.78; ~1:1 waste ratio with permeate pump (maker); filter set ~$50 on Amazon.")
src("hm_maker", "Home Master undersink systems page (manufacturer)", "https://www.homemasterfilters.com/undersink.html", "TMAFC-ERP: water production 75 GPD, waste to pure ratio 1:1 (maker).")
src("fp_hm", "FilterPicks, Home Master (third party)", "https://filterpicks.com/products/home-master/", "States RO membrane $56 every 3 years.")
src("aquatru", "AquaTru Classic product page (manufacturer)", "https://aquatru.com/products/countertop-reverse-osmosis-water-purifier", "12x14x14 in, ~17 lb, 0.75 gal tank, 120V; certified by IAPMO to NSF standards for 84 contaminants. Filter-subscription box (browser read 2026-12-08, not in static HTML): $79.88 year 1, $127.84 year 2.")
src("aquatru_price", "AquaTru storefront (404 page product module)", "https://aquatru.com/products/aquatru-classic", "Page lists 'AquaTru Classic From $475.00' in its popular-products module.")
src("ctf_aquatru", "CountertopFilter, AquaTru Classic (third party)", "https://www.countertopfilter.com/filters/aquatru-classic/", "Cites AquaTru Performance Data Sheet: NSF/ANSI 42, 53, 58, 401, P473; 2-yr bundle $259.65 (about $130/yr); 54 GPD. P473 appears here but not in the maker's own data sheet or page, so it is third-party only.")
src("springwell", "SpringWell whole-house filter page (manufacturer)", "https://www.springwellwater.com/product/water-filters/whole-house-water-filters/", "Product-line page: '9-20 GPM sizing' across sizes, media 1M gal or 10-year life, sediment filter every 6-9 months. The page has no CF1 spec table or price.")
src("ww_springwell", "WellWaterFiltration, SpringWell CF1 (third party)", "https://wellwaterfiltration.org/products/springwell-cf1/", "States $1,160 (sale) as of Oct 2026 and 9 GPM; no NSF/ANSI certification stated on product page.")
src("tww_springwell", "TapWaterWise, SpringWell CF1 (third party)", "https://tapwaterwise.com/springwell-cf1-review/", "States no CF1 listing found in NSF public listings.")
src("hwl", "TheHomeWaterLab, whole-house replacement costs (third party)", "https://thehomewaterlab.com/guides/whole-house-water-filter-replacement", "~$35/yr SpringWell CF1; $73.98 Aquasana Rhino; $125.99-$251.98 iSpring WGB32B (read Oct 12, 2026).")
src("aq_pds", "Aquasana EQ-600 Performance Data Sheet (manufacturer)", "https://cdn.aquasana.com/assets/EQ-600_Performance_Data.pdf", "Tested under NSF/ANSI 42, chlorine reduction; 600,000 gal, 7.0 gpm, max 100 psi.")
src("aq_install", "Aquasana EQ-600 install instructions (manufacturer)", "http://cdn.aquasana.com/assets/EQ-600_Install.pdf", "'NSF Certified to reduce chlorine'; scale reduction not NSF certified.")
src("pwh_eq", "PureWholeHouse, EQ-600 vs EQ-1000 (third party)", "https://purewholehouse.com/aquasana-eq-600-vs-eq-1000/", "Update 2026-09-30: Aquasana no longer lists EQ-600; price $729-$1,498 (2026-10-15); pre-filters ~$60/yr.")
src("pwh_cost", "PureWholeHouse, whole-house filter cost (third party)", "https://purewholehouse.com/whole-house-water-filter-cost/", "WGB32B $420-$441 (also ~$380 at Home Depot); filter set $114/yr; install est. $300-$700.")
src("hd_wgb32b", "Home Depot, iSpring WGB32B listing", "https://www.homedepot.com/p/ISPRING-3-Stage-Whole-House-Water-Filter-System-Reduces-Sediment-Taste-Odor-and-up-to-99-Chlorine-WGB32B/206470818", "Up to 15 GPM, 1\" NPT, 100,000 gal, filters 'tested by a third party to meet NSF/ANSI standards' (maker wording).")
src("nsf_std", "NSF, NSF/ANSI 42, 53 and 401 standards", "https://www.nsf.org/knowledge-library/nsf-ansi-42-53-and-401-filtration-systems-standards")
src("nsf_consumer", "NSF, standards for water treatment systems", "https://www.nsf.org/consumer-resources/articles/standards-water-treatment-systems")
src("nsf_pdf", "NSF, Drinking Water Treatment Units summary (PDF)", "https://stpsprodwe.blob.core.windows.net/media-blobs/d58c0fca06e0f75930b556c77257eaab.pdf", "Standard 58: TDS reduction required; other claims optional.")
src("nsf_db", "NSF certified Drinking Water Treatment Units search", "https://info.nsf.org/Certified/DWTU/")
src("wfi", "WaterFilterIndex, NSF certification checker (third party)", "https://waterfilterindex.com/nsf-certification-checker/", "Says P473 (2016 PFOA/PFOS protocol) was folded into 53/58; re-verify any P473 badge under current listings.")
src("epa_ccr", "EPA, CCR information for consumers", "https://www.epa.gov/ccr/ccr-information-consumers")
src("epa_wells", "EPA, private drinking water wells", "https://www.epa.gov/privatewells")

# ---------------------------------------------------------------- cost model (inputs are cited ranges)
# (equipment_low, equipment_high, annual_low, annual_high, fixed_extra_5yr, cites)
COST = {
 "ispring":  (235, 242, 80, 100, 0,   "twd_rcc7ak ispring_store clearove"),
 "apec":     (219, 231, 30, 85,  0,   "apec techgearlab"),
 "waterdrop":(439, 567, 90, 90,  220, "waterdrop techgearlab"),
 "frizz":    (400, 600, 107,107, 0,   "buyorbypass twd_frizz filtercost"),
 "homemaster":(393,422, 50, 80,  56,  "dwf_hm wfp_hm fp_hm"),
 "aquatru":  (475, 475, 80, 130, 0,   "aquatru_price ctf_aquatru"),
 "springwell":(1160,1160,35, 80, 0,   "ww_springwell hwl springwell"),
 "eq600":    (729, 1498,60, 74,  0,   "pwh_eq hwl"),
 "wgb32b":   (380, 441, 114,252, 0,   "pwh_cost hwl"),
}
def five_year(k):
    el, eh, al, ah, fx, _ = COST[k]
    lo, hi = el + 5*al + fx, eh + 5*ah + fx
    r = lambda v: int(v/10.0 + 0.5)*10  # half-up to $10
    return r(lo), r(hi)
AVAIL = {"apec": "listed as sold out on 2026-12-08", "frizz": "listed as unavailable on 2026-12-08"}
def availnote(k):
    return f" <small><em>({AVAIL[k]})</em></small>" if k in AVAIL else ""
def plain(a, b):
    return f"${a:,}" if a == b else f"${a:,}-${b:,}"
def rng(a, b):
    return f"about ${a:,} (check current price)" if a == b else f"${a:,}-${b:,}"
ASOF = f"as of {RET}"

# ---------------------------------------------------------------- products (spec text only from cited sources)
PRODUCTS = [
 dict(id="ispring", name="iSpring RCC7AK", kind="Under-sink RO, tank", url="https://www.ispringwatersystems.com/product/ispring-6-stage-reverse-osmosis-under-sink-water-filter-system-with-alkaline-remineralization-filter/",
      cert="NSF/ANSI 58 listing on NSF's database; base RCC7AK listing shows TDS reduction only, the -BLK/-BN variants list additional claims[[nsf_rcc7ak]]",
      flow="75 GPD maker rating[[ispring_rcc7ak]]; NSF-listed daily production 21.04 gpd (base model)[[nsf_rcc7ak]]",
      plumb="Under-sink, separate faucet; 6 stages incl. alkaline remineralization[[ispring_rcc7ak]]",
      life="Cartridges every 6-12 months, membrane every 2-3 years[[ispring_store]]"),
 dict(id="apec", name="APEC ROES-50", kind="Under-sink RO, tank", url="https://www.apecwater.com/products/roes-50",
      cert="WQA-listed to NSF/ANSI 58 for TDS reduction only, and NSF/ANSI/CAN 372 lead-free materials[[waterratings_apec]]",
      flow="50 GPD at 60 psi, 30 GPD at 50 psi; 4-gal tank[[apec]]",
      plumb="Needs a drain, no power needed[[wellandtap_apec]]; 26 lb[[hd_apec]]",
      life="Stages 1-3 set about $30; full set about $85[[techgearlab]]"),
 dict(id="waterdrop", name="Waterdrop G3P600", kind="Under-sink RO, tankless", url="https://www.waterdropfilter.com/products/remineralization-ro-system-g3p600",
      cert="Maker states IAPMO R&amp;T certification to NSF/ANSI 58 (TDS reduction) and 372 (lead-free materials)[[waterdrop]]",
      flow="600 GPD, 2:1 pure-to-drain (maker)[[hd_waterdrop]]",
      plumb="Tankless, drain line and power required[[waterdrop]]",
      life="RO filter up to 24 months; carbon filters 6-12 months[[waterdrop]]"),
 dict(id="frizz", name="Frizzlife PD600-TAM3", kind="Under-sink RO, tankless", url="https://www.frizzlife.com/products/pd600tam3",
      cert="Maker: 'Testing performed under NSF/ANSI standards 42&amp;53&amp;58' by SGS[[frizz]]. A third party found no NSF, IAPMO or WQA performance listing[[wits]][[filtercost]]",
      flow="600 GPD (about 0.41 GPM), 2:1 pure-to-drain (maker)[[wits]]",
      plumb="Tankless, needs an outlet[[wits]]",
      life="Pre-filter 12 mo, RO membrane 24 mo, remineralization 12 mo[[twd_frizz]]"),
 dict(id="homemaster", name="Home Master TMAFC-ERP", kind="Under-sink RO, tank + permeate pump", url="https://www.homemasterfilters.com/undersink.html",
      cert="No system-level NSF/WQA/IAPMO listing found by a third party; NSF lists the maker for components only[[wfp_hm]]",
      flow="75 GPD; 1:1 waste-to-pure ratio (maker claim)[[hm_maker]]",
      plumb="Under-sink, drain line required (RO)[[dwf_hm]]",
      life="Maker: filters need service 'only once a year or 3,000 gallons'[[hm_maker]]; a third party says 2,000-2,500 gal[[wfp_hm]]; membrane separate"),
 dict(id="aquatru", name="AquaTru Classic", kind="Countertop RO", url="https://aquatru.com/products/countertop-reverse-osmosis-water-purifier",
      cert="Maker page says tested and certified by IAPMO to NSF standards to reduce 84 contaminants[[aquatru]]; a third-party summary of the data sheet lists NSF/ANSI 42, 53, 58 and 401[[ctf_aquatru]]. We do not state any P473 claim for this product",
      flow="54 GPD (third-party summary of data sheet)[[ctf_aquatru]]; 0.75 gal tank[[aquatru]]",
      plumb="No plumbing or drain; 12x14x14 in, ~17 lb, 120V[[aquatru]]",
      life="Pre/carbon 6 mo, VOC carbon 12 mo, RO membrane 24 mo[[ctf_aquatru]]"),
]
WHOLE = [
 dict(id="springwell", name="SpringWell CF1", kind="Whole-house carbon/KDF tank", url="https://www.springwellwater.com/product/water-filters/whole-house-water-filters/",
      cert="No NSF/ANSI certification stated on the product page[[ww_springwell]]; no listing found in NSF public listings by a third party[[tww_springwell]]",
      flow="Maker page does not list CF1 specs (it shows '9-20 GPM sizing' for the product line)[[springwell]]; a third party gives 9 GPM for the CF1[[ww_springwell]]",
      life="Media 1M gal or 10-year life, sediment filter every 6-9 months (product-line page)[[springwell]]"),
 dict(id="eq600", name="Aquasana Rhino EQ-600 (retired model)", kind="Whole-house tank, no longer sold per a third party", url="https://www.aquasana.com/",
      cert="Maker data sheet says tested and certified by NSF International to NSF/ANSI 42 for chlorine taste and odor reduction; scale reduction is not NSF certified[[aq_pds]][[aq_install]]. We could not find it in NSF's public database on 2026-12-08",
      flow="7.0 gpm rated, 600,000 gal, max 100 psi[[aq_pds]]",
      life="Replacement tank EQ-600R; a third party reports Aquasana no longer lists the EQ-600 (2026-09-30), so availability may be limited[[pwh_eq]]"),
 dict(id="wgb32b", name="iSpring WGB32B", kind="Whole-house 3-stage cartridge", url="https://www.ispringwatersystems.com/",
      cert="Maker says the filters are 'tested by a third party to meet NSF/ANSI standards'; no system listing is cited[[hd_wgb32b]]",
      flow="Up to 15 GPM, 1\" NPT, 100,000 gal capacity (maker)[[hd_wgb32b]]",
      life="Replacement cartridge sets about every 12 months[[pwh_cost]]"),
]
PBY = {p["id"]: p for p in PRODUCTS + WHOLE}

# ---------------------------------------------------------------- affiliate link map
def load_aff():
    p = HERE / "AFFILIATE-LINKS.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {}
AFF = load_aff()
def buy(pid):
    p = PBY[pid]
    a = (AFF.get(pid) or {}).get("affiliate_url")
    if a:
        return f'<a href="{html.escape(a)}" rel="sponsored nofollow noopener">{p["name"]} at manufacturer</a> <small>(affiliate link)</small>'
    return f'<a href="{html.escape(p["url"])}" rel="noopener">{p["name"]}: manufacturer page</a>'

# ---------------------------------------------------------------- page machinery
PAGES = []  # (slug, title, desc, body_fn, kind)
def page(slug, title, desc, kind="Article"):
    def deco(fn):
        PAGES.append(dict(slug=slug, title=title, desc=desc, fn=fn, kind=kind)); return fn
    return deco

class Ctx:
    def __init__(self): self.order = []
    def ref(self, k):
        if k not in S: raise KeyError(k)
        if k not in self.order: self.order.append(k)
        n = self.order.index(k) + 1
        return f'<sup class="cite"><a href="#s-{k}" title="{html.escape(S[k]["title"])}">[{n}]</a></sup>'
def resolve(text, ctx):
    return re.sub(r"\[\[(\w+)\]\]", lambda m: ctx.ref(m.group(1)), text)

NAV = [("index.html","Home"),("how-to-choose.html","How to choose"),("ro-vs-whole-house-vs-pitcher.html","RO vs whole-house vs pitcher"),
       ("certifications.html","Certifications"),("compare.html","Compare"),("best-for.html","Best for..."),
       ("cost-5-year.html","5-year cost"),("faq.html","FAQ"),("about.html","About / method"),("affiliate-disclosure.html","Disclosure")]

def wrap(pg, body, ctx, base):
    url = base.rstrip("/") + "/" + ("" if pg["slug"] == "index.html" else pg["slug"])
    crumbs = [("Home", base.rstrip("/") + "/")]
    if pg["slug"] != "index.html": crumbs.append((pg["title"], url))
    ld = [{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(crumbs)]}]
    if pg["kind"] == "Article":
        ld.append({"@context":"https://schema.org","@type":"Article","headline":pg["title"],"description":pg["desc"],
                   "datePublished":RET,"dateModified":RET,"mainEntityOfPage":url,
                   "author":{"@type":"Organization","name":SITE},"publisher":{"@type":"Organization","name":SITE}})
    if pg.get("faq"):
        ld.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
            {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub(r"<[^>]+>|\[\[\w+\]\]","",a)}} for q,a in pg["faq"]]})
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h==pg["slug"] else ""}>{t}</a>' for h,t in NAV)
    srcs = "".join(
        f'<li id="s-{k}"><a href="{html.escape(S[k]["url"])}" rel="noopener nofollow">{html.escape(S[k]["title"])}</a>'
        f' <span class="u">{html.escape(S[k]["url"])}</span> <em>Retrieved {RET}.</em>'
        + (f' {html.escape(S[k]["note"])}' if S[k]["note"] else "") + "</li>" for k in ctx.order)
    srcblock = f'<section id="sources"><h2>Sources</h2><p class="note">Every figure above is cited to a source below with the date we retrieved it ({RET}). Any price quoted in a source note is as observed on that page, as of {RET} unless a different date is given, and changes often.</p><ol class="srcs">{srcs}</ol></section>' if ctx.order else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(pg["title"])} | {SITE}</title>
<meta name="description" content="{html.escape(pg["desc"])}">
<link rel="canonical" href="{url}">
<link rel="stylesheet" href="style.css">
{"".join('<script type="application/ld+json">'+json.dumps(x, ensure_ascii=False)+'</script>' for x in ld)}
</head><body>
<div class="banner" role="note"><strong>{BANNER}</strong></div>
<div class="disclosure" role="note">{DISCLOSURE} Links marked (affiliate link) are paid links. <a href="affiliate-disclosure.html">Full disclosure</a></div>
<header><a class="brand" href="index.html">{SITE}</a><nav aria-label="Main">{nav}</nav></header>
<main>
<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a>{"" if pg["slug"]=="index.html" else " &rsaquo; "+html.escape(pg["title"])}</nav>
{body}
{srcblock}
</main>
<footer><p>{BANNER}</p><p>Not medical or legal advice. Not affiliated with NSF, EPA or any manufacturer named. Page last compiled {RET}.</p></footer>
</body></html>"""

# ---------------------------------------------------------------- content
def tbl(head, rows, caption):
    h = "".join(f"<th scope=col>{x}</th>" for x in head)
    r = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="tw"><table><caption>{caption}</caption><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>'

@page("index.html", "Water filter buyer guide: RO, whole-house and certifications compared",
      "Research-based water filter guide: how to read your tap-water report, what NSF/ANSI certifications mean, and spec and 5-year cost comparisons of RO and whole-house systems.")
def home():
    return f"""<h1>Pick a water filter from your tap-water report, not from marketing</h1>
<p class="lead">This guide starts with what is in <em>your</em> water, then maps it to certification claims you can look up, and only then to products. Everything here is compiled from manufacturer spec sheets, NSF's public listing database and public agency pages. We did not test any product.</p>
<ol class="steps">
<li><a href="how-to-choose.html"><strong>Read your water report first.</strong></a> Utilities must send a Consumer Confidence Report each year by July 1.[[epa_ccr]] Private wells are not regulated that way.[[epa_wells]]</li>
<li><a href="certifications.html"><strong>Match the certification to the problem.</strong></a> NSF/ANSI 42 covers aesthetic effects; 53 health effects; 58 reverse osmosis; 401 emerging compounds.[[nsf_std]][[nsf_consumer]]</li>
<li><a href="ro-vs-whole-house-vs-pitcher.html"><strong>Choose the format</strong></a>: pitcher, under-sink or countertop RO, or whole-house.</li>
<li><a href="compare.html"><strong>Compare specs</strong></a> for 6 RO systems and 3 whole-house systems, and see <a href="cost-5-year.html">5-year cost ranges</a>.</li>
</ol>
<h2>Shortcuts</h2>
<ul><li><a href="best-for.html">Best for renters, small kitchens, PFAS concern, lowest 5-year cost</a></li>
<li><a href="faq.html">FAQ</a></li><li><a href="about.html">How this site is made</a></li></ul>
<p class="note">Prices on this site are shown only as ranges {ASOF} and change often. Confirm on the manufacturer page before buying.</p>"""

@page("how-to-choose.html", "How to choose a water filter: start with your water report",
      "A step-by-step way to pick a water filter: read your Consumer Confidence Report or test a private well, then match contaminants to NSF/ANSI certification claims.")
def howto():
    return """<h1>How to choose a water filter</h1>
<h2>Step 1. Get your water report</h2>
<p>On public water, the utility must send a Consumer Confidence Report (CCR) every year by July 1. If you did not get one, call the supplier or use EPA's CCR search tool.[[epa_ccr]] The report lists the water source, regulated contaminants found, and phone numbers for follow-up.[[epa_ccr]]</p>
<p>On a private well, no federal rule requires testing, and the owner is responsible for safe water.[[epa_wells]] Use a certified lab and treat the lab result, not a brochure, as your starting point.</p>
<h2>Step 2. Write down what you actually want to reduce</h2>
<p>Examples of what readers look for in their reports: chlorine taste, lead, PFAS, nitrate, hardness or total dissolved solids (TDS). This site does not tell you what is in your water or that any product will fix it; that comes from your report and the certification text below.</p>
<h2>Step 3. Find the certification that names that contaminant</h2>
<ul>
<li>Taste, odor, chlorine: NSF/ANSI 42 (aesthetic effects).[[nsf_std]]</li>
<li>Health-related contaminants such as lead or VOCs: NSF/ANSI 53 (over 50 claims).[[nsf_std]]</li>
<li>Reverse osmosis systems: NSF/ANSI 58; TDS reduction is required, other claims are optional, so check which are listed.[[nsf_pdf]]</li>
<li>Emerging compounds: NSF/ANSI 401 (up to 15 claims).[[nsf_std]]</li>
</ul>
<p>A certificate is per claim and per model. Search the exact model in NSF's database.[[nsf_db]] See the <a href="certifications.html">certification guide</a>.</p>
<h2>Step 4. Pick the format</h2>
<p>Where you need the water (one tap or the whole house), whether you rent, and how much counter or cabinet space you have decide the format. See <a href="ro-vs-whole-house-vs-pitcher.html">RO vs whole-house vs pitcher</a>.</p>
<h2>Step 5. Add up running cost</h2>
<p>Filters are the recurring cost. See the <a href="cost-5-year.html">5-year cost table</a>.</p>
<h2>Step 6. Re-check the listing before you buy</h2>
<p>Model names are reused for variants. For example, NSF's listing for the iSpring RCC7AK family shows different claims for the base model and the -BLK variant.[[nsf_rcc7ak]]</p>"""

@page("ro-vs-whole-house-vs-pitcher.html", "RO vs whole-house vs pitcher filters explained",
      "Plain comparison of pitcher, under-sink and countertop reverse osmosis, and whole-house filters: where they treat water, what to check, and trade-offs from published specs.")
def explainer():
    rows = [
     ["Pitcher / faucet filter", "One glass at a time", "Typically certified under NSF/ANSI 42 and/or 53 (adsorption/filtration)[[nsf_consumer]]", "No plumbing. Cartridge replacement schedule varies by model; check each data sheet."],
     ["Countertop RO", "One counter", "NSF/ANSI 58 covers RO; the claims listed vary by model[[nsf_pdf]]", "No plumbing or drain on the model compared here[[aquatru]]; fill-and-wait batch tank."],
     ["Under-sink RO", "One dedicated faucet", "NSF/ANSI 58; TDS reduction is the only required claim[[nsf_pdf]]", "Needs a drain connection[[wellandtap_apec]]; some models are tankless and need power[[wits]]."],
     ["Whole-house", "Every tap (point-of-entry)", "NSF/ANSI 42 and 53 apply to point-of-entry systems[[nsf_consumer]]; many systems are not listed (see <a href='compare.html'>compare</a>)", "Plumbed in at the main line; rated in GPM and gallons of media life."],
    ]
    return "<h1>RO vs whole-house vs pitcher</h1><p>These are different jobs. Compare what each format is certified to do, not the marketing name.</p>" + \
      tbl(["Format","Treats","Certification route","Install / practical notes"], rows, "Formats compared (sources in each cell)") + """
<h2>How reverse osmosis works</h2>
<p>NSF describes RO as forcing water through a semi-permeable membrane under pressure, usually with extra filters on either side.[[nsf_consumer]] Systems with a drain send reject water to the drain; makers publish ratios such as 2:1 pure-to-drain for some tankless models.[[hd_waterdrop]]</p>
<h2>What a whole-house filter does and does not cover</h2>
<p>Whole-house filters treat all water entering the home. Their certifications are usually narrower than RO: for example the (retired) Aquasana EQ-600 was, per its maker data sheet, certified for chlorine taste and odor reduction under NSF/ANSI 42, and Aquasana states scale reduction is not part of the NSF certification.[[aq_install]]</p>
<h2>Rule of thumb</h2>
<p>If your report points to a drinking-water concern that only a specific certification covers, choose the format that holds that certification for your exact model. Otherwise choose on space, plumbing and running cost.</p>"""

@page("certifications.html", "NSF/ANSI 42, 53, 58, 401 and P473 certifications explained",
      "What NSF/ANSI 42, 53, 58, 401 and P473 certifications mean, how to look up a model in NSF's public database, and what a certification does not tell you.")
def certs():
    rows = [
     ["NSF/ANSI 42", "Aesthetic effects (non-health): chlorine, taste and odor, particulates and similar[[nsf_std]]", "POU and POE"],
     ["NSF/ANSI 53", "Health effects: over 50 claims, e.g. lead, Cryptosporidium, VOCs, chromium[[nsf_std]]", "POU and POE"],
     ["NSF/ANSI 58", "Reverse osmosis systems. TDS reduction required; other claims (e.g. lead, arsenic, fluoride, nitrate) optional[[nsf_pdf]]", "POU RO"],
     ["NSF/ANSI 401", "Emerging compounds / incidental contaminants: up to 15 claims such as some drugs, herbicides, pesticides[[nsf_std]]", "POU and POE"],
     ["NSF P473", "A PFOA/PFOS protocol. One third-party source says it was folded into 53/58, so verify any P473 badge on the current listing[[wfi]]. We state no P473 claim for any product here", "Varies"],
    ]
    return "<h1>Certification guide: NSF/ANSI 42, 53, 58, 401, P473</h1><p>POU = point-of-use, POE = point-of-entry (whole house).</p>" + \
      tbl(["Standard","What it covers (as published)","Scope"], rows, "Certification standards, summarized from NSF and cited sources") + """
<h2>Read the claim, not the number</h2>
<p>Standard 58 lists TDS reduction as the only required claim, so "NSF 58 certified" alone does not mean a system is certified for any particular contaminant.[[nsf_pdf]] The iSpring RCC7AK family illustrates this: the base RCC7AK entry lists TDS reduction, while -BLK variants list additional claims.[[nsf_rcc7ak]]</p>
<h2>Certified vs "tested to" vs "uses certified parts"</h2>
<ul><li><strong>Listed/certified:</strong> the model appears on a certifier's listing (NSF, IAPMO R&amp;T, WQA) for stated claims.</li>
<li><strong>Tested under the protocol:</strong> wording such as "Testing performed under NSF/ANSI standards 42&amp;53&amp;58" (Frizzlife).[[frizz]] A third party found no performance listing for that model.[[wits]]</li>
<li><strong>Certified components:</strong> NSF lists some makers only for component materials, which is not a contaminant-reduction certification.[[wfp_hm]]</li></ul>
<h2>Check any model yourself</h2>
<p>Use NSF's public search: <a href="https://info.nsf.org/Certified/DWTU/" rel="noopener nofollow">info.nsf.org/Certified/DWTU</a>.[[nsf_db]] Open the exact model and read the claim list.</p>
<p class="note">This page does not claim any product removes any contaminant; it only reports certification text published by the cited sources.</p>"""

def prod_rows(items, whole=False):
    rows = []
    for p in items:
        if whole:
            rows.append([f"<strong>{p['name']}</strong><br><small>{p['kind']}</small><br>{buy(p['id'])}", p["cert"], p["flow"], p["life"], f"{rng(*[COST[p['id']][0],COST[p['id']][1]])} <small>({ASOF})</small>{availnote(p['id'])}[[{COST[p['id']][5].split()[0]}]]"])
        else:
            rows.append([f"<strong>{p['name']}</strong><br><small>{p['kind']}</small><br>{buy(p['id'])}", p["cert"], p["flow"], p["plumb"], p["life"], f"{rng(COST[p['id']][0],COST[p['id']][1])} <small>({ASOF})</small>{availnote(p['id'])}[[{COST[p['id']][5].split()[0]}]]"])
    return rows

@page("compare.html", "Water filter comparison: 6 RO systems and 3 whole-house systems",
      "Spec and certification comparison of six under-sink and countertop RO systems and three whole-house filters, compiled from manufacturer sheets and NSF listings.")
def compare():
    return f"""<h1>Comparison: RO and whole-house systems</h1>
<p>Specs and certification status are as stated by the cited sources on {RET}. Price cells are equipment-only ranges {ASOF}; they vary by retailer and sale. "Not found" means the cited source did not show a listing, not that none exists.</p>
<h2>Under-sink and countertop RO (6)</h2>""" + \
      tbl(["System","Certification status","Output / flow","Plumbing / size","Filter life","Equipment price range"], prod_rows(PRODUCTS), "RO systems compared") + \
      "<h2>Whole-house (3)</h2>" + \
      tbl(["System","Certification status","Flow / capacity","Filter / media life","Equipment price range"], prod_rows(WHOLE, True), "Whole-house systems compared") + \
      """<p class="note">Whole-house installation cost is separate; one third-party estimate for these systems is $300-$700 depending on plumbing.[[pwh_cost]]</p>
<p>Next: <a href="cost-5-year.html">5-year cost</a> or <a href="best-for.html">best for your situation</a>.</p>"""

@page("best-for.html", "Best water filter for renters, small kitchens, PFAS concern and lowest 5-year cost",
      "Research-based picks from our comparison table for renters, small kitchens, PFAS concerns and lowest 5-year cost, with the certification text behind each.")
def bestfor():
    lo = sorted(((five_year(k)[0], five_year(k)[1], k) for k in ("ispring","apec","waterdrop","frizz","homemaster","aquatru")))
    cheapest = PBY[lo[0][2]]["name"]
    return f"""<h1>Best for... (research-based picks)</h1>
<p>These are picks from the nine systems on our <a href="compare.html">comparison page</a>, chosen by stated criteria. They are not test results and not rankings of overall quality.</p>
<h2>Renters: AquaTru Classic</h2>
<p>It is a countertop unit with no plumbing or drain connection, 120V plug-in.[[aquatru]] Under-sink RO systems need a drain connection and installation under the sink, which may need landlord approval.[[wellandtap_apec]] Check your lease.</p>
<p>{buy("aquatru")}</p>
<h2>Small kitchens: tankless under-sink (Waterdrop G3P600 or Frizzlife PD600-TAM3)</h2>
<p>Both are tankless, so there is no storage tank under the sink.[[hd_waterdrop]][[wits]] Waterdrop says its tankless design saves up to 70% of under-sink space (maker claim).[[hd_waterdrop]] Both need an outlet. Only the Waterdrop states a certifier (IAPMO R&amp;T) for NSF/ANSI 58 and 372;[[waterdrop]] the Frizzlife states testing under the protocols and a third party found no listing.[[frizz]][[wits]]</p>
<p>{buy("waterdrop")} &middot; {buy("frizz")} <small><em>(Frizzlife page {AVAIL["frizz"]})</em></small></p>
<h2>PFAS concern: no pick from us</h2>
<p>We do not name a PFAS pick. We could not confirm a PFAS-specific certification claim for any of the nine systems from a certifier listing or maker data sheet. AquaTru's page says it is certified by IAPMO to NSF standards for 84 contaminants, and its data sheet is the place to read the exact PFOA/PFOS claim.[[aquatru]] A third-party summary mentions P473, but we could not find that in the maker's own sheet, so we do not rely on it.[[ctf_aquatru]][[wfi]] Several other makers' pages mention PFAS in marketing text; we do not rely on that either. First, check whether your <a href="how-to-choose.html">water report</a> mentions PFAS.[[epa_ccr]] Then look up the exact model and claim in NSF's database or the certifier's listing.[[nsf_db]]</p>
<h2>Lowest 5-year cost (among the six RO systems): {cheapest}</h2>
<p>On the ranges in our <a href="cost-5-year.html">5-year cost table</a> ({ASOF}), {cheapest} has the lowest low-end and high-end total of the six RO systems (equipment plus filters, excluding installation, water and power). It is certified to NSF/ANSI 58 for TDS reduction only, per a third-party summary of the WQA listing, so it is a fit only if TDS is your concern.[[waterratings_apec]]</p>
<p>{buy("apec")} <small><em>(APEC page {AVAIL["apec"]})</em></small></p>
<h2>What we are not picking</h2>
<p>We do not name a whole-house "best". The three whole-house systems differ mostly in certification: only the Aquasana EQ-600 states an NSF/ANSI 42 certification, and a third party reports it is no longer listed by Aquasana.[[aq_pds]][[pwh_eq]]</p>"""

@page("cost-5-year.html", "5-year cost of water filters: equipment plus filter replacements",
      "Five-year cost ranges for six RO and three whole-house water filters, built from cited equipment prices and filter replacement costs, with the formula shown.")
def cost():
    order = ["apec","ispring","homemaster","waterdrop","frizz","aquatru","springwell","eq600","wgb32b"]
    rows = []
    for k in order:
        p = PBY[k]; el, eh, al, ah, fx, cites = COST[k]; a, b = five_year(k)
        c = "".join(f"[[{x}]]" for x in cites.split())
        rows.append([p["name"] + availnote(k), rng(el, eh), plain(al, ah), plain(fx, fx) if fx else "-", f"<strong>{'approx. ' + plain(a, b)}</strong>", c])
    return f"""<h1>5-year cost table</h1>
<p>Formula: <code>5-year cost = equipment + (annual filters x 5) + fixed extras</code>. Inputs are cited ranges {ASOF}; totals are rounded to $10. Excluded: installation, water used by RO drains, electricity, shipping, tax, sales and coupons.</p>""" + \
      tbl(["System","Equipment ({0})".format(ASOF),"Filters per year","Fixed extras in 5 yr","5-year total","Sources"], rows, "5-year cost ranges (inputs cited; equipment prices change often)") + """
<h2>How to read it</h2>
<ul>
<li>Where the low and high are equal, only one price was found; treat it as a single data point.</li>
<li>Waterdrop extras = two RO membrane replacements ($110 each, third-party price) in 5 years at the maker's 24-month membrane life.[[techgearlab]][[waterdrop]] Home Master extra = one $56 membrane (third party).[[fp_hm]]</li>
<li>The iSpring RCC7AK total excludes the RO membrane (due every 2-3 years[[ispring_store]]); a membrane price was not recorded in our sources.</li>
<li>APEC's high end assumes a full $85 filter set every year, which overstates need if membrane and post-carbon last longer.[[techgearlab]]</li>
<li>Whole-house totals exclude professional installation; one third-party estimate is $300-$700.[[pwh_cost]] Aquasana's EQ-600 tank is rated 6 years, so a replacement tank falls outside this 5-year window.[[aq_pds]]</li>
</ul>
<h2>Do your own</h2>
<p>Copy the formula with your local prices: equipment price + 5 x (yearly filter cost from the manufacturer's replacement page) + any membrane or tank replacement due within five years.</p>"""

FAQ = [
 ("Do you test the filters?", "No. This site is research-based: compiled from manufacturer specs, NSF listings and public pages. We did not test any product."),
 ("Is an NSF/ANSI 58 certified RO system certified to remove everything?", "No. Standard 58 requires TDS reduction; other claims are optional and listed per model, so check the listing for the contaminants you care about. [[nsf_pdf]]"),
 ("Where do I find my water quality report?", "Utilities must send a Consumer Confidence Report by July 1 each year; you can also call your supplier or use EPA's CCR search tool. [[epa_ccr]]"),
 ("I have a private well. Do I need a report?", "Private wells are not federally regulated and the owner is responsible for water safety, so use a lab test. [[epa_wells]]"),
 ("What does NSF/ANSI 42 cover?", "Aesthetic effects such as chlorine, taste and odor. It is not a health-contaminant standard. [[nsf_std]]"),
 ("What does NSF/ANSI 53 cover?", "Health-effect claims, over 50 of them, such as lead, Cryptosporidium, VOCs and chromium. [[nsf_std]]"),
 ("Is 'tested to NSF standards' the same as certified?", "Not necessarily. Certified means the model is on a certifier's listing for specific claims; some makers say only that testing was performed under the protocol or that components are certified. [[wfp_hm]][[frizz]]"),
 ("Are your prices current?", "Prices are shown only as ranges with an as-of date and change often. Confirm on the manufacturer page. See the 5-year cost page for inputs. [[twd_rcc7ak]]"),
 ("Do you earn money from links?", "Not at present: there are no affiliate links and no program has approved us yet. If we add them, they will be labeled '(affiliate link)' and cost you nothing extra. See the disclosure page."),
 ("Why are some well-known brands missing?", "We cover nine systems, chosen for having public spec sheets and listings we could cite. Missing brands are not judged good or bad."),
]
@page("faq.html", "Water filter FAQ: certifications, reports, costs", "Answers on NSF certifications, water reports, private wells, pricing and how this research-based site works.", kind="FAQ")
def faq():
    out = "<h1>FAQ</h1>" + "".join(f"<h2>{q}</h2><p>{a}</p>" for q, a in FAQ)
    return out
PAGES[-1]["faq"] = FAQ

@page("about.html", "About and method: how this water filter guide is built",
      "How the guide is compiled from manufacturer specs, NSF listings and public pages, how prices and certifications are handled, and its limits.")
def about():
    return f"""<h1>About and method</h1>
<h2>What this is</h2>
<p>A research-based buyer guide. We read manufacturer spec sheets, NSF's public listings and public agency pages, then compile them. We did not test, handle or measure any product, and nothing here is a lab result.</p>
<h2>Method</h2>
<ol><li>Pick systems with public spec sheets we can cite (6 RO, 3 whole-house).</li>
<li>Record each spec, certification statement and price with the source URL and the date we retrieved it ({RET}). Citations appear inline as [n] and in each page's Sources list.</li>
<li>Where a manufacturer and a third party differ, we say so and prefer the certifier's listing.</li>
<li>Show prices only as ranges with an as-of date.</li>
<li>Report certification text as published; make no contaminant-removal or health claims beyond it.</li></ol>
<h2>Limits</h2>
<ul><li>Several figures come from third-party aggregator sites, labeled as such in Sources. Aggregators can be wrong; check the manufacturer and NSF/IAPMO/WQA listing.</li>
<li>Listings and prices change. Re-check before buying.</li>
<li>This is not medical, plumbing or legal advice.</li></ul>
<h2>AI assistance</h2>
<p>Drafted with AI assistance; every figure checked against the cited source by a human reviewer on 2026-12-08. Prices change, so check the maker.</p>
<h2>Money</h2>
<p>The site has no affiliate links today and may add some later; see the <a href="affiliate-disclosure.html">disclosure</a>. No ads, no paid placements, no manufacturer has reviewed or paid for these pages.</p>"""

@page("affiliate-disclosure.html", "Affiliate disclosure", "Whether this site earns affiliate commissions, and how paid links would be labeled.", kind="Article")
def disclosure():
    return f"""<h1>Affiliate disclosure</h1>
<p><strong>{DISCLOSURE}</strong></p>
<h2>How links are labeled</h2>
<ul><li>Paid links carry rel="sponsored nofollow" and the label "(affiliate link)" next to the button.</li>
<li>Links without that label go to the manufacturer's page and earn us nothing.</li></ul>
<h2>Current status</h2>
<p>As of {RET}, no affiliate program has approved us and the site earns nothing from clicks. Product links are plain manufacturer or retailer links. If affiliate links are added later they will be labeled as above.</p>
<h2>Independence</h2>
<p>Commission rates do not decide which systems appear. Products are compared on cited specs and certifications. We did not test any product and no manufacturer paid for placement.</p>"""

# ---------------------------------------------------------------- css
CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1b2430;background:#fff}
a{color:#0b5cad}.banner{background:#12324f;color:#fff;padding:.5rem 1rem;font-size:.9rem}
.disclosure{background:#fff6dd;border-bottom:1px solid #e6d28f;padding:.5rem 1rem;font-size:.9rem}
header{padding:.75rem 1rem;border-bottom:1px solid #dde3ea}.brand{font-weight:700;font-size:1.2rem;text-decoration:none;color:#12324f}
nav[aria-label=Main]{display:flex;flex-wrap:wrap;gap:.25rem .9rem;margin-top:.4rem;font-size:.9rem}nav a[aria-current]{font-weight:700;color:#12324f}
main{max-width:62rem;margin:0 auto;padding:1rem}h1{font-size:1.7rem;line-height:1.25}h2{margin-top:1.8rem;font-size:1.25rem}
.crumbs{font-size:.85rem;color:#555}.lead{font-size:1.1rem}.note{background:#eef4fa;padding:.6rem .8rem;border-left:4px solid #0b5cad}
.tw{overflow-x:auto;margin:1rem 0}table{border-collapse:collapse;width:100%;min-width:42rem;font-size:.88rem}
caption{text-align:left;font-weight:600;padding:.3rem 0}th,td{border:1px solid #d3dbe4;padding:.45rem .55rem;vertical-align:top;text-align:left}th{background:#eef2f6}
sup.cite{font-size:.7em}.srcs{font-size:.8rem;padding-left:1.2rem}.srcs .u{color:#667;word-break:break-all}
footer{max-width:62rem;margin:2rem auto;padding:1rem;border-top:1px solid #dde3ea;font-size:.85rem;color:#556}
code{background:#f1f3f5;padding:.1rem .3rem}small{color:#445}
@media(min-width:48rem){body{font-size:17px}h1{font-size:2.1rem}}"""

# ---------------------------------------------------------------- build
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--base", default="https://eugenelim9.github.io/water-filter-guide")
    base = ap.parse_args().base
    for pg in PAGES:
        ctx = Ctx(); raw = pg["fn"](); body = resolve(raw, ctx)
        if pg.get("faq"):
            pass
        (HERE / pg["slug"]).write_text(wrap(pg, body, ctx, base), encoding="utf-8")
    (HERE / "style.css").write_text(CSS, encoding="utf-8")
    urls = [base.rstrip("/") + "/" + ("" if p["slug"] == "index.html" else p["slug"]) for p in PAGES]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"  <url><loc>{u}</loc><lastmod>{RET}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    (HERE / "sitemap.xml").write_text(sm, encoding="utf-8")
    (HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base.rstrip('/')}/sitemap.xml\n", encoding="utf-8")
    (HERE / ".nojekyll").write_text("", encoding="utf-8")
    # affiliate TODO map (only created if missing; never overwrites edits)
    ap_path = HERE / "AFFILIATE-LINKS.json"
    if not ap_path.exists():
        m = {p["id"]: {"name": p["name"], "plain_url": p["url"], "affiliate_url": None, "program": "TODO: apply, see ../APPLY-LIST.md", "status": "TODO"} for p in PRODUCTS + WHOLE}
        ap_path.write_text(json.dumps(m, indent=2), encoding="utf-8")
    print(f"built {len(PAGES)} pages, base={base}")
if __name__ == "__main__":
    main()
