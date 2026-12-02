# Review contract

## Report and comparison

Record review date, environment, site and host, deployment evidence if known, business goals, sampled URLs and how they were selected, prior audit identity, first-party properties and filters, windows, applicable practice sources, and access gaps. Prefer a template-level finding when multiple URLs show the same root cause. Provide enough examples to support its scope.

Each finding includes a stable ID, affected URLs/template, dated observation and source, significance and confidence, priority, recommendation, verification step and prior disposition. Choose IDs for the underlying problem rather than dates or guessed causes. Use `new`, `unchanged`, `resolved` (fresh evidence), `regressed` (previously resolved, observed again), `not_rechecked` or `not_applicable` with a reason. Keep owner decisions (such as deferred) and changes in guidance separately recorded. Cite the source URL in addition to the practice ID.

## Evidence guide

| Question | Preferred evidence | Limit |
| --- | --- | --- |
| Can a URL be fetched and rendered as intended? | Actual GET chain, headers, source and rendered page. Compare sitemap, internal navigation and URLs in the canonical/hreflang set. | An HTTP success, robots allowance or sitemap listing alone cannot establish indexing. |
| Is the page indexed by a specific engine? | Relevant engine's URL inspection on the matching property. Record inspected/indexed version dates or reported canonical if available. | A live eligibility test, generic search query and indexing request answer other questions. |
| How did Google Search performance change? | Match date ranges, property, dimensions, search type and filters. Check preliminary data, row limits and canonical or property aggregation. | Chart and row totals can differ. First-party metrics are measured only within their reported scope. |
| How did Google Search generative AI visibility change? | Dedicated report when available. Specify supported surface, clicks, impressions, CTR, search type and granularity. Consult the Search generative AI control's effective value and inheritance when relevant. | Report availability and property scope matter. Coverage includes AI Overviews and AI Mode for Search. A missing report is an unknown. Gemini app and other non-Search products are outside this report. |
| How did Bing AI visibility change? | Bing Webmaster Tools AI Performance citations and referenced pages, and related Insights or Topics Portfolio when available and relevant. | Approximate topic-level metrics, grounding queries and opportunity ranges have their own scope. Citations, impressions and visits are different measures. |
| Is content eligible for a particular AI search surface? | Inspect named crawler policy and response, current platform controls and URL evidence. Check provider scope and crawler purpose in the source guidance. | Search crawlers, training crawlers and user-requested fetches have distinct purposes. Eligible content may never appear in the sampled answers. |
| Did the user experience or business results change? | Field CWV with device, time window and URL/origin coverage. For leads, use authorized analytics and confirmed outcome records where available. | Lab scores are diagnostic. Consent, missing referral data and attribution limit what traffic and conversions establish. |

For a controlled manual AI visibility sample, log surface, prompt, locale, date, logged-in state when relevant and returned source URL. Repeat a stable prompt set if comparing over time and disclose variability. Avoid using a synthetic score or inferring causation from a before/after result where other changes were uncontrolled.

## Optional collector

Run `python3 /path/to/seo-geo-review/scripts/collect.py https://example.com/ --limit 50` for bounded same-origin public HTML discovery. The limit covers page requests, including failures, with one additional robots.txt request. The script uses Python's robots parser for its own user agent, enforces a response size bound and request timeout, and queues only same-origin links and redirects. A missing robots.txt response (HTTP 404) is accepted. An inaccessible or oversized robots.txt stops collection. Do not equate its parser or headers with any specific search crawler.

The script is a sample collector for an explicitly scoped public website. Use a public HTTP(S) start URL with no credentials, private paths or sensitive query values. Review the report for response limits, rendered-only links, skipped or uncollected pages, and other coverage gaps. A collector result does not verify indexing or answer inclusion.
