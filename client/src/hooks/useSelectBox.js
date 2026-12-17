import { useCallback } from 'react';

/**
 * The dropdowns' closed box (customizable select): a `<button type="button"><selectedcontent>` as
 * the select's first child, which shows the choice on one line, cut short with … when it's long, so
 * dropdowns side by side are always the same height (17 Nov 2026). Browsers without customizable
 * selects ignore it.
 *
 * It's put in the page by hand, never drawn by React: React 19 warned "In HTML, <button> cannot be
 * a child of <select>. This will cause a hydration error." on every dropdown in development (17 Dec
 * 2026, the user's report). A ref callback runs only in the browser, once the select is in the page
 * (after hydration on a pre-rendered page), so the pre-rendered HTML never carries it: a browser
 * without customizable selects drops it from the HTML, and hydrating it failed (19 Nov 2026, the
 * audit). React's own options go round it: it never moves a node it didn't make.
 *
 * Returns the select's ref, passing the element on to `refProp` (an object or a function) too.
 */
export default function useSelectBox(refProp) {
  return useCallback(
    (select) => {
      const pass = (value) => {
        if (typeof refProp === 'function') refProp(value);
        else if (refProp) refProp.current = value;
      };
      pass(select);
      if (!select) return undefined;
      const button = document.createElement('button');
      button.type = 'button';
      button.append(document.createElement('selectedcontent'));
      select.prepend(button);
      return () => {
        button.remove();
        pass(null);
      };
    },
    [refProp],
  );
}
