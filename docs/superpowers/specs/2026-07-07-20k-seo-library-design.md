# Global Proxy Compare — 20k Programmatic SEO Library (Design)

Date: 2026-07-07

## Goal
Add ~20,000 SEO-optimized, interlinked pages to globalproxycompare.com. Purely additive — existing pages, blog, and the Onix Digital theme (shared `style.css`) stay untouched. Pages reuse the shared `style.css`/`script.js` so they match the site design.

## Page matrix (~20k)
Facets: proxy **types** (~12), **use cases** (~20), **countries** (~150), 7 **regions**, and **cities** (~1,300) for long-tail volume.

| Family | URL pattern | ~Count | Index |
|---|---|---|---|
| Type × Country | `residential-proxies-in-germany.html` | 1,800 | index |
| Use-case × Country | `germany-proxies-for-web-scraping.html` | 3,000 | index |
| Type × Use-case | `residential-proxies-for-seo.html` | 240 | index |
| Country hub | `proxies-in-germany.html` | 150 | index |
| Type hub | `residential-proxies.html` | 12 | index |
| Use-case hub | `proxies-for-web-scraping.html` | 20 | index |
| Region hub + Region×Type | `europe-proxies.html`, `europe-residential-proxies.html` | ~100 | index |
| City hub | `proxies-in-berlin.html` | ~1,300 | noindex,follow |
| Type × City | `residential-proxies-in-berlin.html` | ~13,000 | noindex,follow |

Indexed core ≈ 5,300; cities fill to ~20,000. City pages are `noindex,follow` (long-tail capture, penalty-safe). Tune pools to land ~20k.

## Per-page content (unique, not spun)
- Unique title / meta description / canonical / OG / H1, keyword-templated.
- 700–1,100 words from **rotating content pools** chosen by a per-slug deterministic hash → no two pages identical.
- Onix sections (shared CSS): page-hero + breadcrumb, intro prose, mini comparison table, "Cheapest Proxies" value-pick CTA, type/region/use-case explainer, FAQ (4–6 Q) with schema, **Related pages** block.
- Schema: `BreadcrumbList` + `FAQPage` (+ `ItemList` on hubs).

## Interlinking
Every page links to: same country → other types; same type → other countries; related use-cases; parent hubs; nearby cities. Hubs link to children. Homepage/footer link to a new `proxy-directory.html` hub so nothing is orphaned.

## Delivery
- Data-driven, idempotent Python generator `tools/generate_seo_library.py` consuming `tools/data/geo.json` (countries/regions/cities) + inline type/use-case pools.
- Outputs: flat `.html` in site root, chunked `sitemap.xml` (+ index), `robots.txt`, `proxy-directory.html` hub.
- Re-runnable; writes a manifest and prints counts. Template generator (not LLM-per-page) for speed/consistency.

## Non-goals
No change to existing pages' content, blog, or theme (only additive footer link to the directory hub).
