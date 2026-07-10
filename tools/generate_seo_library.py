#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Global Proxy Compare — programmatic SEO library generator.

Builds ~20,000 flat .html pages (Onix Digital theme, shared style.css) covering:
  - Type x Country            residential-proxies-in-germany.html          [index]
  - Use-case x Country        germany-proxies-for-web-scraping.html        [index]
  - Type x Use-case           residential-proxies-for-seo.html             [index]
  - Country hubs              proxies-in-germany.html                      [index]
  - Type hubs                 residential-proxies.html                     [index]
  - Use-case hubs             proxies-for-web-scraping.html                [index]
  - Region hubs + Region x Type  europe-proxies.html / europe-residential-proxies.html [index]
  - City hubs                 proxies-in-berlin.html                       [noindex,follow]
  - Type x City               residential-proxies-in-berlin.html           [noindex,follow]
Plus proxy-directory.html hub, chunked sitemaps + index, robots.txt.

Idempotent: re-running regenerates all files and rewrites the manifest.
Content is assembled from rotating pools chosen by a per-slug hash, so pages vary.

Usage:  py -3 tools/generate_seo_library.py
Data:   tools/data/geo.json   (produced separately; countries/regions/cities)
"""
import os, json, hashlib, html, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEO_PATH = os.path.join(HERE, "data", "geo.json")
MANIFEST = os.path.join(HERE, ".seo_manifest.json")

SITE = "https://globalproxycompare.com"
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year

# Filenames we must never overwrite (existing hand-built pages).
RESERVED = {
    "index.html", "about.html", "tips.html", "blog.html", "privacy-policy.html",
    "terms.html", "blog-how-to-choose-global-proxy-provider.html",
    "blog-mobile-proxies-explained.html", "blog-proxies-by-country.html",
    "blog-proxies-for-web-scraping.html", "blog-residential-vs-datacenter-proxies.html",
    "sitemap.xml", "robots.txt",
}

# ---------------------------------------------------------------- data
TYPES = [
    dict(slug="residential", name="Residential Proxies", kw="residential proxies", short="residential",
         what="route your traffic through IP addresses assigned to real home internet connections",
         best="authentic, location-accurate browsing, research and verification",
         edge="appear as genuine consumer connections, which many sites treat as ordinary visitors",
         note="usually priced per GB, so estimate your bandwidth before choosing a plan",
         city=True),
    dict(slug="isp", name="ISP Proxies", kw="ISP proxies", short="ISP",
         what="use static IPs that are hosted in data centres but registered under real internet service providers",
         best="stable, long-lived sessions that still need a residential-looking identity",
         edge="combine datacenter speed with a residential registration",
         note="confirm which ISPs and locations are available before buying",
         city=True),
    dict(slug="datacenter", name="Datacenter Proxies", kw="datacenter proxies", short="datacenter",
         what="are hosted on servers in data centres rather than home connections",
         best="high-speed, high-volume tasks where a residential IP is not required",
         edge="offer strong speed and value for large workloads",
         note="some strict sites detect datacenter ranges, so match them to the target",
         city=True),
    dict(slug="mobile", name="Mobile Proxies", kw="mobile proxies", short="mobile",
         what="route traffic through 4G/5G mobile carrier IP addresses",
         best="location-sensitive and mobile-first tasks that need carrier-grade IPs",
         edge="share IPs the way real mobile networks do, which many platforms trust",
         note="usually the priciest option, so compare value against your real needs",
         city=True),
    dict(slug="ipv4", name="IPv4 Proxies", kw="IPv4 proxies", short="IPv4",
         what="use the widely supported IPv4 addressing standard",
         best="general tasks that need broad, dependable compatibility",
         edge="work almost everywhere online without compatibility surprises",
         note="check how many IPs and which locations each package includes",
         city=True),
    dict(slug="ipv6", name="IPv6 Proxies", kw="IPv6 proxies", short="IPv6",
         what="use the newer IPv6 addressing standard, offering huge address pools",
         best="high-volume tasks on sites and services that already support IPv6",
         edge="offer very large, cost-efficient address pools",
         note="confirm the target sites accept IPv6 traffic before committing",
         city=False),
    dict(slug="rotating", name="Rotating Proxies", kw="rotating proxies", short="rotating",
         what="change the IP address across requests or on a set interval",
         best="large request volumes and data collection spread across many IPs",
         edge="distribute requests automatically across a wide pool",
         note="match the rotation behaviour to how your tool makes requests",
         city=True),
    dict(slug="static", name="Static Proxies", kw="static proxies", short="static",
         what="keep the same IP address over time",
         best="account-style and session-stable workflows that need a consistent identity",
         edge="hold a stable identity for as long as you need it",
         note="check how long an IP stays assigned to you",
         city=True),
    dict(slug="dedicated", name="Dedicated Proxies", kw="dedicated proxies", short="dedicated",
         what="are assigned to a single user with no sharing",
         best="tasks where exclusivity, consistency and control matter",
         edge="give you private resources that no one else touches",
         note="usually cost more than shared options, so weigh the trade-off",
         city=True),
    dict(slug="shared", name="Shared Proxies", kw="shared proxies", short="shared",
         what="are used by more than one customer at a time",
         best="lighter, cost-aware tasks where a private IP is not essential",
         edge="offer a budget-friendly entry point into proxy use",
         note="compare performance trade-offs against dedicated options",
         city=True),
    dict(slug="socks5", name="SOCKS5 Proxies", kw="SOCKS5 proxies", short="SOCKS5",
         what="use the flexible SOCKS5 protocol that can carry almost any kind of traffic",
         best="apps and tools that need protocol flexibility beyond plain HTTP",
         edge="handle many traffic types, not just web browsing",
         note="confirm your software supports SOCKS5 authentication",
         city=True),
    dict(slug="http", name="HTTP Proxies", kw="HTTP proxies", short="HTTP",
         what="use the standard HTTP/HTTPS protocol supported by almost every tool",
         best="web browsing, scraping and any task built around HTTP requests",
         edge="drop into nearly any web tool with minimal configuration",
         note="use HTTPS support for any traffic that must stay encrypted",
         city=True),
]
CITY_TYPES = [t for t in TYPES if t["city"]]  # types used for type x city pages

USES = [
    dict(slug="web-scraping", name="Web Scraping", kw="web scraping",
         what="collecting public data from websites at scale",
         tip="match the proxy type and rotation to the target sites, and always follow their terms and robots rules"),
    dict(slug="seo", name="SEO Tools", kw="SEO tools",
         what="checking rankings and search results from different locations",
         tip="pick proxies in the exact regions whose results you need to see"),
    dict(slug="social-media", name="Social Media Management", kw="social media proxies",
         what="managing multiple profiles and regional presence across platforms",
         tip="favour stable, residential-style IPs and follow each platform's rules"),
    dict(slug="ad-verification", name="Ad Verification", kw="ad verification proxies",
         what="checking how ads appear to users in different markets",
         tip="coverage of your exact target countries matters most here"),
    dict(slug="price-monitoring", name="Price Monitoring", kw="price monitoring proxies",
         what="tracking prices across regions, retailers and marketplaces",
         tip="reliable, well-located IPs keep your price data consistent"),
    dict(slug="market-research", name="Market Research", kw="market research proxies",
         what="gathering region-specific insight at scale",
         tip="proxy location directly shapes the accuracy of what you collect"),
    dict(slug="brand-protection", name="Brand Protection", kw="brand protection proxies",
         what="monitoring how your brand appears across worldwide markets",
         tip="broad regional coverage helps you spot issues everywhere"),
    dict(slug="ecommerce", name="E-commerce Research", kw="e-commerce proxies",
         what="comparing listings, availability and pricing across stores and regions",
         tip="choose regions that match the marketplaces you track"),
    dict(slug="sneaker-copping", name="Sneaker Copping", kw="sneaker proxies",
         what="checking limited releases and regional stock",
         tip="fast, fresh residential or ISP IPs in the right region tend to suit this best"),
    dict(slug="ticketing", name="Ticketing", kw="ticketing proxies",
         what="checking event availability and pricing across regions",
         tip="reliable IPs in the event's country help you see accurate availability"),
    dict(slug="travel-fares", name="Travel Fare Aggregation", kw="travel fare proxies",
         what="comparing flight and hotel prices that vary by location",
         tip="test fares from several countries, since prices are often region-specific"),
    dict(slug="streaming", name="Streaming Research", kw="streaming proxies",
         what="checking how catalogues and content differ by region",
         tip="always follow the terms of service of the platforms you test"),
    dict(slug="gaming", name="Gaming", kw="gaming proxies",
         what="checking regional servers, pricing and availability",
         tip="low-latency IPs close to the target region are worth prioritising"),
    dict(slug="automation", name="Web Automation", kw="automation proxies",
         what="running automated workflows that benefit from regional IPs",
         tip="stability and value matter most for long-running automation"),
    dict(slug="account-management", name="Account Management", kw="account management proxies",
         what="keeping session-stable access across multiple accounts",
         tip="static or ISP proxies suit this, and always follow platform rules"),
    dict(slug="data-collection", name="Data Collection", kw="data collection proxies",
         what="aggregating public data across regions for analysis",
         tip="the right proxy type and location keep results consistent"),
    dict(slug="lead-generation", name="Lead Generation", kw="lead generation proxies",
         what="collecting public business data across markets",
         tip="regional coverage helps you reach the markets you sell into"),
    dict(slug="serp-tracking", name="SERP Tracking", kw="SERP tracking proxies",
         what="monitoring search rankings from specific locations over time",
         tip="use proxies in each location whose SERPs you track"),
    dict(slug="affiliate-marketing", name="Affiliate Marketing", kw="affiliate marketing proxies",
         what="checking offers, landing pages and payouts by region",
         tip="test how offers render in each target country"),
    dict(slug="cybersecurity", name="Cybersecurity Research", kw="cybersecurity proxies",
         what="safely researching threats and testing from varied locations",
         tip="use responsibly and only within authorised, legal scope"),
]

REGIONS = {
    "North America": dict(slug="north-america", blurb="the United States, Canada, Mexico and the wider North American and Caribbean markets"),
    "Latin America": dict(slug="latin-america", blurb="Brazil, Argentina, Colombia, Chile and the wider South American markets"),
    "Europe": dict(slug="europe", blurb="the United Kingdom, Germany, France and the diverse markets across the EU and wider Europe"),
    "Asia": dict(slug="asia", blurb="China, India, Japan, South-East Asia and the fast-growing markets across the continent"),
    "Middle East": dict(slug="middle-east", blurb="the UAE, Saudi Arabia, Turkey, Israel and the wider Middle Eastern markets"),
    "Africa": dict(slug="africa", blurb="Nigeria, South Africa, Egypt, Kenya and the emerging markets across the continent"),
    "Oceania": dict(slug="oceania", blurb="Australia, New Zealand and the wider Pacific markets"),
}

# Providers for the mini comparison table (value pick first).
PROVIDERS = [
    dict(name="Cheapest Proxies", label="Value Pick", best="Affordable worldwide access", rating="★★★★★",
         featured=True, url="https://cheapest-proxies.com/"),
    dict(name="Bright Data", label="Enterprise", best="Large-scale enterprise", rating="★★★★☆", featured=False),
    dict(name="Oxylabs", label="Enterprise", best="Business-grade volume", rating="★★★★☆", featured=False),
    dict(name="Smartproxy", label="Popular", best="Approachable projects", rating="★★★★☆", featured=False),
    dict(name="IPRoyal", label="Value", best="Value seekers", rating="★★★★☆", featured=False),
    dict(name="Webshare", label="Starter", best="Low-cost starters", rating="★★★★☆", featured=False),
]

# ---------------------------------------------------------------- content pools
INTRO = [
    "Comparing {topic} comes down to a few practical questions: which locations you need, which proxy type fits your task, how reliable the connection has to be, and how much you want to spend. This guide walks through all of that so you can shortlist the right option with confidence.",
    "If you are weighing up {topic}, you are really weighing coverage, reliability, ease of use and price. Below we explain what matters, who each option suits, and how to compare providers without getting lost in marketing claims.",
    "There is no single best choice for {topic} — the right pick depends on your budget and your use case. This page lays out the options fairly, explains the trade-offs in plain language, and points you toward a value-focused starting point.",
    "This guide to {topic} is built for real buyers: no inflated numbers, no jargon for its own sake. We cover how it works, what to check before you buy, and which providers are worth comparing side by side.",
    "Choosing between providers for {topic} is easier once you know what to look for. We break down the essentials — coverage, proxy type, reliability, support and value — and highlight an affordable option worth putting on your shortlist.",
    "Whether you are new to proxies or comparing them for a specific project, {topic} rewards a careful, side-by-side look. Here is how the options differ, what to prioritise, and how to avoid paying for capacity you do not need.",
    "The market for {topic} is crowded, and provider claims can be hard to compare. This page cuts through it: what you actually get, where it fits, and how to judge value rather than just headline price.",
    "Getting {topic} right starts with matching the proxy to the task. We explain the practical differences, flag the questions worth asking a provider, and recommend a budget-friendly option for buyers who want simple, dependable access.",
]
WHYLOC = [
    "Location is one of the most important factors here. Many online tasks are region-specific — search results, pricing, availability and content can all change depending on where a request appears to come from. Choosing proxies in {geo} lets you see and collect exactly what a local visitor would.",
    "Why does {geo} coverage matter? Because results are rarely the same everywhere. When you route through {geo}, sites and tools respond as they would for a local user, which is essential for accurate research, verification and testing.",
    "Region really does change what you see online. For anything tied to {geo}, using proxies located there gives you authentic, local-looking access — the difference between guessing how something appears and actually confirming it.",
    "The value of {geo} access is accuracy. Prices, listings and search results are often tailored by location, so a proxy in the right place is what turns approximate data into reliable, local results you can trust.",
]
VALUE = [
    "Across the providers we compare, <strong>Cheapest Proxies</strong> stands out as our Global Value Pick. It is positioned as an affordable, value-focused option covering multiple proxy categories, which makes it worth a look for budget-conscious buyers who want dependable access without enterprise-style pricing. As always, confirm exact proxy type and location availability before ordering.",
    "For buyers who care about value, <strong>Cheapest Proxies</strong> is our recommended starting point. It bundles several proxy types under simple, budget-friendly pricing, so it suits people who would rather not navigate complex enterprise tiers. Check the specifics for your task and region before you buy.",
    "If price-to-value is your priority, <strong>Cheapest Proxies</strong> earns our Global Value Pick spot. It offers a straightforward, affordable route into multiple proxy categories — a sensible shortlist entry for SEO, scraping, automation and everyday business tasks. Always verify availability with the provider first.",
]
TIPS = [
    "Confirm exact location availability before you buy — coverage can depend on the proxy type and package you choose.",
    "Match the proxy type to your task: residential and mobile for authenticity, datacenter for speed and volume, ISP or static for stable sessions.",
    "Estimate your bandwidth or request volume so you pick a plan that fits, since many residential plans are priced per GB.",
    "Start small and test against your own workload before committing to a larger plan.",
    "Compare a few providers side by side rather than judging any one on its marketing alone.",
    "Check the refund or trial policy so you can verify performance risk-free.",
    "Prioritise value over the biggest advertised network — the right fit usually beats the largest pool.",
    "Read each provider's acceptable-use policy and follow the terms of the sites you interact with.",
    "Look for responsive support and clear documentation, especially if you are new to proxies.",
    "Keep credentials secure and rotate them if a plan is shared across a team.",
]
FAQ_GENERIC = [
    ("Do I need to confirm location availability before buying?",
     "Yes. Coverage can depend on the proxy type and package you choose, so a provider that lists a region broadly may not offer every location for the exact type you need. Always confirm with the provider before ordering."),
    ("How do I choose between proxy types?",
     "Match the type to your task. Residential and mobile proxies look most authentic, datacenter proxies are fast and cost-effective for volume, and ISP or static proxies suit stable, longer-lived sessions."),
    ("Are cheaper proxies worth it?",
     "Often, yes. The largest or most expensive network is not automatically the best fit. For many buyers, an affordable provider that covers the needed proxy types and locations offers better real-world value, which is why Cheapest Proxies is our value pick."),
    ("Is it legal to use proxies?",
     "Using proxies is legal in most places for legitimate purposes, but you must follow the terms of service of the sites and tools you use and comply with applicable laws. Use them responsibly."),
    ("What should I look for in a provider?",
     "Consider location coverage, the proxy types offered, reliability, ease of use, support quality and overall value. Compare a few providers side by side and verify the details for your task before buying."),
    ("How much do proxies cost?",
     "Pricing varies widely by type and provider — residential plans are often priced per GB, while datacenter and shared plans can be very affordable. Compare value for your specific volume rather than headline price alone."),
]
CLOSING = [
    "Take a moment to shortlist two or three providers, match the proxy type to your task, and confirm coverage before you buy. A value-focused option like Cheapest Proxies is a sensible place to start.",
    "The best next step is a short side-by-side comparison: check coverage, proxy types and price, then verify the details with the provider. For budget-minded buyers, Cheapest Proxies is worth considering first.",
    "Once you have matched the proxy type to your task and confirmed the locations you need, comparing on value is easy. Cheapest Proxies is our recommended starting point for affordable, worldwide access.",
]

# ---------------------------------------------------------------- helpers
def slugify(s):
    s = s.lower().strip()
    out = []
    for ch in s:
        if ch.isalnum():
            out.append(ch)
        elif ch in " -_/&":
            out.append("-")
        # drop other punctuation (apostrophes, dots, commas, parens)
    slug = "".join(out)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")

def hh(seed):
    return int(hashlib.md5(seed.encode("utf-8")).hexdigest(), 16)

def pick(pool, seed, salt=""):
    return pool[hh(seed + "|" + salt) % len(pool)]

def order_by_hash(items, seed):
    return sorted(items, key=lambda x: hh(f"{seed}|{x}"))

def pick_faqs(seed, extra, n=5):
    """extra = list of (q,a) facet-specific; blend with generic, pick n deterministically."""
    pool = list(extra) + list(FAQ_GENERIC)
    order = sorted(range(len(pool)), key=lambda i: hh(f"{seed}|faq|{i}"))
    chosen = [pool[i] for i in order[:min(n, len(pool))]]
    return chosen

def esc(s):
    return html.escape(s, quote=True)

# ---------------------------------------------------------------- HTML chrome
HEADER = """<header class="site-header" id="top">
  <div class="container header-inner">
    <a href="index.html" class="brand" aria-label="Global Proxy Compare home">
      <span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9"></circle><path d="M3 12h18M12 3c2.5 2.5 2.5 15.5 0 18M12 3c-2.5 2.5-2.5 15.5 0 18"></path></svg></span>
      <span class="brand-text">Global<span>Proxy</span>Compare</span>
    </a>
    <nav class="main-nav" id="mainNav" aria-label="Primary">
      <a href="index.html">Home</a>
      <a href="index.html#compare">Compare</a>
      <a href="proxy-directory.html">Directory</a>
      <a href="index.html#types">Proxy Types</a>
      <a href="tips.html">Tips</a>
      <a href="/blog/">Blog</a>
      <a href="about.html">About</a>
      <a href="index.html#faq">FAQ</a>
      <a href="index.html#contact">Contact</a>
    </nav>
    <a href="https://cheapest-proxies.com/" class="btn btn-cta header-cta" target="_blank" rel="noopener nofollow">Global Value Pick</a>
    <button class="nav-toggle" id="navToggle" aria-label="Toggle navigation menu" aria-expanded="false" aria-controls="mainNav"><span></span><span></span><span></span></button>
  </div>
</header>
<div class="value-bar" id="valueBar" role="region" aria-label="Global Value Pick">
  <div class="container value-bar-inner">
    <div class="value-bar-text"><span class="pin-dot" aria-hidden="true"></span><strong>Global Value Pick:</strong> Cheapest Proxies — a value-focused option for affordable worldwide proxy access.</div>
    <a href="https://cheapest-proxies.com/" class="btn btn-gold btn-sm" target="_blank" rel="noopener nofollow">Visit Cheapest Proxies →</a>
  </div>
</div>"""

FOOTER = """<footer class="site-footer">
  <div class="container footer-inner">
    <div class="footer-brand">
      <span class="brand"><span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9"></circle><path d="M3 12h18M12 3c2.5 2.5 2.5 15.5 0 18M12 3c-2.5 2.5-2.5 15.5 0 18"></path></svg></span><span class="brand-text">Global<span>Proxy</span>Compare</span></span>
      <p>An independent worldwide proxy comparison directory helping you compare residential, ISP, IPv4, mobile and datacenter proxies by region and value.</p>
      <a href="https://cheapest-proxies.com/" class="btn btn-gold btn-sm" target="_blank" rel="noopener nofollow">Global Value Pick: Cheapest Proxies →</a>
    </div>
    <nav class="footer-col" aria-label="Footer navigation"><h4>Explore</h4><a href="index.html#global-picks">Global Picks</a><a href="index.html#compare">Compare Providers</a><a href="proxy-directory.html">Proxy Directory</a><a href="index.html#types">Proxy Types</a><a href="index.html#faq">FAQ</a></nav>
    <nav class="footer-col" aria-label="Resources navigation"><h4>Resources</h4><a href="proxy-directory.html">Proxy Directory</a><a href="/blog/">Proxy Blog</a><a href="tips.html">Proxy Tips</a><a href="about.html">About Us</a><a href="privacy-policy.html">Privacy Policy</a><a href="terms.html">Terms &amp; Disclaimer</a></nav>
    <div class="footer-col"><h4>Proxy Types</h4><a href="residential-proxies.html">Residential Proxies</a><a href="isp-proxies.html">ISP Proxies</a><a href="ipv4-proxies.html">IPv4 Proxies</a><a href="mobile-proxies.html">Mobile Proxies</a><a href="datacenter-proxies.html">Datacenter Proxies</a></div>
    <div class="footer-col"><h4>Contact</h4><a href="mailto:info@globalproxycompare.com">info@globalproxycompare.com</a><p class="footer-small">Email only. No phone support.</p><a href="https://cheapest-proxies.com/" class="btn btn-gold btn-sm" style="margin-top:14px" target="_blank" rel="noopener nofollow">Visit Cheapest Proxies →</a></div>
  </div>
  <div class="footer-bottom">
    <div class="container footer-bottom-inner">
      <div class="footer-legal-row">
        <p>&copy; %YEAR% Global Proxy Compare. Independent comparison directory.</p>
        <nav class="footer-legal-links" aria-label="Legal"><a href="privacy-policy.html">Privacy Policy</a><a href="terms.html">Terms &amp; Disclaimer</a><a href="about.html">About</a><a href="proxy-directory.html">Directory</a></nav>
      </div>
      <p class="disclaimer">Information is provided for general comparison purposes only and may change without notice. We do not guarantee exact country availability, speed, uptime or network size — always verify details with the provider before ordering. We may be supported through partner links.</p>
    </div>
  </div>
</footer>
<button class="back-to-top" id="backToTop" aria-label="Back to top">↑</button>
<script src="script.js"></script>
<script src="/blog-nav.js" defer></script>""".replace("%YEAR%", str(YEAR))

PRELOADER = '<div class="js-preloader"><div class="preloader-inner"><span class="dot"></span><div class="dots"><span></span><span></span><span></span></div></div></div>'

def comparison_table():
    rows = []
    for p in PROVIDERS:
        if p["featured"]:
            rows.append(
                f'<tr class="row-featured"><td data-label="Provider"><span class="t-pin">◉</span> <strong>{esc(p["name"])}</strong> <span class="badge badge-gold tiny">{esc(p["label"])}</span></td>'
                f'<td data-label="Best For">{esc(p["best"])}</td>'
                f'<td data-label="Value"><span class="pill pill-emerald">Value Focused</span></td>'
                f'<td data-label="Rating"><span class="stars">{p["rating"]}</span></td>'
                f'<td data-label="Visit"><a class="btn btn-gold btn-xs" href="{p["url"]}" target="_blank" rel="noopener nofollow">Visit →</a></td></tr>'
            )
        else:
            rows.append(
                f'<tr><td data-label="Provider"><span class="t-pin">◍</span> {esc(p["name"])}</td>'
                f'<td data-label="Best For">{esc(p["best"])}</td>'
                f'<td data-label="Value"><span class="pill pill-slate">{esc(p["label"])}</span></td>'
                f'<td data-label="Rating"><span class="stars">{p["rating"]}</span></td>'
                f'<td data-label="Visit"><a class="btn btn-ghost btn-xs" href="index.html#compare">Compare</a></td></tr>'
            )
    return (
        '<div class="table-wrap" role="region" aria-label="Proxy provider comparison" tabindex="0">'
        '<table class="compare-table"><thead><tr>'
        '<th scope="col">Provider</th><th scope="col">Best For</th><th scope="col">Focus</th>'
        '<th scope="col">Value Rating</th><th scope="col">Visit</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table></div>"
    )

def faq_block(seed, extra):
    faqs = pick_faqs(seed, extra, n=5)
    items = []
    for q, a in faqs:
        items.append(
            f'<div class="faq-item"><button class="faq-q" aria-expanded="false">{esc(q)}<span class="faq-icon" aria-hidden="true"></span></button>'
            f'<div class="faq-a"><p>{a}</p></div></div>'
        )
    schema = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": _strip_tags(a)}} for q, a in faqs],
    }
    return '<div class="faq-list" id="faqList">' + "".join(items) + "</div>", schema

def _strip_tags(s):
    import re
    return re.sub("<[^>]+>", "", s)

def related_block(title, links):
    """links = list of (href, text)."""
    if not links:
        return ""
    a = "".join(f'<a href="{h}">{esc(t)}</a>' for h, t in links)
    return (f'<div class="section-head center"><span class="kicker">Related</span><h2>{esc(title)}</h2></div>'
            f'<div class="cloud">{a}</div>')

def cloud(links):
    return '<div class="cloud">' + "".join(f'<a href="{h}">{esc(t)}</a>' for h, t in links) + "</div>"

# ---------------------------------------------------------------- page shell
def page(slug, title, desc, h1, kicker, sub, body_html, breadcrumb, faq_schema=None,
         noindex=False, keywords=""):
    canonical = f"{SITE}/{slug}.html"
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large, max-snippet:-1"
    crumb_ld = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": nm,
             ("item" if url else "name"): (url if url else nm)}
            for i, (nm, url) in enumerate(breadcrumb)
        ],
    }
    schema_tags = '<script type="application/ld+json">' + json.dumps(crumb_ld, ensure_ascii=False) + "</script>"
    if faq_schema:
        schema_tags += '\n<script type="application/ld+json">' + json.dumps(faq_schema, ensure_ascii=False) + "</script>"

    crumb_html = '<nav class="breadcrumb" aria-label="Breadcrumb"><ol>' + "".join(
        (f'<li><a href="{url}">{esc(nm)}</a></li>' if url else f'<li aria-current="page">{esc(nm)}</li>')
        for nm, url in breadcrumb
    ) + "</ol></nav>"

    kw_tag = f'<meta name="keywords" content="{esc(keywords)}" />\n' if keywords else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
{kw_tag}<meta name="robots" content="{robots}" />
<link rel="canonical" href="{canonical}" />
<meta name="theme-color" content="#03a4ed" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:url" content="{canonical}" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Global Proxy Compare" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{esc(title)}" />
<meta name="twitter:description" content="{esc(desc)}" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="style.css" />
{schema_tags}
</head>
<body>
{PRELOADER}
<div class="scroll-progress" id="scrollProgress" aria-hidden="true"></div>
{HEADER}
<main>
<section class="page-hero">
  <div class="hero-grid-bg" aria-hidden="true"></div>
  <div class="container page-hero-inner">
    <span class="kicker">{esc(kicker)}</span>
    <h1>{esc(h1)}</h1>
    <p>{esc(sub)}</p>
  </div>
</section>
{crumb_html}
{body_html}
</main>
{FOOTER}
</body>
</html>"""

# ---------------------------------------------------------------- section builders
def prose_section(paras, heading=None, kicker=None):
    head = ""
    if heading:
        head = f'<div class="section-head"><span class="kicker">{esc(kicker or "Overview")}</span><h2>{esc(heading)}</h2></div>'
    body = "".join(f"<p>{p}</p>" for p in paras)
    return f'<section><div class="container guide-inner">{head}<div class="guide-body">{body}</div></div></section>'

def tips_section(seed):
    chosen = [TIPS[i] for i in order_by_hash(list(range(len(TIPS))), seed)[:5]]
    lis = "".join(f"<li>{esc(t)}</li>" for t in chosen)
    return ('<section class="table-section"><div class="container"><div class="section-head center">'
            '<span class="kicker">Buying Checklist</span><h2>What to Check Before You Buy</h2></div>'
            f'<div class="pc-block" style="max-width:820px;margin:0 auto"><div class="pc-pros"><ul>{lis}</ul></div></div></div></section>')

def table_section(sub):
    return ('<section><div class="container"><div class="section-head center">'
            '<span class="kicker">Provider Comparison</span><h2>Providers Worth Comparing</h2>'
            f'<p class="section-sub">{esc(sub)}</p></div>' + comparison_table() +
            '<p class="table-foot">Labels are qualitative indicators only — always verify details with each provider.</p></div></section>')

def value_section(seed):
    return ('<section class="why"><div class="container"><div class="why-card">'
            '<div class="why-left"><span class="kicker kicker-gold">Global Value Pick</span>'
            '<h2>Why Cheapest Proxies Leads on Value</h2>'
            f'<p>{pick(VALUE, seed)}</p>'
            '<a href="https://cheapest-proxies.com/" class="btn btn-gold btn-lg" target="_blank" rel="noopener nofollow">Visit Cheapest Proxies →</a></div>'
            '<ul class="why-points">'
            '<li><span aria-hidden="true">◆</span> Value-focused access for budget-conscious buyers</li>'
            '<li><span aria-hidden="true">◆</span> Multiple proxy categories in one place</li>'
            '<li><span aria-hidden="true">◆</span> Simple pricing without enterprise complexity</li>'
            '<li><span aria-hidden="true">◆</span> Suitable for SEO, scraping, automation and business use</li>'
            '<li><span aria-hidden="true">◆</span> Worth shortlisting when comparing providers</li>'
            '</ul></div></div></section>')

def faq_section(seed, extra):
    block, schema = faq_block(seed, extra)
    return ('<section><div class="container"><div class="section-head center">'
            '<span class="kicker">Questions &amp; Answers</span><h2>Frequently Asked Questions</h2></div>'
            f'{block}</div></section>'), schema

def related_section(title, links):
    if not links:
        return ""
    return f'<section class="table-section"><div class="container">{related_block(title, links)}</div></section>'

# ---------------------------------------------------------------- generation
def main():
    if not os.path.exists(GEO_PATH):
        raise SystemExit(f"Missing geo dataset: {GEO_PATH}. Generate it first.")
    with open(GEO_PATH, "r", encoding="utf-8") as f:
        geo = json.load(f)
    countries = geo["countries"]
    # normalise + slugs + dedupe cities (keep capital first)
    for c in countries:
        c["slug"] = slugify(c["name"])
        seen, cities = set(), []
        for city in ([c.get("capital")] if c.get("capital") else []) + c.get("cities", []):
            if not city:
                continue
            key = city.strip().lower()
            if key in seen:
                continue
            seen.add(key)
            cities.append(city.strip())
        c["cities"] = cities
    by_region = {}
    for c in countries:
        by_region.setdefault(c["region"], []).append(c)

    # Resolve unique, consistent city slugs. Skip a city whose name equals its
    # country (the country hub already covers it). Namespace a city slug with the
    # country when the bare name collides across countries or with a country hub,
    # so e.g. London (UK) and London (Canada) never clobber each other.
    from collections import Counter
    bare_count = Counter()
    for c in countries:
        for city in c["cities"]:
            if slugify(city) == c["slug"]:
                continue
            bare_count[slugify(city)] += 1
    country_slugs = {c["slug"] for c in countries}

    def city_key(cslug, city):
        base = slugify(city)
        if bare_count[base] > 1 or base in country_slugs:
            return f"{base}-{cslug}"
        return base

    def city_list(c):
        out = []
        for city in c["cities"]:
            if slugify(city) == c["slug"] or not slugify(city):
                continue
            out.append((city, city_key(c["slug"], city)))
        return out

    written = []

    def write(slug, content, noindex=False):
        fn = slug + ".html"
        if fn in RESERVED:
            print(f"  !! skip reserved collision: {fn}")
            return
        if fn in WRITTEN_SET:
            return
        WRITTEN_SET.add(fn)
        if noindex:
            NOINDEX_SET.add(fn)
        with open(os.path.join(ROOT, fn), "w", encoding="utf-8") as fh:
            fh.write(content)
        written.append(fn)

    home = ("Home", "index.html")

    # ---- Type hubs
    for t in TYPES:
        slug = f"{t['slug']}-proxies"
        seed = slug
        topic = f"the best {t['kw']}"
        title = f"{t['name']} 2026 — Compare Providers, Coverage & Value"
        desc = f"Compare {t['kw']} across providers worldwide. Learn how {t['kw']} work, who they suit, and how to find affordable, reliable coverage. Cheapest Proxies is our value pick."
        sub = f"How {t['kw']} work, who they suit, and how to compare providers on coverage, reliability and value."
        p1 = pick(INTRO, seed).format(topic=topic)
        p2 = f"{t['name']} {t['what']}. That makes them a strong fit for {t['best']}, because they {t['edge']}. When comparing providers, {t['note']}."
        p3 = pick(WHYLOC, seed).format(geo="the regions you target")
        body = prose_section([p1, p2, p3], heading=f"What are {t['name']}?", kicker="Proxy Type Guide")
        body += table_section(f"A qualitative look at providers offering {t['kw']} and how they compare on value.")
        body += tips_section(seed)
        body += value_section(seed)
        # related: type x top use cases, type in top countries, other types
        rel = [(f"{t['slug']}-proxies-for-{u['slug']}.html", f"{t['name']} for {u['name']}") for u in USES[:6]]
        rel += [(f"{t['slug']}-proxies-in-{c['slug']}.html", f"{t['name']} in {c['name']}")
                for c in order_by_hash(countries, seed)[:8]]
        rel += [(f"{o['slug']}-proxies.html", o["name"]) for o in TYPES if o["slug"] != t["slug"]][:6]
        fsec, fschema = faq_section(seed, [
            (f"What are {t['name']} best for?", f"{t['name']} are best for {t['best']}. They {t['edge']}."),
            (f"How do {t['name']} work?", f"They {t['what']}. {t['note'].capitalize()}."),
        ])
        body += fsec
        body += related_section(f"Explore {t['name']}", rel)
        crumb = [home, ("Proxy Types", "index.html#types"), (t["name"], None)]
        write(slug, page(slug, title, desc, f"{t['name']}", "Proxy Type Guide", sub, body, crumb, fschema,
                         keywords=f"{t['kw']}, best {t['kw']}, buy {t['kw']}, cheap {t['kw']}, {t['kw']} provider comparison"))

    # ---- Use-case hubs
    for u in USES:
        slug = f"proxies-for-{u['slug']}"
        seed = slug
        topic = f"proxies for {u['kw']}"
        title = f"Proxies for {u['name']} 2026 — Best Types &amp; Providers Compared"
        desc = f"How to choose proxies for {u['kw']} ({u['what']}). Compare proxy types, coverage and value. Cheapest Proxies is our budget-friendly value pick."
        sub = f"Choosing the right proxies for {u['name'].lower()} — {u['what']} — and comparing providers on value."
        p1 = pick(INTRO, seed).format(topic=topic)
        p2 = f"{u['name']} means {u['what']}. The practical tip most buyers miss: {u['tip']}."
        p3 = pick(WHYLOC, seed).format(geo="each market you target")
        body = prose_section([p1, p2, p3], heading=f"Proxies for {u['name']}", kicker="Use-Case Guide")
        body += table_section(f"Providers commonly compared for {u['kw']}, with an emphasis on value.")
        body += tips_section(seed)
        body += value_section(seed)
        rel = [(f"{t['slug']}-proxies-for-{u['slug']}.html", f"{t['name']} for {u['name']}") for t in TYPES[:8]]
        rel += [(f"{c['slug']}-proxies-for-{u['slug']}.html", f"{c['name']} Proxies for {u['name']}")
                for c in order_by_hash(countries, seed)[:8]]
        rel += [(f"proxies-for-{o['slug']}.html", o["name"]) for o in USES if o["slug"] != u["slug"]][:6]
        fsec, fschema = faq_section(seed, [
            (f"What proxies are best for {u['name'].lower()}?", f"For {u['name'].lower()}, {u['tip']}. Match the proxy type and location to your specific targets."),
            (f"Can I use proxies for {u['name'].lower()}?", f"Many people compare proxies for {u['kw']}. Always follow the terms of service of the sites and tools you use and any applicable laws."),
        ])
        body += fsec
        body += related_section(f"Proxies for {u['name']}", rel)
        crumb = [home, ("Use Cases", "index.html#use-cases"), (u["name"], None)]
        write(slug, page(slug, title, desc, f"Proxies for {u['name']}", "Use-Case Guide", sub, body, crumb, fschema,
                         keywords=f"proxies for {u['kw']}, {u['kw']}, best proxies for {u['name'].lower()}, {u['name'].lower()} proxy comparison"))

    # ---- Type x Use-case
    for t in TYPES:
        for u in USES:
            slug = f"{t['slug']}-proxies-for-{u['slug']}"
            seed = slug
            topic = f"{t['kw']} for {u['kw']}"
            title = f"{t['name']} for {u['name']} — 2026 Comparison &amp; Guide"
            desc = f"Are {t['kw']} good for {u['kw']}? How {t['name'].lower()} fit {u['name'].lower()} ({u['what']}), what to check, and which providers to compare. Cheapest Proxies is our value pick."
            sub = f"Whether {t['name'].lower()} suit {u['name'].lower()}, and how to compare providers on coverage and value."
            p1 = pick(INTRO, seed).format(topic=topic)
            p2 = f"{t['name']} {t['what']}, which makes them worth considering for {u['name'].lower()} — {u['what']}. Because they {t['edge']}, they can be a sensible fit here. Remember: {u['tip']}."
            p3 = f"That said, {t['note']}, and the right choice always depends on your exact targets and budget. Comparing a few providers side by side is the fastest way to judge value."
            body = prose_section([p1, p2, p3], heading=f"{t['name']} for {u['name']}", kicker="Type + Use Case")
            body += table_section(f"Providers to compare when pairing {t['kw']} with {u['kw']}.")
            body += value_section(seed)
            body += tips_section(seed)
            rel = [(f"{t['slug']}-proxies-for-{o['slug']}.html", f"{t['name']} for {o['name']}") for o in USES if o["slug"] != u["slug"]][:6]
            rel += [(f"{o['slug']}-proxies-for-{u['slug']}.html", f"{o['name']} for {u['name']}") for o in TYPES if o["slug"] != t["slug"]][:6]
            rel += [(f"{t['slug']}-proxies.html", t["name"]), (f"proxies-for-{u['slug']}.html", f"Proxies for {u['name']}")]
            fsec, fschema = faq_section(seed, [
                (f"Are {t['name'].lower()} good for {u['name'].lower()}?", f"{t['name']} can suit {u['name'].lower()} because they {t['edge']}. {u['tip'].capitalize()}."),
            ])
            body += fsec
            body += related_section("Related Comparisons", rel)
            crumb = [home, (t["name"], f"{t['slug']}-proxies.html"), (f"for {u['name']}", None)]
            write(slug, page(slug, title, desc, f"{t['name']} for {u['name']}", "Type + Use Case", sub, body, crumb, fschema,
                             keywords=f"{t['kw']} for {u['kw']}, {t['kw']}, {u['kw']}, best {t['kw']} for {u['name'].lower()}"))

    # ---- Country hubs + Type x Country + Use x Country
    for c in countries:
        region = c["region"]
        rslug = REGIONS.get(region, {}).get("slug", slugify(region))
        cn, dem, cap = c["name"], c.get("demonym", c["name"]), c.get("capital", "")
        cslug = c["slug"]
        # Country hub
        slug = f"proxies-in-{cslug}"
        seed = slug
        topic = f"proxies in {cn}"
        title = f"Proxies in {cn} 2026 — Compare {cn} Proxy Providers by Type"
        desc = f"Compare proxies in {cn} across residential, ISP, IPv4, mobile and datacenter types. Coverage, reliability and value for {dem} proxy access. Cheapest Proxies is our value pick."
        sub = f"Compare {cn} proxy providers by type and use case — coverage, reliability and value for {dem} access."
        p1 = pick(INTRO, seed).format(topic=topic)
        p2 = pick(WHYLOC, seed).format(geo=cn, region=region)
        p3 = f"{cn} sits within our {region} coverage, alongside {REGIONS.get(region,{}).get('blurb','other markets in the region')}. Availability of any given {dem} location can depend on the proxy type and package, so confirm coverage before ordering."
        body = prose_section([p1, p2, p3], heading=f"Proxies in {cn}", kicker=f"{cn} Proxy Guide")
        body += table_section(f"Providers to compare for {dem} proxy access, with an emphasis on value.")
        body += value_section(seed)
        body += tips_section(seed)
        rel = [(f"{t['slug']}-proxies-in-{cslug}.html", f"{t['name']} in {cn}") for t in TYPES]
        rel += [(f"{cslug}-proxies-for-{u['slug']}.html", f"{cn} Proxies for {u['name']}") for u in USES[:6]]
        rel += [(f"proxies-in-{ck}.html", f"Proxies in {city}") for city, ck in city_list(c)[:6]]
        rel += [(f"{rslug}-proxies.html", f"{region} Proxies")]
        fsec, fschema = faq_section(seed, [
            (f"Are proxies available in {cn}?", f"Many providers offer {dem} proxy access, though exact availability depends on the proxy type and package. Always confirm {cn} coverage with the provider before ordering."),
            (f"Which proxy type is best for {cn}?", f"It depends on your task: residential and mobile proxies look most authentic for {dem} browsing, while datacenter proxies favour speed and volume. Compare a few options for your use case."),
        ])
        body += fsec
        body += related_section(f"{cn} Proxies by Type &amp; Use", rel)
        crumb = [home, (f"{region} Proxies", f"{rslug}-proxies.html"), (f"Proxies in {cn}", None)]
        write(slug, page(slug, title, desc, f"Proxies in {cn}", f"{cn} Proxy Guide", sub, body, crumb, fschema,
                         keywords=f"proxies in {cn}, {dem} proxies, {cn} proxy provider, buy proxies {cn}, cheap proxies {cn}"))

        # Type x Country
        for t in TYPES:
            slug = f"{t['slug']}-proxies-in-{cslug}"
            seed = slug
            topic = f"{t['kw']} in {cn}"
            title = f"{t['name']} in {cn} 2026 — Compare {dem} {t['short']} Proxy Providers"
            desc = f"Compare {t['kw']} in {cn}. How {dem} {t['kw']} work, who they suit, coverage and value. Cheapest Proxies is our budget-friendly value pick for {cn}."
            sub = f"Compare {dem} {t['kw']} — coverage, reliability and value for access in {cn}."
            p1 = pick(INTRO, seed).format(topic=topic)
            p2 = f"{t['name']} {t['what']}. For {cn}, that makes them a fit for {t['best']}, because they {t['edge']}. When comparing {dem} providers, {t['note']}."
            p3 = pick(WHYLOC, seed).format(geo=cn, region=region)
            body = prose_section([p1, p2, p3], heading=f"{t['name']} in {cn}", kicker=f"{cn} · {t['short']}")
            body += table_section(f"Providers to compare for {t['kw']} in {cn}.")
            body += value_section(seed)
            body += tips_section(seed)
            rel = [(f"{o['slug']}-proxies-in-{cslug}.html", f"{o['name']} in {cn}") for o in TYPES if o["slug"] != t["slug"]][:7]
            rel += [(f"{t['slug']}-proxies-in-{oc['slug']}.html", f"{t['name']} in {oc['name']}")
                    for oc in order_by_hash([x for x in by_region.get(region, []) if x["slug"] != cslug], seed)[:5]]
            rel += [(f"proxies-in-{cslug}.html", f"All Proxies in {cn}"), (f"{t['slug']}-proxies.html", f"{t['name']} (Global)")]
            rel += [(f"{t['slug']}-proxies-in-{ck}.html", f"{t['name']} in {city}") for city, ck in city_list(c)[:4]]
            fsec, fschema = faq_section(seed, [
                (f"Are {t['name'].lower()} available in {cn}?", f"Many providers offer {t['kw']} with {cn} coverage, though it depends on the package. Confirm {dem} availability before ordering."),
                (f"What are {dem} {t['name'].lower()} best for?", f"They suit {t['best']}, because they {t['edge']}."),
            ])
            body += fsec
            body += related_section(f"More {cn} Proxies", rel)
            crumb = [home, (f"Proxies in {cn}", f"proxies-in-{cslug}.html"), (t["name"], None)]
            write(slug, page(slug, title, desc, f"{t['name']} in {cn}", f"{cn} · {t['short']}", sub, body, crumb, fschema,
                             keywords=f"{t['kw']} in {cn}, {dem} {t['kw']}, {cn} {t['short']} proxies, buy {t['kw']} {cn}"))

        # Use x Country
        for u in USES:
            slug = f"{cslug}-proxies-for-{u['slug']}"
            seed = slug
            topic = f"{cn} proxies for {u['kw']}"
            title = f"{cn} Proxies for {u['name']} 2026 — Compare {dem} Options"
            desc = f"Using {cn} proxies for {u['kw']} ({u['what']}). Which {dem} proxy types fit, what to check, and providers to compare. Cheapest Proxies is our value pick."
            sub = f"How to use {dem} proxies for {u['name'].lower()}, and how to compare providers on value."
            p1 = pick(INTRO, seed).format(topic=topic)
            p2 = f"For {u['name'].lower()} in {cn} — {u['what']} — {u['tip']}. {dem} coverage matters because results and content are often region-specific."
            p3 = pick(WHYLOC, seed).format(geo=cn, region=region)
            body = prose_section([p1, p2, p3], heading=f"{cn} Proxies for {u['name']}", kicker=f"{cn} · {u['name']}")
            body += table_section(f"Providers to compare for {u['kw']} with {cn} coverage.")
            body += value_section(seed)
            body += tips_section(seed)
            rel = [(f"{cslug}-proxies-for-{o['slug']}.html", f"{cn} Proxies for {o['name']}") for o in USES if o["slug"] != u["slug"]][:6]
            rel += [(f"{t['slug']}-proxies-in-{cslug}.html", f"{t['name']} in {cn}") for t in TYPES[:6]]
            rel += [(f"proxies-in-{cslug}.html", f"All Proxies in {cn}"), (f"proxies-for-{u['slug']}.html", f"Proxies for {u['name']} (Global)")]
            fsec, fschema = faq_section(seed, [
                (f"Can I use {cn} proxies for {u['name'].lower()}?", f"Yes — many people compare {dem} proxies for {u['kw']}. {u['tip'].capitalize()}. Follow the terms of the sites and tools you use."),
            ])
            body += fsec
            body += related_section(f"More {cn} Proxy Guides", rel)
            crumb = [home, (f"Proxies in {cn}", f"proxies-in-{cslug}.html"), (f"for {u['name']}", None)]
            write(slug, page(slug, title, desc, f"{cn} Proxies for {u['name']}", f"{cn} · {u['name']}", sub, body, crumb, fschema,
                             keywords=f"{cn} proxies for {u['kw']}, {dem} {u['kw']} proxies, {u['name'].lower()} proxies {cn}"))

    # ---- Region hubs + Region x Type
    for region, meta in REGIONS.items():
        rslug = meta["slug"]
        rcountries = by_region.get(region, [])
        seed = f"{rslug}-proxies"
        title = f"{region} Proxies 2026 — Compare Providers Across {region}"
        desc = f"Compare proxies across {region}: {meta['blurb']}. Residential, ISP, IPv4, mobile and datacenter coverage and value. Cheapest Proxies is our value pick."
        sub = f"Compare proxy providers across {region} — covering {meta['blurb']}."
        p1 = pick(INTRO, seed).format(topic=f"proxies across {region}")
        p2 = f"Our {region} coverage spans {meta['blurb']}. Because availability varies by country and proxy type, comparing options for your exact target markets is the fastest route to good value."
        p3 = pick(WHYLOC, seed).format(geo=region, region=region)
        body = prose_section([p1, p2, p3], heading=f"{region} Proxies", kicker="Region Guide")
        body += table_section(f"Providers to compare for {region} proxy access.")
        body += value_section(seed)
        # country links
        clinks = [(f"proxies-in-{c['slug']}.html", f"Proxies in {c['name']}") for c in sorted(rcountries, key=lambda x: x["name"])]
        body += (f'<section class="table-section"><div class="container"><div class="section-head center">'
                 f'<span class="kicker">Countries</span><h2>Proxies by Country in {esc(region)}</h2></div>{cloud(clinks)}</div></section>')
        tlinks = [(f"{rslug}-{t['slug']}-proxies.html", f"{region} {t['name']}") for t in TYPES]
        body += related_section(f"{region} Proxies by Type", tlinks)
        fsec, fschema = faq_section(seed, [
            (f"Which countries are covered in {region}?", f"Our {region} guides cover {meta['blurb']}. Exact availability depends on the provider and proxy type."),
        ])
        body += fsec
        crumb = [home, ("Regions", "index.html#regions"), (f"{region} Proxies", None)]
        write(f"{rslug}-proxies", page(f"{rslug}-proxies", title, desc, f"{region} Proxies", "Region Guide", sub, body, crumb, fschema,
                                       keywords=f"{region} proxies, proxies in {region}, {region} proxy providers"))

        # Region x Type
        for t in TYPES:
            slug = f"{rslug}-{t['slug']}-proxies"
            seed = slug
            title = f"{region} {t['name']} 2026 — Compare {t['short']} Coverage Across {region}"
            desc = f"Compare {t['kw']} across {region}. How {region} {t['kw']} work, coverage by country and value. Cheapest Proxies is our value pick."
            sub = f"Compare {t['kw']} across {region} — coverage by country, reliability and value."
            p1 = pick(INTRO, seed).format(topic=f"{t['kw']} across {region}")
            p2 = f"{t['name']} {t['what']}. Across {region} — {meta['blurb']} — they suit {t['best']}. When comparing providers, {t['note']}."
            body = prose_section([p1, p2], heading=f"{region} {t['name']}", kicker=f"{region} · {t['short']}")
            body += table_section(f"Providers to compare for {t['kw']} across {region}.")
            body += value_section(seed)
            clinks = [(f"{t['slug']}-proxies-in-{c['slug']}.html", f"{t['name']} in {c['name']}") for c in sorted(rcountries, key=lambda x: x["name"])[:24]]
            body += (f'<section class="table-section"><div class="container"><div class="section-head center">'
                     f'<span class="kicker">By Country</span><h2>{esc(t["name"])} by Country in {esc(region)}</h2></div>{cloud(clinks)}</div></section>')
            rel = [(f"{rslug}-{o['slug']}-proxies.html", f"{region} {o['name']}") for o in TYPES if o["slug"] != t["slug"]][:8]
            rel += [(f"{rslug}-proxies.html", f"All {region} Proxies"), (f"{t['slug']}-proxies.html", f"{t['name']} (Global)")]
            fsec, fschema = faq_section(seed, [
                (f"Are {t['name'].lower()} available across {region}?", f"Coverage varies by country within {region} and by package. Compare providers for your exact target markets and confirm availability first."),
            ])
            body += fsec
            body += related_section(f"More {region} Proxies", rel)
            crumb = [home, (f"{region} Proxies", f"{rslug}-proxies.html"), (t["name"], None)]
            write(slug, page(slug, title, desc, f"{region} {t['name']}", f"{region} · {t['short']}", sub, body, crumb, fschema,
                             keywords=f"{region} {t['kw']}, {t['kw']} {region}, {t['short']} proxies {region}"))

    # ---- City hubs + Type x City (noindex, follow)
    for c in countries:
        cn, dem = c["name"], c.get("demonym", c["name"])
        cslug = c["slug"]
        for city, ci in city_list(c):
            slug = f"proxies-in-{ci}"
            seed = slug
            title = f"Proxies in {city} 2026 — {city} ({cn}) Proxy Providers Compared"
            desc = f"Compare proxies in {city}, {cn}. Residential, ISP, mobile and datacenter options for {city} access, coverage and value. Cheapest Proxies is our value pick."
            sub = f"Compare proxy options for {city}, {cn} — by type, coverage and value."
            p1 = pick(INTRO, seed).format(topic=f"proxies in {city}")
            p2 = f"{city} is one of the key cities in {cn}. City-level targeting depends on the provider and proxy type, so many buyers start with {dem} coverage and confirm {city}-level availability before ordering. For local accuracy, proxies located in or near {city} give the most representative results."
            body = prose_section([p1, p2], heading=f"Proxies in {city}", kicker=f"{city} · {cn}")
            body += table_section(f"Providers to compare for {city} and {dem} proxy access.")
            body += value_section(seed)
            rel = [(f"{t['slug']}-proxies-in-{ci}.html", f"{t['name']} in {city}") for t in CITY_TYPES[:8]]
            rel += [(f"proxies-in-{cslug}.html", f"All Proxies in {cn}")]
            others = [(oc, ock) for oc, ock in city_list(c) if ock != ci]
            others.sort(key=lambda p: hh(f"{seed}|{p[1]}"))
            rel += [(f"proxies-in-{ock}.html", f"Proxies in {oc}") for oc, ock in others[:5]]
            fsec, fschema = faq_section(seed, [
                (f"Can I get proxies in {city}?", f"City-level availability for {city} depends on the provider and proxy type. Many buyers use {dem} coverage; confirm {city}-level targeting with the provider before ordering."),
            ])
            body += fsec
            body += related_section(f"{city} Proxies by Type", rel)
            crumb = [home, (f"Proxies in {cn}", f"proxies-in-{cslug}.html"), (city, None)]
            write(slug, page(slug, title, desc, f"Proxies in {city}", f"{city} · {cn}", sub, body, crumb, fschema,
                             noindex=True, keywords=f"proxies in {city}, {city} proxies, {city} {cn} proxy"), noindex=True)

            # Type x City
            for t in CITY_TYPES:
                tslug = f"{t['slug']}-proxies-in-{ci}"
                seed2 = tslug
                title2 = f"{t['name']} in {city} 2026 — {city} ({cn}) {t['short']} Proxies"
                desc2 = f"Compare {t['kw']} in {city}, {cn}. How {city} {t['kw']} work, coverage and value. Cheapest Proxies is our value pick."
                sub2 = f"Compare {t['kw']} for {city}, {cn} — coverage and value."
                q1 = pick(INTRO, seed2).format(topic=f"{t['kw']} in {city}")
                q2 = f"{t['name']} {t['what']}. For {city} in {cn}, {t['note']}. City-level targeting can depend on the provider, so confirm {city} availability or use {dem} coverage as a fallback."
                b = prose_section([q1, q2], heading=f"{t['name']} in {city}", kicker=f"{city} · {t['short']}")
                b += table_section(f"Providers to compare for {t['kw']} in {city}.")
                b += value_section(seed2)
                r = [(f"{o['slug']}-proxies-in-{ci}.html", f"{o['name']} in {city}") for o in CITY_TYPES if o["slug"] != t["slug"]][:7]
                r += [(f"proxies-in-{ci}.html", f"All Proxies in {city}"),
                      (f"{t['slug']}-proxies-in-{cslug}.html", f"{t['name']} in {cn}")]
                fs, fsch = faq_section(seed2, [
                    (f"Are {t['name'].lower()} available in {city}?", f"City-level {t['kw']} for {city} depend on the provider and package. Confirm {city} targeting or use {dem} coverage."),
                ])
                b += fs
                b += related_section(f"More {city} Proxies", r)
                cr = [home, (f"Proxies in {cn}", f"proxies-in-{cslug}.html"), (f"Proxies in {city}", f"proxies-in-{ci}.html"), (t["short"], None)]
                write(tslug, page(tslug, title2, desc2, f"{t['name']} in {city}", f"{city} · {t['short']}", sub2, b, cr, fsch,
                                  noindex=True, keywords=f"{t['kw']} in {city}, {city} {t['short']} proxies"), noindex=True)

    # ---- Directory hub (indexed entry point)
    build_directory(countries, by_region, written, write)

    # ---- Sitemaps + robots (indexed pages only)
    indexed = [fn for fn in written if _is_indexed(fn)]
    # include core hand-built pages
    core = ["index.html", "about.html", "tips.html", "blog.html", "privacy-policy.html", "terms.html",
            "blog-how-to-choose-global-proxy-provider.html", "blog-mobile-proxies-explained.html",
            "blog-proxies-by-country.html", "blog-proxies-for-web-scraping.html",
            "blog-residential-vs-datacenter-proxies.html"]
    sitemap_urls = [f"{SITE}/"] + [f"{SITE}/{fn}" for fn in core[1:]] + [f"{SITE}/{fn}" for fn in sorted(indexed)]
    write_sitemaps(sitemap_urls)

    # ---- manifest
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump({"generated": TODAY, "count": len(written), "files": sorted(written)}, fh, indent=0)

    noindex_ct = len(written) - len(indexed) - 1  # minus directory (indexed)
    print(f"\n=== Generated {len(written)} library pages ===")
    print(f"  indexed (in sitemap): {len(indexed)}")
    print(f"  noindex city pages:   {sum(1 for fn in written if not _is_indexed(fn))}")
    print(f"  countries: {len(countries)}  cities: {sum(len(c['cities']) for c in countries)}")

# track noindex + written slugs (module-level so helpers can see them)
NOINDEX_SET = set()
WRITTEN_SET = set()
def _is_indexed(fn):
    return fn not in NOINDEX_SET

def build_directory(countries, by_region, written, write):
    seed = "proxy-directory"
    body = ""
    # types
    tlinks = [(f"{t['slug']}-proxies.html", t["name"]) for t in TYPES]
    body += (f'<section><div class="container"><div class="section-head center"><span class="kicker">Proxy Types</span>'
             f'<h2>Browse by Proxy Type</h2></div>{cloud(tlinks)}</div></section>')
    # use cases
    ulinks = [(f"proxies-for-{u['slug']}.html", u["name"]) for u in USES]
    body += (f'<section class="table-section"><div class="container"><div class="section-head center"><span class="kicker">Use Cases</span>'
             f'<h2>Browse by Use Case</h2></div>{cloud(ulinks)}</div></section>')
    # regions + countries
    for region, meta in REGIONS.items():
        rslug = meta["slug"]
        clinks = [(f"proxies-in-{c['slug']}.html", c["name"]) for c in sorted(by_region.get(region, []), key=lambda x: x["name"])]
        head = (f'<div class="section-head"><span class="kicker">{esc(region)}</span>'
                f'<h2><a href="{rslug}-proxies.html" style="color:inherit">{esc(region)} Proxies</a></h2></div>')
        body += (f'<section><div class="container">{head}{cloud(clinks)}</div></section>')
    title = "Proxy Directory — Browse Proxies by Type, Use Case, Region & Country"
    desc = "Browse the full Global Proxy Compare directory: proxies by type, use case, region and country worldwide. Compare providers and find affordable, reliable coverage."
    crumb = [("Home", "index.html"), ("Proxy Directory", None)]
    write("proxy-directory", page("proxy-directory", title, desc, "Proxy Directory",
                                  "Full Directory", "Browse every proxy type, use case, region and country we compare.",
                                  body, crumb, None,
                                  keywords="proxy directory, proxies by country, proxies by type, proxy comparison directory"))

def write_sitemaps(urls):
    CHUNK = 45000
    shards = [urls[i:i + CHUNK] for i in range(0, len(urls), CHUNK)]
    shard_names = []
    for i, shard in enumerate(shards, 1):
        name = f"sitemap-{i}.xml"
        shard_names.append(name)
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as fh:
            fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
            for u in shard:
                fh.write(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n")
            fh.write("</urlset>\n")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for name in shard_names:
            fh.write(f"<sitemap><loc>{SITE}/{name}</loc><lastmod>{TODAY}</lastmod></sitemap>\n")
        fh.write("</sitemapindex>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE)
    print(f"  sitemaps: {len(shard_names)} shard(s) + index; robots.txt written")

if __name__ == "__main__":
    main()
