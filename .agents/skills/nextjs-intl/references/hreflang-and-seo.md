# Locale metadata and hreflang

Generate metadata from the same route inventory as navigation and static generation. Resolve locale from awaited route params. Pass it explicitly to `getTranslations` in `generateMetadata` when using the legacy request-locale approach.

For each content record, build its map of **existing equivalent absolute public URLs**. Include the current page among the alternates. Build the route using the appropriate `getPathname({locale, href})` or the explicit host mapping. For dynamic content supply the locale's actual slug, not the current locale's slug. Normalize the public origin/domain, base path and trailing slash according to production. `getPathname` does not add a configured `basePath` by itself.

Example metadata construction once the URLs have been resolved:

```ts
import type {Metadata} from 'next';

export function languageAlternates(
  canonical: string,
  equivalents: Record<string, string>,
  fallback?: string
): Metadata['alternates'] {
  return {
    canonical,
    languages: fallback ? {...equivalents, 'x-default': fallback} : equivalents
  };
}
```

Provide `x-default` if there is an appropriate default destination, such as a real language selector. Assign each published, indexable translation its own canonical unless another documented duplicate policy applies. Check reciprocal alternates and exclude unavailable or non-equivalent locales. Ensure the sitemap or proxy-generated header, if present, agrees with the HTML. When manually generating a more accurate alternate set for a proxy-backed site, consider disabling the automatic alternate links if they conflict. Follow the project's verified metadata precedence.

Inspect generated HTML and request representative URLs using production-like host behavior. Compare the canonical to the final public URL and resolve all alternates in the set. A working development URL cannot establish that the exported localized path exists.
