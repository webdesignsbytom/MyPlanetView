import React from 'react';
// Utils
import { NEW_TAB_WORDS } from '@/utils/layout/newTab';

/**
 * " (opens in a new tab)" for screen readers only, put last inside a link with
 * `target="_blank"`, so its name says it leaves the page (audit 3, 23 Dec 2026, D1). Nothing is
 * drawn. A link named by an aria-label ends that label with NEW_TAB_WORDS instead.
 */
function NewTabHint() {
  return <span className='sr-only'>{NEW_TAB_WORDS}</span>;
}

export default NewTabHint;
