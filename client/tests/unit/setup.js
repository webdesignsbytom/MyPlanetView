// First, before React DOM loads: the browser's AnimationEvent, which jsdom lacks (see there)
import './browserEvents.js';
import { afterEach } from 'vitest';
import { cleanup, configure } from '@testing-library/react';

// React Testing Library: act() warnings on, and each test starts with an empty page and storage
globalThis.IS_REACT_ACT_ENVIRONMENT = true;

// findBy… and waitFor wait up to 5 s, not 1: with all ~400 files running at once (or the e2e
// suite beside them), a lazy panel or a mocked reply could take longer than a second, and
// passing tests failed on a busy machine (22 Nov 2026)
configure({ asyncUtilTimeout: 5000 });

// The test site's sample quotes and count (src/dev/memberSamples.js) are decided as the page's
// code loads, which is before any test: off, so every test sees utils/data/membersSayData.js as
// it is (tests/unit/utils/members/shownMemberWords.test.js turns them on)
try {
  localStorage.setItem('mpv:memberSamples', 'off');
} catch {
  // a `@vitest-environment node` test has no storage, and so no samples
}

// Prices in pounds (utils/plans/currency.js CURRENCY_KEY, the currency picker's choice): the
// tests were written in pounds, and the machine's own time zone must never change what they see.
// tests/unit/utils/plans/currency.test.js clears it to test the guess.
const pickPounds = () => {
  try {
    localStorage.setItem('mpv:currency', 'GBP');
  } catch {
    // a `@vitest-environment node` test has no storage
  }
};
pickPounds();

afterEach(() => {
  cleanup();
  try {
    localStorage.clear();
    sessionStorage.clear();
  } catch {
    // a `@vitest-environment node` test has no storage
  }
  pickPounds();
});
