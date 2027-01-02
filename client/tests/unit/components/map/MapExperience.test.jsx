import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, waitFor } from '@testing-library/react';
import { preloadMomentPage } from '@/hooks/useMomentPage';
import MapExperience from '@/components/map/MapExperience';
import { preloadCountryLists } from '@/utils/map/preloadCountryLists';
import { preloadSharing } from '@/utils/sharing/sharingCache';
import { preloadPhotoShows } from '@/utils/shows/showsCache';
import { preloadReferral } from '@/hooks/useReferral';
import { myMaps } from '@/utils/map/mapListCache';
import { DEFAULT_MAP_SETTINGS } from '@/utils/map/mapSettings';
import { WELCOME_SHOWN_KEY } from '@/utils/map/welcome';
import { QUICK_FILL_SHOWN_KEY } from '@/utils/map/quickFill';
import { TIPS_SHOWN_KEY } from '@/utils/map/mapTips';
import { saveConsent } from '@/utils/analytics/consent';
import { COOKIE_POLICY_NAME } from '@/utils/constants/constants';
import { todayDay } from '@/utils/map/celebrations';
import { SEASON_STYLES } from '@/utils/map/mapStyles';
import { loadRangeRecap, loadYearRecap } from '@/utils/recap/recap';
import { LOOK_BACK_SHOWN_KEY } from '@/utils/recap/lookBacks';
import { forget, remember } from '@/utils/data/panelCache';
import { ALBUM_VIEW_KEY, UNPLACED_VIEW } from '@/utils/photos/photoFolders';
import { withProviders } from './helpers';

// Everything round the map page's state is a stand-in, so what's tested is what MapExperience
// itself decides: the loading screen, the first-load dialogs, which panel is open
const { stub, viewport, toolbar, panelProps, oneShotsState } = vi.hoisted(() => {
  // The map's Life's One Shots (useOneShots), as a test sets them
  const oneShotsState = { oneShots: [], suggestions: [], loading: false, error: null, save: null, remove: null, reload: () => {} };
  // The props each stand-in last got, so a test can call what the page handed it
  const panelProps = {};
  const stub = (name) => {
    const Panel = (props) => {
      panelProps[name] = props;
      return (
      <div
        data-panel={name}
        data-code={props.code ?? undefined}
        data-first={props.first === undefined ? undefined : String(props.first)}
        data-share={props.share === undefined ? undefined : String(props.share)}
      >
        {props.onClose ? (
          <button type='button' onClick={props.onClose}>
            {`close ${name}`}
          </button>
        ) : null}
      </div>
      );
    };
    Panel.preload = vi.fn(() => Promise.resolve({}));
    return Panel;
  };
  const viewport = { svgRef: () => {}, handlers: {}, afterTap: (run) => run(), focusOn: vi.fn(), zoomIn: vi.fn(), zoomOut: vi.fn(), reset: vi.fn() };
  const toolbar = { props: null };
  return { stub, viewport, toolbar, panelProps, oneShotsState };
});

vi.mock('@/hooks/useMapViewport', () => ({ default: () => viewport, useViewportZoom: () => false }));
vi.mock('@/hooks/usePhotoPage', () => ({
  default: () => ({ photos: [], nextCursor: null, loading: false, reload: () => {} }),
  preloadPhotoPage: vi.fn(() => Promise.resolve()),
}));
vi.mock('@/hooks/useMomentPage', () => ({ preloadMomentPage: vi.fn(() => Promise.resolve()), refreshMomentPage: vi.fn(() => Promise.resolve()) }));
vi.mock('@/hooks/useLandmarks', () => {
  // The list a place completed is read from (15 Dec 2026): France and the UK have some to go,
  // Iceland two
  const list = [
    { id: 'lm-eiffel', countryCode: 'FR' },
    { id: 'lm-louvre', countryCode: 'FR' },
    { id: 'lm-tower', countryCode: 'GB' },
    { id: 'lm-big-ben', countryCode: 'GB' },
    { id: 'lm-stonehenge', countryCode: 'GB' },
    { id: 'lm-surtsey', countryCode: 'IS' },
    { id: 'lm-thingvellir', countryCode: 'IS' },
  ];
  return {
    default: () => ({ landmarks: [] }),
    preloadLandmarks: vi.fn(() => Promise.resolve()),
    loadLandmarks: vi.fn(() => Promise.resolve({ all: list, inPlace: (code) => list.filter((l) => l.countryCode === code) })),
  };
});
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));
vi.mock('@/hooks/useOneShots', async (importOriginal) => ({ ...(await importOriginal()), default: () => oneShotsState }));
// The looks back at a year: what the recap holds, as a test sets it
vi.mock('@/utils/recap/recap', async (importOriginal) => ({ ...(await importOriginal()), loadYearRecap: vi.fn(), loadRangeRecap: vi.fn() }));
// A wide screen only where a test asks for one
const { media } = vi.hoisted(() => ({ media: { wide: false } }));
vi.mock('@/hooks/useMediaQuery', () => ({ default: (query) => media.wide && query.startsWith('(min-width: 1024px)') }));
vi.mock('@/hooks/useAchievements', () => ({
  default: () => ({ goals: [], badges: [], loading: false, news: null, check: () => {}, dismissNews: () => {} }),
}));
vi.mock('@/utils/map/mapListCache', () => ({
  forgetMapLists: vi.fn(),
  myMaps: { load: vi.fn(() => Promise.resolve([])), peek: vi.fn(() => null) },
  sharedTrips: { load: vi.fn(() => Promise.resolve([])) },
}));
vi.mock('@/utils/map/preloadCountryLists', () => ({
  preloadCountryLists: vi.fn(() => Promise.resolve()),
  countryListsOf: () => ({ photos: 'none', moments: 'none' }),
  countryPhotoFilters: (source, code) => ({ ...source, country: code }),
  countryMomentFilters: (source, code) => ({ ...source, country: code }),
}));
vi.mock('@/utils/sharing/sharingCache', () => ({ preloadSharing: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/shows/showsCache', () => ({ preloadPhotoShows: vi.fn(() => Promise.resolve()) }));
vi.mock('@/hooks/useReferral', () => ({ preloadReferral: vi.fn(() => Promise.resolve()) }));
// The rest of the loading screen's jobs, answered at once: unmocked they'd call the network, and how
// long that takes to fail depends on the machine, so the loading screen lifted late (or not at all)
vi.mock('@/hooks/usePhotoGroups', async (importOriginal) => ({ ...(await importOriginal()), preloadPhotoGroups: vi.fn(() => Promise.resolve()) }));
vi.mock('@/hooks/usePhotoTags', async (importOriginal) => ({ ...(await importOriginal()), preloadPhotoTags: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/achievements/badgeStoryCache', async (importOriginal) => ({ ...(await importOriginal()), preloadBadgeStories: vi.fn(() => Promise.resolve()) }));
vi.mock('@/hooks/useBucketList', async (importOriginal) => ({ ...(await importOriginal()), preloadBucketList: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/map/pinDetailCache', async (importOriginal) => ({ ...(await importOriginal()), preloadPinDetails: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/flights/flightLogCache', async (importOriginal) => ({ ...(await importOriginal()), preloadFlightLog: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/travelCopies/travelCopyCache', async (importOriginal) => ({ ...(await importOriginal()), preloadTravelCopies: vi.fn(() => Promise.resolve()) }));
vi.mock('@/components/map/WorldMap', async () => {
  // It reads the page's One Shots context too, as a country's ticket does
  const { useOneShotsHere } = await vi.importActual('@/hooks/useOneShots');
  const WorldMap = (props) => {
    toolbar.oneShotsHere = useOneShotsHere();
    toolbar.worldMap = props;
    return (
      <div data-world-map={props.label}>
        <button type='button' onClick={() => props.onSelectCountry('FR')}>
          pick France
        </button>
      </div>
    );
  };
  return { default: WorldMap };
});
vi.mock('@/components/map/MapToolbar', () => ({
  default: (props) => {
    toolbar.props = props;
    return (
      <nav data-open-panel={props.openPanel ?? ''}>
        {['stats', 'countries', 'trips', 'oneShots', 'photos', 'share', 'feedback', 'settings'].map((id) => (
          <button key={id} type='button' onClick={() => props.onToggle(id)}>
            {`tool ${id}`}
          </button>
        ))}
      </nav>
    );
  },
}));
// The unit the page hands its panels (24 Nov 2026): the provider's value, as the stand-in saw it
const { unitSeen } = vi.hoisted(() => ({ unitSeen: { value: null } }));
vi.mock('@/hooks/useDistanceUnit', () => ({
  DistanceUnitProvider: ({ value, children }) => {
    unitSeen.value = value;
    return children;
  },
  default: () => unitSeen.value ?? 'km',
}));
vi.mock('@/components/map/MapHoverLayer', () => ({ default: () => null }));
vi.mock('@/components/map/VerifyEmailBanner', () => ({ default: () => <p data-verify-banner /> }));
vi.mock('@/components/achievements/GoalTag', () => ({ default: () => null }));
vi.mock('@/components/achievements/AwardNews', () => ({ default: () => null }));
vi.mock('@/components/travelCopies/TravelCopyBanner', () => ({ default: () => null }));
vi.mock('@/components/recap/RecapTag', () => ({ default: () => null }));
vi.mock('@/components/moments/AnniversaryTag', () => ({ default: () => null }));
vi.mock('@/components/trips/TripCountdownTag', () => ({ default: () => <p data-countdown-tag /> }));
vi.mock('@/components/map/lazyMapPanels', () => {
  const names = [
    'BadgesGoalsPanel', 'CelebrationDialog', 'OneShotsPanel', 'CountryListPanel', 'CountryMapView', 'CountryPanel', 'ExtraMapDialog', 'ShareCardDialog', 'MapPosterDialog',
    'QuickFillDialog', 'YearRecapDialog', 'MapSwitcher', 'MapTipsDialog', 'PhotoUploadPanel', 'PhotoViewer', 'SettingsPanel',
    'ShareDialog', 'Slideshow', 'StatsPanel', 'TimelinePanel', 'TripsPanel', 'WhereNextPanel', 'MapPhotosPanel', 'PinPanel', 'StringsPanel',
    'FeedbackPanel', 'ChristmasInviteDialog', 'ShortcutsDialog', 'GoToCountryDialog', 'WelcomeDialog', 'BucketListPanel',
  ];
  return { ...Object.fromEntries(names.map((name) => [name, stub(name)])), preloadTool: vi.fn(), preloadWhenIdle: vi.fn(() => () => {}) };
});

const MAP = {
  id: 'map-1',
  name: 'Our trips',
  groupType: 'COUPLE',
  splitUk: false,
  visits: [{ countryCode: 'GB', status: 'LIVED' }],
  travellers: [{ id: 't1', name: 'Charlie' }],
  stats: { countries: 1, continents: 1, photos: 0, specialPlaces: 0 },
};
// An account the map has greeted already (the welcome, 19 Dec 2026, is tested on its own below)
const SETTINGS = { ...DEFAULT_MAP_SETTINGS, welcomeShown: true };
const actions = () => ({ setVisit: vi.fn(), refresh: vi.fn(), reload: vi.fn(), setMapStyle: vi.fn(), setDesign: vi.fn(), addTrip: vi.fn() });

const open = ({ as = MapExperience, ...props } = {}) => {
  // The page itself, or a test's wrapper round it
  const Page = as;
  const onChangeSetting = vi.fn();
  const result = render(
    withProviders(
      <Page
        map={MAP}
        trips={[]}
        role='OWNER'
        actions={actions()}
        currentUser={{ id: 'user-1', name: 'Charlie' }}
        settings={SETTINGS}
        onChangeSetting={onChangeSetting}
        {...props}
      />,
      { route: '/maps/map-1' },
    ),
  );
  const q = (selector) => result.container.querySelector(selector);
  const panel = (name) => q(`[data-panel="${name}"]`);
  const click = (text) => fireEvent.click([...result.container.querySelectorAll('button')].find((b) => b.textContent === text));
  return { ...result, q, panel, click, onChangeSetting };
};

// The ones that open the first time a map loads, as if they'd shown this visit already
const seenDialogs = () => {
  sessionStorage.setItem(WELCOME_SHOWN_KEY, '1');
  sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
  sessionStorage.setItem(TIPS_SHOWN_KEY, '1');
};

describe('MapExperience', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    media.wide = false;
    preloadCountryLists.mockImplementation(() => Promise.resolve());
    loadYearRecap.mockReset();
    loadRangeRecap.mockReset();
  });
  afterEach(() => vi.useRealTimers());

  describe('the loading screen', () => {
    it('covers the map, out of reach, until every panel’s data is in', async () => {
      seenDialogs();
      let finish;
      preloadCountryLists.mockReturnValue(new Promise((resolve) => (finish = resolve)));
      const { q } = open();
      expect(q('[data-map-loading]')).not.toBeNull();
      expect(q('[inert]')).not.toBeNull();
      // The map is drawn underneath meanwhile
      expect(q('[data-world-map="Our trips: world map"]')).not.toBeNull();
      // Its bar fills as the jobs come in (8 Dec 2026, the user's wish): with the country lists
      // still out, past the jobs' start (a fifth) but not full
      await act(async () => {});
      const filled = Number(q('[data-map-loading] [role="progressbar"]').getAttribute('aria-valuenow'));
      expect(filled).toBeGreaterThan(20);
      expect(filled).toBeLessThan(100);
      await act(async () => finish());
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      expect(q('[inert]')).toBeNull();
      expect(preloadSharing).toHaveBeenCalledWith('maps', 'map-1');
      // The map's saved slideshows too, so the share dialog has no spinner (14 Dec 2026)
      expect(preloadPhotoShows).toHaveBeenCalledWith('map-1');
      // The timeline's every moment, as the timeline asks for them (17 Dec 2026, the user's wish)
      expect(preloadMomentPage).toHaveBeenCalledWith({ mapId: 'map-1', limit: 60, pages: 10 });
      expect(myMaps.load).toHaveBeenCalledWith('user-1');
      // The owner's invite link, for Settings' "A free month from you" (21 Dec 2026)
      expect(preloadReferral).toHaveBeenCalled();
    });

    it('fetches the invite link for the map’s owner alone', async () => {
      seenDialogs();
      const { q } = open({ role: 'EDITOR' });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      expect(preloadReferral).not.toHaveBeenCalled();
    });

    // 2 Jan 2027, the user: "give editors sharing too": an editor's share dialog has the settings
    it('fetches the share settings for an editor too, never for a viewer', async () => {
      seenDialogs();
      const editor = open({ role: 'EDITOR' });
      await waitFor(() => expect(editor.q('[data-map-loading]')).toBeNull());
      expect(preloadSharing).toHaveBeenCalledWith('maps', 'map-1');
      editor.unmount();
      preloadSharing.mockClear();
      const viewer = open({ role: 'VIEWER' });
      await waitFor(() => expect(viewer.q('[data-map-loading]')).toBeNull());
      expect(preloadSharing).not.toHaveBeenCalled();
    });

    // 2 Jan 2027, the browser test run's finding 3: /map's pick of your map (or the background
    // fetch once signed in) had just read your maps, and the map asked for them again
    it('asks for your maps only when the page hasn’t got them already', async () => {
      seenDialogs();
      myMaps.peek.mockReturnValue([{ id: 'map-1', role: 'OWNER' }]);
      try {
        const { q } = open();
        await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
        expect(myMaps.peek).toHaveBeenCalledWith('user-1');
        expect(myMaps.load).not.toHaveBeenCalled();
      } finally {
        myMaps.peek.mockReturnValue(null);
      }
    });

    it('lifts after 20 seconds whatever is still on its way', async () => {
      seenDialogs();
      vi.useFakeTimers();
      preloadCountryLists.mockReturnValue(new Promise(() => {}));
      const { q } = open();
      await act(async () => {
        vi.advanceTimersByTime(19999);
      });
      expect(q('[data-map-loading]')).not.toBeNull();
      await act(async () => {
        vi.advanceTimersByTime(1);
      });
      expect(q('[data-map-loading]')).toBeNull();
    });

    it('fetches no share settings, slideshows or map lists through a share link', async () => {
      seenDialogs();
      const { q } = open({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      expect(preloadSharing).not.toHaveBeenCalled();
      expect(preloadPhotoShows).not.toHaveBeenCalled();
      expect(preloadReferral).not.toHaveBeenCalled();
      expect(myMaps.load).not.toHaveBeenCalled();
      expect(toolbar.props.canShare).toBe(false);
      expect(toolbar.props.canSwitch).toBe(false);
    });
  });

  describe('the first-load dialogs', () => {
    // The cookie pop-up answered on an earlier visit (the tips wait for it)
    beforeEach(() => localStorage.setItem(COOKIE_POLICY_NAME, JSON.stringify({ analytics: 'denied', version: '1.1.0' })));

    // The answer is kept for the rest of the file once given (consent.js), so this is the one test
    // without it: a new account's welcome (19 Dec 2026) and the tips both wait for it
    it('waits for the cookie pop-up to be answered before the welcome and the tips, which it would cover on a phone', async () => {
      localStorage.removeItem(COOKIE_POLICY_NAME);
      sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
      const { q, panel, click } = open({ settings: DEFAULT_MAP_SETTINGS });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      await act(async () => {});
      expect(panel('WelcomeDialog')).toBeNull();
      expect(panel('MapTipsDialog')).toBeNull();
      expect(sessionStorage.getItem(WELCOME_SHOWN_KEY)).toBeNull();
      expect(sessionStorage.getItem(TIPS_SHOWN_KEY)).toBeNull();
      act(() => saveConsent('denied'));
      await waitFor(() => expect(panel('WelcomeDialog')).not.toBeNull());
      expect(panel('MapTipsDialog')).toBeNull();
      click('close WelcomeDialog');
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(sessionStorage.getItem(TIPS_SHOWN_KEY)).toBe('1');
    });

    it('asks "Where have you been?" once for a new map’s owner, and the tips wait for it', async () => {
      const { panel, onChangeSetting, click } = open();
      await waitFor(() => expect(panel('QuickFillDialog')).not.toBeNull());
      expect(panel('QuickFillDialog').getAttribute('data-first')).toBe('true');
      expect(onChangeSetting).toHaveBeenCalledWith('countriesAsked', true);
      expect(sessionStorage.getItem(QUICK_FILL_SHOWN_KEY)).toBe('1');
      expect(panel('MapTipsDialog')).toBeNull();
      click('close QuickFillDialog');
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('QuickFillDialog')).toBeNull();
      expect(sessionStorage.getItem(TIPS_SHOWN_KEY)).toBe('1');
    });

    // 22 Dec 2026: each country it adds is celebrated, and the tips wait for the last of them
    it('opens the tips only once the countries "Where have you been?" added have been celebrated', async () => {
      delete panelProps.CelebrationDialog;
      const { panel, click } = open();
      await waitFor(() => expect(panel('QuickFillDialog')).not.toBeNull());
      await act(async () => {
        await panelProps.QuickFillDialog.onSaved(2, [
          { code: 'FR', status: 'VISITED' },
          { code: 'IT', status: 'VISITED' },
        ]);
      });
      click('close QuickFillDialog');
      await waitFor(() => expect(panelProps.CelebrationDialog?.celebration).toMatchObject({ code: 'FR' }));
      await act(async () => {});
      expect(panel('MapTipsDialog')).toBeNull();
      expect(sessionStorage.getItem(TIPS_SHOWN_KEY)).toBeNull();
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(panelProps.CelebrationDialog.celebration).toMatchObject({ code: 'IT' }));
      expect(panel('MapTipsDialog')).toBeNull();
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('CelebrationDialog')).toBeNull();
    });

    it('never asks a map with countries on it, or an account asked before, or twice a visit', async () => {
      const full = { ...MAP, visits: ['FR', 'ES', 'IT', 'PT'].map((countryCode) => ({ countryCode, status: 'VISITED' })) };
      for (const props of [{ map: full }, { settings: { ...SETTINGS, countriesAsked: true } }, { role: 'VIEWER' }]) {
        sessionStorage.clear();
        const { panel, unmount } = open(props);
        await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
        expect(panel('QuickFillDialog')).toBeNull();
        unmount();
      }
      sessionStorage.clear();
      sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
      const { panel } = open();
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('QuickFillDialog')).toBeNull();
    });

    // The welcome (19 Dec 2026, the user's wish: "a welcome panel that shows up after the map loads
    // for the first time for new people"): first of them, once per account
    it('welcomes a new account first, once, then asks "Where have you been?", then the tips', async () => {
      const { panel, q, onChangeSetting, click } = open({ settings: DEFAULT_MAP_SETTINGS });
      await waitFor(() => expect(panel('WelcomeDialog')).not.toBeNull());
      expect(q('[data-map-loading]')).toBeNull();
      expect(onChangeSetting).toHaveBeenCalledWith('welcomeShown', true);
      expect(sessionStorage.getItem(WELCOME_SHOWN_KEY)).toBe('1');
      // It's handed the map, for its passport
      expect(panelProps.WelcomeDialog.map.id).toBe('map-1');
      expect(panel('QuickFillDialog')).toBeNull();
      expect(panel('MapTipsDialog')).toBeNull();
      click('close WelcomeDialog');
      await waitFor(() => expect(panel('QuickFillDialog')).not.toBeNull());
      expect(panel('WelcomeDialog')).toBeNull();
      click('close QuickFillDialog');
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
    });

    // 2 Jan 2027, the user's report: a new account was asked "Where have you been?" in place of
    // the welcome, on this browser's copy of another account's settings
    it('decides only once the account’s own settings are in, not on this browser’s copy', async () => {
      const onChangeSetting = vi.fn();
      const page = (settings, settingsLoaded) => (
        <MapExperience map={MAP} trips={[]} role='OWNER' actions={actions()} currentUser={{ id: 'user-1', name: 'Charlie' }} settings={settings} settingsLoaded={settingsLoaded} onChangeSetting={onChangeSetting} />
      );
      const { q, panel, rerender } = open({ settings: { ...DEFAULT_MAP_SETTINGS, welcomeShown: true }, settingsLoaded: false, onChangeSetting });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      expect(panel('WelcomeDialog')).toBeNull();
      expect(panel('QuickFillDialog')).toBeNull();
      expect(panel('MapTipsDialog')).toBeNull();
      // The account's own: none saved, a new one's
      rerender(withProviders(page(DEFAULT_MAP_SETTINGS, true), { route: '/maps/map-1' }));
      await waitFor(() => expect(panel('WelcomeDialog')).not.toBeNull());
      expect(onChangeSetting).toHaveBeenCalledWith('welcomeShown', true);
      expect(panel('QuickFillDialog')).toBeNull();
    });

    it('welcomes someone new on a map shared with them too, then the tips', async () => {
      const { panel, click } = open({ settings: DEFAULT_MAP_SETTINGS, role: 'VIEWER' });
      await waitFor(() => expect(panel('WelcomeDialog')).not.toBeNull());
      click('close WelcomeDialog');
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('QuickFillDialog')).toBeNull();
    });

    it('never welcomes an account welcomed or asked before, a share link, or twice a visit', async () => {
      const cases = [
        { settings: { ...DEFAULT_MAP_SETTINGS, welcomeShown: true } },
        { settings: { ...DEFAULT_MAP_SETTINGS, countriesAsked: true } },
        { settings: DEFAULT_MAP_SETTINGS, shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null },
      ];
      for (const props of cases) {
        sessionStorage.clear();
        sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
        const { panel, onChangeSetting, unmount } = open(props);
        await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
        expect(panel('WelcomeDialog')).toBeNull();
        expect(onChangeSetting).not.toHaveBeenCalledWith('welcomeShown', true);
        unmount();
      }
      sessionStorage.clear();
      sessionStorage.setItem(WELCOME_SHOWN_KEY, '1');
      sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
      const { panel } = open({ settings: DEFAULT_MAP_SETTINGS });
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('WelcomeDialog')).toBeNull();
    });

    it('shows the tips once a visit, and not when they’re switched off', async () => {
      sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
      sessionStorage.setItem(TIPS_SHOWN_KEY, '1');
      const seen = open();
      await waitFor(() => expect(seen.q('[data-map-loading]')).toBeNull());
      expect(seen.panel('MapTipsDialog')).toBeNull();
      seen.unmount();
      sessionStorage.removeItem(TIPS_SHOWN_KEY);
      const off = open({ settings: { ...SETTINGS, showTips: false } });
      await waitFor(() => expect(off.q('[data-map-loading]')).toBeNull());
      expect(off.panel('MapTipsDialog')).toBeNull();
    });
  });

  // The Christmas map (3 Dec 2026, the user's wish): a pop-up from 1 December for the map's owner
  // and co-owners, once a season, after the first-load dialogs; and the page dressed in it
  describe('the Christmas map', () => {
    const on = (date) => {
      vi.useFakeTimers({ toFake: ['Date'] });
      vi.setSystemTime(date);
    };
    const withSeason = () => ({ ...actions(), setSeasonStyle: vi.fn(), setChristmasSwapped: vi.fn() });
    const CHRISTMAS_MAP = { ...MAP, seasonStyle: 'christmas', seasonStyleUntil: '2027-01-31', christmasSwapped: false };
    beforeEach(() => localStorage.setItem(COOKIE_POLICY_NAME, JSON.stringify({ analytics: 'denied', version: '1.1.0' })));

    it('offers it in December once the tips are closed, remembers the year, and tries it at once', async () => {
      on(new Date(2026, 11, 3, 10));
      sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
      const season = withSeason();
      const { panel, click, onChangeSetting } = open({ actions: season });
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('ChristmasInviteDialog')).toBeNull();
      click('close MapTipsDialog');
      await waitFor(() => expect(panel('ChristmasInviteDialog')).not.toBeNull());
      expect(onChangeSetting).toHaveBeenCalledWith('christmasAsked', 2026);
      act(() => panelProps.ChristmasInviteDialog.onTry());
      expect(season.setSeasonStyle).toHaveBeenCalledWith('christmas', '2027-01-31');
      click('close ChristmasInviteDialog');
      expect(panel('ChristmasInviteDialog')).toBeNull();
    });

    it('never asks a viewer, an account asked this season, in January, or a map already in it', async () => {
      const cases = [
        [new Date(2026, 11, 3, 10), { role: 'VIEWER' }],
        [new Date(2026, 11, 3, 10), { settings: { ...SETTINGS, christmasAsked: 2026 } }],
        [new Date(2027, 0, 10, 10), {}],
        [new Date(2026, 11, 3, 10), { map: CHRISTMAS_MAP }],
      ];
      for (const [date, props] of cases) {
        on(date);
        seenDialogs();
        const { q, panel, onChangeSetting, unmount } = open({ actions: withSeason(), ...props });
        await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
        await act(async () => {});
        expect(panel('ChristmasInviteDialog')).toBeNull();
        expect(onChangeSetting).not.toHaveBeenCalledWith('christmasAsked', expect.anything());
        unmount();
      }
    });

    it('dresses the page: the places wrapped, flakes with the animated sea, until the season ends', () => {
      on(new Date(2026, 11, 3, 10));
      seenDialogs();
      const swapped = open({ map: { ...CHRISTMAS_MAP, christmasSwapped: true }, actions: withSeason() });
      expect(swapped.q('[data-map-page]').getAttribute('data-map-style')).toBe('christmas');
      expect(swapped.q('[data-map-page]').getAttribute('data-christmas')).toBe('unvisited');
      expect(swapped.q('[data-snowfall]')).not.toBeNull();
      swapped.unmount();
      const still = open({ map: CHRISTMAS_MAP, settings: { ...SETTINGS, animatedSea: false } });
      expect(still.q('[data-map-page]').getAttribute('data-christmas')).toBe('visited');
      expect(still.q('[data-snowfall]')).toBeNull();
      still.unmount();
      // February: the map's own style again
      on(new Date(2027, 1, 1, 10));
      const after = open({ map: CHRISTMAS_MAP });
      expect(after.q('[data-map-page]').getAttribute('data-map-style')).toBe('animated');
      expect(after.q('[data-map-page]').getAttribute('data-christmas')).toBeNull();
    });

    it('offers the Christmas card in Settings to the owner in the season only', () => {
      on(new Date(2026, 11, 3, 10));
      seenDialogs();
      const december = open({ actions: withSeason() });
      december.click('tool settings');
      expect(panelProps.SettingsPanel.seasonalStyles).toEqual(SEASON_STYLES);
      expect(typeof panelProps.SettingsPanel.onChristmasSwap).toBe('function');
      december.unmount();
      on(new Date(2027, 2, 1, 10));
      const march = open({ actions: withSeason() });
      march.click('tool settings');
      expect(panelProps.SettingsPanel.seasonalStyles).toBeUndefined();
    });
  });

  // The looks back at a year of travel (8 Dec 2026, the user's wish: "New year pop up. Review of
  // your last years travel and stats. With a optional slide show. Same thing for users
  // birthdays.... and both will need a toggle for on and off")
  describe('the looks back at a year', () => {
    const on = (date) => {
      vi.useFakeTimers({ toFake: ['Date'] });
      vi.setSystemTime(date);
    };
    const SOMETHING = { places: ['FR'], countries: 1, photos: 2, videos: 0, stamps: { count: 0 }, trips: [], moments: 0 };
    const NOTHING = { places: [], countries: 0, photos: 0, videos: 0, stamps: { count: 0 }, trips: [], moments: 0 };
    // Charlie's own traveller on the map, born on 3 June 1990
    const BIRTHDAY_MAP = { ...MAP, travellers: [{ id: 't1', name: 'Charlie', userId: 'user-1', birthDate: '1990-06-03' }] };
    const settled = async (q) => {
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      await act(async () => {});
    };
    beforeEach(() => {
      localStorage.setItem(COOKIE_POLICY_NAME, JSON.stringify({ analytics: 'denied', version: '1.1.0' }));
      sessionStorage.removeItem(LOOK_BACK_SHOWN_KEY);
      loadYearRecap.mockResolvedValue(SOMETHING);
      loadRangeRecap.mockResolvedValue(SOMETHING);
    });

    it('in January opens on last year once the tips are closed, keeping it to once a year and one a visit', async () => {
      on(new Date(2027, 0, 6, 10));
      sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
      sessionStorage.removeItem(TIPS_SHOWN_KEY);
      const { panel, click, onChangeSetting } = open();
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('YearRecapDialog')).toBeNull();
      click('close MapTipsDialog');
      await waitFor(() => expect(panel('YearRecapDialog')).not.toBeNull());
      expect(loadYearRecap).toHaveBeenCalledWith('map-1', 2026);
      expect(panelProps.YearRecapDialog.lookBack).toEqual({ kind: 'newYear', year: 2026, shownYear: 2027 });
      expect(onChangeSetting).toHaveBeenCalledWith('newYearReviewShown', 2027);
      expect(sessionStorage.getItem(LOOK_BACK_SHOWN_KEY)).toBe('1');
      click('close YearRecapDialog');
      expect(panel('YearRecapDialog')).toBeNull();
    });

    // 23 Dec 2026, the user's wish: "a button like share my map url" on the year's share slide
    it('the year’s “Share my map’s link” closes it and opens the map’s own sharing', async () => {
      on(new Date(2027, 0, 6, 10));
      seenDialogs();
      const { panel } = open();
      await waitFor(() => expect(panel('YearRecapDialog')).not.toBeNull());
      expect(panel('ShareDialog')).toBeNull();
      act(() => panelProps.YearRecapDialog.onShareLink());
      await waitFor(() => expect(panel('ShareDialog')).not.toBeNull());
      expect(panel('YearRecapDialog')).toBeNull();
    });

    it('on a birthday opens on the year since the last one', async () => {
      on(new Date(2026, 5, 5, 10));
      seenDialogs();
      const { q, panel, onChangeSetting } = open({ map: BIRTHDAY_MAP });
      await settled(q);
      await waitFor(() => expect(panel('YearRecapDialog')).not.toBeNull());
      expect(loadRangeRecap).toHaveBeenCalledWith('map-1', '2025-06-03', '2026-06-03');
      expect(panelProps.YearRecapDialog.lookBack).toEqual({ kind: 'birthday', from: '2025-06-03', to: '2026-06-03', age: 36, name: 'Charlie', shownYear: 2026 });
      expect(onChangeSetting).toHaveBeenCalledWith('birthdayReviewShown', 2026);
    });

    it('a birthday in December waits for the Christmas pop-up', async () => {
      on(new Date(2026, 11, 3, 10));
      seenDialogs();
      // Settings that keep what's changed, as the page's own do
      function KeepsSettings(props) {
        const [settings, setSettings] = React.useState(SETTINGS);
        return <MapExperience {...props} settings={settings} onChangeSetting={(key, value) => setSettings((now) => ({ ...now, [key]: value }))} />;
      }
      const { panel, click } = open({
        map: { ...BIRTHDAY_MAP, travellers: [{ ...BIRTHDAY_MAP.travellers[0], birthDate: '1990-12-01' }] },
        actions: { ...actions(), setSeasonStyle: vi.fn() },
        as: KeepsSettings,
      });
      await waitFor(() => expect(panel('ChristmasInviteDialog')).not.toBeNull());
      expect(panel('YearRecapDialog')).toBeNull();
      expect(loadRangeRecap).not.toHaveBeenCalled();
      click('close ChristmasInviteDialog');
      await waitFor(() => expect(panel('YearRecapDialog')).not.toBeNull());
      expect(panelProps.YearRecapDialog.lookBack.kind).toBe('birthday');
    });

    it('stays away with its switch off, once shown this year or this visit, on a share link, signed out, or with nothing to show', async () => {
      const january = new Date(2027, 0, 6, 10);
      const cases = [
        [january, { settings: { ...SETTINGS, showNewYearReview: false } }],
        [january, { settings: { ...SETTINGS, newYearReviewShown: 2027 } }],
        [january, {}, () => sessionStorage.setItem(LOOK_BACK_SHOWN_KEY, '1')],
        [january, { shareCode: 'ABCD-EFGH-JKLM', role: 'VIEWER', actions: null }],
        [january, { currentUser: null, role: 'VIEWER', actions: null }],
        [january, {}, () => loadYearRecap.mockResolvedValue(NOTHING)],
        [new Date(2026, 5, 5, 10), { map: BIRTHDAY_MAP, settings: { ...SETTINGS, showBirthdayReview: false } }],
        [new Date(2026, 5, 5, 10), { map: BIRTHDAY_MAP, settings: { ...SETTINGS, birthdayReviewShown: 2026 } }],
        // Someone else's birthday on the map isn't yours
        [new Date(2026, 5, 5, 10), { map: { ...BIRTHDAY_MAP, travellers: [{ ...BIRTHDAY_MAP.travellers[0], userId: 'user-2' }] } }],
      ];
      for (const [date, props, before] of cases) {
        on(date);
        seenDialogs();
        sessionStorage.removeItem(LOOK_BACK_SHOWN_KEY);
        before?.();
        const { q, panel, onChangeSetting, unmount } = open(props);
        await settled(q);
        expect(panel('YearRecapDialog'), JSON.stringify(props)).toBeNull();
        expect(onChangeSetting).not.toHaveBeenCalledWith('newYearReviewShown', expect.anything());
        expect(onChangeSetting).not.toHaveBeenCalledWith('birthdayReviewShown', expect.anything());
        unmount();
        loadYearRecap.mockResolvedValue(SOMETHING);
      }
    });
  });

  describe('the panels', () => {
    beforeEach(() => seenDialogs());

    it('fetches every toolbar panel while the browser is idle, One Shots too', async () => {
      const { preloadWhenIdle } = await import('@/components/map/lazyMapPanels');
      open();
      const ids = preloadWhenIdle.mock.calls.at(-1)[0];
      expect(ids[0]).toBe('countries');
      for (const id of ['stats', 'trips', 'next', 'strings', 'timeline', 'badges', 'oneShots', 'settings', 'play', 'photos', 'upload', 'share', 'switcher', 'feedback', 'goTo', 'shortcuts']) {
        expect(ids).toContain(id);
      }
    });

    it('fetches only what a share link’s viewer can open', async () => {
      const { preloadWhenIdle } = await import('@/components/map/lazyMapPanels');
      open({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null });
      const ids = preloadWhenIdle.mock.calls.at(-1)[0];
      expect(ids).toContain('oneShots');
      for (const id of ['strings', 'upload', 'share', 'switcher', 'feedback']) expect(ids).not.toContain(id);
    });

    // 13 Dec 2026, the user's wish: the sea stands still while a menu from the menu bar is open,
    // "not little things like popups or badge achieved modals or progress menus"
    it('holds the sea still while a menu from the menu bar is open, not under a country’s ticket', () => {
      const { q, panel, click } = open();
      const paused = () => q('[data-sea]').hasAttribute('data-sea-paused');
      expect(q('[data-sea]').getAttribute('data-sea')).toBe('animated');
      expect(paused()).toBe(false);
      for (const tool of ['stats', 'countries', 'oneShots', 'photos', 'feedback', 'settings']) {
        click(`tool ${tool}`);
        expect(paused()).toBe(true);
        click(`tool ${tool}`);
        expect(paused()).toBe(false);
      }
      click('tool share');
      expect(panel('ShareDialog')).not.toBeNull();
      expect(paused()).toBe(true);
      click('close ShareDialog');
      expect(paused()).toBe(false);
      click('pick France');
      expect(panel('CountryPanel')).not.toBeNull();
      expect(paused()).toBe(false);
      // A menu opened over the ticket's place stands it still again
      click('tool stats');
      expect(paused()).toBe(true);
    });

    it('opens a tool’s panel over the dimmed map, and a press on the map closes it', async () => {
      const { q, panel, click } = open();
      expect(q('[data-map-scrim]')).toBeNull();
      click('tool stats');
      expect(panel('StatsPanel')).not.toBeNull();
      expect(q('[data-map-panels]')).not.toBeNull();
      expect(q('nav').getAttribute('data-open-panel')).toBe('stats');
      fireEvent.click(q('[data-map-scrim]'));
      expect(panel('StatsPanel')).toBeNull();
      expect(q('[data-map-scrim]')).toBeNull();
    });

    // 14 Dec 2026, the user's wish: a country marked from the list is never dated by itself (from
    // 24 Nov it was dated today); sending no date keeps one it has
    it('sends no date with a status from the country list', async () => {
      const acts = actions();
      const map = { ...MAP, visits: [...MAP.visits, { countryCode: 'ES', status: 'WANT_TO_GO', firstVisitedOn: '2010-04-01' }] };
      const { click } = open({ actions: acts, map });
      click('tool countries');
      await waitFor(() => expect(panelProps.CountryListPanel).toBeTruthy());
      await act(async () => {
        await panelProps.CountryListPanel.onChangeStatus('DE', 'VISITED');
        await panelProps.CountryListPanel.onChangeStatus('ES', 'VISITED');
        await panelProps.CountryListPanel.onChangeStatus('JP', 'WANT_TO_GO');
        await panelProps.CountryListPanel.onChangeStatus('GB', null);
      });
      expect(acts.setVisit.mock.calls).toEqual([
        ['DE', 'VISITED', undefined],
        ['ES', 'VISITED', undefined],
        ['JP', 'WANT_TO_GO', undefined],
        ['GB', null, undefined],
      ]);
    });

    // 24 Nov 2026, the user's wish: "Open passport" in the country list and Where to go next
    it('links the statistics, the country list and Where to go next to the passport', async () => {
      // The stand-in toolbar's onToggle, as "Where to go next" has no button of its own there
      const toggle = (tool) => act(() => toolbar.props.onToggle(tool));
      const own = open();
      for (const [tool, name] of [['stats', 'StatsPanel'], ['countries', 'CountryListPanel'], ['next', 'WhereNextPanel']]) {
        toggle(tool);
        await waitFor(() => expect(panelProps[name]?.passportHref).toBe('/maps/map-1/passport'));
      }
      own.unmount();
      for (const key of Object.keys(panelProps)) delete panelProps[key];
      open({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null });
      for (const [tool, name] of [['countries', 'CountryListPanel'], ['next', 'WhereNextPanel']]) {
        toggle(tool);
        await waitFor(() => expect(panelProps[name]?.passportHref).toBe('/shared/ABCD-EFGH-JKMN/passport'));
      }
    });

    // 1 Jan 2027, the user's decision: the bucket list, and its ticks among a country's moments,
    // are changed by the map's owner alone; its co-owners and editors read them
    it('lets only the map’s owner change the bucket list and its ticks', async () => {
      const toggle = (tool) => act(() => toolbar.props.onToggle(tool));
      for (const [role, owns] of [['OWNER', true], ['CO_OWNER', false], ['EDITOR', false]]) {
        const page = open({ role });
        toggle('bucket');
        await waitFor(() => expect(panelProps.BucketListPanel).toBeTruthy());
        expect(panelProps.BucketListPanel.canEdit).toBe(owns);
        page.click('pick France');
        expect(panelProps.CountryPanel.canEditTicks).toBe(owns);
        page.unmount();
        for (const key of Object.keys(panelProps)) delete panelProps[key];
      }
    });

    // 24 Nov 2026, the user's wish: "Americans in miles always", and a choice; 25 Nov 2026: the UK too
    it('gives its panels miles for a map whose home is in the United States or the UK, unless the viewer chose', () => {
      const home = (code) => ({ ...MAP, stats: { ...MAP.stats, homeCountryCode: code } });
      const one = open({ map: home('FR') });
      expect(unitSeen.value).toBe('km');
      one.unmount();
      const uk = open({ map: home('GB') });
      expect(unitSeen.value).toBe('miles');
      uk.unmount();
      const two = open({ map: home('US') });
      expect(unitSeen.value).toBe('miles');
      two.unmount();
      open({ map: home('US'), settings: { ...SETTINGS, distanceUnit: 'km' } });
      expect(unitSeen.value).toBe('km');
    });

    // 24 Nov 2026, the user's wish: the Strings panel opens from the country list, its stamp gone
    it('opens the Strings panel from the country list, for editors only', async () => {
      const toggle = (tool) => act(() => toolbar.props.onToggle(tool));
      const own = open();
      expect(toolbar.props.canString).toBeUndefined();
      toggle('countries');
      await waitFor(() => expect(panelProps.CountryListPanel?.onOpenStrings).toBeTypeOf('function'));
      act(() => panelProps.CountryListPanel.onOpenStrings());
      await waitFor(() => expect(own.container.querySelector('[data-panel="StringsPanel"]')).not.toBeNull());
      expect(own.container.querySelector('[data-panel="CountryListPanel"]')).toBeNull();
      own.unmount();
      for (const key of Object.keys(panelProps)) delete panelProps[key];
      open({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null });
      toggle('countries');
      await waitFor(() => expect(panelProps.CountryListPanel).toBeTruthy());
      expect(panelProps.CountryListPanel.onOpenStrings).toBeNull();
    });

    // 24 Nov 2026, the user's wish: a newly visited country is tied to the one visited before it
    describe('strings to a newly visited country', () => {
      const VISITED = {
        ...MAP,
        visits: [
          { countryCode: 'GB', status: 'LIVED', firstVisitedOn: '1990-05-01' },
          { countryCode: 'FR', status: 'VISITED', firstVisitedOn: '2019-04-12' },
        ],
        strings: [],
      };
      const markFromList = async (code) => {
        await waitFor(() => expect(panelProps.CountryListPanel).toBeTruthy());
        await act(async () => {
          await panelProps.CountryListPanel.onChangeStatus(code, 'VISITED');
        });
      };

      it('ties one from the place visited just before, from the country list or the ticket', async () => {
        const acts = { ...actions(), tieString: vi.fn().mockResolvedValue({ id: 's1' }) };
        const { click } = open({ actions: acts, map: VISITED });
        click('tool countries');
        await markFromList('DE');
        expect(acts.tieString).toHaveBeenCalledWith('FR', 'DE', 'VISITED');
        // From its ticket too (CountryPanel tells the page once it's saved)
        click('pick France');
        await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
        act(() => panelProps.CountryPanel.onVisitMarked('ES', null, 'VISITED', todayDay()));
        expect(acts.tieString).toHaveBeenLastCalledWith('FR', 'ES', 'VISITED');
        // Nothing for the map's first wish, or a change between visited and lived in
        acts.tieString.mockClear();
        act(() => panelProps.CountryPanel.onVisitMarked('JP', null, 'WANT_TO_GO', null));
        act(() => panelProps.CountryPanel.onVisitMarked('FR', 'VISITED', 'LIVED', '2019-04-12'));
        expect(acts.tieString).not.toHaveBeenCalled();
      });

      it('ties none while the strings are switched off, or when one joins them already', async () => {
        const acts = { ...actions(), tieString: vi.fn().mockResolvedValue({ id: 's1' }) };
        const off = open({ actions: acts, map: VISITED, settings: { ...SETTINGS, showStrings: false } });
        off.click('tool countries');
        await markFromList('DE');
        expect(acts.tieString).not.toHaveBeenCalled();
        off.unmount();
        const tied = open({ actions: acts, map: { ...VISITED, strings: [{ id: 's9', from: 'DE', to: 'FR' }] } });
        tied.click('tool countries');
        await markFromList('DE');
        expect(acts.tieString).not.toHaveBeenCalled();
      });

      // Planned strings (25 Nov 2026, the user's wish): a place newly wanted is tied to the one
      // wanted just before it, in the order they were marked
      const WANTED = {
        ...VISITED,
        visits: [
          ...VISITED.visits,
          { countryCode: 'IS', status: 'WANT_TO_GO', firstVisitedOn: null, markedAt: '2026-03-01T10:00:00Z' },
          { countryCode: 'PE', status: 'WANT_TO_GO', firstVisitedOn: null, markedAt: '2026-05-01T10:00:00Z' },
        ],
      };

      it('ties a planned string from the place wanted just before a newly wanted one', async () => {
        const acts = { ...actions(), tieString: vi.fn().mockResolvedValue({ id: 'p1' }) };
        const { click } = open({ actions: acts, map: WANTED });
        click('pick France');
        await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
        act(() => panelProps.CountryPanel.onVisitMarked('JP', null, 'WANT_TO_GO', null));
        expect(acts.tieString).toHaveBeenCalledWith('PE', 'JP', 'PLANNED');
        // Not again for one wanted already
        acts.tieString.mockClear();
        act(() => panelProps.CountryPanel.onVisitMarked('PE', 'WANT_TO_GO', 'WANT_TO_GO', null));
        expect(acts.tieString).not.toHaveBeenCalled();
      });

      it('ties no planned string while they’re switched off, or when one joins them already', async () => {
        const acts = { ...actions(), tieString: vi.fn().mockResolvedValue({ id: 'p1' }) };
        const off = open({ actions: acts, map: WANTED, settings: { ...SETTINGS, showPlannedStrings: false } });
        off.click('pick France');
        await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
        act(() => panelProps.CountryPanel.onVisitMarked('JP', null, 'WANT_TO_GO', null));
        expect(acts.tieString).not.toHaveBeenCalled();
        off.unmount();
        const tied = open({ actions: acts, map: { ...WANTED, strings: [{ id: 'p9', kind: 'PLANNED', from: 'JP', to: 'PE' }] } });
        tied.click('pick France');
        await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
        act(() => panelProps.CountryPanel.onVisitMarked('JP', null, 'WANT_TO_GO', null));
        expect(acts.tieString).not.toHaveBeenCalled();
      });
    });

    // 2 Jan 2027, the browser test run's finding 10: the map's strings and string mode's words
    // read in travel order, as the Strings list does, not the server's code order
    it('hands the map its strings’ travel order, worked out once, and says a string tied that way', async () => {
      const visits = [
        { countryCode: 'XK', status: 'VISITED', firstVisitedOn: null, markedAt: '2027-01-02T10:00:00Z' },
        { countryCode: 'AQ', status: 'VISITED', firstVisitedOn: null, markedAt: '2027-01-02T10:05:00Z' },
      ];
      const acts = { ...actions(), tieString: vi.fn().mockResolvedValue({ id: 's1', from: 'AQ', to: 'XK' }) };
      const { container, click } = open({ actions: acts, map: { ...MAP, visits, strings: [] } });
      const ranks = toolbar.worldMap.stringRanks;
      expect([...ranks.entries()]).toEqual([
        ['XK', 0],
        ['AQ', 1],
      ]);
      // Memoised: the same order after a change that isn't the map's places, so the map's
      // strings aren't drawn again for it
      click('tool stats');
      expect(toolbar.worldMap.stringRanks).toBe(ranks);
      // String mode: Antarctica pressed first, then Kosovo; said as travelled
      act(() => toolbar.props.onToggle('strings'));
      await waitFor(() => expect(panelProps.StringsPanel).toBeTruthy());
      act(() => panelProps.StringsPanel.onStringMode('VISITED'));
      act(() => toolbar.worldMap.onSelectCountry('AQ'));
      await act(async () => {
        await toolbar.worldMap.onSelectCountry('XK');
      });
      expect(acts.tieString).toHaveBeenCalledWith('AQ', 'XK', 'VISITED');
      await waitFor(() => expect(container.textContent).toContain('Tied Kosovo to Antarctica.'));
    });

    it('swaps one panel for another, and the same tool again closes it', () => {
      const { panel, click } = open();
      click('tool stats');
      click('tool countries');
      expect(panel('StatsPanel')).toBeNull();
      expect(panel('CountryListPanel')).not.toBeNull();
      click('tool countries');
      expect(panel('CountryListPanel')).toBeNull();
    });

    it('closes the open panel for the share dialog', () => {
      const { panel, click, q } = open();
      click('tool settings');
      click('tool share');
      expect(panel('SettingsPanel')).toBeNull();
      expect(panel('ShareDialog')).not.toBeNull();
      expect(q('nav').getAttribute('data-open-panel')).toBe('share');
    });

    // 29 Dec 2026, the user's wish: the album fills a phone's screen, as a country's panel does
    it('opens the photo album edge to edge on phones, the other panels with room round them', () => {
      const { click, q } = open();
      click('tool photos');
      expect(q('[data-map-panels]').getAttribute('class').split(' ')).toContain('inset-0');
      click('tool settings');
      const classes = q('[data-map-panels]').getAttribute('class').split(' ');
      expect(classes).toContain('inset-3');
      expect(classes).not.toContain('inset-0');
    });

    // 24 Nov 2026, the user's wish: "Play my world" is in the photo album, not a stamp of its own
    it('plays the whole map’s slideshow from the photo album, over it', () => {
      const { panel, click } = open();
      click('tool photos');
      act(() => panelProps.MapPhotosPanel.onPlay());
      expect(panel('Slideshow')).not.toBeNull();
      expect(panelProps.Slideshow.country).toBeNull();
      // The album is still there under it
      expect(panel('MapPhotosPanel')).not.toBeNull();
      act(() => panelProps.Slideshow.onClose());
      expect(panel('Slideshow')).toBeNull();
      expect(panel('MapPhotosPanel')).not.toBeNull();
    });

    // 19 Dec 2026, the user's wish: the end card's Share opens "Make a slideshow" for the map's
    // editors with a verified email, its photos to choose from as the album's or the country's
    it('gives the slideshow “Make a slideshow” for its end card, for verified editors only', async () => {
      const mine = open();
      mine.click('tool photos');
      act(() => panelProps.MapPhotosPanel.onPlay());
      expect(panelProps.Slideshow.makeShow).toEqual({ mapId: 'map-1', source: { mapId: 'map-1', limit: 60, display: true }, defaultTitle: 'Our trips' });
      act(() => panelProps.Slideshow.onClose());
      mine.unmount();

      const verify = (await import('@/hooks/useMustVerifyEmail')).default;
      verify.mockReturnValue(true);
      const unverified = open();
      unverified.click('tool photos');
      act(() => panelProps.MapPhotosPanel.onPlay());
      expect(panelProps.Slideshow.makeShow).toBeNull();
      unverified.unmount();
      verify.mockReturnValue(false);

      const viewer = open({ role: 'VIEWER' });
      viewer.click('tool photos');
      act(() => panelProps.MapPhotosPanel.onPlay());
      expect(panelProps.Slideshow.makeShow).toBeNull();
    });

    // 24 Nov 2026, the user's wish: Settings shows the tips, not a stamp of their own
    it('opens the tips from Settings any time, even switched off, closing Settings', async () => {
      const { panel, click, q } = open({ settings: { ...SETTINGS, showTips: false } });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      expect(panel('MapTipsDialog')).toBeNull();
      click('tool settings');
      act(() => panelProps.SettingsPanel.onShowTips());
      expect(panel('SettingsPanel')).toBeNull();
      expect(panel('MapTipsDialog')).not.toBeNull();
      // The owner hears about sharing
      expect(panel('MapTipsDialog').getAttribute('data-share')).toBe('true');
      click('close MapTipsDialog');
      expect(panel('MapTipsDialog')).toBeNull();
    });

    // 2 Jan 2027, the browser test run's finding 40: a visitor has no Settings, so the tips come
    // only as the map opens, and point to neither sharing nor Settings
    it('leaves sharing and Settings out of the tips through a share link', async () => {
      sessionStorage.removeItem(TIPS_SHOWN_KEY);
      const { panel } = open({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null });
      await waitFor(() => expect(panel('MapTipsDialog')).not.toBeNull());
      expect(panel('MapTipsDialog').getAttribute('data-share')).toBe('false');
      expect(panelProps.MapTipsDialog.settings).toBe(false);
    });

    // 2 Jan 2027, the browser test run's finding 40 and the user: "dont show the settings panel on
    // a shared map then? visitors dont need it right?"; "editors are part of the map so get everything"
    it('gives a visitor no Settings, on a map shared with them or a share link, and never opens it', async () => {
      const { preloadWhenIdle } = await import('@/components/map/lazyMapPanels');
      const visitors = [{ role: 'VIEWER' }, { shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null }];
      for (const props of visitors) {
        for (const key of Object.keys(panelProps)) delete panelProps[key];
        const page = open(props);
        await waitFor(() => expect(page.q('[data-map-loading]')).toBeNull());
        expect(toolbar.props.showSettings).toBe(false);
        expect(preloadWhenIdle.mock.calls.at(-1)[0]).not.toContain('settings');
        // Whatever asks for it: the stand-in toolbar still has the stamp
        page.click('tool settings');
        expect(page.panel('SettingsPanel')).toBeNull();
        expect(panelProps.SettingsPanel).toBeUndefined();
        expect(toolbar.props.openPanel ?? null).toBeNull();
        page.unmount();
      }
    });

    // 2 Jan 2027, the user: "editors and owners should have pretty much the same powers"
    it('gives the map’s editors Settings with the map’s look: its style, the Christmas swap and the visited look', async () => {
      for (const role of ['EDITOR', 'CO_OWNER', 'OWNER']) {
        for (const key of Object.keys(panelProps)) delete panelProps[key];
        const page = open({ role, actions: { ...actions(), setChristmasSwapped: vi.fn(), setVisitedLook: vi.fn() } });
        expect(toolbar.props.showSettings).toBe(true);
        page.click('tool settings');
        await waitFor(() => expect(page.panel('SettingsPanel')).not.toBeNull());
        expect(panelProps.SettingsPanel.onMapStyleChange).toEqual(expect.any(Function));
        expect(panelProps.SettingsPanel.onChristmasSwap).toEqual(expect.any(Function));
        expect(panelProps.SettingsPanel.onVisitedLookChange).toEqual(expect.any(Function));
        page.unmount();
        for (const key of Object.keys(panelProps)) delete panelProps[key];
      }
    });

    // 2 Jan 2027, the browser test run's finding 38: a visitor reads the owner's first name where
    // the map's own people read "your"; with no name, "this map’s"
    it('names the owner to a visitor, and no one to the map’s own people', async () => {
      const named = { ...MAP, ownerName: 'Riley Morgan' };
      const cases = [
        [{ role: 'VIEWER', map: named }, 'Riley'],
        [{ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null, map: named }, 'Riley'],
        [{ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null, map: { ...MAP, ownerName: null } }, ''],
        [{ role: 'EDITOR', map: named }, null],
        [{ role: 'OWNER', map: named }, null],
      ];
      for (const [props, whose] of cases) {
        for (const key of Object.keys(panelProps)) delete panelProps[key];
        const page = open(props);
        page.click('tool stats');
        await waitFor(() => expect(panelProps.StatsPanel).toBeTruthy());
        expect(panelProps.StatsPanel.whose).toBe(whose);
        page.click('tool photos');
        await waitFor(() => expect(panelProps.MapPhotosPanel).toBeTruthy());
        expect(panelProps.MapPhotosPanel.whose).toBe(whose);
        page.unmount();
        for (const key of Object.keys(panelProps)) delete panelProps[key];
      }
    });

    it('opens a country picked on the map, edge to edge on phones, hiding the key', () => {
      const { panel, click, q } = open();
      expect(q('ul[aria-label="Map key"]')).not.toBeNull();
      click('pick France');
      expect(panel('CountryPanel').getAttribute('data-code')).toBe('FR');
      expect(q('[data-map-panels]').getAttribute('class')).toContain('inset-0');
      expect(q('ul[aria-label="Map key"]')).toBeNull();
      click('close CountryPanel');
      expect(panel('CountryPanel')).toBeNull();
    });

    // 25 Nov 2026, the user's wish: Settings turns these off
    it('leaves out the next trip’s countdown and the map key when the viewer switches them off', () => {
      const shown = open();
      expect(shown.q('[data-countdown-tag]')).not.toBeNull();
      expect(shown.q('ul[aria-label="Map key"]')).not.toBeNull();
      shown.unmount();
      const off = open({ settings: { ...SETTINGS, showTripCountdown: false, showMapKey: false } });
      expect(off.q('[data-countdown-tag]')).toBeNull();
      expect(off.q('ul[aria-label="Map key"]')).toBeNull();
    });

    it('fetches the country panel’s code on the first press on the map', async () => {
      const { CountryPanel } = await import('@/components/map/lazyMapPanels');
      const { q } = open();
      fireEvent.pointerDown(q('main'));
      expect(CountryPanel.preload).toHaveBeenCalled();
    });
  });

  // 13 Dec 2026, the user's idea: single keys for the map's tools (utils/map/mapShortcuts.js)
  describe('the keyboard shortcuts', () => {
    beforeEach(() => seenDialogs());
    const key = (k, more = {}) => fireEvent.keyDown(document.body, { key: k, ...more });
    const ready = async (props) => {
      const page = open(props);
      await waitFor(() => expect(page.q('[data-map-loading]')).toBeNull());
      return page;
    };

    it('opens a tool with its key, and shuts it with the key again', async () => {
      const { panel, q } = await ready();
      key('g');
      expect(panel('MapPhotosPanel')).not.toBeNull();
      expect(q('nav').getAttribute('data-open-panel')).toBe('photos');
      // Another tool's key replaces it, as its stamp does
      key('l');
      expect(panel('MapPhotosPanel')).toBeNull();
      expect(panel('CountryListPanel')).not.toBeNull();
      key('L');
      expect(panel('CountryListPanel')).toBeNull();
      for (const [k, name] of [['s', 'StatsPanel'], ['t', 'TimelinePanel'], ['b', 'BadgesGoalsPanel'], ['w', 'WhereNextPanel'], ['o', 'OneShotsPanel'], ['m', 'MapSwitcher']]) {
        key(k);
        expect(panel(name), k).not.toBeNull();
        key(k);
      }
    });

    it('opens “Go to a country” with /, whose choice opens its ticket with the map moved to it', async () => {
      const { panel } = await ready();
      key('/');
      expect(panel('GoToCountryDialog')).not.toBeNull();
      expect(panelProps.GoToCountryDialog.splitUk).toBe(false);
      act(() => panelProps.GoToCountryDialog.onGo('FR'));
      expect(panel('GoToCountryDialog')).toBeNull();
      expect(panel('CountryPanel').getAttribute('data-code')).toBe('FR');
      expect(viewport.focusOn).toHaveBeenCalled();
    });

    it('lists the shortcuts with ?, and from Settings’ Help, leaving out what this viewer can’t use', async () => {
      const { panel, click } = await ready();
      key('?', { shiftKey: true });
      expect(panel('ShortcutsDialog')).not.toBeNull();
      // No full screen in this browser (jsdom)
      expect(panelProps.ShortcutsDialog.hidden).toEqual(['fullscreen']);
      expect(panelProps.ShortcutsDialog.settings).toBe(true);
      click('close ShortcutsDialog');
      expect(panel('ShortcutsDialog')).toBeNull();
      key('?');
      click('close ShortcutsDialog');
      click('tool settings');
      act(() => panelProps.SettingsPanel.onShowShortcuts());
      // Over Settings, which stays
      expect(panel('ShortcutsDialog')).not.toBeNull();
      expect(panel('SettingsPanel')).not.toBeNull();
    });

    it('names the keys on the toolbar and the menus’ tab', async () => {
      const { q } = await ready();
      expect(toolbar.props.shortcuts).toBe(true);
      expect(q('[data-menus-tab]').getAttribute('title')).toBe('Hide the menus (H)');
    });

    it('leaves out “Your maps” on a share link, where M does nothing', async () => {
      const { panel } = await ready({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null });
      key('m');
      expect(panel('MapSwitcher')).toBeNull();
      key('g');
      expect(panel('MapPhotosPanel')).not.toBeNull();
      key('g');
      key('?');
      expect(panelProps.ShortcutsDialog.hidden).toEqual(['switcher', 'fullscreen']);
      // No Settings to turn them off in (2 Jan 2027, the browser test run's finding 40)
      expect(panelProps.ShortcutsDialog.settings).toBe(false);
    });

    it('does nothing while the loading screen is up, or when the viewer turned them off', async () => {
      let finish;
      preloadCountryLists.mockReturnValue(new Promise((resolve) => (finish = resolve)));
      const loading = open();
      key('g');
      expect(loading.panel('MapPhotosPanel')).toBeNull();
      await act(async () => finish());
      loading.unmount();
      const { panel, q } = await ready({ settings: { ...SETTINGS, keyboardShortcuts: false } });
      key('g');
      key('/');
      expect(panel('MapPhotosPanel')).toBeNull();
      expect(panel('GoToCountryDialog')).toBeNull();
      expect(toolbar.props.shortcuts).toBe(false);
      expect(q('[data-menus-tab]').getAttribute('title')).toBe('Hide the menus');
    });

    it('never takes a key typed with Ctrl', async () => {
      const { panel } = await ready();
      key('h', { ctrlKey: true });
      key('g', { ctrlKey: true });
      expect(panel('MapPhotosPanel')).toBeNull();
    });

    // The stubs here aren't modal: the shortcuts stop because / or ? was pressed, as a key typed
    // while the dialog's code still loads would otherwise be one ("fra": F went full screen)
    it('takes no keys from the moment / or ? is pressed until its dialog closes', async () => {
      const { panel, click } = await ready();
      key('/');
      key('t');
      key('l');
      expect(panel('TimelinePanel')).toBeNull();
      expect(panel('CountryListPanel')).toBeNull();
      click('close GoToCountryDialog');
      key('?');
      key('g');
      expect(panel('MapPhotosPanel')).toBeNull();
      click('close ShortcutsDialog');
      key('g');
      expect(panel('MapPhotosPanel')).not.toBeNull();
    });
  });

  describe('the page', () => {
    beforeEach(() => seenDialogs());

    it('names the map for screen readers and is the page’s main', () => {
      const { q } = open();
      expect(q('main#main-content h1').textContent).toBe('Our trips');
    });

    // The browser test run's finding 24 (1 Jan 2027): the page's box, hidden-overflow, had been
    // scrolled 12 px with Badges & Goals open, showing a strip of sea along the bottom
    it('fills the screen in a box that clips, never one that can be scrolled', () => {
      const own = open();
      const page = own.q('[data-map-page]').className.split(/\s+/);
      expect(page).toEqual(expect.arrayContaining(['relative', 'flow-root', 'h-dvh', 'w-full', 'overflow-clip']));
      expect(page.filter((name) => /^overflow-/.test(name))).toEqual(['overflow-clip']);
      own.unmount();
      // A share link's page the same
      const shared = open({ map: MAP, role: 'VIEWER', actions: null, shareCode: 'ABCD-EFGH-JKMN' });
      expect(shared.q('[data-map-page]').className).toContain('overflow-clip');
    });

    it('wears the map’s own style, else the viewer’s', () => {
      const own = open({ map: { ...MAP, style: 'starry' } });
      expect(own.q('[data-map-style]').getAttribute('data-map-style')).toBe('starry');
      own.unmount();
      const viewer = open({ settings: { ...SETTINGS, style: 'old-map' } });
      expect(viewer.q('[data-map-style]').getAttribute('data-map-style')).toBe('old-map');
    });

    it('draws the map’s design for its style while it’s switched on', () => {
      const design = { shown: true, countries: { FR: '#123456' } };
      const { q, unmount } = open({ map: { ...MAP, style: 'starry', designs: { starry: design } } });
      expect(q('[data-map-design]')).not.toBeNull();
      expect(q('style').textContent).toContain('g[data-code="FR"]');
      unmount();
      // Another style's design isn't this one's
      const other = open({ map: { ...MAP, style: 'old-map', designs: { starry: design } } });
      expect(other.q('[data-map-design]')).toBeNull();
    });

    // The map's banner and the supporter badge on it went on 23 Dec 2026 (the user's wish:
    // "delete this banner on the top of the map"), whatever the old switches say
    it('draws no banner along the top, not even a paying owner’s on a wide screen', () => {
      media.wide = true;
      const old = { ...SETTINGS, showUserBanner: true, showSupporterBadge: true };
      const own = open({ map: { ...MAP, supporter: { plan: 'PREMIUM', name: 'First Class', shown: true } }, settings: old });
      expect(own.q('section[aria-label="Map banner"]')).toBeNull();
      expect(own.q('[data-banner-band]')).toBeNull();
      expect(own.q('[data-supporter-badge]')).toBeNull();
      own.unmount();
      const shared = open({ map: MAP, role: 'VIEWER', actions: null, shareCode: 'ABCD-EFGH-JKMN', settings: old });
      expect(shared.q('section[aria-label="Map banner"]')).toBeNull();
    });

    it('filters only the pictures in Black and white', () => {
      const { q } = open({ map: { ...MAP, style: 'mono' } });
      expect(q('[data-mono-map]')).not.toBeNull();
      expect(q('filter#mpv-mono-pictures')).not.toBeNull();
    });

    it('tells an unverified owner to verify, and never through a share link', async () => {
      const verify = (await import('@/hooks/useMustVerifyEmail')).default;
      verify.mockReturnValue(true);
      const mine = open();
      expect(mine.q('[data-verify-banner]')).not.toBeNull();
      mine.unmount();
      const shared = open({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null });
      expect(shared.q('[data-verify-banner]')).toBeNull();
      verify.mockReturnValue(false);
    });

    it('says a locked map isn’t paid for', () => {
      const { container } = open({ map: { ...MAP, locked: true } });
      expect(container.querySelector('[aria-label="This map isn’t paid for"]')).not.toBeNull();
    });
  });

  // 24 Nov 2026, the user's wish: stars, the model and the passport's stamp
  describe('the celebration', () => {
    // The map page with its statistics open: they carry the landmark marks (`collected`)
    const withMarks = async (props = {}) => {
      seenDialogs();
      const view = open(props);
      await waitFor(() => expect(view.q('[data-map-loading]')).toBeNull());
      view.click('tool stats');
      await waitFor(() => expect(panelProps.StatsPanel?.collected).toBeTruthy());
      return view;
    };
    const celebration = () => panelProps.CelebrationDialog?.celebration;

    beforeEach(() => {
      delete panelProps.CelebrationDialog;
    });

    // 24 Nov 2026, the user's wish: a tick that marks a new country celebrates the landmark, then
    // the country once that's closed; the country is tied to the place before it, never dated (14 Dec 2026)
    it('celebrates a landmark’s first stamp from a tick, then the new country it marked', async () => {
      const setLandmarkBeen = vi.fn().mockResolvedValue({ landmarkId: 'lm-eiffel', been: true, countryCode: 'FR' });
      const acts = { ...actions(), setLandmarkBeen, tieString: vi.fn().mockResolvedValue({ id: 's1' }) };
      const { panel } = await withMarks({ actions: acts });
      await act(async () => {
        await panelProps.StatsPanel.collected.onToggle('lm-eiffel', true);
      });
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toEqual({
        kind: 'landmark',
        landmarkId: 'lm-eiffel',
        stampedOn: todayDay(),
        photoUrl: null,
        newPlace: 'FR',
        modelId: null,
      });
      expect(panelProps.CelebrationDialog.passportHref).toBe('/maps/map-1/passport');
      // France, tied to the place visited before it (the UK, lived in), and given no date
      expect(acts.setVisit).not.toHaveBeenCalled();
      expect(acts.tieString).toHaveBeenCalledWith('GB', 'FR', 'VISITED');

      // Closed: France's own celebration, straight after
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(celebration()).toEqual({ kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: null }));
      act(() => panelProps.CelebrationDialog.onClose());
      expect(panel('CelebrationDialog')).toBeNull();
    });

    it('says nothing new of a place already on the map, nor of a landmark stamped already', async () => {
      const setLandmarkBeen = vi.fn().mockResolvedValue({ landmarkId: 'lm-tower', been: true, countryCode: 'GB' });
      const map = { ...MAP, stampedLandmarkIds: ['lm-big-ben'] };
      const { panel } = await withMarks({ map, actions: { ...actions(), setLandmarkBeen } });
      await act(async () => {
        await panelProps.StatsPanel.collected.onToggle('lm-tower', true);
      });
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration().newPlace).toBeNull();
      // Big Ben has a photo's stamp: ticking it too stamps nothing new
      act(() => panelProps.CelebrationDialog.onClose());
      expect(panel('CelebrationDialog')).toBeNull();
      await act(async () => {
        await panelProps.StatsPanel.collected.onToggle('lm-big-ben', true);
      });
      expect(panel('CelebrationDialog')).toBeNull();
      // Nor does a tick taken off
      await act(async () => {
        await panelProps.StatsPanel.collected.onToggle('lm-tower', false);
      });
      expect(panel('CelebrationDialog')).toBeNull();
    });

    it('celebrates a photo’s confirmed landmark with that photo, dated when it was taken', async () => {
      const { panel } = await withMarks({ actions: { ...actions(), setLandmarkBeen: vi.fn() } });
      act(() => panelProps.StatsPanel.collected.onPhotoStamped('lm-eiffel', { id: 'p1', takenAt: '2019-05-02T10:00:00.000Z', thumbUrl: 'https://x/p1.webp' }));
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toEqual({ kind: 'landmark', landmarkId: 'lm-eiffel', stampedOn: '2019-05-02', photoUrl: 'https://x/p1.webp', newPlace: null });
    });

    // 15 Dec 2026, the user's wish: "after completing all the items from a country to visit ...
    // another animation after the first animation saying you completed a country. well done. share"
    it('celebrates a place completed after the landmark (and the new country) that completed it, and shares its gold medal', async () => {
      const setLandmarkBeen = vi.fn().mockResolvedValue({ landmarkId: 'lm-surtsey', been: true, countryCode: 'IS' });
      const acts = { ...actions(), setLandmarkBeen, tieString: vi.fn().mockResolvedValue({ id: 's1' }) };
      const map = { ...MAP, tickedLandmarkIds: ['lm-thingvellir'] };
      const { panel } = await withMarks({ map, actions: acts });
      await act(async () => {
        await panelProps.StatsPanel.collected.onToggle('lm-surtsey', true);
      });
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toMatchObject({ kind: 'landmark', landmarkId: 'lm-surtsey', newPlace: 'IS' });
      expect(panelProps.CelebrationDialog.onShare).toBeNull();
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(celebration()).toMatchObject({ kind: 'country', code: 'IS' }));
      act(() => panelProps.CelebrationDialog.onClose());
      // Then Iceland completed: both its landmarks stamped
      await waitFor(() => expect(celebration()).toEqual({ kind: 'complete', code: 'IS', total: 2 }));

      // "Share a picture": the celebration closes and the gold medal's card opens
      act(() => panelProps.CelebrationDialog.onShare());
      expect(panel('CelebrationDialog')).toBeNull();
      await waitFor(() => expect(panelProps.ShareCardDialog?.card).toMatchObject({ kicker: 'Gold medal', title: 'Iceland', medal: 'gold' }));
      expect(panelProps.ShareCardDialog.title).toBe('Share your medal');
    });

    // 22 Dec 2026, the user's wish: each country the upload panel's photos put on the map is
    // celebrated, as one marked by hand, dated by its earliest photo of the batch
    it('celebrates each country an upload batch made visited, in turn', async () => {
      const view = await withMarks();
      view.click('tool photos');
      act(() => panelProps.MapPhotosPanel.onAddPhotos());
      expect(view.panel('PhotoUploadPanel')).not.toBeNull();
      act(() => panelProps.PhotoUploadPanel.onBatchDone([]));
      expect(view.panel('CelebrationDialog')).toBeNull();
      act(() =>
        panelProps.PhotoUploadPanel.onBatchDone([
          { code: 'KE', firstVisitedOn: '2019-05-04' },
          { code: 'PE', firstVisitedOn: null },
        ]),
      );
      await waitFor(() => expect(celebration()).toEqual({ kind: 'country', code: 'KE', status: 'VISITED', firstVisitedOn: '2019-05-04' }));
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(celebration()).toEqual({ kind: 'country', code: 'PE', status: 'VISITED', firstVisitedOn: null }));
    });

    // 2 Jan 2027, the browser test run's finding 16 (the user: "add a section on the album for
    // unplaced"): the upload's note names them, and leads there
    it('opens the album on its Unplaced photos from the upload’s note, a photo there opening in the photo viewer', async () => {
      const view = await withMarks();
      view.click('tool photos');
      expect(typeof panelProps.MapPhotosPanel.onPlacePhoto).toBe('function');
      act(() => panelProps.MapPhotosPanel.onAddPhotos());
      expect(view.panel('PhotoUploadPanel')).not.toBeNull();
      act(() => panelProps.PhotoUploadPanel.onShowUnplaced());
      expect(view.panel('PhotoUploadPanel')).toBeNull();
      expect(view.panel('MapPhotosPanel')).not.toBeNull();
      expect(sessionStorage.getItem(ALBUM_VIEW_KEY)).toBe(UNPLACED_VIEW);
      act(() => panelProps.MapPhotosPanel.onPlacePhoto({ id: 'p-unplaced', countryCode: null }));
      await waitFor(() => expect(view.panel('PhotoViewer')).not.toBeNull());
      expect(panelProps.PhotoViewer.photoId).toBe('p-unplaced');
      // The album stays under it
      expect(view.panel('MapPhotosPanel')).not.toBeNull();
    });

    it('celebrates a place completed by a photo’s confirmed landmark too, and none with some still to go', async () => {
      const map = { ...MAP, stampedLandmarkIds: ['lm-surtsey'] };
      const { panel } = await withMarks({ map, actions: { ...actions(), setLandmarkBeen: vi.fn() } });
      act(() => panelProps.StatsPanel.collected.onPhotoStamped('lm-thingvellir', { id: 'p1', takenAt: '2013-06-08T10:00:00.000Z', thumbUrl: 'https://x/p1.webp' }));
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toMatchObject({ kind: 'landmark', landmarkId: 'lm-thingvellir' });
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(celebration()).toEqual({ kind: 'complete', code: 'IS', total: 2 }));
      act(() => panelProps.CelebrationDialog.onClose());
      expect(panel('CelebrationDialog')).toBeNull();

      // France has the Louvre to go: the landmark alone
      act(() => panelProps.StatsPanel.collected.onPhotoStamped('lm-eiffel', { id: 'p2', thumbUrl: 'https://x/p2.webp' }));
      await waitFor(() => expect(celebration()).toMatchObject({ kind: 'landmark', landmarkId: 'lm-eiffel' }));
      act(() => panelProps.CelebrationDialog.onClose());
      expect(panel('CelebrationDialog')).toBeNull();
    });

    it('celebrates a country marked visited from its ticket', async () => {
      seenDialogs();
      const { panel, click, q } = open();
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('pick France');
      await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
      act(() => panelProps.CountryPanel.onVisitMarked('FR', 'WANT_TO_GO', 'VISITED', '2016-08-01'));
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toEqual({ kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: '2016-08-01' });
      act(() => panelProps.CelebrationDialog.onClose());

      // Lived in, from visited: no first visit
      act(() => panelProps.CountryPanel.onVisitMarked('FR', 'VISITED', 'LIVED', null));
      expect(panel('CelebrationDialog')).toBeNull();
    });

    // 27 Nov 2026, the user's report: "I clicked visited Iowa ... The country visited animation
    // did not play": a state that brings its country (and a region: Hawaii) celebrates each
    // newly visited, the first tied to the place before it, none dated (14 Dec 2026); the map read again
    it('celebrates the country a state brought from its own map, giving it no date', async () => {
      seenDialogs();
      const acts = { ...actions(), tieString: vi.fn().mockResolvedValue({ id: 's1' }) };
      const { panel, click, q } = open({ actions: acts });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('pick France');
      await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
      act(() => panelProps.CountryPanel.onOpenCountryMap('US'));
      await waitFor(() => expect(panelProps.CountryMapView?.onVisitsChanged).toBeTruthy());
      await act(async () => {
        await panelProps.CountryMapView.onVisitsChanged([
          { countryCode: 'XH', status: 'VISITED', firstVisitedOn: null },
          { countryCode: 'US', status: 'VISITED', firstVisitedOn: null },
        ]);
      });
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toEqual({ kind: 'country', code: 'XH', status: 'VISITED', firstVisitedOn: null });
      expect(acts.setVisit).not.toHaveBeenCalled();
      // The first tied to the place visited before it (GB), the country it brought not
      expect(acts.tieString).toHaveBeenCalledTimes(1);
      expect(acts.tieString).toHaveBeenCalledWith('GB', 'XH', 'VISITED');
      expect(acts.refresh).toHaveBeenCalled();
      // Then the US
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(celebration()).toEqual({ kind: 'country', code: 'US', status: 'VISITED', firstVisitedOn: null }));
    });

    // 15 Dec 2026, the user's wish: "a little section for my 3 trips ... the first image from
    // each trip and the title" beside a country's own map
    it('hands a country’s own map the trips that went there, each with its first photo there', async () => {
      seenDialogs();
      const key = 'photo-groups:map:map-1';
      remember(key, {
        total: 2,
        countries: [],
        unplaced: null,
        trips: [],
        noTrip: null,
        groups: [{ countryCode: 'VN', tripId: 'trip-2015', count: 2, cover: { id: 'p1', thumbUrl: 'caves.webp' } }],
      });
      try {
        const trips = [
          { id: 'trip-2015', title: 'Vietnam 2015', status: 'COMPLETED', startDate: '2015-03-06', countryCodes: ['VN'] },
          { id: 'trip-2012', title: 'Vietnam 2012', status: 'COMPLETED', startDate: '2012-02-04', countryCodes: ['VN'], coverThumbUrl: 'citadel.webp' },
          { id: 'trip-next', title: 'Vietnam again', status: 'PLANNED', startDate: '2027-02-01', countryCodes: ['VN'] },
          { id: 'trip-fr', title: 'Paris', status: 'COMPLETED', startDate: '2019-04-10', countryCodes: ['FR'] },
        ];
        const { click, q } = open({ trips });
        await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
        click('pick France');
        await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
        act(() => panelProps.CountryPanel.onOpenCountryMap('VN'));
        await waitFor(() => expect(panelProps.CountryMapView?.code).toBe('VN'));
        await waitFor(() => expect(panelProps.CountryMapView.trips).toHaveLength(2));
        // Oldest first; the planned one and France's left out; its photo there, else the trip's cover
        expect(panelProps.CountryMapView.trips.map(({ trip, cover }) => [trip.id, cover])).toEqual([
          ['trip-2012', 'citadel.webp'],
          ['trip-2015', 'caves.webp'],
        ]);
        expect(panelProps.CountryMapView.noTripLinks).toBe(false);
      } finally {
        forget(key);
      }
    });

    it('celebrates nothing for a state whose country was visited already, or a clear', async () => {
      seenDialogs();
      const acts = actions();
      const { panel, click, q } = open({ actions: acts });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('pick France');
      await waitFor(() => expect(panelProps.CountryPanel).toBeTruthy());
      act(() => panelProps.CountryPanel.onOpenCountryMap('GB'));
      await waitFor(() => expect(panelProps.CountryMapView?.onVisitsChanged).toBeTruthy());
      await act(async () => {
        await panelProps.CountryMapView.onVisitsChanged([{ countryCode: 'GB', status: 'VISITED' }]);
        await panelProps.CountryMapView.onVisitsChanged([]);
        await panelProps.CountryMapView.onVisitsChanged();
      });
      expect(acts.refresh).toHaveBeenCalledTimes(3);
      expect(acts.setVisit).not.toHaveBeenCalled();
      expect(panel('CelebrationDialog')).toBeNull();
    });

    // 24 Nov 2026, the user's wish: the list gives the country its passport page too
    it('celebrates a country marked visited from the country list, undated, once saved', async () => {
      seenDialogs();
      const acts = actions();
      const { panel, click, q } = open({ actions: acts });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('tool countries');
      await waitFor(() => expect(panelProps.CountryListPanel).toBeTruthy());
      await act(async () => {
        await panelProps.CountryListPanel.onChangeStatus('DE', 'VISITED');
      });
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toEqual({ kind: 'country', code: 'DE', status: 'VISITED', firstVisitedOn: null });
      act(() => panelProps.CelebrationDialog.onClose());
      // Not for a wish, a change between visited and lived in, or a save that failed
      await act(async () => {
        await panelProps.CountryListPanel.onChangeStatus('JP', 'WANT_TO_GO');
        await panelProps.CountryListPanel.onChangeStatus('GB', 'VISITED');
      });
      acts.setVisit.mockRejectedValueOnce(new Error('offline'));
      await act(async () => {
        await panelProps.CountryListPanel.onChangeStatus('IT', 'VISITED').catch(() => {});
      });
      expect(panel('CelebrationDialog')).toBeNull();
    });

    // 22 Dec 2026, the user's wish: "if i open tick several countries ... and then press the add
    // button i need the celebration animations to play for each country"
    it('celebrates each country "Where have you been?" adds, in the order ticked, one after another', async () => {
      seenDialogs();
      const acts = actions();
      const map = { ...MAP, visits: [...MAP.visits, { countryCode: 'PE', status: 'WANT_TO_GO' }] };
      const { panel, click, q } = open({ map, actions: acts });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('tool countries');
      await waitFor(() => expect(panelProps.CountryListPanel).toBeTruthy());
      act(() => panelProps.CountryListPanel.onQuickFill());
      await waitFor(() => expect(panel('QuickFillDialog')).not.toBeNull());
      await act(async () => {
        await panelProps.QuickFillDialog.onSaved(3, [
          { code: 'FR', status: 'VISITED' },
          // The UK is lived in already: nothing new
          { code: 'GB', status: 'VISITED' },
          { code: 'JP', status: 'LIVED' },
          // A wish, now visited
          { code: 'PE', status: 'VISITED' },
        ]);
      });
      // Queued before the dialog closes, the map read again meanwhile
      expect(acts.refresh).toHaveBeenCalled();
      expect(celebration()).toEqual({ kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: null });
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(celebration()).toEqual({ kind: 'country', code: 'JP', status: 'LIVED', firstVisitedOn: null }));
      act(() => panelProps.CelebrationDialog.onClose());
      await waitFor(() => expect(celebration()).toEqual({ kind: 'country', code: 'PE', status: 'VISITED', firstVisitedOn: null }));
      act(() => panelProps.CelebrationDialog.onClose());
      expect(panel('CelebrationDialog')).toBeNull();
      // Nothing tied or dated, as before
      expect(acts.setVisit).not.toHaveBeenCalled();
    });

    // 2 Jan 2027, the browser test run's finding 11 (after "Lived there" for Japan the list had
    // closed); the user: "fix it". Closing a celebration ("Carry on") never touches the open panel
    it('leaves the country list open as each celebration closes, marked from a row or "Where have you been?"', async () => {
      seenDialogs();
      const acts = actions();
      const { panel, click, q } = open({ actions: acts });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('tool countries');
      await waitFor(() => expect(panelProps.CountryListPanel).toBeTruthy());
      await act(async () => {
        await panelProps.CountryListPanel.onChangeStatus('JP', 'LIVED');
      });
      await waitFor(() => expect(celebration()).toEqual({ kind: 'country', code: 'JP', status: 'LIVED', firstVisitedOn: null }));
      act(() => panelProps.CelebrationDialog.onClose());
      expect(panel('CelebrationDialog')).toBeNull();
      expect(panel('CountryListPanel')).not.toBeNull();

      act(() => panelProps.CountryListPanel.onQuickFill());
      await waitFor(() => expect(panel('QuickFillDialog')).not.toBeNull());
      await act(async () => {
        await panelProps.QuickFillDialog.onSaved(1, [{ code: 'FR', status: 'VISITED' }]);
      });
      act(() => panelProps.QuickFillDialog.onClose());
      expect(celebration()).toMatchObject({ kind: 'country', code: 'FR' });
      act(() => panelProps.CelebrationDialog.onClose());
      expect(panel('CelebrationDialog')).toBeNull();
      expect(panel('CountryListPanel')).not.toBeNull();
    });

    it('celebrates nothing from "Where have you been?" while the viewer has turned it off', async () => {
      seenDialogs();
      const { panel, click, q } = open({ settings: { ...SETTINGS, showCelebrations: false } });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('tool countries');
      await waitFor(() => expect(panelProps.CountryListPanel).toBeTruthy());
      act(() => panelProps.CountryListPanel.onQuickFill());
      await waitFor(() => expect(panel('QuickFillDialog')).not.toBeNull());
      await act(async () => {
        await panelProps.QuickFillDialog.onSaved(1, [{ code: 'FR', status: 'VISITED' }]);
      });
      expect(panel('CelebrationDialog')).toBeNull();
    });

    it('never shows while the viewer has turned it off in Settings; it has no box of its own', async () => {
      const setLandmarkBeen = vi.fn().mockResolvedValue({ landmarkId: 'lm-eiffel', been: true, countryCode: 'FR' });
      const view = await withMarks({ actions: { ...actions(), setLandmarkBeen } });
      await act(async () => {
        await panelProps.StatsPanel.collected.onToggle('lm-eiffel', true);
      });
      await waitFor(() => expect(view.panel('CelebrationDialog')).not.toBeNull());
      // 24 Nov 2026, the user's wish: no "Don't show these again" box
      expect(panelProps.CelebrationDialog.onHideCelebrations).toBeUndefined();
      view.unmount();

      delete panelProps.CelebrationDialog;
      const off = await withMarks({ settings: { ...SETTINGS, showCelebrations: false }, actions: { ...actions(), setLandmarkBeen } });
      await act(async () => {
        await panelProps.StatsPanel.collected.onToggle('lm-louvre', true);
      });
      expect(off.panel('CelebrationDialog')).toBeNull();
    });

    // Feedback (25 Nov 2026, the user's wish): for anyone signed in, with the map and its style
    it('offers Feedback to a signed-in viewer and opens it with the map, its style and the screen', async () => {
      seenDialogs();
      const { panel, click, q } = open();
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      expect(toolbar.props.canFeedback).toBe(true);
      click('tool feedback');
      await waitFor(() => expect(panel('FeedbackPanel')).not.toBeNull());
      expect(panelProps.FeedbackPanel).toMatchObject({ mapId: 'map-1', styleId: expect.any(String), phone: true });
      act(() => panelProps.FeedbackPanel.onClose());
      expect(panel('FeedbackPanel')).toBeNull();
    });

    it('offers no Feedback to someone signed out on a share link', () => {
      open({ shareCode: 'ABCD-EFGH-JKMN', role: 'VIEWER', actions: null, currentUser: null });
      expect(toolbar.props.canFeedback).toBe(false);
    });

    // Life's One Shots (24 Nov 2026): a first tick celebrated, a change not
    it('celebrates a first One Shot, never a change, and marks a country visited by reading the map again', async () => {
      seenDialogs();
      const refresh = vi.fn();
      oneShotsState.save = vi.fn().mockResolvedValue({ oneShot: { itemKey: 'lion', seenOn: '2024-03-12', datePrecision: 'DAY', countryCode: 'KE', photo: null }, created: true, countryCode: 'KE' });
      oneShotsState.remove = vi.fn().mockResolvedValue();
      const { panel, click, q } = open({ actions: { ...actions(), refresh } });
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      click('tool oneShots');
      await waitFor(() => expect(panelProps.OneShotsPanel).toBeTruthy());
      expect(panelProps.OneShotsPanel.canEdit).toBe(true);
      // A tick shares itself from its dialog (19 Dec 2026): its own card, over the panel
      expect(panelProps.OneShotsPanel.onShareCard).toBeUndefined();
      act(() =>
        panelProps.OneShotsPanel.onShare({ key: 'lion', list: 'WILDLIFE', name: 'Lion' }, { itemKey: 'lion', countryCode: 'KE', photos: [] }, null),
      );
      await waitFor(() => expect(panelProps.ShareCardDialog?.card).toMatchObject({ kicker: 'Life’s One Shots', title: 'Lion', highlight: ['KE'] }));
      expect(panelProps.ShareCardDialog.title).toBe('Share your One Shot');
      await act(async () => {
        await panelProps.OneShotsPanel.onSave('lion', { countryCode: 'KE' });
      });
      expect(oneShotsState.save).toHaveBeenCalledWith('lion', { countryCode: 'KE' });
      expect(refresh).toHaveBeenCalled();
      await waitFor(() => expect(panel('CelebrationDialog')).not.toBeNull());
      expect(celebration()).toEqual({ kind: 'oneShot', itemKey: 'lion', seenOn: '2024-03-12', datePrecision: 'DAY', countryCode: 'KE', photoUrl: null });
      act(() => panelProps.CelebrationDialog.onClose());

      oneShotsState.save.mockResolvedValue({ oneShot: { itemKey: 'lion' }, created: false, countryCode: null });
      await act(async () => {
        await panelProps.OneShotsPanel.onSave('lion', { notes: 'x' });
      });
      expect(panel('CelebrationDialog')).toBeNull();
      await act(async () => {
        await panelProps.OneShotsPanel.onRemove('lion');
      });
      expect(oneShotsState.remove).toHaveBeenCalledWith('lion');
    });

    it('opens the One Shots panel at an item from what the page’s context offers (a country’s ticket)', async () => {
      seenDialogs();
      oneShotsState.oneShots = [{ itemKey: 'puffin', countryCode: 'IE' }];
      const { q } = open();
      await waitFor(() => expect(q('[data-map-loading]')).toBeNull());
      expect(toolbar.oneShotsHere.oneShots).toEqual([{ itemKey: 'puffin', countryCode: 'IE' }]);
      act(() => toolbar.oneShotsHere.open('northern-lights'));
      await waitFor(() => expect(panelProps.OneShotsPanel?.focusKey).toBe('northern-lights'));
      oneShotsState.oneShots = [];
    });

    it('gives a viewer nothing to celebrate with', async () => {
      await withMarks({ role: 'VIEWER' });
      expect(panelProps.StatsPanel.collected.onToggle).toBeNull();
      expect(panelProps.StatsPanel.collected.onPhotoStamped).toBeNull();
    });

    // 21 Dec 2026, the user's wish: a visitor doesn't need the unplaced photos
    it('gives the statistics the unplaced photos’ button for an editor alone', async () => {
      const own = await withMarks();
      expect(typeof panelProps.StatsPanel.onShowUnplaced).toBe('function');
      own.unmount();
      delete panelProps.StatsPanel;
      await withMarks({ role: 'VIEWER' });
      expect(panelProps.StatsPanel.onShowUnplaced).toBeUndefined();
    });

    // 2 Jan 2027, the browser test run's finding 16 (the user: yes): "Unplaced (N)" opens the
    // album's "Unplaced photos", not the Unplaced photos panel
    it('opens the album on its Unplaced photos from the statistics’ button', async () => {
      const view = await withMarks();
      act(() => panelProps.StatsPanel.onShowUnplaced());
      expect(view.panel('StatsPanel')).toBeNull();
      expect(view.panel('MapPhotosPanel')).not.toBeNull();
      expect(sessionStorage.getItem(ALBUM_VIEW_KEY)).toBe(UNPLACED_VIEW);
    });
  });
});
