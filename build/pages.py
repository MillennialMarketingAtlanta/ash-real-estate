# Page bodies for the ASH Real Estate site. Imported by build.py, which supplies the shared helpers.
#
# IDX slots
# ---------
# Wherever MLS listings or the IDX search will appear, the markup is wrapped in
#   <!--IDX:key--> ...preview content... <!--/IDX-->
# Replace everything between the two comments with the IDX provider's embed code for that slot (see README).

TOWNS = ["Auburn", "Opelika", "Smiths Station", "Loachapoka", "Beauregard", "Salem", "Waverly", "Notasulga"]


def marquee():
    run = "".join(f'<span>{t}</span><i aria-hidden="true"></i>' for t in TOWNS)
    return f'''<p class="sr-only">Areas we serve: {", ".join(TOWNS)}</p>
<div class="marquee">
  <div class="mq-track" aria-hidden="true"><div class="mq-run">{run}</div><div class="mq-run">{run}</div></div>
</div>'''


STEPS = {
    "buy": [
        ("Start with a Conversation", "Before we look at a single listing, we get to know you: how you live, what matters most and where you see yourself settling in."),
        ("Search with Focus", "We share new listings as they come to market and walk through homes with you, offering an honest perspective on each one."),
        ("Make a Strong Offer", "Guided by recent sales and our read on the neighborhood, we help you shape an offer that is thoughtful and competitive."),
        ("Close with Confidence", "From inspection to closing day, we coordinate the details and keep you informed, so the move feels as good as the home."),
    ],
    "sell": [
        ("Talk Through Your Goals", "We begin with a walk through your home and a conversation about your timing, your next chapter and what success looks like for you."),
        ("Price It Right", "A careful look at recent sales and current competition shapes a pricing strategy you can feel confident in."),
        ("Prepare and Present", "Thoughtful staging guidance, professional photography and video, and a listing that tells your home's story."),
        ("Negotiate and Close", "We review each offer with you, weighing price, financing, contingencies and timing, then negotiate on your behalf and see every detail through to closing."),
    ],
}


def process():
    lists = ""
    for key, steps in STEPS.items():
        items = "".join(f'<li style="--i:{i}"><span class="n">{i + 1}</span><h3>{h}</h3><p>{p}</p></li>' for i, (h, p) in enumerate(steps))
        lists += f'<div id="steps-{key}" role="tabpanel" aria-labelledby="seg-{key}"{"" if key == "buy" else " hidden"}><ol class="hw-steps">{items}</ol></div>'
    return f'''<section class="band process" data-process>
  <div class="wrap">
    <div class="process-head">
      <h2>Thoughtful Guidance, Start to Finish</h2>
      <div class="seg" role="tablist" aria-label="Show the steps for">
        <button role="tab" id="seg-buy" aria-controls="steps-buy" aria-selected="true">Buying</button>
        <button role="tab" id="seg-sell" aria-controls="steps-sell" aria-selected="false" tabindex="-1">Selling</button>
        <span class="seg-ind" aria-hidden="true"></span>
      </div>
    </div>
    <div class="hw-wrap"><span class="hw-line" aria-hidden="true"></span>{lists}</div>
  </div>
</section>'''


LIFE = [  # (image, alt text)
    ("life-bistro.jpg", "A neighborhood restaurant with brick walls and linen-topped tables"),
    ("life-park.jpg", "A walker and her dog on a shaded park path"),
    ("life-cafe.jpg", "Café tables on a brick sidewalk"),
    ("life-school.jpg", "Families walking into a brick elementary school"),
    ("life-greenway.jpg", "A wooden footbridge over a creek on a wooded trail"),
    ("life-golf.jpg", "A golfer on a pine-lined course in morning light"),
    ("life-pickleball.jpg", "A game of pickleball on a park court"),
]


def life_section(ph):
    strips = "".join(f'<button type="button" class="fs-strip{" on" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{a}"><img src="images/{f}" alt="" loading="lazy"></button>' for i, (f, a) in enumerate(LIFE))
    return f'''<section class="band on-white life">
  <div class="wrap">
    <div class="life-head"><h2>Life in Lee County</h2><p class="lede">Saturday mornings downtown, evening walks under the oaks, a familiar face at the coffee shop. It&rsquo;s the everyday moments that make this place home.</p></div>
    <!-- Filmstrip: one photo opens wide at a time. It moves on its own every few seconds; hovering or tapping a strip opens it. -->
    <div class="filmstrip" data-filmstrip>{strips}</div>
  </div>
</section>'''


def page_bodies(h):
    """h: the helpers from build.py (a simple namespace)."""
    ph, listing, tiles, pg_hero, carousel = h.ph, h.listing, h.tiles, h.pg_hero, h.carousel
    LISTINGS, RESALE, AGENTS, agent_card = h.LISTINGS, h.RESALE, h.AGENTS, h.agent_card
    ALL = RESALE + LISTINGS
    L = h.IDX_LINKS
    QS_FIELDS, QS_FILTERS, ADDRESS, PHONE, PHONE_TEL, EMAIL = h.QS_FIELDS, h.QS_FILTERS, h.ADDRESS, h.PHONE, h.PHONE_TEL, h.EMAIL
    areas_section = h.areas_section

    CTA = '''<section class="band on-navy cta-band">
  <div class="wrap center">
    <h2>Let's Talk About Your Next Move</h2>
    <div class="actions"><a class="btn" href="contact.html?interest=selling">Sell Your Home</a><a class="btn ghost" href="search.html">Explore Homes</a></div>
  </div>
</section>'''

    # ------------------------------------------------------------ HOME
    home = f'''
<section class="hero">
  <video autoplay muted loop playsinline preload="metadata" poster="images/hero-poster.jpg" aria-hidden="true">
    <source src="video/hero.mp4" type="video/mp4">
  </video>
  <div class="wrap">
    <h1>A Distinguished Approach<br class="d-br"> to Auburn Real Estate.</h1>
    <p>Real estate is personal. At ASH Real Estate, we bring local knowledge, thoughtful guidance and a genuine commitment to the people and places that make Auburn, Opelika and the surrounding communities home.</p>
    <div class="hero-actions"><a class="btn" href="#home-search">Explore Homes</a></div>
  </div>
</section>

<section class="home-search" id="home-search">
  <div class="wrap">
    <div class="hs-head">
      <h2>Find Your Place Here</h2>
      <p class="lede">From the charm of established Auburn neighborhoods to the growing communities surrounding Opelika, discover homes that complement the way you live and where you envision your next chapter.</p>
    </div>
    <!--IDX:quick-search-->
    <form class="hs-form" action="/search" method="get" role="search" data-remedi-skip>
      <label class="hs-q" for="q-loc"><span class="sr">City, neighborhood, ZIP or address</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>
        <input id="q-loc" name="location" placeholder="City, neighborhood, ZIP or address" autocomplete="off"></label>
      <div class="hs-row">{QS_FILTERS}
        <button class="btn" type="submit">Search Homes</button>
      </div>
    </form>
    <!--/IDX-->
    <nav class="hs-quick" aria-label="Popular searches"><span>Popular searches</span>
      <a href="{h.search_url('auburn')}">Auburn</a><a href="{h.search_url('opelika')}">Opelika</a><a href="{h.search_url('all')}">Smiths Station and Lee County</a><a href="{h.search_url('new-construction')}">New Construction</a><a href="contact.html?interest=renting">Homes for Lease</a>
    </nav>
  </div>
</section>

<section class="band intro-split">
  <div class="wrap">
    <h2>Built on Relationships. Grounded in Local Expertise.</h2>
    <div>
      <p class="lede">At ASH Real Estate, we believe the best real estate experiences begin with a relationship. As an independently owned brokerage based in Auburn, we bring a personal perspective to every transaction, combining an intimate understanding of our local market with a thoughtful approach to buying, selling and leasing.</p>
      <p class="lede">Our commitment extends beyond the closing table, because the relationships we build matter just as much as the homes we represent.</p>
      <p class="more-link"><a class="link" href="about.html">Get to Know ASH</a></p>
    </div>
  </div>
</section>

{marquee()}

<section class="band on-white">
  <div class="wrap">
    <div class="head-row">
      <div class="head"><h2>Featured Properties</h2></div>
      <a class="link" href="/search#results">View All Properties</a>
    </div>
    <!--IDX:featured  IDX Broker Showcase widget 15682: the 5 newest active listings in Dawson Corner, Dickson Place and Swann's Bridge-->
    <div class="carousel idx-carousel" data-idx-carousel>
      <div class="idx-cards" id="home-featured">
        <script charset="UTF-8" type="text/javascript" id="idxwidgetsrc-15682" src="https://search.ashrealestatehome.com/idx/customshowcasejs.php?widgetid=15682"></script>
        <noscript><p><a class="link" href="{L['new-construction']}">See the newest homes in Dawson Corner, Dickson Place and Swann's Bridge</a></p></noscript>
      </div>
      <div class="car-bar" role="scrollbar" tabindex="0" aria-label="Scroll featured properties" aria-orientation="horizontal"><div class="car-thumb"></div></div>
    </div>
    <!--/IDX-->
  </div>
</section>

{areas_section()}

{life_section(ph)}

{process()}

<section class="band on-stone">
  <div class="wrap">
    <div class="head-row">
      <div class="head"><h2>New Construction</h2><p class="lede">For buyers drawn to something new, we offer the same personal representation, from the first community visit through the final walkthrough. A few of the communities nearby:</p></div>
      <a class="link" href="services.html#new-construction">Buying New with ASH</a>
    </div>
    <div class="grid-3">{tiles()}</div>
  </div>
</section>

{CTA}
'''

    # ------------------------------------------------------------ SEARCH
    chips = "".join(f'<a href="{h.search_url(k)}" data-area="{k}">{label}</a>' for k, label, *_ in h.SEARCH_AREAS)
    areas_js = "{" + ",".join(f'"{k}":{w}' for k, _, _, w, _ in h.SEARCH_AREAS) + ',"lee-county":15683}'
    search = f'''
{pg_hero("Search Properties", "Discover the possibilities of home across Auburn, Opelika and the surrounding communities.", "Search Properties", "header-search.jpg")}
<div id="idx-search" data-idx-slot>
<!--IDX:search-->
<section class="filterbar" aria-label="Filter properties">
  <div class="wrap">
    <form action="/search" method="get" role="search" data-remedi-skip>{QS_FIELDS.replace('id="q-', 'id="s-').replace('for="q-', 'for="s-')}
      <div class="field"><label for="s-baths">Bathrooms</label><select id="s-baths" name="baths"><option value="">Any</option><option>2+</option><option>3+</option><option>4+</option></select></div>
      <button class="btn" type="submit" style="margin-left:22px">Update Results</button>
    </form>
  </div>
</section>
<!--/IDX-->
</div>
<section class="results" id="results">
  <div class="wrap res-wrap">
    <div class="res-head">
      <div>
        <h2 data-area-title>Homes for Sale in Lee County</h2>
        <p class="res-sub">Active listings, newest first. Select a home for photos and details.</p>
      </div>
      <nav class="area-chips" aria-label="Choose an area">{chips}<a href="/contact?interest=renting">For Lease</a></nav>
    </div>
    <div class="res-shell">
      <div class="res-list">
        <div class="idx-cards" id="search-grid" aria-live="polite">
          <script>(function(){{var A={areas_js},k=(new URLSearchParams(location.search).get("area")||"all");if(!A[k])k="all";document.write('<script charset="UTF-8" type="text/javascript" id="idxwidgetsrc-'+A[k]+'" src="https://search.ashrealestatehome.com/idx/customshowcasejs.php?widgetid='+A[k]+'"><\\/script>');}})();</script>
          <noscript><p><a class="link" href="{L['lee-county']}">See every home for sale in Lee County</a></p></noscript>
        </div>
        <div class="res-more"><a class="btn ghost" data-area-all href="{L['lee-county']}">See Every Listing</a></div>
      </div>
      <aside class="res-map" aria-label="Map of homes for sale">
        <div class="map-fallback">{h.lee_map().replace('class="lee-map"', 'class="lee-map static"', 1)}<a class="btn" href="{L['map']}">Browse Homes on the Map</a></div>
        <div id="search-map">
          <script charset="UTF-8" type="text/javascript" id="idxwidgetsrc-3875" src="https://search.ashrealestatehome.com/idx/mapwidgetjs.php?widgetid=3875"></script>
        </div>
      </aside>
    </div>
    <div class="search-ways">
      <a class="sway" href="{L['map']}"><strong>Map Search</strong><span>Draw an area or browse homes on the map.</span></a>
      <a class="sway" href="{L['advanced']}"><strong>Advanced Search</strong><span>Filter by subdivision, lot size, year built and more.</span></a>
      <a class="sway" href="{L['address']}"><strong>Search by Address</strong><span>Look up a specific property.</span></a>
      <a class="sway" href="{L['listing-id']}"><strong>Search by MLS Number</strong><span>Go straight to a listing you've seen.</span></a>
    </div>
  </div>
</section>
<section class="band on-navy">
  <div class="wrap cols-2">
    <div><h2>New Listings, Sent to You</h2><span class="bar"></span><p class="lede">Tell us what you&rsquo;re looking for, and we&rsquo;ll let you know when the right home comes along.</p></div>
    <form class="form" data-crm-form="listing-alerts" data-remedi-name="Listing Alerts" novalidate>
      <div class="f"><label for="la-name">Name</label><input id="la-name" name="name" autocomplete="name" required></div>
      <div class="f"><label for="la-email">Email</label><input id="la-email" name="email" type="email" autocomplete="email" required></div>
      <div class="f full"><label for="la-area">Areas and price range</label><input id="la-area" name="criteria" placeholder="e.g. Auburn or Opelika, 4 bedrooms, up to $600,000"></div>
      <label class="check full" data-remedi-consent><input type="checkbox" name="consent" value="yes" required><span>I agree to receive listing emails from ASH Real Estate and to the <a href="privacy.html">Privacy Policy</a>. I can unsubscribe at any time.</span></label>
      <div class="full"><button class="btn" type="submit">Create My Alert</button></div>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>
  </div>
</section>
'''

    # ------------------------------------------------------------ ABOUT
    VALUES = [
        ("Put People First", "Every recommendation starts with what is best for the client, even when that means waiting, walking away or saying no."),
        ("Let the Numbers Lead", "Pricing and offer advice backed by recent sales, current competition and how the market is moving right now."),
        ("Know How Homes Come Together", "We understand how neighborhoods are planned and homes are built, which helps clients judge construction, lots and value."),
        ("Show Every Home at Its Best", "Professional photography, video and thoughtful marketing for every listing, whatever its price."),
        ("Stay Close to Lee County", "We're invested in this community and want to see Auburn, Opelika and the towns around them thrive."),
    ]
    values = "".join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in VALUES)
    about = f'''
{pg_hero("Built Around Our Clients", "An independently owned brokerage rooted in Auburn, built on the belief that real estate is about people first.", "About", "header-about.jpg")}
<section class="band mission">
  <div class="wrap narrow">
    <p class="mission-text" data-words>Our mission is to guide every client home with clear advice, careful preparation and steady communication, and to be someone they can count on long after closing.</p>
  </div>
</section>
<section class="band on-white">
  <div class="wrap values-wrap">
    <div class="values-head"><h2>What Guides Us</h2><p class="lede">Five ideas shape the way we work, whatever brings you to us.</p></div>
    <ul class="values" data-stagger>{values}</ul>
  </div>
</section>
<section class="split reverse on-stone">
  {ph("about-detail.jpg", "", alt="A painted brick fireplace")}
  <div class="copy">
    <h2>The Distinction is in the Details</h2>
    <span class="bar"></span>
    <p>Good real estate service comes down to small things done well: a pricing conversation backed by data, photography that shows a home at its best, and a call returned the same day.</p>
    <p>We&rsquo;re building ASH Real Estate one relationship at a time, hoping to be the people you call again and recommend to those you care about.</p>
    <p style="margin-top:12px"><a class="link" href="agents.html">Meet Our Agents</a></p>
  </div>
</section>
<section class="band on-navy">
  <div class="wrap narrow cta">
    <div><h2>Grow Your Business with ASH Real Estate</h2><p class="lede" style="margin-top:18px">We&rsquo;re always glad to talk with agents who value genuine client relationships, thoughtful marketing and a collaborative team.</p></div>
    <div class="actions"><a class="btn" href="contact.html?interest=joining">Join ASH Real Estate</a></div>
  </div>
</section>
'''

    # ------------------------------------------------------------ AGENTS
    agents = f'''
{pg_hero("Our Agents", "Meet the people behind ASH Real Estate. They live here, work here and know these neighborhoods by heart.", "Our Agents", "header-agents.jpg")}
<section class="band">
  <div class="wrap">
    <div class="roster">{"".join(agent_card(i, *a) for i, a in enumerate(AGENTS))}</div>
  </div>
</section>
'''

    # ------------------------------------------------------------ SERVICES
    def ticks(items):
        return '<ul class="ticks">' + "".join(f"<li><b>{h}</b><span>{p}</span></li>" for h, p in items) + "</ul>"

    SERVICES = [
        ("buying", "Buying", "services-buying.jpg",
         "Purchasing a home is one of life&rsquo;s most meaningful decisions. With an in-depth understanding of the local market and a personal approach to representation, our agents help you navigate the process with clarity and confidence, from the initial search to the closing table.",
         [("Market Insight", "In-depth local market knowledge to help you evaluate opportunities and make informed decisions."),
          ("Personalized Property Search", "A tailored search experience with timely updates on properties that align with your priorities."),
          ("Local Connections", "Access to a trusted network of local lenders, inspectors and closing attorneys."),
          ("Skilled Negotiation", "Strategic negotiation and dedicated representation of your interests throughout the transaction.")],
         '<a class="btn" href="search.html">Search Homes</a><a class="btn ghost" href="contact.html?interest=buying">Let&rsquo;s Connect</a>'),
        ("selling", "Selling", "services-selling.jpg",
         "Every home deserves a thoughtful approach to its sale. At ASH Real Estate, we combine local market expertise, strategic positioning and distinguished marketing to showcase your property&rsquo;s unique value, while providing personal guidance throughout every stage of the selling process.",
         [("Strategic Pricing", "Comprehensive market analysis and a tailored pricing strategy designed to position your home competitively."),
          ("Property Preparation", "Personalized recommendations to enhance your home&rsquo;s presentation and appeal."),
          ("Property Presentation", "Professional photography, compelling property narratives and thoughtfully designed marketing materials."),
          ("Targeted Marketing", "A strategic approach to print and digital marketing designed to connect your property with prospective buyers.")],
         '<a class="btn" href="contact.html?interest=valuation">Request a Home Valuation</a>'),
        ("leasing", "Leasing", "services-renting.jpg",
         "Whether you&rsquo;re looking for a place to call home or entrusting us with your property, we guide both sides of a lease with care.",
         [("For Prospective Tenants", "Help finding a home to lease and reviewing the lease terms."),
          ("For Owners", "Lease pricing, marketing and tenant placement.")],
         '<a class="btn" href="contact.html?interest=renting">Ask About Leasing</a>'),
    ]
    svc = "".join(f'''<section class="split svc{" reverse" if i % 2 else ""}{" on-white" if i % 2 else ""}" id="{k}" aria-labelledby="h-{k}">
  {ph(img, "", alt="")}
  <div class="copy">
    <h2 id="h-{k}">{t}</h2><span class="bar"></span>
    <p class="lede">{intro}</p>
    {ticks(items)}
    <div class="actions">{acts}</div>
  </div>
</section>''' for i, (k, t, img, intro, items, acts) in enumerate(SERVICES))

    services = f'''
{pg_hero("Services", "However you&rsquo;re moving, we&rsquo;re beside you with local insight, honest counsel and a steady hand.", "Services", "header-services.jpg")}
<nav class="subnav" aria-label="Services" data-spy><div class="wrap"><a href="#buying">Buying</a><a href="#selling">Selling</a><a href="#leasing">Leasing</a><a href="#new-construction">New Construction</a></div></nav>
{svc}
<section class="band on-navy" id="new-construction">
  <div class="wrap">
    <div class="head"><h2>New Construction</h2><span class="bar"></span>
      <p class="lede">Building or buying new is exciting, and there&rsquo;s a lot to consider. We represent you from the first community visit and contract through design selections and the final walkthrough. Nearby communities include:</p></div>
    <div class="grid-3">{tiles()}</div>
    <div style="margin-top:36px"><a class="btn" href="{h.search_url('new-construction')}">Browse New Construction Homes</a></div>
  </div>
</section>
'''

    # ------------------------------------------------------------ CONTACT
    INTENTS = [
        ("buying", "Buy a Home"), ("selling", "Sell a Home"), ("valuation", "Get a Home Valuation"),
        ("renting", "Lease a Home"), ("new-construction", "Buy New Construction"), ("joining", "Join ASH Real Estate"),
    ]
    ICONS = {
        "buying": '<path d="M6 30V17L20 6l14 11v13"/><path d="M15 30v-8h10v8"/><path d="M2 30h36"/>',
        "selling": '<path d="M10 34V4"/><path d="M10 7h20v13H10"/><path d="M15 12h10M15 15h7"/><path d="M4 34h14"/>',
        "valuation": '<path d="M4 34h32"/><path d="M8 30v-8M16 30V16M24 30v-10M32 30V8"/><path d="M6 18l9-8 8 5 11-10"/>',
        "renting": '<circle cx="13" cy="20" r="7"/><circle cx="13" cy="20" r="2"/><path d="M20 20h16M30 20v6M35 20v4"/>',
        "new-construction": '<path d="M6 34V18L20 7l14 11v16"/><path d="M6 18h28M13 13v21M27 13v21M6 26h28"/><path d="M2 34h36"/>',
        "other": '<circle cx="20" cy="20" r="14"/><path d="M13 20h.01M20 20h.01M27 20h.01" stroke-width="3"/>',
        "joining": '<circle cx="14" cy="13" r="5"/><circle cx="27" cy="15" r="4"/><path d="M4 33c0-6 4.5-10 10-10s10 4 10 10"/><path d="M22 24c1.5-1.2 3.2-1.8 5-1.8 4.5 0 8 3.4 8 8.8"/>',
    }
    picker = "".join(f'''<button type="button" class="pick" data-interest="{k}" aria-pressed="false" style="--i:{i}">
        <svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[k]}</svg>
        <span class="pick-t">{t}</span><span class="pick-a" aria-hidden="true"></span></button>''' for i, (k, t) in enumerate(INTENTS))
    contact = f'''
{pg_hero("Contact Us", "Whether you&rsquo;re ready to make a move or simply have a question, we&rsquo;d love to hear from you.", "Contact", "header-contact.jpg")}
<section class="band">
  <div class="wrap narrow">
    <div class="picker-wrap"><div class="picker-head"><h2>What Can We Help With?</h2><p class="lede">Choose one to start, and we&rsquo;ll make sure your message reaches the right person.</p></div><div class="picker" data-picker>{picker}</div></div>
  </div>
  <div class="wrap narrow contact-grid">
    <!-- CRM: this form posts to CRM.endpoint in js/site.js. Field names map to CRM fields. -->
    <form class="form" data-crm-form="contact" data-remedi-name="Contact Form" novalidate>
      <div class="f"><label for="c-first">First name</label><input id="c-first" name="first_name" autocomplete="given-name" required></div>
      <div class="f"><label for="c-last">Last name</label><input id="c-last" name="last_name" autocomplete="family-name" required></div>
      <div class="f"><label for="c-email">Email</label><input id="c-email" name="email" type="email" autocomplete="email" required></div>
      <div class="f"><label for="c-phone">Phone</label><input id="c-phone" name="phone" type="tel" autocomplete="tel"></div>
      <div class="f full"><label for="c-interest">How can we help?</label>
        <select id="c-interest" name="interest">
          <option value="buying">I'm looking to buy</option>
          <option value="selling">I'm thinking of selling</option>
          <option value="valuation">I'd like a home valuation</option>
          <option value="renting">I'm interested in leasing</option>
          <option value="new-construction">I'm interested in new construction</option>
          <option value="joining">I'm an agent interested in joining ASH</option>
          <option value="other">Something else</option>
        </select></div>
      <div class="f full"><label for="c-msg">Message</label><textarea id="c-msg" name="message"></textarea></div>
      <label class="check full" data-remedi-consent><input type="checkbox" name="consent" value="yes" required><span>I agree that ASH Real Estate may contact me by phone, text or email about my inquiry, and to the <a href="privacy.html">Privacy Policy</a>. Message and data rates may apply. Reply STOP to opt out of texts.</span></label>
      <div class="full"><button class="btn" type="submit">Send Message</button></div>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>
    <aside class="details">
      <h2 style="font-size:30px">Visit Our Office</h2><span class="bar"></span>
      <dl>
        <dt>Address</dt><dd>{ADDRESS[0]}<br>{ADDRESS[1]}</dd>
        <dt>Phone</dt><dd><a href="tel:{PHONE_TEL}">{PHONE}</a></dd>
        <dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
      </dl>
    </aside>
  </div>
</section>
'''
    return dict(home=home, search=search, about=about, agents=agents, services=services, contact=contact)
