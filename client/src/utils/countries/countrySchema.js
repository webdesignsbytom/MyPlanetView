// Structured data for the country guides: only what the page shows (playbook M4). A guide
// is a WebPage about the country (named, with its Wikidata item), written by GUIDE_AUTHOR (named
// in its practical facts: 19 Dec 2026, the user's wish) and reviewed by them on its "Last checked"
// date. A published guide's words are also an Article (the SEO review of 26 Dec 2026, section 2.3:
// Google takes a page's dates and picture from an Article, never from lastReviewed): its headline
// the h1, published and modified on the day it was last checked (the date at its top), its picture
// its share picture, by the writer the About page describes (GUIDE_AUTHOR_PAGE_URL), from the
// business. The breadcrumb trail adds its own BreadcrumbList (components/common/Breadcrumbs). The
// index is a CollectionPage listing the guides in the order shown.
import { SITE_LANGUAGE } from '@/utils/constants/constants';
import { businessRef, collectionPageSchema, compact, guideAuthorRef, isoDate, websiteRef } from '@/utils/seo/schema';
import getCanonical from '@/utils/seo/getCanonical';
import { countrySharePicture } from '@/utils/seo/sharePictures';
import { hasPoster } from '@/utils/map/posterData';

const CONTEXT = 'https://schema.org';

// The guide's h1 as text: the English name, then its own where it's spelt otherwise
// (CountryPageHeader draws the two on rows of their own)
export const guideHeadline = (page) => (page.ownName ? `${page.name} – ${page.ownName.name}` : page.name);

// A published guide's dates, as ISO times (the build's checker wants one with a time): the day
// it was last checked, shown at its top. Null for a draft, which claims none.
export const guideDates = (page) => {
  const checked = page.status === 'checked' ? isoDate(page.lastChecked) : undefined;
  return checked ? { published: checked, modified: checked } : null;
};

export const countryPageSchema = (page, meta) => {
  const url = getCanonical(meta.path);
  const country = { '@type': 'Country', name: page.name, sameAs: `https://www.wikidata.org/wiki/${page.facts.wikidata}` };
  const webPage = compact({
    '@type': 'WebPage',
    url,
    name: meta.title,
    description: meta.desc,
    inLanguage: SITE_LANGUAGE,
    isPartOf: websiteRef,
    author: guideAuthorRef,
    lastReviewed: page.lastChecked || undefined,
    reviewedBy: page.lastChecked ? guideAuthorRef : undefined,
    about: country,
  });
  const dates = guideDates(page);
  if (!dates) return { '@context': CONTEXT, ...webPage };

  const articleId = `${url}#guide`;
  return {
    '@context': CONTEXT,
    '@graph': [
      { ...webPage, '@id': url, mainEntity: { '@id': articleId } },
      {
        '@type': 'Article',
        '@id': articleId,
        mainEntityOfPage: { '@id': url },
        headline: guideHeadline(page),
        description: meta.desc,
        inLanguage: SITE_LANGUAGE,
        image: countrySharePicture(page.slug, hasPoster(page.code)),
        datePublished: dates.published,
        dateModified: dates.modified,
        author: guideAuthorRef,
        publisher: businessRef,
        about: country,
      },
    ],
  };
};

// A list of guides' page (a continent's, /travel/europe): its guides, each by its address (the
// index's rows carry it, scripts/country-pages.mjs)
export const countriesIndexSchema = (pages, meta) =>
  collectionPageSchema({
    path: meta.path,
    name: meta.title,
    description: meta.desc,
    items: pages.map((page) => ({ name: page.name, path: page.path })),
  });

// /travel: what it shows, its continents (`{ name, path }` each; 26 Dec 2026), never every guide
export const travelIndexSchema = (continents, meta) =>
  collectionPageSchema({ path: meta.path, name: meta.title, description: meta.desc, items: continents });
