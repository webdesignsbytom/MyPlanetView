import React, { useCallback, useEffect, useId, useRef, useState } from 'react';
// Icons
import { IoChevronBack, IoChevronForward, IoDownloadOutline } from 'react-icons/io5';
// Components
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';

// How a page turns, as the passport's do: not at all with reduced motion; a slide on phones (and
// touch screens); else a page turning over on its left edge, as a book's
function turnStyle() {
  if (typeof window === 'undefined' || !window.matchMedia) return null;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return null;
  if (window.matchMedia('(max-width: 767px), (pointer: coarse)').matches) return 'slide';
  return 'turn';
}
// As long as the CSS's turn (styles/scrapbook.css .scrap-turn-stage)
const TURN_MS = 700;
// The keys that turn the page, unless they're for a field or a dialog (a photo open full screen)
const TURN_KEYS = { ArrowLeft: -1, ArrowRight: 1 };

/**
 * One page of the scrapbook open, in the scrapbook page's place (24 Dec 2026, the user's wish:
 * "click on and render a new component which has the page on it, not a new page ... then we have a
 * back button to the main section", and "click next and previous to see the other ones in the
 * list and have a page turning animation like in the passport"): "Back to all pages", then the
 * page bar ("Previous page", where it is in the list, "Next page"), the page (`renderPage(page)`)
 * and the buttons again under it. `pages` is the list as the cards show it (sorted, searched; each
 * with its `id` and `name`, a country's page or a landmark's: utils/scrapbook/countryPages.js),
 * `index` the page open; `onIndex(i)` turns to another, `onBack()` goes back to the cards. The
 * arrow keys turn the pages too. While a page turns, the page left is drawn too, hidden from
 * screen readers, turning away (next) or under the one turning in (previous). Opened, it's
 * scrolled to and focused; a page turned from the foot scrolls back to the top. "Download page"
 * saves the page open as a picture (utils/scrapbook/pageImage.js; 25 Dec 2026, the user's wish).
 */
function ScrapbookViewer({ pages, index, onIndex, onBack, renderPage }) {
  const statusId = useId();
  const sectionRef = useRef(null);
  const pageRef = useRef(null);
  const timer = useRef(0);
  // The page being drawn as a picture (its id), and the page whose picture failed
  const [saving, setSaving] = useState(null);
  const [failed, setFailed] = useState(null);
  // While a page turns: { from (the page left), dir ('next' | 'previous'), style, key }
  const [turn, setTurn] = useState(null);
  const page = pages[index];
  const count = pages.length;

  useEffect(() => {
    const section = sectionRef.current;
    section?.scrollIntoView?.({ block: 'start' });
    section?.focus({ preventScroll: true });
    return () => clearTimeout(timer.current);
  }, []);

  const go = useCallback(
    (to) => {
      if (to < 0 || to >= count || to === index) return;
      const style = turnStyle();
      clearTimeout(timer.current);
      setTurn(style ? { from: pages[index], dir: to > index ? 'next' : 'previous', style, key: `${index}-${to}` } : null);
      if (style) timer.current = setTimeout(() => setTurn(null), TURN_MS);
      onIndex(to);
      const section = sectionRef.current;
      if (section && section.getBoundingClientRect().top < 0) section.scrollIntoView?.({ block: 'start' });
    },
    [count, index, onIndex, pages],
  );

  useEffect(() => {
    const onKey = (e) => {
      const step = TURN_KEYS[e.key];
      if (!step || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (e.target?.closest?.('input, textarea, select, [contenteditable="true"], [role="dialog"]')) return;
      if (document.querySelector('[aria-modal="true"]')) return;
      e.preventDefault();
      go(index + step);
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [go, index]);

  if (!page) return null;
  const left = turn ? turn.from : null;

  const download = async () => {
    const sheet = pageRef.current?.firstElementChild;
    if (!sheet || saving) return;
    setSaving(page.id);
    setFailed(null);
    try {
      const { downloadPageImage } = await import('@/utils/scrapbook/pageImage');
      await downloadPageImage(sheet, page.name);
    } catch {
      setFailed(page.id);
    } finally {
      setSaving(null);
    }
  };

  const previous = (
    <Button quiet onClick={() => go(index - 1)} disabled={index === 0}>
      <IoChevronBack aria-hidden='true' />
      <span className='sr-only sm:not-sr-only'>Previous page</span>
    </Button>
  );
  const next = (
    <Button quiet onClick={() => go(index + 1)} disabled={index === count - 1}>
      <span className='sr-only sm:not-sr-only'>Next page</span>
      <IoChevronForward aria-hidden='true' />
    </Button>
  );

  return (
    <section ref={sectionRef} tabIndex={-1} aria-labelledby={statusId} className='scrap-viewer grid gap-6 focus:outline-none' data-scrapbook-viewer=''>
      <div className='grid gap-3'>
        <div className='grid grid-cols-[auto_auto] items-center justify-between gap-3'>
          <Button quiet onClick={onBack}>
            <IoChevronBack aria-hidden='true' />
            Back to all pages
          </Button>
          <Button quiet onClick={download} busy={Boolean(saving)}>
            {saving ? <LoadingSpinner xs /> : <IoDownloadOutline aria-hidden='true' />}
            Download page
          </Button>
        </div>
        {failed === page.id ? <InlineAlert>The picture of this page couldn’t be made. Try again.</InlineAlert> : null}
        <nav aria-label='Scrapbook pages' className='scrap-viewer-bar grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 rounded-lg px-3 py-3 sm:px-4'>
          {previous}
          <p id={statusId} role='status' className='scrap-viewer-at text-center text-sm' data-scrapbook-at={index + 1}>
            Page {index + 1} of {count}
            <span className='sr-only'>: {page.name}</span>
          </p>
          {next}
        </nav>
      </div>

      <div className='scrap-book scrap-turn-stage' data-turn={turn?.style} data-dir={turn?.dir}>
        {/* The page open: the sheet turning in (previous), else what the turning sheet uncovers */}
        <div key={page.id} ref={pageRef} className='scrap-turn-page' data-role={turn?.dir === 'previous' ? 'sheet' : 'under'}>
          {renderPage(page)}
        </div>
        {left ? (
          <div key={`left-${turn.key}`} className='scrap-turn-page' data-role={turn.dir === 'next' ? 'sheet' : 'under'} aria-hidden='true' inert>
            {renderPage(left)}
          </div>
        ) : null}
      </div>

      <div className='scrap-viewer-bar grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 rounded-lg px-3 py-3 sm:px-4'>
        {previous}
        <Button quiet onClick={onBack} className='justify-self-center'>
          Back to all pages
        </Button>
        {next}
      </div>
    </section>
  );
}

export default ScrapbookViewer;
