import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import MapStylePicker from '@/components/map/MapStylePicker';
import MapTypePicker from '@/components/map/MapTypePicker';
import LandmarkPinsPicker from '@/components/map/LandmarkPinsPicker';
import SettingsSwitchList from '@/components/map/settings/SettingsSwitchList';
import LookSettings from '@/components/map/settings/LookSettings';
import { DASHED_ROWS } from '@/components/map/settings/settingsLook';
import FreeMonthSection from '@/components/map/FreeMonthSection';
import VisitStatusSelect from '@/components/map/VisitStatusSelect';
import CountryStatusControl from '@/components/map/CountryStatusControl';
import CountryListItem from '@/components/map/CountryListItem';
import { DEFAULT_MAP_SETTINGS } from '@/utils/map/mapSettings';
import { SEASON_STYLES } from '@/utils/map/mapStyles';
import { createReferral, getReferral } from '@/api/referralsApi';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import { clearPanelCache } from '@/utils/data/panelCache';
import { SIGN_UP_PAGE_URL } from '@/utils/constants/routes';

// FreeMonthSection's invite link (useReferral)
vi.mock('@/api/referralsApi', () => ({ getReferral: vi.fn(), createReferral: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));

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

  // 18 Dec 2026, the user's design: one choice a row, under its heading, beside the switches
  it('puts one choice to a row', () => {
    const { container } = render(<LandmarkPinsPicker value='zoomed' onChange={() => {}} />);
    const classes = container.querySelector('fieldset[data-landmark-pins-picker]').getAttribute('class').split(' ');
    expect(classes).toContain('grid');
    expect(classes.some((c) => /grid-cols/.test(c))).toBe(false);
  });
});

// Settings' switches (18 Dec 2026, the user's design): one group a list, each row the words on
// the left and the switch on the right, a dashed line between each two
describe('SettingsSwitchList', () => {
  const group = (name, settings = DEFAULT_MAP_SETTINGS, props = {}) => {
    const onChange = vi.fn();
    const result = render(<SettingsSwitchList group={name} settings={settings} onChange={onChange} {...props} />);
    return { ...result, onChange };
  };

  it('heads each group with its legend, a switch a row, each on or off as set', () => {
    const legends = ['countries', 'map', 'sky', 'lookBack', 'help'].map((name) => {
      const { container, unmount } = group(name);
      const legend = container.querySelector('legend').textContent;
      unmount();
      return legend;
    });
    // The sun and moon went on 14 Dec 2026, and with them the sky; the looks back 8 Dec 2026
    expect(legends).toEqual(['Show on the map', 'Map details', 'Sea and hover', 'Looking back', 'Help']);
    const { container } = group('countries', { ...DEFAULT_MAP_SETTINGS, showMoments: false });
    expect(container.querySelector('#setting-showMoments').checked).toBe(false);
    expect(container.querySelector('#setting-showVisited').checked).toBe(true);
    const { container: back } = group('lookBack', { ...DEFAULT_MAP_SETTINGS, showBirthdayReview: false });
    expect(back.querySelector('#setting-showNewYearReview').checked).toBe(true);
    expect(back.querySelector('#setting-showBirthdayReview').checked).toBe(false);
  });

  it('puts the words on the left and the switch on the right, a dashed line between rows', () => {
    const { container } = group('map');
    const row = container.querySelector('[data-setting-row="showGrid"]');
    expect(row.className).toContain('grid-cols-[minmax(0,1fr)_auto]');
    const [label, box] = row.children;
    expect(label.tagName).toBe('LABEL');
    expect(label.getAttribute('for')).toBe('setting-showGrid');
    expect(box.querySelector('#setting-showGrid')).not.toBeNull();
    const rows = row.parentElement;
    for (const rule of DASHED_ROWS.split(' ')) expect(rows.classList.contains(rule)).toBe(true);
    expect(screen.getByLabelText('Latitude and longitude lines').id).toBe('setting-showGrid');
  });

  it('says which setting changed and how', () => {
    const { container, onChange } = group('sky');
    fireEvent.click(container.querySelector('#setting-animatedSea'));
    expect(onChange).toHaveBeenCalledWith('animatedSea', false);
  });

  it('locks the label switch while the lines are off', () => {
    const { container } = group('map', { ...DEFAULT_MAP_SETTINGS, showGrid: false });
    expect(container.querySelector('#setting-showGridLabels').disabled).toBe(true);
  });

  it('locks the Detailed map’s lines and names on, with a note saying why', () => {
    const { container } = group('map', { ...DEFAULT_MAP_SETTINGS, mapType: 'detailed', showGrid: false, showCountryNames: false });
    const names = container.querySelector('#setting-showCountryNames');
    expect(names.checked).toBe(true);
    expect(names.disabled).toBe(true);
    const note = document.getElementById(names.getAttribute('aria-describedby'));
    expect(note.textContent).toContain('The Detailed map always shows these');
    expect(container.querySelector('#setting-showGrid').checked).toBe(true);
    // No note where nothing's locked
    const { container: sky } = group('sky', { ...DEFAULT_MAP_SETTINGS, mapType: 'detailed' });
    expect(sky.textContent).not.toContain('The Detailed map always shows these');
  });

  // 13 Dec 2026, the user's wish: the places' names in their own language and script. It changes
  // the hover card and the ticket's title too, so it stays free while the map's names are off,
  // and the Detailed map, which locks the names on, leaves it to the viewer
  it('switches the names to their own language under Map details, after the names, never locked', () => {
    const { container, onChange } = group('map', { ...DEFAULT_MAP_SETTINGS, mapType: 'detailed', showCountryNames: false });
    const boxes = [...container.querySelectorAll('input[type="checkbox"]')].map((box) => box.id);
    expect(boxes.indexOf('setting-ownCountryNames')).toBe(boxes.indexOf('setting-showCountryNames') + 1);
    const own = screen.getByLabelText('Country names in their own language');
    expect(own.checked).toBe(false);
    expect(own.disabled).toBe(false);
    fireEvent.click(own);
    expect(onChange).toHaveBeenCalledWith('ownCountryNames', true);
  });

  // The map's banner went on 23 Dec 2026 (the user's wish), and its switch with it
  it('has no switch for the old banner', () => {
    const { container } = group('map');
    expect(container.querySelector('#setting-showUserBanner')).toBeNull();
    expect(container.querySelector('.max-lg\\:hidden')).toBeNull();
  });

  // 25 Nov 2026, the user's wish: switches for the next trip's countdown and the map key,
  // which phones never show, so its switch isn't there either
  it('switches the next trip’s countdown and the map key, the key’s hidden on phones', () => {
    const { container: countries, onChange } = group('countries');
    const countdown = countries.querySelector('#setting-showTripCountdown');
    expect(countdown.checked).toBe(true);
    expect(countdown.closest('.phone\\:hidden')).toBeNull();
    fireEvent.click(countdown);
    expect(onChange).toHaveBeenCalledWith('showTripCountdown', false);
    const { container: details, onChange: onDetails } = group('map', { ...DEFAULT_MAP_SETTINGS, showMapKey: false });
    const key = details.querySelector('#setting-showMapKey');
    expect(key.checked).toBe(false);
    expect(key.closest('.phone\\:hidden')).not.toBeNull();
    fireEvent.click(key);
    expect(onDetails).toHaveBeenCalledWith('showMapKey', true);
  });

  it('puts what it’s given under its rows', () => {
    const { container } = group('help', DEFAULT_MAP_SETTINGS, { children: <button type='button'>Under</button> });
    expect(container.querySelector('fieldset').lastElementChild.textContent).toBe('Under');
  });
});

// Map overlays, Map details and Preferences, each in two columns (18 Dec 2026, the user's design)
describe('LookSettings', () => {
  const part = (name, props = {}) => {
    const onChangeSetting = vi.fn();
    const result = render(<LookSettings part={name} settings={DEFAULT_MAP_SETTINGS} onChangeSetting={onChangeSetting} {...props} />);
    return { ...result, onChangeSetting };
  };
  const legends = (column) => [...column.querySelectorAll('legend')].map((l) => l.textContent);
  const column = (container, side) => container.querySelector(`[data-settings-column="${side}"]`);

  it('puts what the map shows beside the landmark pins and the distances', () => {
    const { container } = part('overlays');
    expect(legends(column(container, 'left'))).toEqual(['Show on the map']);
    expect(legends(column(container, 'right'))).toEqual(['Landmark pins', 'Distances']);
  });

  it('puts the map’s details beside the sea and hover', () => {
    const { container } = part('details');
    expect(legends(column(container, 'left'))).toEqual(['Map details']);
    expect(legends(column(container, 'right'))).toEqual(['Sea and hover']);
  });

  // The supporter badge's Travel class went with the map's banner (23 Dec 2026, the user's wish)
  it('puts the looks back beside Help, and no Travel class, even for a paying owner', () => {
    const { container, unmount } = part('preferences');
    expect(legends(column(container, 'left'))).toEqual(['Looking back']);
    expect(legends(column(container, 'right'))).toEqual(['Help']);
    unmount();
    const supporter = { plan: 'PREMIUM', name: 'First Class', shown: true };
    const { container: owner } = part('preferences', { map: { supporter } });
    expect(legends(column(owner, 'left'))).toEqual(['Looking back']);
    expect(owner.querySelector('[data-supporter-settings]')).toBeNull();
  });

  // 24 Nov 2026, the user's wish: the tips' own toolbar stamp moved here
  it('ends Help with “Show the tips”, where it’s given, set apart from its switches', () => {
    const onShowTips = vi.fn();
    const { container, unmount } = part('preferences', { onShowTips });
    const buttons = container.querySelector('[data-help-buttons]');
    expect(buttons.classList.contains('pt-3')).toBe(true);
    expect(buttons.closest('fieldset').querySelector('legend').textContent).toBe('Help');
    fireEvent.click(screen.getByText('Show the tips'));
    expect(onShowTips).toHaveBeenCalled();
    unmount();
    part('preferences');
    expect(screen.queryByText('Show the tips')).toBeNull();
  });

  // 13 Dec 2026, the user's idea: the map's keyboard shortcuts, a switch to turn them off (WCAG
  // 2.1.4) and their list, in Help; phones have no keyboard, so neither shows there
  it('switches the keyboard shortcuts in Help, with their list beside the tips, never on phones', () => {
    const onChangeSetting = vi.fn();
    const onShowShortcuts = vi.fn();
    const ui = (settings) => (
      <LookSettings part='preferences' settings={settings} onChangeSetting={onChangeSetting} onShowTips={() => {}} onShowShortcuts={onShowShortcuts} />
    );
    const { container, rerender } = render(ui(DEFAULT_MAP_SETTINGS));
    const box = container.querySelector('#setting-keyboardShortcuts');
    expect(box.checked).toBe(true);
    expect(box.closest('.phone\\:hidden')).not.toBeNull();
    const buttons = () => [...container.querySelectorAll('[data-help-buttons] button')];
    expect(buttons().map((b) => b.textContent)).toEqual(['Show the tips', 'Keyboard shortcuts']);
    expect(buttons()[1].closest('.phone\\:hidden')).not.toBeNull();
    fireEvent.click(buttons()[1]);
    expect(onShowShortcuts).toHaveBeenCalled();
    fireEvent.click(box);
    expect(onChangeSetting).toHaveBeenCalledWith('keyboardShortcuts', false);
    // Turned off, there's no list to show
    rerender(ui({ ...DEFAULT_MAP_SETTINGS, keyboardShortcuts: false }));
    expect(container.querySelector('#setting-keyboardShortcuts').checked).toBe(false);
    expect(buttons().map((b) => b.textContent)).toEqual(['Show the tips']);
  });
});

describe('FreeMonthSection', () => {
  const REFERRAL = { code: 'CHARLIE2345', perYear: 12, friendsJoined: 0, friendsPaid: 0, monthsEarned: 0, monthsLeftThisYear: 12 };
  beforeEach(() => {
    getReferral.mockReset();
    createReferral.mockReset();
    useMustVerifyEmail.mockReturnValue(false);
    clearPanelCache();
  });
  // The other pickers below see a verified account
  afterEach(() => useMustVerifyEmail.mockReturnValue(false));

  // 18 Dec 2026, the user's design: no line above it (the Plan part's columns part it), its
  // switch on the right as every other
  it('is a fieldset in a plain wrapper, its words on the left and the switch on the right', async () => {
    getReferral.mockResolvedValue({ referral: REFERRAL });
    const onChange = vi.fn();
    const { container } = render(<FreeMonthSection checked onChange={onChange} />);
    const section = container.querySelector('[data-free-month-section]');
    expect(section.className).not.toContain('border-t');
    expect(section.firstElementChild.matches('fieldset[data-free-month-settings]')).toBe(true);
    const box = screen.getByLabelText('Offer people who see my map a free month from me');
    expect(container.querySelector('label[for="setting-offerFreeMonth"]').nextElementSibling.contains(box)).toBe(true);
    fireEvent.click(box);
    expect(onChange).toHaveBeenCalledWith(false);
    await act(async () => {});
  });

  // 21 Dec 2026, the user's wish: a link to give out, not only the offer on shared maps
  it('gives the invite link under the switch, with the copy button inside the field', async () => {
    getReferral.mockResolvedValue({ referral: REFERRAL });
    const { container } = render(<FreeMonthSection checked={false} onChange={() => {}} />);
    const invite = container.querySelector('section[data-free-month-invite]');
    expect(invite.previousElementSibling.matches('fieldset[data-free-month-settings]')).toBe(true);
    expect(screen.getByRole('region', { name: 'Your invite link' })).toBe(invite);
    // The same link whether the switch is on or off
    const link = await screen.findByLabelText('Your invite link', { selector: 'input' });
    expect(link.value).toBe(`${window.location.origin}${SIGN_UP_PAGE_URL}?code=CHARLIE2345`);
    expect(invite.contains(link)).toBe(true);
    expect(invite.querySelector('[data-share-link-field] [data-share-link-copy]')).not.toBeNull();
    expect(screen.getByLabelText('Share the link')).toBeTruthy();
  });

  it('makes the link when there’s none yet, and asks an unverified owner to verify first', async () => {
    getReferral.mockResolvedValue({ referral: { code: null, perYear: 12 } });
    createReferral.mockResolvedValue({ referral: REFERRAL });
    const { unmount } = render(<FreeMonthSection checked onChange={() => {}} />);
    const make = await screen.findByText('Get my invite link');
    await act(async () => fireEvent.click(make));
    expect(createReferral).toHaveBeenCalled();
    expect(screen.getByLabelText('Your invite link', { selector: 'input' }).value).toContain('?code=CHARLIE2345');
    unmount();

    clearPanelCache();
    useMustVerifyEmail.mockReturnValue(true);
    render(<FreeMonthSection checked onChange={() => {}} />);
    expect(await screen.findByText(/to get your invite link/)).toBeTruthy();
    expect(screen.queryByText('Get my invite link')).toBeNull();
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
      expect(container.querySelector('select')).toBeNull();
      // Opened and left without a choice: once focus leaves it, it's a stamp again
      fireEvent.click(container.querySelector('button'));
      fireEvent.blur(container.querySelector('select'));
      expect(container.querySelector('select')).toBeNull();
      expect(container.querySelector('button')).not.toBeNull();
      expect(onChange).toHaveBeenCalledTimes(1);
    } finally {
      delete HTMLSelectElement.prototype.showPicker;
    }
  });

  // 2 Jan 2027, the browser test run's finding 11: after "Lived there" was chosen for Japan the
  // country list had closed. The dropdown stayed swapped in, focused, until the celebration took
  // focus: putting it away (Escape, or a press on the map beside it) shut the list
  it('turns back into its stamp, focused, as soon as a status is chosen', () => {
    const onChange = vi.fn();
    const { container, rerender } = render(<CountryStatusControl code='JP' countryName='Japan' status={null} onChange={onChange} />);
    fireEvent.click(screen.getByLabelText('Status for Japan: Not yet'));
    fireEvent.change(container.querySelector('select#status-JP'), { target: { value: 'LIVED' } });
    expect(onChange).toHaveBeenCalledWith('JP', 'LIVED');
    expect(container.querySelector('select')).toBeNull();
    rerender(<CountryStatusControl code='JP' countryName='Japan' status='LIVED' onChange={onChange} />);
    const stamp = screen.getByLabelText('Status for Japan: Lived there');
    expect(document.activeElement).toBe(stamp);
  });

  it('leaves focus where it went when it turns back into a stamp by focus leaving', () => {
    const { container } = render(
      <>
        <CountryStatusControl code='JP' countryName='Japan' status={null} onChange={() => {}} />
        <button type='button'>Elsewhere</button>
      </>,
    );
    fireEvent.click(screen.getByLabelText('Status for Japan: Not yet'));
    const elsewhere = screen.getByText('Elsewhere');
    act(() => elsewhere.focus());
    expect(container.querySelector('select')).toBeNull();
    expect(document.activeElement).toBe(elsewhere);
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
