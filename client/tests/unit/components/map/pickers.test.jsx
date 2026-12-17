import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import MapStylePicker from '@/components/map/MapStylePicker';
import MapTypePicker from '@/components/map/MapTypePicker';
import LandmarkPinsPicker from '@/components/map/LandmarkPinsPicker';
import MapSettingsToggles, { DASHED_BETWEEN } from '@/components/map/MapSettingsToggles';
import FreeMonthSection from '@/components/map/FreeMonthSection';
import VisitStatusSelect from '@/components/map/VisitStatusSelect';
import CountryStatusControl from '@/components/map/CountryStatusControl';
import CountryListItem from '@/components/map/CountryListItem';
import { DEFAULT_MAP_SETTINGS } from '@/utils/map/mapSettings';
import { SEASON_STYLES } from '@/utils/map/mapStyles';

// Settings' pickers and the visit status controls

describe('MapStylePicker', () => {
  it('offers the five styles as cards, each in its own colours', () => {
    const { container } = render(<MapStylePicker value='starry' onChange={() => {}} />);
    const cards = [...container.querySelectorAll('label[data-map-style]')];
    expect(cards.map((c) => c.getAttribute('data-map-style'))).toEqual(['animated', 'mono', 'old-map', 'starry', 'engraved']);
    expect(screen.getByLabelText('Starry night').checked).toBe(true);
    // The hidden radio stays inside its card (a far ancestor scrolled the page)
    for (const card of cards) expect(card.getAttribute('class')).toContain('relative');
    // Each previewed by its picture, or the plain sea where it has none
    for (const card of cards) expect(card.querySelector('img') || card.querySelector('span.bg-map-sea')).not.toBeNull();
    expect(cards[3].querySelector('img')).not.toBeNull();
    // The engraved ocean's card shows its waves (25 Nov 2026)
    expect(cards[4].querySelector('img').getAttribute('src')).toContain('engraved-ocean');
    expect(screen.getByLabelText('Engraved ocean')).toBeTruthy();
  });

  it('loads each card’s strip, 320 or 640 wide, never the style’s full picture (26 Nov 2026, the audit)', () => {
    const { container } = render(<MapStylePicker value='animated' onChange={() => {}} />);
    for (const picture of container.querySelectorAll('picture')) {
      const img = picture.querySelector('img');
      const avif = picture.querySelector('source[type="image/avif"]');
      expect(img.getAttribute('src')).toMatch(/preview-[a-z-]+-320\.webp/);
      expect(img.getAttribute('srcset')).toMatch(/-320\.webp 320w, .*-640\.webp 640w/);
      expect(avif.getAttribute('srcset')).toMatch(/-320\.avif 320w, .*-640\.avif 640w/);
      expect(`${img.getAttribute('srcset')} ${avif.getAttribute('srcset')}`).not.toMatch(/-(800|949|1200|1774|1792|2560)\./);
      expect(img.getAttribute('sizes')).toBe('(min-width: 640px) 17rem, 45vw');
      expect(img.hasAttribute('data-keep-colour')).toBe(true);
    }
    // Black and white's card is the World map's strip in greys
    expect(container.querySelector('label[data-map-style="mono"] img').getAttribute('class')).toContain('grayscale');
  });

  // The Christmas map (3 Dec 2026): offered after the others in its season, saying when
  it('adds the season’s styles after the others, with their months and picture', () => {
    const onChange = vi.fn();
    const { container } = render(<MapStylePicker value='animated' onChange={onChange} seasonal={SEASON_STYLES} />);
    const cards = [...container.querySelectorAll('label[data-map-style]')];
    expect(cards.map((c) => c.getAttribute('data-map-style'))).toEqual(['animated', 'mono', 'old-map', 'starry', 'engraved', 'christmas']);
    expect(cards[5].textContent).toBe('ChristmasDecember and January');
    expect(cards[5].querySelector('img').getAttribute('src')).toMatch(/preview-christmas-320\.webp/);
    fireEvent.click(screen.getByLabelText(/^Christmas/));
    expect(onChange).toHaveBeenCalledWith('christmas');
    // Out of season, none
    const { container: plain } = render(<MapStylePicker value='animated' onChange={onChange} />);
    expect(plain.querySelector('label[data-map-style="christmas"]')).toBeNull();
  });

  it('calls back with the style picked, and shows a note when given one', () => {
    const onChange = vi.fn();
    render(<MapStylePicker value='animated' onChange={onChange} note='Everyone sees this style.' />);
    fireEvent.click(screen.getByLabelText('Old map'));
    expect(onChange).toHaveBeenCalledWith('old-map');
    expect(screen.getByText('Everyone sees this style.')).toBeTruthy();
  });
});

describe('MapTypePicker', () => {
  it('offers Regular and Detailed, with what each shows', () => {
    const onChange = vi.fn();
    const { container } = render(<MapTypePicker value='regular' onChange={onChange} />);
    expect(screen.getByLabelText(/Regular/).checked).toBe(true);
    expect(screen.getByText('Names and lines everywhere')).toBeTruthy();
    for (const card of container.querySelectorAll('label')) expect(card.getAttribute('class')).toContain('relative');
    fireEvent.click(screen.getByLabelText(/Detailed/));
    expect(onChange).toHaveBeenCalledWith('detailed');
  });

  it('loads each card’s strip, never the 949-pixel picture', () => {
    const { container } = render(<MapTypePicker value='regular' onChange={() => {}} />);
    const sources = [...container.querySelectorAll('img')].map((img) => img.getAttribute('src'));
    expect(sources).toHaveLength(2);
    expect(sources[0]).toMatch(/preview-regular-320\.webp/);
    expect(sources[1]).toMatch(/preview-detailed-320\.webp/);
  });
});

describe('LandmarkPinsPicker', () => {
  it('offers the four modes, the chosen one ticked', () => {
    const onChange = vi.fn();
    render(<LandmarkPinsPicker value='stamped' onChange={onChange} />);
    expect(screen.getByLabelText('Only the landmarks in your passport').checked).toBe(true);
    expect(screen.getByLabelText('When zoomed in').checked).toBe(false);
    fireEvent.click(screen.getByLabelText('Off'));
    expect(onChange).toHaveBeenCalledWith('off');
  });

  // 14 Dec 2026, the user's wish: two to a row on large screens, each column as wide as its choices
  it('puts two to a row on large screens only, the columns sized to their choices', () => {
    const { container } = render(<LandmarkPinsPicker value='zoomed' onChange={() => {}} />);
    const classes = container.querySelector('fieldset[data-landmark-pins-picker]').getAttribute('class').split(' ');
    expect(classes).toEqual(expect.arrayContaining(['grid', 'lg:grid-cols-[auto_auto]', 'lg:justify-start']));
    expect(classes.some((c) => /^(sm|md):grid-cols/.test(c) || c === 'grid-cols-2')).toBe(false);
  });
});

describe('MapSettingsToggles', () => {
  it('lists the switches in their five groups, each on or off as set', () => {
    const { container } = render(<MapSettingsToggles settings={{ ...DEFAULT_MAP_SETTINGS, showMoments: false, showBirthdayReview: false }} onChange={() => {}} />);
    expect([...container.querySelectorAll('legend')].map((l) => l.textContent)).toEqual([
      'Show on the map',
      'Map details',
      // The sun and moon went on 14 Dec 2026, and with them the sky
      'Sea and hover',
      // The looks back at a year (8 Dec 2026)
      'Looking back',
      'Help',
    ]);
    expect(container.querySelector('#setting-showMoments').checked).toBe(false);
    expect(container.querySelector('#setting-showVisited').checked).toBe(true);
    expect(container.querySelector('#setting-showNewYearReview').checked).toBe(true);
    expect(container.querySelector('#setting-showBirthdayReview').checked).toBe(false);
  });

  // 15 Dec 2026, the user's wishes: a dashed line between the groups (as between Settings' other
  // sections), and Help's buttons set further below its switches
  it('parts its groups with a dashed line, and sets Help’s buttons apart from its switches', () => {
    const { container } = render(<MapSettingsToggles settings={DEFAULT_MAP_SETTINGS} onChange={() => {}} onShowTips={() => {}} />);
    const groups = container.querySelector('[data-setting-groups]');
    for (const rule of DASHED_BETWEEN.split(' ')) expect(groups.classList.contains(rule)).toBe(true);
    expect(DASHED_BETWEEN).toContain('[&>*:not(:last-child)]:border-dashed');
    expect(container.querySelector('[data-help-buttons]').classList.contains('pt-3')).toBe(true);
  });

  it('the free month’s section has a dashed line above it, on a wrapper round its fieldset', () => {
    const { container } = render(<FreeMonthSection checked onChange={() => {}} />);
    const section = container.querySelector('[data-free-month-section]');
    expect(section.className).toContain('border-t-2 border-dashed');
    expect(section.firstElementChild.matches('fieldset[data-free-month-settings]')).toBe(true);
  });

  // 24 Nov 2026, the user's wish: the tips' own toolbar stamp moved here
  it('ends Help with “Show the tips”, where it’s given', () => {
    const onShowTips = vi.fn();
    const { container, unmount } = render(<MapSettingsToggles settings={DEFAULT_MAP_SETTINGS} onChange={() => {}} onShowTips={onShowTips} />);
    const help = [...container.querySelectorAll('fieldset')].find((f) => f.querySelector('legend').textContent === 'Help');
    fireEvent.click(help.querySelector('button'));
    expect(help.querySelector('button').textContent).toBe('Show the tips');
    expect(onShowTips).toHaveBeenCalled();
    unmount();
    render(<MapSettingsToggles settings={DEFAULT_MAP_SETTINGS} onChange={() => {}} />);
    expect(screen.queryByText('Show the tips')).toBeNull();
  });

  // 13 Dec 2026, the user's idea: the map's keyboard shortcuts, a switch to turn them off (WCAG
  // 2.1.4) and their list, in Help; phones have no keyboard, so neither shows there
  it('switches the keyboard shortcuts in Help, with their list beside the tips, never on phones', () => {
    const onChange = vi.fn();
    const onShowShortcuts = vi.fn();
    const ui = (settings) => <MapSettingsToggles settings={settings} onChange={onChange} onShowTips={() => {}} onShowShortcuts={onShowShortcuts} />;
    const { container, rerender } = render(ui(DEFAULT_MAP_SETTINGS));
    const help = () => [...container.querySelectorAll('fieldset')].find((f) => f.querySelector('legend').textContent === 'Help');
    const box = help().querySelector('#setting-keyboardShortcuts');
    expect(box.checked).toBe(true);
    expect(box.closest('.phone\\:hidden')).not.toBeNull();
    const buttons = () => [...help().querySelectorAll('button')];
    expect(buttons().map((b) => b.textContent)).toEqual(['Show the tips', 'Keyboard shortcuts']);
    expect(buttons()[1].closest('.phone\\:hidden')).not.toBeNull();
    fireEvent.click(buttons()[1]);
    expect(onShowShortcuts).toHaveBeenCalled();
    fireEvent.click(box);
    expect(onChange).toHaveBeenCalledWith('keyboardShortcuts', false);
    // Turned off, there's no list to show
    rerender(ui({ ...DEFAULT_MAP_SETTINGS, keyboardShortcuts: false }));
    expect(help().querySelector('#setting-keyboardShortcuts').checked).toBe(false);
    expect(buttons().map((b) => b.textContent)).toEqual(['Show the tips']);
  });

  it('says which setting changed and how', () => {
    const onChange = vi.fn();
    const { container } = render(<MapSettingsToggles settings={DEFAULT_MAP_SETTINGS} onChange={onChange} />);
    fireEvent.click(container.querySelector('#setting-animatedSea'));
    expect(onChange).toHaveBeenCalledWith('animatedSea', false);
  });

  it('locks the label switch while the lines are off', () => {
    const { container } = render(<MapSettingsToggles settings={{ ...DEFAULT_MAP_SETTINGS, showGrid: false }} onChange={() => {}} />);
    expect(container.querySelector('#setting-showGridLabels').disabled).toBe(true);
  });

  it('locks the Detailed map’s lines and names on, with a note saying why', () => {
    const { container } = render(
      <MapSettingsToggles settings={{ ...DEFAULT_MAP_SETTINGS, mapType: 'detailed', showGrid: false, showCountryNames: false }} onChange={() => {}} />,
    );
    const names = container.querySelector('#setting-showCountryNames');
    expect(names.checked).toBe(true);
    expect(names.disabled).toBe(true);
    const note = document.getElementById(names.getAttribute('aria-describedby'));
    expect(note.textContent).toContain('The Detailed map always shows these');
    expect(container.querySelector('#setting-showGrid').checked).toBe(true);
  });

  // 13 Dec 2026, the user's wish: the places' names in their own language and script. It changes
  // the hover card and the ticket's title too, so it stays free while the map's names are off,
  // and the Detailed map, which locks the names on, leaves it to the viewer
  it('switches the names to their own language under Map details, after the names, never locked', () => {
    const onChange = vi.fn();
    const { container } = render(
      <MapSettingsToggles settings={{ ...DEFAULT_MAP_SETTINGS, mapType: 'detailed', showCountryNames: false }} onChange={onChange} />,
    );
    const details = [...container.querySelectorAll('fieldset')].find((f) => f.querySelector('legend').textContent === 'Map details');
    const boxes = [...details.querySelectorAll('input[type="checkbox"]')].map((box) => box.id);
    expect(boxes.indexOf('setting-ownCountryNames')).toBe(boxes.indexOf('setting-showCountryNames') + 1);
    const own = container.querySelector('#setting-ownCountryNames');
    expect(own.checked).toBe(false);
    expect(own.disabled).toBe(false);
    expect(own.getAttribute('aria-label')).toBe('Country names in their own language');
    fireEvent.click(own);
    expect(onChange).toHaveBeenCalledWith('ownCountryNames', true);
  });

  it('hides the banner’s switch below wide screens', () => {
    const { container } = render(<MapSettingsToggles settings={DEFAULT_MAP_SETTINGS} onChange={() => {}} />);
    expect(container.querySelector('#setting-showUserBanner').closest('.max-lg\\:hidden')).not.toBeNull();
  });

  // 25 Nov 2026, the user's wish: switches for the next trip's countdown and the map key,
  // which phones never show, so its switch isn't there either
  it('switches the next trip’s countdown and the map key, the key’s hidden on phones', () => {
    const onChange = vi.fn();
    const { container } = render(<MapSettingsToggles settings={{ ...DEFAULT_MAP_SETTINGS, showMapKey: false }} onChange={onChange} />);
    const countdown = container.querySelector('#setting-showTripCountdown');
    const key = container.querySelector('#setting-showMapKey');
    expect(countdown.checked).toBe(true);
    expect(key.checked).toBe(false);
    expect(countdown.closest('.phone\\:hidden')).toBeNull();
    expect(key.closest('.phone\\:hidden')).not.toBeNull();
    fireEvent.click(countdown);
    expect(onChange).toHaveBeenCalledWith('showTripCountdown', false);
    fireEvent.click(key);
    expect(onChange).toHaveBeenCalledWith('showMapKey', true);
  });
});

describe('VisitStatusSelect', () => {
  it('names itself for the country unless a visible label does', () => {
    const { container } = render(<VisitStatusSelect id='s' countryName='France' status='VISITED' onChange={() => {}} />);
    const select = container.querySelector('select');
    expect(select.getAttribute('aria-label')).toBe('Status for France');
    expect(select.value).toBe('VISITED');
    expect([...select.querySelectorAll('option')].map((o) => o.textContent)).toEqual(['Not yet', 'Visited', 'Lived there', 'Want to go']);
    const { container: labelled } = render(<VisitStatusSelect id='t' countryName='France' labelled onChange={() => {}} />);
    expect(labelled.querySelector('select').hasAttribute('aria-label')).toBe(false);
    expect(labelled.querySelector('select').value).toBe('');
  });

  it('gives the status chosen, or null for "Not yet"', () => {
    const onChange = vi.fn();
    const { container } = render(<VisitStatusSelect id='s' countryName='Peru' status='LIVED' onChange={onChange} />);
    const select = container.querySelector('select');
    fireEvent.change(select, { target: { value: 'WANT_TO_GO' } });
    fireEvent.change(select, { target: { value: '' } });
    expect(onChange.mock.calls).toEqual([['WANT_TO_GO'], [null]]);
  });
});

describe('CountryStatusControl', () => {
  it('is a stamp button naming the country and its status', () => {
    render(<CountryStatusControl code='FR' countryName='France' status='VISITED' onChange={() => {}} />);
    const stamp = screen.getByLabelText('Status for France: Visited');
    expect(stamp.tagName).toBe('BUTTON');
    expect(stamp.getAttribute('aria-haspopup')).toBe('listbox');
    expect(stamp.textContent).toContain('Visited');
    render(<CountryStatusControl code='PE' countryName='Peru' onChange={() => {}} />);
    expect(screen.getByLabelText('Status for Peru: Not yet')).toBeTruthy();
  });

  it('swaps in the real dropdown, focused, and opens it where it can', () => {
    const showPicker = vi.fn();
    HTMLSelectElement.prototype.showPicker = showPicker;
    try {
      const onChange = vi.fn();
      const { container } = render(<CountryStatusControl code='FR' countryName='France' status={null} onChange={onChange} />);
      fireEvent.click(screen.getByLabelText('Status for France: Not yet'));
      const select = container.querySelector('select#status-FR');
      expect(document.activeElement).toBe(select);
      expect(showPicker).toHaveBeenCalled();
      fireEvent.change(select, { target: { value: 'LIVED' } });
      expect(onChange).toHaveBeenCalledWith('FR', 'LIVED');
      // Once focus leaves it, it's a stamp again
      fireEvent.blur(select);
      expect(container.querySelector('select')).toBeNull();
      expect(container.querySelector('button')).not.toBeNull();
    } finally {
      delete HTMLSelectElement.prototype.showPicker;
    }
  });

  // 17 Dec 2026: the map page fetches a small place's detailed outline then, so its celebration
  // opens with it at once (Bali's was a jagged polygon)
  it('says which place’s dropdown opened, before anything is chosen', () => {
    const onOpen = vi.fn();
    const onChange = vi.fn();
    render(
      <ul>
        <CountryListItem country={{ code: 'XB', name: 'Bali' }} canEdit onChangeStatus={onChange} onOpenStatus={onOpen} onShow={() => {}} />
      </ul>,
    );
    fireEvent.click(screen.getByLabelText('Status for Bali: Not yet'));
    expect(onOpen).toHaveBeenCalledWith('XB');
    expect(onChange).not.toHaveBeenCalled();
  });

  it('still opens where showPicker throws (Safari)', () => {
    HTMLSelectElement.prototype.showPicker = () => {
      throw new Error('not allowed');
    };
    try {
      const { container } = render(<CountryStatusControl code='FR' countryName='France' onChange={() => {}} />);
      fireEvent.click(container.querySelector('button'));
      expect(document.activeElement).toBe(container.querySelector('select'));
    } finally {
      delete HTMLSelectElement.prototype.showPicker;
    }
  });
});

describe('CountryListItem', () => {
  const country = { code: 'JP', name: 'Japan' };

  it('opens the country from its name', () => {
    const onShow = vi.fn();
    render(
      <ul>
        <CountryListItem country={country} status='VISITED' canEdit={false} onChangeStatus={() => {}} onShow={onShow} />
      </ul>,
    );
    fireEvent.click(screen.getByText('Japan'));
    expect(onShow).toHaveBeenCalledWith('JP');
  });

  it('shows the status in words for someone who can’t change it', () => {
    const { container } = render(
      <ul>
        <CountryListItem country={country} canEdit={false} onChangeStatus={() => {}} onShow={() => {}} />
      </ul>,
    );
    expect(container.querySelectorAll('button').length).toBe(1);
    expect(screen.getByText('Not yet').tagName).toBe('SPAN');
  });

  it('gives an editor the status stamp', () => {
    render(
      <ul>
        <CountryListItem country={country} status='WANT_TO_GO' canEdit onChangeStatus={() => {}} onShow={() => {}} />
      </ul>,
    );
    expect(screen.getByLabelText('Status for Japan: Want to go')).toBeTruthy();
  });
});
