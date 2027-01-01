import React, { useCallback, useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CountryListPanel from '@/components/map/CountryListPanel';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import useModalA11y from '@/hooks/useModalA11y';
import { REGION_PLACES, SPECIAL_PLACES, countriesOnMap } from '@/utils/map/countries';

// Every country, special place and region: plain selectors only, and more time than usual
const open = (props = {}, splitUk = false) => {
  const onChangeStatus = vi.fn().mockResolvedValue();
  const onShowCountry = vi.fn();
  const result = render(
    <MemoryRouter>
      <SplitUkProvider value={splitUk}>
        <CountryListPanel visitsByCode={{}} canEdit={false} onChangeStatus={onChangeStatus} onShowCountry={onShowCountry} onClose={() => {}} {...props} />
      </SplitUkProvider>
    </MemoryRouter>,
  );
  const panel = document.querySelector('[data-map-panel]');
  const names = () => [...panel.querySelectorAll('li > button:first-child')].map((b) => b.textContent);
  const counts = () => panel.querySelector('p[aria-live="polite"]').textContent;
  return { ...result, panel, names, counts, onChangeStatus, onShowCountry };
};

describe('CountryListPanel', { timeout: 30000 }, () => {
  it('is a ticket with every country under its letter, then the special places and regions', () => {
    const { panel, counts } = open();
    expect(panel.querySelector('h2').textContent).toBe('Countries');
    expect(panel.textContent).toContain('Travel log, A to Z');
    const headings = [...panel.querySelectorAll('section > h3')].map((h) => h.textContent);
    expect(headings[0]).toBe('A');
    expect(headings).toContain('Special places');
    expect(headings[headings.length - 1]).toBe('Regions');
    const all = countriesOnMap(false).length;
    expect(counts()).toBe(`${all} of ${all} countries, ${SPECIAL_PLACES.length} of ${SPECIAL_PLACES.length} special places, ${REGION_PLACES.length} of ${REGION_PLACES.length} regions`);
  });

  it('files Côte d’Ivoire under C, accents folded', () => {
    const { panel } = open();
    const c = [...panel.querySelectorAll('section')].find((s) => s.querySelector('h3').textContent === 'C');
    expect(c.textContent).toContain("Côte d'Ivoire");
  });

  it('finds a place by name, ignoring accents and case', () => {
    const { panel, names, counts } = open();
    fireEvent.change(panel.querySelector('#country-search'), { target: { value: 'COTE' } });
    expect(names()).toEqual(["Côte d'Ivoire"]);
    expect(counts()).toMatch(/^1 of \d+ countries, 0 of 5 special places, 0 of \d+ regions$/);
    fireEvent.change(panel.querySelector('#country-search'), { target: { value: 'zzzz' } });
    expect(screen.getByText('Nowhere matches that. Try another spelling or show all places.')).toBeTruthy();
  });

  it('shows only the places with a status chosen', () => {
    const { panel, names } = open({ visitsByCode: { FR: 'VISITED', JP: 'WANT_TO_GO', XB: 'VISITED', AQ: 'VISITED' } });
    fireEvent.change(panel.querySelector('#country-filter'), { target: { value: 'VISITED' } });
    expect(names()).toEqual(['France', 'Antarctica', 'Bali']);
    fireEvent.change(panel.querySelector('#country-filter'), { target: { value: 'WANT_TO_GO' } });
    expect(names()).toEqual(['Japan']);
  });

  it('opens a place from its name', () => {
    const { onShowCountry } = open();
    fireEvent.click(screen.getByText('Peru'));
    expect(onShowCountry).toHaveBeenCalledWith('PE');
  });

  it('lists the UK’s nations instead of the UK on a split map', () => {
    const split = open({}, true).names();
    expect(split).toContain('Scotland');
    expect(split).not.toContain('United Kingdom');
  });

  it('keeps the UK in the list while its old mark waits for its nations', () => {
    const { names } = open({ visitsByCode: { GB: 'VISITED' } }, true);
    expect(names()).toContain('United Kingdom');
    expect(names()).toContain('England');
  });

  it('shows statuses in words to someone who can’t change them, and stamps to an editor', () => {
    const viewer = open({ visitsByCode: { FR: 'VISITED' } });
    expect(viewer.panel.querySelector('[aria-label^="Status for"]')).toBeNull();
    viewer.unmount();
    const editor = open({ canEdit: true, visitsByCode: { FR: 'VISITED' } });
    expect(editor.panel.querySelector('[aria-label="Status for France: Visited"]')).not.toBeNull();
  });

  it('saves a status from a row, and says why one failed', async () => {
    const { panel, onChangeStatus } = open({ canEdit: true });
    onChangeStatus.mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    fireEvent.click(panel.querySelector('[aria-label="Status for Peru: Not yet"]'));
    fireEvent.change(panel.querySelector('select#status-PE'), { target: { value: 'VISITED' } });
    expect(onChangeStatus).toHaveBeenCalledWith('PE', 'VISITED');
    await waitFor(() => expect(panel.querySelector('[role="alert"]').textContent).toBe('Offline.'));
  });

  it('jumps to the special places and puts focus on their heading', () => {
    const { panel } = open();
    const scroller = panel.querySelector('.overflow-y-auto');
    scroller.style.overflowY = 'auto';
    scroller.scrollBy = vi.fn();
    vi.stubGlobal('matchMedia', () => ({ matches: true }));
    fireEvent.click(screen.getByText('Special places', { selector: 'button' }));
    expect(scroller.scrollBy).toHaveBeenCalledWith(expect.objectContaining({ behavior: 'auto' }));
    expect(document.activeElement.textContent).toBe('Special places');
  });

  // 13 Dec 2026, the user's wish: an alphabet at the top to jump to a letter's countries
  it('has an alphabet under the search that jumps to a letter and puts focus on its heading', () => {
    const { panel, names } = open();
    const jump = panel.querySelector('nav[data-letter-jump]');
    expect(jump.getAttribute('aria-label')).toBe('Jump to a letter');
    // Under the search and the filter, before the list
    expect(jump.previousElementSibling.querySelector('#country-search')).not.toBeNull();
    const letters = [...jump.querySelectorAll('button')];
    expect(letters.map((b) => b.textContent).join('')).toBe('ABCDEFGHIJKLMNOPQRSTUVWXYZ');
    // No country starts with X
    expect(letters.filter((b) => b.disabled).map((b) => b.textContent)).toEqual(['X']);
    // Not a list: the rows stay the panel's only list items
    expect(names()).not.toContain('A');
    const scroller = panel.querySelector('.overflow-y-auto');
    scroller.style.overflowY = 'auto';
    scroller.scrollBy = vi.fn();
    vi.stubGlobal('matchMedia', () => ({ matches: false }));
    fireEvent.click(jump.querySelector('[data-letter="P"]'));
    expect(scroller.scrollBy).toHaveBeenCalledWith(expect.objectContaining({ behavior: 'smooth' }));
    expect(document.activeElement.tagName).toBe('H3');
    expect(document.activeElement.textContent).toBe('P');
    expect(document.activeElement.parentElement.textContent).toContain('Peru');
  });

  it('turns off the letters a search or a filter leaves with no country', () => {
    const { panel } = open({ visitsByCode: { FR: 'VISITED', JP: 'WANT_TO_GO' } });
    const on = () => [...panel.querySelectorAll('[data-letter-jump] button:not(:disabled)')].map((b) => b.textContent);
    fireEvent.change(panel.querySelector('#country-search'), { target: { value: 'land' } });
    expect(on()).toContain('F');
    expect(on()).not.toContain('A');
    fireEvent.change(panel.querySelector('#country-search'), { target: { value: 'zzzz' } });
    expect(on()).toEqual([]);
    // Still there, every letter off, so the panel doesn't jump about as you type
    expect(panel.querySelectorAll('[data-letter-jump] button')).toHaveLength(26);
    fireEvent.change(panel.querySelector('#country-search'), { target: { value: '' } });
    fireEvent.change(panel.querySelector('#country-filter'), { target: { value: 'VISITED' } });
    expect(on()).toEqual(['F']);
  });

  it('offers ticking several countries, and says when it’s locked', () => {
    const onQuickFill = vi.fn();
    open({ onQuickFill, locked: true });
    fireEvent.click(screen.getByText('Tick several countries'));
    expect(onQuickFill).toHaveBeenCalled();
    expect(screen.getByText(/to tick off countries/)).toBeTruthy();
  });

  // 15 Dec 2026, the user's wish: the unplaced photos open from the statistics panel only
  it('has no unplaced photos button, whatever it is handed', () => {
    const { panel } = open({ onShowUnplaced: vi.fn(), unplacedCount: 4 });
    expect(panel.textContent).not.toContain('Unplaced photos');
  });

  // 24 Nov 2026, the user's wish
  it('links to the passport, beside "Tick several countries" or on its own', () => {
    const both = open({ onQuickFill: vi.fn(), passportHref: '/maps/m1/passport' });
    const link = both.panel.querySelector('[data-passport-link]');
    expect(link.textContent).toBe('Open passport');
    expect(link.getAttribute('href')).toBe('/maps/m1/passport');
    // One row, the two side by side from sm
    const row = link.parentElement;
    expect(row.className).toContain('sm:grid-flow-col');
    expect(row.textContent).toBe('Tick several countriesOpen passport');
    both.unmount();
    const alone = open({ passportHref: '/shared/ABCD-EFGH-JKMN/passport' });
    expect(alone.panel.querySelector('[data-passport-link]').parentElement.children).toHaveLength(1);
    expect(screen.queryByText('Tick several countries')).toBeNull();
    alone.unmount();
    expect(open().panel.querySelector('[data-passport-link]')).toBeNull();
  });

  // The photo scan from a folder (job 17): the owner's and co-owners' way to it from the map
  it('links to the photo scan, the four buttons two to a row', () => {
    const all = open({ onQuickFill: vi.fn(), scanHref: '/scan?map=m1', onOpenStrings: vi.fn(), passportHref: '/maps/m1/passport' });
    const link = all.panel.querySelector('[data-scan-link]');
    expect(link.textContent).toBe('Scan your photos');
    expect(link.getAttribute('href')).toBe('/scan?map=m1');
    const row = link.parentElement;
    expect(row.textContent).toBe('Tick several countriesScan your photosStringsOpen passport');
    expect(row.className).toContain('sm:grid-cols-2');
    all.unmount();
    expect(open({ passportHref: '/maps/m1/passport' }).panel.querySelector('[data-scan-link]')).toBeNull();
  });

  // 24 Nov 2026, the user's wish: the Strings panel opens from here, its toolbar stamp gone
  it('opens the Strings panel, in the row between ticking several and the passport', () => {
    const onOpenStrings = vi.fn();
    const all = open({ onQuickFill: vi.fn(), onOpenStrings, passportHref: '/maps/m1/passport' });
    const row = all.panel.querySelector('[data-passport-link]').parentElement;
    expect(row.textContent).toBe('Tick several countriesStringsOpen passport');
    const strings = [...row.querySelectorAll('button')].find((b) => b.textContent === 'Strings');
    expect(strings.querySelector('svg[aria-hidden="true"]')).not.toBeNull();
    fireEvent.click(strings);
    expect(onOpenStrings).toHaveBeenCalledTimes(1);
    all.unmount();
    // Not for viewers
    const viewer = open({ passportHref: '/maps/m1/passport' });
    expect([...viewer.panel.querySelectorAll('button')].some((b) => b.textContent === 'Strings')).toBe(false);
  });

  // The capital cities checklist (10 Dec 2026, job 19): open to anyone, beside Strings
  it('opens the capitals checklist, after Strings', () => {
    const onOpenCapitals = vi.fn();
    const all = open({ onQuickFill: vi.fn(), onOpenStrings: vi.fn(), onOpenCapitals, passportHref: '/maps/m1/passport' });
    const row = all.panel.querySelector('[data-passport-link]').parentElement;
    expect(row.textContent).toBe('Tick several countriesStringsCapital citiesOpen passport');
    expect(row.className).toContain('sm:grid-cols-2');
    fireEvent.click([...row.querySelectorAll('button')].find((b) => b.textContent === 'Capital cities'));
    expect(onOpenCapitals).toHaveBeenCalledTimes(1);
    // Strings and Capital cities share a row on a phone too, melting into the grid from sm
    // (20 Dec 2026, the user's wish)
    const pair = row.querySelector('[data-list-pair]');
    expect(pair.textContent).toBe('StringsCapital cities');
    expect(pair.className).toContain('grid-cols-2');
    expect(pair.className).toContain('sm:contents');
    all.unmount();
    // A share link's viewer has it too, beside the passport
    const viewer = open({ onOpenCapitals, passportHref: '/shared/ABCD-EFGH-JKMN/passport' });
    expect(viewer.panel.querySelector('[data-passport-link]').parentElement.textContent).toBe('Capital citiesOpen passport');
  });

  // The flight log (22 Dec 2026, the user's wish): after Capital cities, before the passport
  it('opens the flight log, after Capital cities', () => {
    const onOpenFlightLog = vi.fn();
    const all = open({ onQuickFill: vi.fn(), onOpenStrings: vi.fn(), onOpenCapitals: vi.fn(), onOpenFlightLog, passportHref: '/maps/m1/passport' });
    const row = all.panel.querySelector('[data-passport-link]').parentElement;
    expect(row.textContent).toBe('Tick several countriesStringsCapital citiesFlight logOpen passport');
    expect(row.className).toContain('sm:grid-cols-2');
    const flights = [...row.querySelectorAll('button')].find((b) => b.textContent === 'Flight log');
    expect(flights.querySelector('svg[aria-hidden="true"]')).not.toBeNull();
    fireEvent.click(flights);
    expect(onOpenFlightLog).toHaveBeenCalledTimes(1);
    all.unmount();
    // Not without it (a share link)
    const viewer = open({ onOpenCapitals: vi.fn(), passportHref: '/shared/ABCD-EFGH-JKMN/passport' });
    expect([...viewer.panel.querySelectorAll('button')].some((b) => b.textContent === 'Flight log')).toBe(false);
  });

  // 2 Jan 2027, the browser test run's finding 11 (after "Lived there" was chosen for Japan the
  // list had closed; "Where have you been?" left it open); the user: "fix it"
  it('stays open round a celebration of a status chosen from a row, focus back on that row’s stamp after "Carry on"', async () => {
    // The map page's part: the list open in its state, the save, then the celebration over it
    let saved = null;
    let celebrate = null;
    const onCloseList = vi.fn();
    function Celebration({ onClose }) {
      const ref = useModalA11y(onClose);
      return (
        <div ref={ref} role='dialog' aria-modal='true' data-celebration='country'>
          <button type='button' aria-label='Close' onClick={onClose} />
          <button type='button' onClick={onClose}>
            Carry on
          </button>
        </div>
      );
    }
    function MapPage() {
      const [listOpen, setListOpen] = useState(true);
      const [visits, setVisits] = useState({});
      const [celebrating, setCelebrating] = useState(false);
      celebrate = () => setCelebrating(true);
      const onChangeStatus = useCallback(async (code, status) => {
        setVisits((now) => ({ ...now, [code]: status }));
        await new Promise((resolve) => {
          saved = resolve;
        });
      }, []);
      return (
        <>
          {listOpen ? (
            <CountryListPanel
              visitsByCode={visits}
              canEdit
              onChangeStatus={onChangeStatus}
              onShowCountry={() => {}}
              onClose={() => {
                onCloseList();
                setListOpen(false);
              }}
            />
          ) : null}
          {celebrating ? <Celebration onClose={() => setCelebrating(false)} /> : null}
        </>
      );
    }
    render(
      <MemoryRouter>
        <SplitUkProvider value={false}>
          <MapPage />
        </SplitUkProvider>
      </MemoryRouter>,
    );
    const panel = document.querySelector('[data-map-panel]');
    fireEvent.change(panel.querySelector('#country-search'), { target: { value: 'Japan' } });
    fireEvent.click(screen.getByLabelText('Status for Japan: Not yet'));
    fireEvent.change(panel.querySelector('select#status-JP'), { target: { value: 'LIVED' } });
    // While it saves: the stamp, not a dropdown left to put away
    expect(panel.querySelector('select#status-JP')).toBeNull();
    const stamp = screen.getByLabelText('Status for Japan: Lived there');
    expect(document.activeElement).toBe(stamp);
    await act(async () => {
      saved();
    });
    act(() => celebrate());
    expect(panel.contains(document.activeElement)).toBe(false);
    fireEvent.click(screen.getByText('Carry on'));
    expect(document.querySelector('[data-celebration]')).toBeNull();
    expect(onCloseList).not.toHaveBeenCalled();
    expect(document.querySelector('[data-map-panel]')).toBe(panel);
    expect(document.activeElement).toBe(screen.getByLabelText('Status for Japan: Lived there'));
  });
});
