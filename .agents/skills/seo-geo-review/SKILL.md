---
name: seo-geo-review
description: Audit a website's technical SEO, content, and visibility in generative search. Use for crawl and index checks, repeat audits, and interpreting Search Console, Bing, analytics or field data. Produces prioritized findings with evidence. Site changes require separate scope.
---

# SEO and GEO Review

## When To Use

Review a launched site, compare a previous audit, or inspect a local release candidate against an explicitly named environment. This workflow reads evidence and reports findings.

## Inputs To Collect First

Identify the site, environment and deployed revision when available, audience, locales, business goals, and top user journeys. Locate project instructions, prior findings, and relevant first-party properties. Confirm the property matches the host and URL scope before using any connector. Record the review date and coverage gaps.

## Procedure

### Step 1 — Refresh sources and choose a representative sample

Use the required `seo-practice-research` companion for current provider guidance applicable to the findings. Continue with dated evidence if the companion or sources are unavailable and disclose the limits. Start with the homepage, major templates, business-critical and multilingual routes, and previous unresolved findings. Add sitemap and crawl samples as needed. Record how URLs were chosen and which findings can be generalized.

### Step 2 — Verify the live technical and content evidence

For representative URLs inspect actual GET responses, redirects, headers, raw HTML and rendered output where JavaScript matters. Compare robots rules, index directives, canonicals, sitemap entries, internal links, and locale alternates. Distinguish crawl access, intended indexability, reported indexing and search appearance. Inspect content for task relevance, accuracy, first-hand evidence and clear attribution where appropriate. Validate supported structured data against visible content. Check mobile experience and field Core Web Vitals where available, using lab evidence for diagnosis.

The bounded [HTML collector](./references/review-contract.md#optional-collector) can help inventory public pages. Choose report coverage by URL and template, including important pages missing from discovery. Confirm scope and access before using it.

### Step 3 — Check first-party and AI-specific evidence

Use authorized read-only reports for the verified properties. Where applicable, record Google organic and generative AI Search data, effective property inclusion settings, Bing AI Performance citations and covered surfaces, and provider-specific crawler policies. Record metric definitions, dates and data grain before comparison. Use [the review contract](./references/review-contract.md#evidence-guide) to handle missing reports, canonical aggregation, field performance, referrals and manual probes. Treat observed manual AI answers as sampled observations with volatile coverage.

### Step 4 — Deliver findings tied to action and recheck

Prioritize by business relevance, impact, confidence and effort. For each finding cite the observed evidence and guidance, affected URLs, recommended change and a concrete recheck. Distinguish actionable platform guidance from experiments. Compare prior findings on equivalent scope and mark resolution only with fresh evidence. Report unknowns with their effect on decisions. Save the report in the established private project location when requested or customary and authorized. Keep project data out of shared practice records.

## Completion Checks

- Environment, date, sample, first-party property, windows, filters and missing coverage are explicit.
- Each substantive finding has URL or template scope, evidence, confidence, recommendation and recheck.
- Prior findings have comparable evidence or a clear reason they could not be rechecked.
- Search, generative reports, referrals and commercial outcomes retain their separate definitions.

## References

- [Review contract, evidence rules and collector](./references/review-contract.md)
- Required companion `seo-practice-research` and its domain index.
