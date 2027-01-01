import { useEffect, useRef, useState } from 'react';

// How many tickets each part of a month page shows at first, and how many more each "Show more"
// adds (1 Jan 2027, the user's wish: "list 20 things max in each section ... then have a show more
// button to load the next 20")
export const MONTH_PICKS_PER_PAGE = 20;

/**
 * A month page's list a page at a time. Every ticket stays in the page (the pre-rendered page
 * keeps each guide's link and the countries its ItemList names); those past `shown` only carry
 * `hidden`, so their posters don't load. `showMore` shows the next lot and puts the keyboard's
 * focus on the first new ticket's link, once drawn; the list's `ul` takes `listRef`. `more` is how
 * many are still hidden.
 */
export function useMonthPaging(total) {
  const [shown, setShown] = useState(MONTH_PICKS_PER_PAGE);
  const listRef = useRef(null);
  // The first ticket a press of "Show more" brought in
  const focusFrom = useRef(null);
  useEffect(() => {
    if (focusFrom.current === null) return;
    listRef.current?.querySelectorAll('li h3 a')[focusFrom.current]?.focus();
    focusFrom.current = null;
  }, [shown]);
  const showMore = () => {
    focusFrom.current = shown;
    setShown((count) => count + MONTH_PICKS_PER_PAGE);
  };
  return { shown, listRef, showMore, more: Math.max(0, total - shown) };
}
