import { afterEach, describe, expect, it } from 'vitest';
import { ensureFullSheet } from '@/utils/navigation/fullSheet';

// The full stylesheet, added before an app page opened from a public page is drawn (31 Dec 2026, the
// audit's SPD-3; scripts/lib/siteSheets.mjs)

const FULL = '/assets/s-full.css';
const sheetLink = (doc, sheet, href = `/assets/s-${sheet}.css`) => {
  const link = doc.createElement('link');
  link.rel = 'stylesheet';
  link.href = href;
  if (sheet) link.dataset.siteSheet = sheet;
  return link;
};
// A page as a build writes it: the full sheet named on <html>, the public one linked, a page's own after
const builtPage = ({ full = FULL, links = ['public', null] } = {}) => {
  const doc = document.implementation.createHTMLDocument('');
  if (full) doc.documentElement.dataset.fullSheet = full;
  for (const sheet of links) doc.head.append(sheetLink(doc, sheet, sheet ? undefined : '/assets/s-about.css'));
  return doc;
};
const fullLinks = (doc) => doc.querySelectorAll('link[data-site-sheet="full"]');
const settledYet = async (promise) => {
  let settled = false;
  promise.then(
    () => (settled = true),
    () => (settled = true),
  );
  for (let turn = 0; turn < 5; turn += 1) await Promise.resolve();
  return settled;
};

describe('ensureFullSheet', () => {
  afterEach(() => {
    delete document.documentElement.dataset.fullSheet;
    for (const link of document.head.querySelectorAll('link')) link.remove();
  });

  it('does nothing on the dev server and in tests, which have one stylesheet', async () => {
    const doc = builtPage({ full: null });
    await expect(ensureFullSheet(doc)).resolves.toBeUndefined();
    expect(fullLinks(doc)).toHaveLength(0);
  });

  it('adds nothing on the app shell, which links the full sheet already', async () => {
    const doc = builtPage({ links: ['full'] });
    await expect(ensureFullSheet(doc)).resolves.toBeUndefined();
    expect(fullLinks(doc)).toHaveLength(1);
  });

  it('adds the full sheet right after the public one, and is ready only once it has loaded', async () => {
    const doc = builtPage();
    const ready = ensureFullSheet(doc);
    const [link] = fullLinks(doc);
    expect(link.previousElementSibling.dataset.siteSheet).toBe('public');
    expect(link.nextElementSibling.getAttribute('href')).toBe('/assets/s-about.css');
    expect(link.getAttribute('href')).toBe(FULL);
    expect(link.rel).toBe('stylesheet');
    expect(link.getAttribute('crossorigin')).toBe('');
    expect(await settledYet(ready)).toBe(false);
    link.dispatchEvent(new Event('load'));
    await expect(ready).resolves.toBeUndefined();
  });

  it('adds it once, however many pages ask for it', async () => {
    const doc = builtPage();
    const first = ensureFullSheet(doc);
    const second = ensureFullSheet(doc);
    expect(second).toBe(first);
    expect(fullLinks(doc)).toHaveLength(1);
    fullLinks(doc)[0].dispatchEvent(new Event('load'));
    await first;
    await ensureFullSheet(doc);
    expect(fullLinks(doc)).toHaveLength(1);
  });

  it("puts it at the end of the head when there's no public sheet's link to follow", () => {
    const doc = builtPage({ links: [] });
    ensureFullSheet(doc);
    expect(doc.head.lastElementChild.dataset.siteSheet).toBe('full');
  });

  it('when it can’t load, asks for the reload a page’s missing code gets, and the next page tries again', async () => {
    document.documentElement.dataset.fullSheet = FULL;
    document.head.append(sheetLink(document, 'public'));
    const reported = [];
    const listener = (event) => reported.push(event);
    window.addEventListener('vite:preloadError', listener);
    try {
      const ready = ensureFullSheet();
      fullLinks(document)[0].dispatchEvent(new Event('error'));
      await expect(ready).rejects.toThrow(`Unable to load the stylesheet ${FULL}`);
      expect(reported).toHaveLength(1);
      expect(reported[0].payload.message).toContain(FULL);
      expect(fullLinks(document)).toHaveLength(0);

      const again = ensureFullSheet();
      expect(again).not.toBe(ready);
      fullLinks(document)[0].dispatchEvent(new Event('load'));
      await expect(again).resolves.toBeUndefined();
    } finally {
      window.removeEventListener('vite:preloadError', listener);
    }
  });

  it('lets the page carry on when a handler takes over the failure', async () => {
    const doc = builtPage();
    // A page made with createHTMLDocument has no window, so stand one in for the event
    const target = new EventTarget();
    target.addEventListener('vite:preloadError', (event) => event.preventDefault());
    Object.defineProperty(doc, 'defaultView', { value: target });
    const ready = ensureFullSheet(doc);
    fullLinks(doc)[0].dispatchEvent(new Event('error'));
    await expect(ready).resolves.toBeUndefined();
  });
});
