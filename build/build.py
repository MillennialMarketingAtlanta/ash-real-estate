"""Builds the ASH Real Estate static site from shared partials.
Run: python3 build/build.py   (writes the .html files into the site root)
Every output page is plain HTML, so the site deploys to GitHub Pages as-is."""
import pathlib, html
import datetime as _dt, hashlib as _hl

OUT = pathlib.Path(__file__).resolve().parent.parent

PHONE = "(334) 246-1646"
PHONE_TEL = "+13342461646"
EMAIL = "info@ashrealestatehome.com"
ADDRESS = ["326 N. College Street", "Auburn, AL 36830"]
SITE = "https://ashrealestatehome.com"
GA_ID = "GTM-NXGV4LXR"   # Google tag ID from Google Analytics. Empty = no tracking code.
UPDATED = "November 20, 2026"

NAV = [("search.html", "Search Properties"), ("services.html", "Services"), ("agents.html", "Our Agents"), ("about.html", "About"), ("contact.html", "Contact")]

COMMUNITY_SITES = {
    "Dawson Corner": "https://dawsoncorner.com/",
    "Swann's Bridge": "https://swannsbridgeauburn.com/",
    "Dickson Place": "https://alexanderscotthomes.com/dickson-place/",
}

# Featured listings: pulled from each community's available-homes page on Nov 20, 2026.
# Replace with the IDX featured-listings widget once connected.
LISTINGS = [
    ("listing-3541-dickson-place-dr.jpg", "$499,895", "3541 Dickson Place Drive", "Opelika", "Dickson Place", ["4 beds", "4 baths", "2,741 sq ft"], "https://alexanderscotthomes.com/properties/listing/LeeCountyAL/179381/Opelika/3541-DICKSON-PLACE-Drive"),
    ("listing-3053-dawson-corner-ln.jpg", "$555,300", "3053 Dawson Corner Lane", "Auburn", "Dawson Corner", ["4 beds", "4 baths", "2,096 sq ft"], "https://dawsoncorner.com/properties/listing/LeeCountyAL/179414/Auburn/3053-DAWSON-CORNER-Lane"),
    ("listing-315-tundra-swann-ln.jpg", "$472,900", "315 Tundra Swann Lane", "Auburn", "Swann's Bridge", ["3 beds", "2 baths", "1,803 sq ft"], "https://swannsbridgeauburn.com/properties/listing/LeeCountyAL/181466/Auburn/315-TUNDRA-SWANN-Lane"),
    ("listing-1503-baxter-blvd.jpg", "$449,890", "1503 Baxter Boulevard", "Opelika", "Dickson Place", ["3 beds", "4 baths", "1,870 sq ft"], "https://alexanderscotthomes.com/properties/listing/LeeCountyAL/181700/Opelika/1503-BAXTER-Boulevard"),
    ("listing-2004-dawson-corner-loop.jpg", "$517,300", "2004 Dawson Corner Loop", "Auburn", "Dawson Corner", ["3 beds", "3 baths", "1,767 sq ft"], "https://dawsoncorner.com/properties/listing/LeeCountyAL/181729/Auburn/2004-DAWSON-CORNER-Loop"),
    ("listing-513-whooper-ln.jpg", "$474,600", "513 Whooper Lane", "Auburn", "Swann's Bridge", ["3 beds", "2 baths", "1,800 sq ft"], "https://swannsbridgeauburn.com/properties/listing/LeeCountyAL/179401/Auburn/513-WHOOPER-Lane"),
]

# Resale placeholders until the IDX feed is connected.
RESALE = [
    ("resale-1.jpg", "$685,000", "Street Address", "Auburn", "Single-Family Home", ["4 beds", "3.5 baths", "3,120 sq ft"], "search.html"),
    ("resale-2.jpg", "$549,000", "Street Address", "Opelika", "Single-Family Home", ["4 beds", "3 baths", "2,640 sq ft"], "search.html"),
    ("resale-3.jpg", "$825,000", "Street Address", "Auburn", "Single-Family Home", ["5 beds", "4.5 baths", "3,980 sq ft"], "search.html"),
    ("resale-4.jpg", "$415,000", "Street Address", "Opelika", "Townhome", ["3 beds", "2.5 baths", "1,940 sq ft"], "search.html"),
    ("resale-5.jpg", "$472,500", "Street Address", "Auburn", "Single-Family Home", ["3 beds", "2 baths", "2,210 sq ft"], "search.html"),
]

# From the agents' business cards.
AGENTS = [
    ("Kelly Hiett", "Real Estate Agent", "(251) 303-3442", "+12513033442", "khiett@ashrealestatehome.com"),
    ("Leisa Lee", "Real Estate Agent", "(334) 430-5561", "+13344305561", "llee@ashrealestatehome.com"),
    ("Brad Roberson", "Real Estate Agent", "(256) 318-4781", "+12563184781", "broberson@ashrealestatehome.com"),
    ("Mary Taber", "Real Estate Agent", "(334) 787-0801", "+13347870801", "mtaber@ashrealestatehome.com"),
    ("Laurie Woodham", "Real Estate Agent", "(334) 707-7817", "+13347077817", "lwoodham@ashrealestatehome.com"),
]

COMMUNITIES = [
    ("community-dawson-corner.jpg", "Dawson Corner", "Auburn", "A gated 55+ community of villas with a clubhouse, resort-style pool, pickleball and a dog park."),
    ("community-swanns-bridge.jpg", "Swann's Bridge", "Auburn", "Townhomes and single-family homes with a clubhouse, pool and outdoor fireplace, and lawn care included."),
    ("community-dickson-place.jpg", "Dickson Place", "Opelika", "Townhomes and single-family homes near the Opelika Sportsplex, with lawn care included and amenities planned."),
]


# Descriptive alt text for photos that carry no caption of their own (SEO and screen readers).
ALT = {
    "header-about.jpg": "A brick home entry with a wood front door and a lantern",
    "header-agents.jpg": "A kitchen island with stools and a vase of greenery",
    "header-contact.jpg": "A round dining table and upholstered chairs beside tall windows",
    "header-search.jpg": "Navy double front doors framed by a lantern and a boxwood urn",
    "header-services.jpg": "Two chairs and a side table on a covered front porch",
    "services-buying.jpg": "A table lamp and magnolia stems on a side table",
    "services-renting.jpg": "A round wood table with woven chairs beside a window",
    "services-selling.jpg": "A linen sofa with a navy pillow and a knit throw",
    "area-auburn.jpg": "Brick storefronts along a shaded downtown sidewalk",
    "area-opelika.jpg": "A historic brick downtown with flower planters along the sidewalk",
    "area-county.jpg": "A pasture with a white fence and tall pines at sunrise",
}


def ph(file, note, ar=None, dark=False, alt="", eager=False):
    style = f' style="--ar:{ar}"' if ar else ""
    cls = "ph dark" if dark else "ph"
    alt = alt or ALT.get(file, "")
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<figure class="{cls}"{style}><img src="images/{file}" alt="{html.escape(alt)}" {load}>'
            '</figure>')


def header(active):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="ASH Real Estate home">{'<img class="logo-light" src="img/ash-logo-ivory.svg" alt="ASH Real Estate" width="120" height="49"><img class="logo-dark" src="img/ash-logo-navy.svg" alt="" width="120" height="49">' if active == "index.html" else '<img src="img/ash-logo-navy.svg" alt="ASH Real Estate" width="120" height="49">'}</a>
    <div class="hdr-right">
      <a class="btn hdr-cta" href="contact.html">Let&rsquo;s Connect</a>
      <button class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><span></span><span></span></button>
    </div>
    <nav class="nav" id="site-nav" aria-label="Main"><a href="index.html"{" aria-current=page" if active == "index.html" else ""}>Home</a>{links}<a class="btn" href="contact.html">Let&rsquo;s Connect</a></nav>
  </div>
  <div class="nav-scrim" aria-hidden="true"></div>
</header>'''


# ---------------------------------------------------------------- IDX BROKER LINKS
IDX = "https://search.ashrealestatehome.com/idx"
IDX_RES = IDX + "/results/listings?idxID=e279&pt=1"
IDX_LINKS = {
    "auburn": IDX_RES + "&ccz=city&city[]=2007&srt=newest",
    "opelika": IDX_RES + "&ccz=city&city[]=34561&srt=newest",
    "lee-county": IDX_RES + "&ccz=county&county[]=1408&srt=newest",
    "new-construction": IDX_RES + "&a_subdivision[]=DAWSON+CORNER+VILLAS&a_subdivision[]=DICKSON+PLACE&a_subdivision[]=SWANN%27S+BRIDGE&srt=newest",
    "map": IDX_RES + "&ccz=county&county[]=1408&a_propStatus[]=Active&srt=newest",  # map of active homes (the IDX map search page cannot default to Active)
    "advanced": IDX + "/search/advanced",
    "address": IDX + "/search/address",
    "listing-id": IDX + "/search/listingid",
}

# Search page areas: key -> (chip label, page heading, Showcase grid widget id, full IDX results)
SEARCH_AREAS = [
    ("all", "All Lee County", "Homes for Sale in Lee County", 15683, IDX_LINKS["lee-county"]),
    ("auburn", "Auburn", "Homes for Sale in Auburn", 15684, IDX_LINKS["auburn"]),
    ("opelika", "Opelika", "Homes for Sale in Opelika", 15685, IDX_LINKS["opelika"]),
    ("new-construction", "New Construction", "New Construction Homes", 15686, IDX_LINKS["new-construction"]),
]
def search_url(key):
    return "/search" + ("" if key == "all" else "?area=" + key) + "#results"

_ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSET_V = _hl.md5((_ROOT/'css/site.css').read_bytes() + (_ROOT/'js/site.js').read_bytes()).hexdigest()[:8]

FOOTER = f'''<footer class="site-footer on-navy">
  <div class="wrap">
    <div class="top">
      <div>
        <a class="brand" href="index.html" aria-label="ASH Real Estate home"><img src="img/ash-logo-ivory.svg" alt="ASH Real Estate" width="156" height="64"></a>
        <p>An independently owned real estate brokerage rooted in Auburn, Alabama, offering thoughtful representation and local expertise throughout Auburn, Opelika and the greater Lee County area.</p>
      </div>
      <div><h2 class="ft-h">Explore</h2><ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)}</ul></div>
      <div><h2 class="ft-h">Services</h2><ul>
        <li><a href="services.html#buying">Buying</a></li>
        <li><a href="services.html#selling">Selling</a></li>
        <li><a href="services.html#leasing">Leasing</a></li>
        <li><a href="services.html#new-construction">New Construction</a></li>
      </ul></div>
      <div><h2 class="ft-h">Office</h2><ul>
        <li>{ADDRESS[0]}<br>{ADDRESS[1]}</li>
        <li><a href="tel:{PHONE_TEL}">{PHONE}</a></li>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul></div>
    </div>
    <div class="legal">
      <p>&copy; <span data-year>2026</span> ASH Real Estate. All rights reserved. <a href="privacy.html">Privacy Policy</a>.</p>
      <p class="eho">Equal Housing Opportunity</p>
      <!--MLS-->
      <p class="mls-note">© {_dt.date.today().year} Lee County MLS RETS (LCMLS-RETS). All rights reserved. The data relating to real estate for sale on this website comes in part from the Internet Data Exchange Program of LCMLS-RETS. Real estate listings held by IDX Brokerage firms other than ASH Real Estate are marked with the Internet Data Exchange logo or the Internet Data Exchange thumbnail logo and detailed information about them includes the name of the listing Brokers. Information provided is deemed reliable but not guaranteed.</p>
      <!--/MLS-->
    </div>
  </div>
</footer>'''


# Opening logo animation (homepage only). Plays once per browser session and never
# for visitors who ask for reduced motion. Without JavaScript the overlay never shows.
INTRO_HEAD = '<script>(function(){var seen=false;try{seen=!!sessionStorage.getItem("ashIntro")}catch(e){}if(!seen&&!(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches))document.documentElement.classList.add("intro-on")})()</script>\n'
INTRO = '<div class="ash-intro" aria-hidden="true"><img src="img/ash-logo-ivory.svg" alt="" width="320" height="131" fetchpriority="high"></div>\n'


def ga_tag():
    if not GA_ID:
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtm.js?id={GA_ID}"></script>\n'
            '<script>\n  window.dataLayer = window.dataLayer || [];\n  function gtag(){dataLayer.push(arguments);}\n  gtag(\'js\', new Date());\n</script>\n')


ORG_ID = f"{SITE}/#organization"
ORG = {
    "@type": "RealEstateAgent", "@id": ORG_ID, "name": "ASH Real Estate", "url": f"{SITE}/",
    "logo": f"{SITE}/img/icon-512.png", "image": f"{SITE}/images/og-image.jpg",
    "description": "An independently owned real estate brokerage rooted in Auburn, Alabama, offering thoughtful representation and local expertise throughout Auburn, Opelika and the greater Lee County area.",
    "telephone": "+1-334-246-1646", "email": EMAIL,
    "address": {"@type": "PostalAddress", "streetAddress": ADDRESS[0], "addressLocality": "Auburn",
                "addressRegion": "AL", "postalCode": "36830", "addressCountry": "US"},
    "areaServed": [{"@type": "City", "name": "Auburn, Alabama"}, {"@type": "City", "name": "Opelika, Alabama"},
                   {"@type": "City", "name": "Smiths Station, Alabama"}, {"@type": "AdministrativeArea", "name": "Lee County, Alabama"}],
    "knowsAbout": ["Home buying", "Home selling", "Residential leasing", "New construction homes"],
    # Add the brokerage's social and directory profile URLs here as they go live (Google Business Profile, Facebook, Instagram).
    "sameAs": [],
}
CRUMB_NAMES = {"search.html": "Search Properties", "services.html": "Services", "agents.html": "Our Agents",
               "about.html": "About", "contact.html": "Contact", "privacy.html": "Privacy Policy"}


def schema(file):
    import json
    graph = [dict(ORG, **({} if ORG["sameAs"] else {"sameAs": None}))]
    graph[0] = {k: v for k, v in graph[0].items() if v is not None}
    if file == "index.html":
        graph.append({"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "ASH Real Estate", "publisher": {"@id": ORG_ID}})
    if file in CRUMB_NAMES:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": CRUMB_NAMES[file], "item": f"{SITE}/{file[:-5]}"}]})
    if file == "agents.html":
        for name, role, phone, tel, email in AGENTS:
            slug = f"agent-{name.split()[0].lower()}-{name.split()[-1].lower()}.jpg"
            graph.append({"@type": "Person", "name": name, "jobTitle": role, "telephone": tel, "email": email,
                          "image": f"{SITE}/images/{slug}", "worksFor": {"@id": ORG_ID}})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + '</script>\n'


def page(file, title, desc, active, body, noindex=False):
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
{ga_tag()}<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ASH Real Estate">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}/images/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="ASH Real Estate, Auburn, Alabama">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{SITE}/images/og-image.jpg">
<meta name="robots" content="{"noindex, follow" if noindex else "index, follow, max-image-preview:large"}">
<meta property="og:url" content="{SITE}/{"" if file == "index.html" else file[:-5]}">
<link rel="canonical" href="{SITE}/{"" if file == "index.html" else file[:-5]}">
<meta name="theme-color" content="#071638">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preload" href="fonts/newsreader-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/site.css?v={ASSET_V}">
{'<link rel="preload" href="images/hero-poster.jpg" as="image" fetchpriority="high">' if file == "index.html" else ""}
{"" if noindex else schema(file)}{INTRO_HEAD if file == "index.html" else ""}</head>
<body{' class="home"' if file == "index.html" else ""}>
{INTRO if file == "index.html" else ""}{header(active)}
<main id="main">
{body}
</main>
{FOOTER}
<script src="js/site.js?v={ASSET_V}"></script>
<script src="https://www.remedire.com/api/public/leads.js?s=CXlGN7ZOtSt8bRguOPPU8zuK"
  data-source="CXlGN7ZOtSt8bRguOPPU8zuK" async
  onerror="var s=this;setTimeout(function(){{var n=document.createElement('script');n.src=s.src;n.async=true;n.setAttribute('data-source',s.getAttribute('data-source'));document.body.appendChild(n)}},30000)"></script>
</body>
</html>
'''
    (OUT / file).write_text(doc)


# ---------------------------------------------------------------- Lee County map (build/leemap.py)
import sys as _sys
_sys.path.insert(0, str(OUT / "build"))
from leemap import lee_map


AREAS = [
    ("auburn", "Auburn", "Tree-lined streets, a lively downtown and neighborhoods where people know each other by name, from long-established addresses to newer communities.", search_url("auburn"), "Explore Auburn Homes"),
    ("opelika", "Opelika", "Restored brick storefronts along Railroad Avenue, a local dining scene worth lingering over and golf at Grand National just down the road.", search_url("opelika"), "Explore Opelika Homes"),
    ("county", "Smiths Station and Lee County", "Room to breathe in Smiths Station, Salem and Beauregard, with established subdivisions, wooded lots and acreage at a slower pace.", search_url("all"), "Explore Lee County Homes"),
]


def areas_section():
    items = "".join(f'''<li class="area{" on" if i == 0 else ""}" data-area="{k}">
        <h3><button type="button" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="area-{k}">{n}</button></h3>
        <div class="more" id="area-{k}"><div><figure class="area-ph"><img src="images/area-{k}.jpg" alt="{html.escape(ALT.get(f"area-{k}.jpg", ""))}" loading="lazy"></figure><p>{d}</p><a class="link" href="{u}">{b}</a></div></div></li>''' for i, (k, n, d, u, b) in enumerate(AREAS))
    return f'''<section class="band areas" id="areas">
  <div class="wrap areas-grid" data-areas>
    <div class="areas-copy">
      <h2>The Places We Call Home</h2>
      <p class="lede">From the traditions and energy of Auburn to the historic charm of downtown Opelika and the quieter communities beyond, every corner of this area has a character of its own. Explore the communities we know, love and are proud to represent.</p>
      <ul class="area-list">{items}</ul>
    </div>
    <div class="areas-map">{lee_map()}</div>
  </div>
</section>'''


# ---------------------------------------------------------------- shared bits
def listing(img, price, street, city, community, meta, url):
    new = not url.endswith(".html")
    ext = ' target="_blank" rel="noopener"' if new else ""
    card = f'''<a class="listing" href="{url}"{ext}>
  {ph(img, "Listing photo.", alt=f"{street}, {city}")}
  <div class="price">{price}</div><div class="addr">{street}, {city}</div>
  <div class="comm">{community}</div>
  <div class="meta">{"".join(f"<span>{m}</span>" for m in meta)}</div>
</a>'''
    return card.replace('</figure>', '<span class="tag">New Construction</span></figure>', 1) if new else card


def agent_card(i, name, role, phone, tel, email):
    first = name.split()[0]
    slug = f"agent-{name.split()[0].lower()}-{name.split()[-1].lower()}.jpg"
    pic = ph(slug, "Headshot.", alt=name).replace('</figure>', f'''<div class="over"><a href="tel:{tel}">{phone}</a><a href="mailto:{email}">{email}</a><a class="btn" href="mailto:{email}?subject=Inquiry%20for%20{first}">Get in Touch</a></div></figure>''', 1)
    return f'''<article class="agent">
  {pic}
  <h2>{name}</h2><div class="role">{role}</div>
  <div class="contact"><a href="tel:{tel}">{phone}</a><a href="mailto:{email}">{email}</a></div>
</article>'''


def tiles():
    return "".join(f'''<a class="tile" href="{COMMUNITY_SITES[name]}" target="_blank" rel="noopener">{ph(img, "", alt=name)}
  <div class="cap"><h3>{name}</h3><span>{city}, Alabama</span></div></a>''' for img, name, city, _ in COMMUNITIES)


def pg_hero(title, lede, crumb, img=None, note=""):
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span>{crumb}</nav>'
    pic = ph(img, note, eager=True) if img else ""
    cls = "pg-hero" if img else "pg-hero plain"
    return f'''<section class="{cls}">
  <div class="txt">{crumbs}<h1>{title}</h1><p class="lede">{lede}</p></div>
  {pic}
</section>'''


ARROW = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="{d}"/></svg>'


def carousel(items):
    return f'''<div class="carousel" data-carousel>
  <div class="car-track">{items}</div>
  <div class="car-bar" role="scrollbar" aria-label="Scroll featured properties" aria-orientation="horizontal" tabindex="0"><div class="car-thumb"></div></div>
  <div class="car-count"><span>Drag to explore</span><span data-car-count></span></div>
</div>'''


QS_FIELDS = '''
  <div class="field"><label for="q-loc">Location</label><input id="q-loc" name="location" placeholder="City, neighborhood or ZIP" autocomplete="off"></div>
  <div class="field"><label for="q-price">Price</label><select id="q-price" name="price"><option value="">Any price</option><option>Under $400,000</option><option>$400,000 – $700,000</option><option>$700,000 – $1,000,000</option><option>$1,000,000+</option></select></div>
  <div class="field"><label for="q-beds">Bedrooms</label><select id="q-beds" name="beds"><option value="">Any</option><option>2+</option><option>3+</option><option>4+</option><option>5+</option></select></div>
  <div class="field"><label for="q-type">Type</label><select id="q-type" name="type"><option value="">Any</option><option>Single family</option><option>Townhome</option><option>Condo</option><option>Land and acreage</option><option>For lease</option></select></div>'''

# Homepage search section: the same filters without the location field (it gets its own large input).
QS_FILTERS = QS_FIELDS.split("</div>", 1)[1]

# ---------------------------------------------------------------- PAGES (bodies live in build/pages.py)
import sys, types
sys.path.insert(0, str(OUT / "build"))
from pages import page_bodies
B = page_bodies(types.SimpleNamespace(**globals()))

page("index.html", "Auburn, AL Real Estate and Homes for Sale | ASH Real Estate",
     "ASH Real Estate is an independent brokerage rooted in Auburn, Alabama, helping clients buy, sell and lease homes in Auburn, Opelika and Lee County.",
     "index.html", B["home"])
page("search.html", "Homes for Sale in Auburn and Opelika, AL | ASH Real Estate",
     "Search homes for sale and lease in Auburn, Opelika, Smiths Station and across Lee County, Alabama, including new construction, with ASH Real Estate.",
     "search.html", B["search"])
page("about.html", "About Our Auburn, AL Brokerage | ASH Real Estate",
     "ASH Real Estate is an independently owned brokerage in Auburn, Alabama, built on relationships and local expertise across Auburn, Opelika and Lee County.",
     "about.html", B["about"])
page("agents.html", "Real Estate Agents in Auburn, AL | ASH Real Estate",
     "Meet the agents of ASH Real Estate and reach Kelly, Leisa, Brad, Mary or Laurie about buying, selling or leasing a home in Auburn, Opelika and Lee County.",
     "agents.html", B["agents"])
page("services.html", "Buy, Sell or Lease a Home in Auburn, AL | ASH Real Estate",
     "Buyer and seller representation, leasing and new construction guidance from ASH Real Estate in Auburn, Opelika and Lee County, Alabama.",
     "services.html", B["services"])
page("contact.html", "Contact ASH Real Estate | Auburn, AL Real Estate Office",
     "Visit, call or message ASH Real Estate at 326 N. College Street in Auburn, Alabama. Call (334) 246-1646 about buying, selling or leasing a home.",
     "contact.html", B["contact"])

# ---------------------------------------------------------------- PRIVACY
privacy = f'''
{pg_hero("Privacy Policy", "How ASH Real Estate collects, uses and protects your information.", "Privacy Policy")}
<section class="band">
  <div class="wrap prose">
    <p class="updated">Last Updated: {UPDATED}</p>
    <p>This Privacy Policy explains how ASH Real Estate ("ASH," "we," "us" or "our") collects, uses and shares information about you when you visit workwithash.com (the "Site"), contact us, or use our services. By using the Site, you agree to the practices described here.</p>

    <h2>1. Information We Collect</h2>
    <h3>Information You Provide</h3>
    <p>When you submit a form, request a home valuation, create a listing alert, apply to join ASH, or otherwise contact us, we collect the details you share, such as your name, email address, phone number, property address, home search preferences and the content of your message.</p>
    <h3>Information Collected Automatically</h3>
    <p>When you use the Site, we and our service providers may automatically collect information about your device and activity, including IP address, browser type, pages viewed, referring pages, the date and time of your visit, and general location derived from your IP address. We collect this through cookies, pixels and similar technologies.</p>
    <h3>Information from Other Sources</h3>
    <p>We may receive information about you from our MLS and property search (IDX) provider, our customer relationship management (CRM) system, advertising partners and publicly available sources, and combine it with information you provide.</p>

    <h2>2. How We Use Your Information</h2>
    <ul>
      <li>To respond to your inquiries and provide real estate services you request.</li>
      <li>To send listing alerts, market updates and other communications you have asked to receive.</li>
      <li>To manage our client relationships and improve our services.</li>
      <li>To operate, secure and improve the Site, and to understand how it is used.</li>
      <li>To show you relevant advertising, as described below.</li>
      <li>To comply with legal obligations and protect our rights and the rights of others.</li>
    </ul>

    <h2>3. How We Share Your Information</h2>
    <p>We do not sell your personal information. We may share it with:</p>
    <ul>
      <li>ASH agents and staff who need it to serve you.</li>
      <li>Service providers who help us operate the Site and our business, such as hosting, CRM, email, texting, IDX and analytics providers, under obligations to protect it.</li>
      <li>Parties to a transaction you are involved in, such as lenders, closing attorneys and cooperating brokers, when you ask us to.</li>
      <li>Professional advisors, and authorities when required by law or to protect rights and safety.</li>
      <li>A successor in the event of a merger, acquisition or sale of all or part of our business.</li>
    </ul>

    <h2>4. Cookies, Analytics and Advertising</h2>
    <p>We use cookies and similar technologies to remember your preferences, measure Site traffic and improve our marketing. We may work with analytics and advertising partners, such as Google and Meta, who use these technologies to show you ads based on your visits to the Site and other websites. You can block or delete cookies in your browser settings, and opt out of interest-based advertising through the tools those partners provide. Our Site honors Global Privacy Control signals where required by law.</p>

    <h2>5. Your Choices</h2>
    <ul>
      <li><strong>Email:</strong> use the unsubscribe link in any marketing email.</li>
      <li><strong>Text messages:</strong> reply STOP to opt out at any time, or HELP for help.</li>
      <li><strong>Access and deletion:</strong> contact us to request access to, correction of or deletion of your personal information, subject to legal exceptions.</li>
    </ul>

    <h2>6. Text Messaging Terms</h2>
    <p>If you provide your mobile number and consent to receive texts, ASH may send messages about your inquiry, property alerts and related services. Consent is not a condition of any purchase or service. Message frequency varies. Message and data rates may apply. Reply STOP to unsubscribe or HELP for help. Carriers are not liable for delayed or undelivered messages. We do not share mobile numbers or text messaging consent with third parties for their own marketing purposes.</p>

    <h2>7. Data Retention</h2>
    <p>We keep personal information for as long as needed to provide our services, maintain business and transaction records, and meet legal and regulatory requirements. When it is no longer needed, we delete or de-identify it.</p>

    <h2>8. Security</h2>
    <p>We use reasonable administrative, technical and physical safeguards to protect personal information. No method of transmission or storage is completely secure, so we cannot guarantee absolute security.</p>

    <h2>9. Third-Party Sites</h2>
    <p>The Site links to websites we do not control, including community websites and listing pages. Their privacy practices are governed by their own policies.</p>

    <h2>10. Children</h2>
    <p>The Site is not intended for anyone under 18, and we do not knowingly collect personal information from children. If you believe a child has provided us information, please contact us and we will delete it.</p>

    <h2>11. Additional Rights for Residents of Certain States</h2>
    <p>Depending on where you live, you may have rights under state privacy laws to know what personal information we hold about you, to correct or delete it, to obtain a copy, and to opt out of targeted advertising. To exercise these rights, contact us as described below. We will verify your request and respond within the time required by law, and you may appeal a decision by replying to our response.</p>

    <h2>12. Changes to This Policy</h2>
    <p>We may update this Privacy Policy from time to time. When we do, we will revise the "Last Updated" date above, and for material changes we will provide additional notice on the Site.</p>

    <h2>13. Contact Us</h2>
    <p>For questions or requests about this Privacy Policy, contact ASH Real Estate at <a href="mailto:{EMAIL}">{EMAIL}</a>, call <a href="tel:{PHONE_TEL}">{PHONE}</a>, or write to us at {ADDRESS[0]}, {ADDRESS[1]}.</p>
  </div>
</section>
'''
page("privacy.html", "Privacy Policy | ASH Real Estate",
     "How ASH Real Estate collects, uses and protects the information you share through our website, forms and listing alerts.", "", privacy)

print("built", sorted(p.name for p in OUT.glob("*.html")))

# ---------------------------------------------------------------- CLEAN ADDRESSES
# Links read /search, /services and so on (GitHub Pages serves search.html at /search).
import re as _re
_PAGES = "index|search|about|agents|services|contact|privacy"
def clean_links(doc):
    doc = _re.sub(r'href="index\.html', 'href="/', doc)
    return _re.sub(rf'href="({_PAGES})\.html', r'href="/\1', doc)
import datetime as _dt
page("404.html", "Page Not Found | ASH Real Estate", "The page you were looking for could not be found.", "",
     f'''{pg_hero("Page Not Found", "The page you&rsquo;re looking for may have moved. Try one of these instead.", "Page Not Found")}
<section class="band"><div class="wrap"><div class="actions"><a class="btn" href="index.html">Go to the Homepage</a> <a class="btn ghost" href="search.html">Search Homes</a> <a class="btn ghost" href="contact.html">Contact Us</a></div></div></section>''', noindex=True)
_404 = clean_links((OUT / "404.html").read_text())
# GitHub Pages serves 404.html at any missing address, so its files must load from the site root.
_404 = _re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|/|data:)([^"]+)"', r'\1="/\2"', _404)
(OUT / "404.html").write_text(_404)
for _f in OUT.glob("*.html"):
    if _f.name not in ("idx-wrapper.html", "404.html"):
        _f.write_text(clean_links(_f.read_text()))

# ---------------------------------------------------------------- DOMAIN (GitHub Pages custom domain, sitemap, robots)
(OUT / "CNAME").write_text("ashrealestatehome.com\n")
_pages = ["", "search", "about", "agents", "services", "contact", "privacy"]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}/{u}</loc><lastmod>{_dt.date.today().isoformat()}</lastmod></url>\n" for u in _pages) + "</urlset>\n")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

# ---------------------------------------------------------------- IDX BROKER WRAPPER
# IDX Broker's dynamic wrapper reads this page and places its search, results and
# listing pages between idxStart and idxStop, inside the ASH header and footer.
# Every link and file is absolute because the IDX pages live on search.ashrealestatehome.com.
import re as _re
page("idx-wrapper.html", "Search Homes | ASH Real Estate",
     "Search homes for sale in Auburn, Opelika and Lee County, Alabama with ASH Real Estate.",
     "search.html",
     '<div class="idx-main"><div class="wrap">\n<div id="idxStart"></div><div id="idxStop"></div>\n</div></div>')
_w = clean_links((OUT / "idx-wrapper.html").read_text())
_w = _re.sub(r'\s*<!--MLS-->.*?<!--/MLS-->', '', _w, flags=_re.S)
_w = _re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|data:)([^"]+)"', lambda m: f'{m.group(1)}="{SITE}/{m.group(2).lstrip("/")}"', _w)
_w = _w.replace('<link rel="stylesheet" href="' + SITE + f'/css/site.css?v={ASSET_V}">',
                '<link rel="stylesheet" href="' + SITE + f'/css/site.css?v={ASSET_V}">\n<meta name="robots" content="noindex">')
_w = _re.sub(r'<link rel="canonical"[^>]*>\n?', '', _w)
_w = _re.sub(r'<meta property="og:url"[^>]*>\n?', '', _w)
_w = _re.sub(r'<script src="https://www.remedire.com[^>]*>\s*</script>\n?', '', _w, flags=_re.S)
# IDX caches the wrapper: links are versioned by content hash, so clear the wrapper cache in IDX after each deploy
# _w = _w.replace(f"/css/site.css?v={ASSET_V}", "/css/site.css").replace(f"/js/site.js?v={ASSET_V}", "/js/site.js")
(OUT / "idx-wrapper.html").write_text(_w)
