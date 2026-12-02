---
name: nextjs-intl
description: Configure or debug next-intl v4 with the Next.js 16 App Router. Use for locale routing, message loading, switchers, hreflang, or static export. Covers proxy-backed routing and prefix-based exports. Excludes Pages Router and other i18n libraries.
argument-hint: "Locales, default locale, routing requirements, build mode, and current error or goal."
user-invocable: false
license: MIT
compatibility: "Next.js 16 App Router and next-intl v4. Follow the repository's locked Node.js, TypeScript (if used), and package manager versions."
metadata:
  version: "1.3.0"
  last-updated: "2026-12-02"
---

# next-intl with Next.js App Router

## When To Use

Add or repair locale-aware routing and translations in a Next.js 16 App Router project, including static exports. Preserve public paths and deployment behavior when modifying an existing site.

## Inputs To Collect First

Read the lockfile, app route tree, next-intl and Next.js config, message layout, and deployed host rules. Identify locales, default locale, current public URLs, required translations, `basePath`/slash policy, build mode, root URL behavior, and whether translated slugs need a host mapping. Use the existing package manager and dependencies.

## Procedure

### Step 1 — Pick the routing path before changing files

- **Static export** (`output: 'export'`): use physical, prefixed routes for every locale, disable server negotiation, and omit proxy-dependent `pathnames` rewrites. When translated public slugs are required, generate them as real routes or reuse the project's verified host/artifact mapping. Preserve existing published paths and verify the host behavior directly.
- **Next.js server deployment**: use `proxy.ts` with next-intl when the project needs negotiation, domain/prefix routing or `pathnames` rewrites. Static rendering of pages on a Next.js server can coexist with Proxy. Verify the matcher and existing host rules.

### Step 2 — Wire the matching locale and messages

Keep `defineRouting`, `createNavigation`, request config and the next-intl plugin aligned. Use `next/root-params` when the installed version exposes it and `[locale]` is a root parameter. The next-intl docs describe it as enabled by default starting with Next.js 16.3. Retain the supported `setRequestLocale` path on compatible existing projects where root params are unavailable or would require experimental configuration. Validate locales and use awaited route params in Next.js 16. See [routing and messages](./references/routing-and-messages.md) for both patterns.

For an export, enumerate every intended locale and dynamic slug combination with `generateStaticParams`. Use `getTranslations` in async Server Components, the hook in synchronous components, and a client provider only where client consumers need it. Preserve ICU arguments, plural/select rules and rich text tags. Check message parity using the project’s existing fallback policy and supported type augmentation.

### Step 3 — Keep navigation and alternate URLs in sync

Use locale-aware navigation for equivalent routes. Dynamic route switches need the target locale's actual slug or route parameters. Preserve query parameters where they matter and avoid linking to missing translations. Derive self-canonicals, hreflang and sitemap URLs from the same public route inventory. See [switching and rendering](./references/page-and-switcher.md) and [metadata and hreflang](./references/hreflang-and-seo.md).

### Step 4 — Verify the production path

Run the repository’s build and relevant type/message checks. For exports, serve the real generated output with production-like routing. Exercise direct deep links in each representative locale, locale switching, translated dynamic slugs, root behavior, assets and an invalid locale. Inspect rendered `lang`, titles, canonicals and reciprocal alternates against the emitted routes. For runtime projects, verify the deployed-mode matcher and negotiated paths. See [static export troubleshooting](./references/static-export-gotchas.md).

## Completion Checks

- Routing and locale-loading mode agree with the installed versions and the target host.
- Published locale URLs, translated dynamic paths and navigation targets resolve to the intended content.
- Metadata identifies equivalent pages per locale, with matching canonical URLs.
- Production build and applicable artifact or runtime checks are reported with gaps.

## References

- [Routing and messages](./references/routing-and-messages.md)
- [Switching and page rendering](./references/page-and-switcher.md)
- [Metadata and hreflang](./references/hreflang-and-seo.md)
- [Static export troubleshooting](./references/static-export-gotchas.md)
- [Primary documentation and release notes](./references/external-links.md)
