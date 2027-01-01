// Structured data for a "Where to go in <month>" page: only what the page shows (playbook
// M4). A CollectionPage listing the guides it links, in the order shown (at their best,
// then good), reviewed on the month's "Last checked" date, which is also its date of publishing
// and change once checked (the SEO review of 26 Dec 2026, section 2.3: Google reads those two).
import { collectionPageSchema, isoDate } from '@/utils/seo/schema';
import { countryPagePath } from '@/utils/countries/countryPages';

export const monthPageSchema = (page, meta) => {
  const checked = page.status === 'checked' ? isoDate(page.lastChecked) : undefined;
  return {
    ...collectionPageSchema({
      path: meta.path,
      name: meta.title,
      description: meta.desc,
      items: [...page.picks.best, ...page.picks.good].map((pick) => ({ name: pick.name, path: countryPagePath(pick.slug) })),
    }),
    ...(page.lastChecked ? { lastReviewed: page.lastChecked } : {}),
    ...(checked ? { datePublished: checked, dateModified: checked } : {}),
  };
};
