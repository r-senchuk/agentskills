# Page rendering and locale switching

## Static parameters and root layout

Export `generateStaticParams` from the localized segment layout when all pages below it use the locale list:

```ts
import {routing} from '@/i18n/routing';

export function generateStaticParams() {
  return routing.locales.map((locale) => ({locale}));
}
```

For dynamic content, generate locale-specific slugs from the same inventory used by navigation and metadata. A child `generateStaticParams` can read the parent locale in its `options.params`. Return only published combinations for an export. Treat page/layout `params` as a promise in Next.js 16, independently of the generator's parent-params input.

In a localized root layout, set `<html lang={locale}>` and the appropriate `dir` when needed. Add the HTML/body shell only where the route tree defines a root layout. Validate the locale before rendering localized content where the request config does not already enforce it. For the legacy static pattern, call `setRequestLocale(locale)` before request-dependent next-intl APIs in each relevant page/layout. Pass an explicit validated locale to translation APIs from `generateMetadata`.

```tsx
import {getTranslations, setRequestLocale} from 'next-intl/server';
import {hasLocale} from 'next-intl';
import {notFound} from 'next/navigation';
import {routing} from '@/i18n/routing';

export default async function AboutPage({params}: {
  params: Promise<{locale: string}>;
}) {
  const {locale} = await params;
  if (!hasLocale(routing.locales, locale)) notFound();

  // Legacy setup only. Omit when using the root-params request config.
  setRequestLocale(locale);
  const t = await getTranslations('About');
  return <h1>{t('title')}</h1>;
}
```

## Switch equivalent pages

Prefer links to existing translated equivalents. Give each a language name, identify the current locale, and preserve keyboard interaction and focus. For a route with shared slugs and no typed `pathnames`, a locale-aware `Link` can receive the locale-neutral pathname and target locale. With typed `pathnames`, pass the internal route and `params`. For translated slugs, resolve the current content ID to the destination locale's own slug. For an explicit host/export map, use the actual public href rather than adding a second prefix. Do not copy the current path's locale-specific slugs and assume they resolve elsewhere.

Carry through relevant query or fragment state when needed by the feature. Reading runtime `searchParams` in a Server Component can change static rendering behavior. Use a static-compatible client approach where the export needs query behavior, and verify any Suspense requirements in the installed Next.js version.
