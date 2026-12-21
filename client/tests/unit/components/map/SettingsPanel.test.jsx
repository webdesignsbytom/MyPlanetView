import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import SettingsPanel from '@/components/map/SettingsPanel';
import useMediaQuery from '@/hooks/useMediaQuery';
import { saveMapSetup } from '@/utils/map/saveMapSetup';
import { DEFAULT_MAP_SETTINGS } from '@/utils/map/mapSettings';
import { SEASON_STYLES } from '@/utils/map/mapStyles';
import { SETTINGS_SECTION_KEY } from '@/utils/map/settingsSections';
import { SiteLookContext } from '@/components/site/siteLook';

// Settings (18 Dec 2026, the user's design): a list down the side, each part a page of its own

vi.mock('@/hooks/useMediaQuery', () => ({ default: vi.fn(() => false) }));
vi.mock('@/utils/map/saveMapSetup', () => ({ saveMapSetup: vi.fn() }));
// "Plan"'s invite link (FreeMonthSection's, 21 Dec 2026; tested in pickers.test.jsx): no sign-in
// or server here
vi.mock('@/api/referralsApi', () => ({ getReferral: vi.fn(() => new Promise(() => {})), createReferral: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));
// The map's own sections have tests of their own: stand-ins that say they're there
const { section } = vi.hoisted(() => ({
  section: (name) => ({ default: (props) => <div data-section={name} data-locked={String(Boolean(props.locked))} /> }),
}));
vi.mock('@/components/map/MapHomeSection', () => section('home'));
vi.mock('@/components/map/MapDownloadSection', () => section('download'));
vi.mock('@/components/map/MapImportSection', () => section('import'));
// Only with a way to add photos, as the real one (tested in MapAddPhotosSection.test.jsx)
vi.mock('@/components/map/MapAddPhotosSection', () => ({
  default: ({ onAddPhotos, scanHref }) =>
    onAddPhotos || scanHref ? <button type='button' data-section='addPhotos' data-scan={scanHref || ''} onClick={onAddPhotos || undefined} /> : null,
}));
vi.mock('@/components/map/MapUpgradeSection', () => section('upgrade'));
vi.mock('@/components/map/MainMapSection', () => section('main'));
vi.mock('@/components/map/DeleteMapSection', () => section('delete'));
vi.mock('@/components/travelCopies/TravelCopySection', () => section('copies'));
vi.mock('@/components/map/design/MapDesignSection', () => ({
  default: ({ styleId, onOpenStrings }) => (
    <button type='button' data-section='design' data-style={styleId} onClick={onOpenStrings || undefined}>
      Design
    </button>
  ),
}));
vi.mock('@/components/map/design/VisitedLookSection', () => ({ default: ({ styleId }) => <div data-section='visited' data-style={styleId} /> }));
vi.mock('@/components/onboarding/MapSetupForm', () => ({
  default: ({ onSubmit, canRename, submitLabel, typeBehindButton }) => (
    <button
      type='button'
      data-section='setup'
      data-can-rename={String(canRename)}
      data-type-behind-button={String(Boolean(typeBehindButton))}
      onClick={() => onSubmit({ name: 'New name' })}
    >
      {submitLabel}
    </button>
  ),
}));

const MAP = { id: 'map-1', name: 'Our trips', groupType: 'COUPLE', isDefault: false, travellers: [{ id: 't1', name: 'Charlie' }] };
const open = (props = {}) => {
  const onChangeSetting = vi.fn();
  const result = render(
    <SettingsPanel settings={DEFAULT_MAP_SETTINGS} onChangeSetting={onChangeSetting} map={MAP} canEdit isOwner onMapSaved={vi.fn()} onClose={() => {}} {...props} />,
  );
  return { ...result, onChangeSetting };
};
const items = (container) => [...container.querySelectorAll('[data-settings-item]')].map((el) => el.getAttribute('data-settings-item'));
const choose = (label) => fireEvent.click(screen.getByText(label, { selector: '[data-settings-item] span' }));
// The part showing, and the stand-ins shown in it
const showing = (container) => [...container.querySelectorAll('[data-settings-section]')].filter((el) => !el.hidden).map((el) => el.getAttribute('data-settings-section'));
const sections = (container) =>
  [...container.querySelectorAll('[data-section]')].filter((el) => !el.closest('[hidden]')).map((el) => el.getAttribute('data-section'));

describe('SettingsPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useMediaQuery.mockReturnValue(false);
    sessionStorage.clear();
  });

  // 68rem, no wider on a big screen, and 39rem tall (18 Dec 2026, the user: 76% of the screen was
  // "way too wide", then "a little taller so this doesnt need a scrollbar")
  it('is 68rem wide and 39rem tall whatever it shows, its title as written', () => {
    open();
    const panel = document.querySelector('[data-map-panel]');
    const classes = panel.getAttribute('class').split(' ');
    expect(classes).toContain('nophone:w-[68rem]');
    expect(classes).not.toContain('lg:w-[76vw]');
    expect(classes).toContain('nophone:h-[39rem]');
    expect(panel.querySelector('h2').textContent).toBe('Settings');
  });

  it('writes its title as it is on the map page, never in capitals', () => {
    render(
      <SiteLookContext.Provider value='atlas'>
        <SettingsPanel settings={DEFAULT_MAP_SETTINGS} onChangeSetting={() => {}} map={MAP} onClose={() => {}} />
      </SiteLookContext.Provider>,
    );
    const title = document.querySelector('[data-plain-title]');
    expect(title.textContent).toBe('Settings');
    expect(title.className).not.toContain('uppercase');
  });

  it('lists every part for the owner, how it looks first, the map’s after a line', () => {
    const { container } = open({ onDesignChange: vi.fn(), onVisitedLookChange: vi.fn() });
    expect(items(container)).toEqual(['style', 'visited', 'design', 'overlays', 'details', 'preferences', 'thisMap', 'plan', 'import']);
    const groups = [...container.querySelectorAll('[data-settings-group]')];
    expect(groups.map((g) => g.getAttribute('data-settings-group'))).toEqual(['look', 'map']);
    expect(screen.getByRole('navigation', { name: 'Settings' })).toBeTruthy();
  });

  it('gives a co-owner the look and design, never the plan, and an editor the map but not its look', () => {
    const { container: coOwner, unmount } = open({ isOwner: false, canManage: true, onDesignChange: vi.fn(), onVisitedLookChange: vi.fn() });
    expect(items(coOwner)).toEqual(['style', 'visited', 'design', 'overlays', 'details', 'preferences', 'thisMap', 'import']);
    unmount();
    const { container: editor, unmount: done } = open({ isOwner: false, canManage: false, onDesignChange: vi.fn(), onVisitedLookChange: vi.fn() });
    expect(items(editor)).toEqual(['style', 'overlays', 'details', 'preferences', 'thisMap', 'import']);
    done();
    const { container: viewer } = open({ canEdit: false, isOwner: false });
    expect(items(viewer)).toEqual(['style', 'overlays', 'details', 'preferences']);
    expect(viewer.querySelector('[data-settings-group="map"]')).toBeNull();
  });

  it('has only how it looks without a map', () => {
    const { container } = open({ map: null, canEdit: true });
    expect(items(container)).toEqual(['style', 'overlays', 'details', 'preferences']);
  });

  it('opens on the map style, the one showing marked, and shows a part when its row is pressed', () => {
    const { container } = open();
    expect(showing(container)).toEqual(['style']);
    const row = container.querySelector('[data-settings-item="style"]');
    expect(row.getAttribute('aria-current')).toBe('true');
    expect(document.getElementById(row.getAttribute('aria-controls')).getAttribute('data-settings-section')).toBe('style');
    // Each part a region named by its row
    expect(screen.getByRole('region', { name: 'Map style' })).toBeTruthy();
    choose('Map details');
    expect(showing(container)).toEqual(['details']);
    expect(container.querySelector('[data-settings-item="details"]').getAttribute('aria-current')).toBe('true');
    expect(row.hasAttribute('aria-current')).toBe(false);
    expect(screen.getByRole('region', { name: 'Map details' })).toBeTruthy();
    // Every part stays on the page, hidden, so a half-filled form survives a look elsewhere
    expect(container.querySelectorAll('[data-settings-section]').length).toBe(items(container).length);
  });

  // 22 Dec 2026, the user's wish: Life's One Shots' slim tickets, with smaller notches and bigger icons
  it('draws each part as a slim ticket, its icon on the stub, the one showing burgundy', () => {
    const { container } = open();
    const tickets = [...container.querySelectorAll('[data-settings-item]')].map((button) => button.closest('li'));
    for (const ticket of tickets) {
      expect(ticket.className.split(' ')).toEqual(expect.arrayContaining(['stub-ticket', 'stub-ticket-slim', 'relative', 'overflow-hidden']));
      const notches = ticket.querySelectorAll('.stub-ticket-notch');
      expect(notches).toHaveLength(2);
      expect(notches[0].className).toContain('size-3.5');
      const stub = ticket.querySelector('[data-settings-stub]');
      expect(stub.className).toContain('border-dashed');
      expect(stub.querySelector('svg').getAttribute('class')).toContain('h-6');
    }
    const style = container.querySelector('[data-settings-item="style"]').closest('li');
    expect(style.className).toContain('stub-ticket-chosen');
    expect(style.className).not.toContain('stub-ticket-link');
    choose('Map details');
    expect(style.className).toContain('stub-ticket-link');
    expect(container.querySelector('[data-settings-item="details"]').closest('li').className).toContain('stub-ticket-chosen');
  });

  it('keeps room between the part’s words and its scrollbar, and never scrolls sideways', () => {
    const { container } = open();
    const part = container.querySelector('[data-settings-part]');
    expect(part.className).toContain('pr-4');
    expect(part.className).not.toContain('pr-1');
    expect(part.className).toContain('overflow-x-hidden');
  });

  it('opens where it was left, for the rest of the visit', () => {
    const { unmount } = open();
    choose('Preferences');
    expect(sessionStorage.getItem(SETTINGS_SECTION_KEY)).toBe('preferences');
    unmount();
    const { container } = open();
    expect(showing(container)).toEqual(['preferences']);
    // A part this person doesn't have opens the first
    sessionStorage.setItem(SETTINGS_SECTION_KEY, 'plan');
    const { container: viewer } = open({ canEdit: false, isOwner: false });
    expect(showing(viewer)).toEqual(['style']);
  });

  describe('on a phone', () => {
    beforeEach(() => useMediaQuery.mockImplementation((query) => String(query).includes('max-width')));

    it('shows the list alone until a part is pressed, then the part under the way back', () => {
      const { container } = open();
      expect(container.querySelector('[data-settings-view]').getAttribute('data-settings-view')).toBe('list');
      expect(showing(container)).toEqual([]);
      // No row marked: the list is all there is
      expect(container.querySelector('[aria-current]')).toBeNull();
      choose('Map overlays');
      expect(container.querySelector('[data-settings-view]').getAttribute('data-settings-view')).toBe('part');
      expect(container.querySelector('[data-settings-nav]')).toBeNull();
      expect(showing(container)).toEqual(['overlays']);
      expect(document.activeElement.getAttribute('data-settings-section')).toBe('overlays');
      fireEvent.click(screen.getByText('All settings'));
      expect(showing(container)).toEqual([]);
      expect(document.activeElement.getAttribute('data-settings-item')).toBe('overlays');
    });
  });

  it('gives the owner the map’s details, its home and deleting it, under “This map”', () => {
    const { container } = open();
    choose('This map');
    expect(sections(container)).toEqual(['setup', 'home', 'delete']);
    // Who the map is for behind "Change map type" (27 Nov 2026, the user's wish)
    expect(container.querySelector('[data-section="setup"]').getAttribute('data-type-behind-button')).toBe('true');
    expect(screen.getByText('About this map')).toBeTruthy();
  });

  it('gives the owner the map’s plan and the free month under “Plan”', () => {
    const { container } = open();
    choose('Plan');
    expect(sections(container)).toEqual(['upgrade', 'main']);
    expect(container.querySelector('[data-free-month-settings]')).not.toBeNull();
  });

  it('gives the map its import, copies and download under “Import and download”', () => {
    const { container } = open();
    choose('Import and download');
    expect(sections(container)).toEqual(['import', 'copies', 'download']);
  });

  // 22 Dec 2026, the user's wish: the ways to add photos, first, for anyone lost on a big site
  it('puts the ways to add photos first under “Import and download”, when the map gives them', () => {
    const onAddPhotos = vi.fn();
    const { container } = open({ onAddPhotos, scanHref: '/scan?map=map-1' });
    choose('Import and download');
    expect(sections(container)).toEqual(['addPhotos', 'import', 'copies', 'download']);
    const add = container.querySelector('[data-section="addPhotos"]');
    expect(add.getAttribute('data-scan')).toBe('/scan?map=map-1');
    fireEvent.click(add);
    expect(onAddPhotos).toHaveBeenCalledTimes(1);
  });

  // Job 3 (10 Dec 2026): the owner's free month for whoever opens their links
  it('gives the owner the free month’s switch, on to start with', () => {
    const { container, onChangeSetting } = open();
    choose('Plan');
    const box = container.querySelector('[data-free-month-settings] input[type="checkbox"]');
    expect(box.checked).toBe(true);
    expect(screen.getByLabelText('Offer people who see my map a free month from me')).toBe(box);
    fireEvent.click(box);
    expect(onChangeSetting).toHaveBeenCalledWith('offerFreeMonth', false);
    expect(open({ settings: { ...DEFAULT_MAP_SETTINGS, offerFreeMonth: false } }).container.querySelectorAll('[data-free-month-settings] input')[0].checked).toBe(false);
  });

  it('gives an editor the travellers, downloads and imports only', () => {
    const { container } = open({ isOwner: false, canManage: false });
    choose('This map');
    expect(sections(container)).toEqual(['setup']);
    expect(container.querySelector('[data-section="setup"]').getAttribute('data-can-rename')).toBe('false');
    choose('Import and download');
    expect(sections(container)).toEqual(['import', 'download']);
    expect(container.querySelector('[data-free-month-settings]')).toBeNull();
  });

  it('gives a co-owner the map’s home and copies, never its plan or deletion', () => {
    const { container } = open({ isOwner: false, canManage: true });
    choose('This map');
    expect(sections(container)).toEqual(['setup', 'home']);
    choose('Import and download');
    expect(sections(container)).toEqual(['import', 'copies', 'download']);
    expect(container.querySelector('[data-free-month-settings]')).toBeNull();
  });

  it('keeps the main map out of upgrading, making main and deleting', () => {
    const { container } = open({ map: { ...MAP, isDefault: true } });
    choose('This map');
    expect(sections(container)).toEqual(['setup', 'home']);
    choose('Plan');
    expect(sections(container)).toEqual([]);
    // Its free month only
    expect(container.querySelector('[data-free-month-settings]')).not.toBeNull();
  });

  it('saves the map’s set-up, then refreshes it', async () => {
    saveMapSetup.mockResolvedValue();
    const onMapSaved = vi.fn();
    open({ onMapSaved });
    choose('This map');
    fireEvent.click(screen.getByText('Save map'));
    await waitFor(() => expect(onMapSaved).toHaveBeenCalled());
    expect(saveMapSetup).toHaveBeenCalledWith('map-1', expect.objectContaining({ id: 'map-1' }), { name: 'New name' }, { canRename: true });
  });

  it('passes the lock for an unverified address to the owner’s sections', () => {
    const { container } = open({ locked: true });
    choose('This map');
    expect(container.querySelector('[data-section="delete"]').getAttribute('data-locked')).toBe('true');
  });

  it('gives the owner and co-owners the map style’s design, with the way to the strings’ colours', () => {
    const onOpenStrings = vi.fn();
    const { container } = open({ onDesignChange: vi.fn(), mapStyle: 'starry', onOpenStrings });
    choose('Custom design');
    const design = container.querySelector('[data-section="design"]');
    expect(design.getAttribute('data-style')).toBe('starry');
    fireEvent.click(design);
    expect(onOpenStrings).toHaveBeenCalled();
  });

  // How the places been to show is the map's, in every style (25 Nov 2026, the user's wish)
  it('gives the owner and co-owners how the places been to show, under “Visited places”', () => {
    const { container } = open({ onVisitedLookChange: vi.fn(), mapStyle: 'old-map' });
    choose('Visited places');
    expect(container.querySelector('[data-section="visited"]').getAttribute('data-style')).toBe('old-map');
  });

  it('sets the map’s style for everyone when the viewer can, saying so', () => {
    const onMapStyleChange = vi.fn();
    open({ mapStyle: 'old-map', onMapStyleChange });
    expect(screen.getByText('Visible to everyone you share this map with.')).toBeTruthy();
    expect(screen.getByLabelText('Old map').checked).toBe(true);
    fireEvent.click(screen.getByLabelText('Starry night'));
    expect(onMapStyleChange).toHaveBeenCalledWith('starry');
  });

  // The Christmas map (3 Dec 2026, the user's wish), offered in December and January
  it('offers the season’s style to the owner and co-owners in its season, as one of the map’s', () => {
    const onMapStyleChange = vi.fn();
    open({ mapStyle: 'old-map', onMapStyleChange, seasonalStyles: SEASON_STYLES });
    const christmas = screen.getByLabelText(/^Christmas/);
    expect(christmas.closest('label').textContent).toContain('December and January');
    fireEvent.click(christmas);
    expect(onMapStyleChange).toHaveBeenCalledWith('christmas');
  });

  it('offers no seasonal style out of season, nor for a viewer’s own style', () => {
    open({ mapStyle: 'old-map', onMapStyleChange: vi.fn() });
    expect(screen.queryByLabelText(/^Christmas/)).toBeNull();
  });

  it('puts the Christmas section in place of the visited look, and keeps the design for after', () => {
    const onChristmasSwap = vi.fn();
    const map = { ...MAP, seasonStyle: 'christmas', seasonStyleUntil: '2027-01-31' };
    const { container } = open({
      map,
      mapStyle: 'christmas',
      onMapStyleChange: vi.fn(),
      seasonalStyles: SEASON_STYLES,
      onDesignChange: vi.fn(),
      onVisitedLookChange: vi.fn(),
      onChristmasSwap,
    });
    expect(container.querySelector('label[data-map-style="christmas"] input').checked).toBe(true);
    choose('Visited places');
    expect(sections(container)).toEqual([]);
    expect(container.querySelector('[data-christmas-settings]').textContent).toContain('Until 31 January');
    fireEvent.click(screen.getByLabelText(/Switch it round/));
    expect(onChristmasSwap).toHaveBeenCalledWith(true);
    choose('Custom design');
    expect(sections(container)).toEqual([]);
    expect(container.querySelector('[data-design-christmas]').textContent).toContain('kept, unseen, for after the season');
  });

  it('keeps someone else’s choice of style for their own maps, saying so', () => {
    const { onChangeSetting } = open({ mapStyle: 'old-map', canEdit: false });
    expect(screen.getByText(/shown in the style its owner chose/)).toBeTruthy();
    // Their own style is the one ticked
    expect(screen.getByLabelText('World map').checked).toBe(true);
    fireEvent.click(screen.getByLabelText('Starry night'));
    expect(onChangeSetting).toHaveBeenCalledWith('style', 'starry');
  });

  it('changes the viewer’s own settings', () => {
    const { onChangeSetting, container } = open();
    fireEvent.click(screen.getByLabelText(/Detailed/));
    choose('Map overlays');
    fireEvent.click(screen.getByLabelText('Always, at every zoom'));
    fireEvent.click(container.querySelector('#setting-showMoments'));
    expect(onChangeSetting.mock.calls).toEqual([
      ['mapType', 'detailed'],
      ['landmarkPins', 'always'],
      ['showMoments', false],
    ]);
  });

  // 24 Nov 2026, the user's wish: "Americans in miles always", and a choice
  // 25 Nov 2026, the user's wish: just kilometres or miles, the home's ticked until one's chosen
  it('chooses kilometres or miles under Map overlays, the map home’s unit ticked to start with', () => {
    const { onChangeSetting, unmount } = open({ map: { ...MAP, stats: { homeCountryCode: 'FR' } } });
    choose('Map overlays');
    expect(screen.getByText('Distances')).toBeTruthy();
    expect([...document.querySelectorAll('input[name="distanceUnit"]')].map((r) => r.value)).toEqual(['km', 'miles']);
    // Side by side on one row (19 Dec 2026, the user's wish)
    expect(document.querySelector('[data-distance-choices]').className).toContain('grid-flow-col');
    expect(screen.getByLabelText('Kilometres').checked).toBe(true);
    fireEvent.click(screen.getByLabelText('Miles'));
    expect(onChangeSetting).toHaveBeenCalledWith('distanceUnit', 'miles');
    unmount();
    // A home in the UK (or the United States) is in miles until the viewer chooses
    open({ map: { ...MAP, stats: { homeCountryCode: 'GB' } } });
    expect(screen.getByLabelText('Miles').checked).toBe(true);
  });

  it('ticks the unit the viewer chose, whatever the home', () => {
    open({ map: { ...MAP, stats: { homeCountryCode: 'US' } }, settings: { ...DEFAULT_MAP_SETTINGS, distanceUnit: 'km' } });
    expect(screen.getByLabelText('Kilometres').checked).toBe(true);
  });

  it('ends Preferences’ Help with the tips and the shortcuts’ list', () => {
    const onShowTips = vi.fn();
    const onShowShortcuts = vi.fn();
    open({ onShowTips, onShowShortcuts });
    choose('Preferences');
    fireEvent.click(screen.getByText('Show the tips'));
    fireEvent.click(screen.getByText('Keyboard shortcuts', { selector: 'button, button *' }));
    expect(onShowTips).toHaveBeenCalled();
    expect(onShowShortcuts).toHaveBeenCalled();
  });

  // The supporter badge (24 Nov 2026, the user's wish): a paying owner's, on unless turned off
  describe('the supporter badge, in Preferences', () => {
    const PAID = { ...MAP, supporter: { plan: 'PREMIUM', name: 'First Class', shown: true } };

    it('shows a paying owner their badge, on, with its switch', () => {
      const { container, onChangeSetting } = open({ map: PAID });
      choose('Preferences');
      const section = container.querySelector('[data-supporter-settings]');
      // "Travel class", as the user drew it (18 Dec 2026)
      expect(section.querySelector('legend').textContent).toBe('Travel class');
      // The badge as it looks, not a link here
      const badge = section.querySelector('[data-supporter-badge]');
      expect(badge.getAttribute('data-supporter-badge')).toBe('PREMIUM');
      expect(badge.tagName).toBe('SPAN');
      expect(badge.textContent).toContain('First Class member');
      const box = screen.getByLabelText('Show my First Class badge');
      expect(box.checked).toBe(true);
      expect(document.getElementById(box.getAttribute('aria-describedby')).textContent).toMatch(/every map you own/);
      fireEvent.click(box);
      expect(onChangeSetting).toHaveBeenCalledWith('showSupporterBadge', false);
    });

    it('shows the switch off once it’s turned off', () => {
      open({ map: PAID, settings: { ...DEFAULT_MAP_SETTINGS, showSupporterBadge: false } });
      expect(screen.getByLabelText('Show my First Class badge').checked).toBe(false);
    });

    it('isn’t there for an owner on Economy, or for anyone but the owner', () => {
      const { container } = open();
      expect(container.querySelector('[data-supporter-settings]')).toBeNull();
      const { container: coOwner } = open({ map: PAID, isOwner: false, canManage: true });
      expect(coOwner.querySelector('[data-supporter-settings]')).toBeNull();
    });
  });
});
