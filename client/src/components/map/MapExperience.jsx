import React, { Suspense, useCallback, useEffect, useMemo, useReducer, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
// Constants
import { MAP_PAGE_URL, VS_PAGE_URL, comparePath, mapBucketListPath, mapPassportPath, mapPath, mapTripsPath, scanPath, sharedPassportPath } from '@/utils/constants/routes';
// Hooks
import useMapViewport, { useViewportZoom } from '@/hooks/useMapViewport';
import usePhotoPage, { preloadPhotoPage } from '@/hooks/usePhotoPage';
import usePhotoGroups, { preloadPhotoGroups } from '@/hooks/usePhotoGroups';
import { preloadPhotoTags } from '@/hooks/usePhotoTags';
import { preloadMomentPage, refreshMomentPage } from '@/hooks/useMomentPage';
import { TIMELINE_MOMENTS } from '@/utils/moments/timelineMoments';
import useLandmarks, { loadLandmarks, preloadLandmarks } from '@/hooks/useLandmarks';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { DistanceUnitProvider } from '@/hooks/useDistanceUnit';
import { OwnCountryNamesProvider } from '@/hooks/useOwnCountryNames';
import useMediaQuery from '@/hooks/useMediaQuery';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useMapTheme from '@/hooks/useMapTheme';
import useMapPageDocument from '@/hooks/useMapPageDocument';
import useAchievements from '@/hooks/useAchievements';
import useCookieChoiceMade from '@/hooks/useCookieChoiceMade';
import useSignUpInvite from '@/hooks/useSignUpInvite';
import useMapShortcuts from '@/hooks/useMapShortcuts';
import useFullscreen from '@/hooks/useFullscreen';
import { SiteLookContext, useAtlasDocument } from '@/components/site/siteLook';
// Components
import WorldMap from './WorldMap';
import MapBackground from './MapBackground';
import MapDesignStyle from './MapDesignStyle';
import MonoPictureFilter from './MonoPictureFilter';
import MapToolbar from './MapToolbar';
import SlideAway from './chrome/SlideAway';
import MenusTab from './chrome/MenusTab';
import MapZoomControls from './MapZoomControls';
import StringModeTag from './StringModeTag';
import MakeYourOwnTag from '@/components/signUpInvite/MakeYourOwnTag';
import SignUpInviteCard from '@/components/signUpInvite/SignUpInviteCard';
import MapLegend from './MapLegend';
import MapHoverLayer from './MapHoverLayer';
import MapPanelFallback from './MapPanelFallback';
import MapOverlayBoundary from './MapOverlayBoundary';
import ShareLoading from '@/components/sharing/ShareLoading';
import VerifyEmailBanner from './VerifyEmailBanner';
import JoinedMapNote from './JoinedMapNote';
import MapLoading from './MapLoading';
import MapLoadingStep from './MapLoadingStep';
import { useMapLoadingProgress } from './mapLoadingContext';
import MapPlanBanner from './MapPlanBanner';
import TravelCopyBanner from '@/components/travelCopies/TravelCopyBanner';
import GoalTag from '@/components/achievements/GoalTag';
import AwardNews from '@/components/achievements/AwardNews';
import { LANDMARK_MIN_ZOOM } from './LandmarkPins';
import ErrorBoundary from '@/utils/error/ErrorBoundary';
// Panels, fetched when first wanted (lazyMapPanels.js)
import {
  AwardShareDialog,
  BadgesGoalsPanel,
  CelebrationDialog,
  CountryListPanel,
  CountryMapView,
  CountryPanel,
  ExtraMapDialog,
  ShareCardDialog,
  MapPosterDialog,
  VideoMakerDialog,
  GuessGameDialog,
  FlightLogDialog,
  QuickFillDialog,
  WelcomeDialog,
  ChristmasInviteDialog,
  YearRecapDialog,
  MapSwitcher,
  MapTipsDialog,
  ShortcutsDialog,
  GoToCountryDialog,
  PhotoUploadPanel,
  PhotoViewer,
  SettingsPanel,
  ShareDialog,
  Slideshow,
  StatsPanel,
  TimelinePanel,
  TripsPanel,
  PlanTripPanel,
  WhereNextPanel,
  StringsPanel,
  FeedbackPanel,
  MapPhotosPanel,
  OneShotsPanel,
  CapitalsPanel,
  BucketListPanel,
  PinPanel,
  preloadTool,
  preloadWhenIdle,
} from './lazyMapPanels';
// Utils
import { maxTravellersFor } from '@/utils/map/saveMapSetup';
import { nearestGoal } from '@/utils/achievements/goals';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { countryMapTrips } from '@/utils/map/countryMapTrips';
import { countsAsVisited } from '@/utils/map/visitStatus';
import { firstVisitOfTick } from '@/utils/map/firstVisit';
import { hasString, previousPlannedPlace, previousVisitedPlace, stringKindOf, stringLabel, travelEnds, travelRanks } from '@/utils/map/mapStrings';
import { distanceUnitFor } from '@/utils/map/distanceUnits';
import { MAP_PHOTOS, UNPLACED_PHOTOS } from '@/utils/map/mapPhotoLists';
import { UNPLACED_VIEW, keepAlbumView } from '@/utils/photos/photoFolders';
import { forgetMapLists, myMaps, sharedTrips as sharedTripList } from '@/utils/map/mapListCache';
import { forgetLastMap } from '@/utils/map/lastMap';
import { inTransferGrace } from '@/utils/map/mapGrace';
import { countryListsOf, countryMomentFilters, countryPhotoFilters, preloadCountryLists } from '@/utils/map/preloadCountryLists';
import { ROOMY_PANELS } from '@/utils/map/panelLoading';
import { preloadSharing } from '@/utils/sharing/sharingCache';
import { beenToCodes } from '@/utils/sharing/sharePicture';
import { preloadPhotoShows } from '@/utils/shows/showsCache';
import { earnedBadgeKeys, ensureBadgeStories, preloadBadgeStories, refreshBadgeStories } from '@/utils/achievements/badgeStoryCache';
import { preloadBucketList } from '@/hooks/useBucketList';
import { preloadPinDetails } from '@/utils/map/pinDetailCache';
import { preloadFlightLog } from '@/utils/flights/flightLogCache';
import { preloadTravelCopies } from '@/utils/travelCopies/travelCopyCache';
import { preloadReferral } from '@/hooks/useReferral';
import { createValueStore } from '@/utils/map/valueStore';
import { createLoadingProgress } from '@/utils/map/loadingProgress';
import { canEditRole, canManageRole } from '@/utils/sharing/shareRoles';
import { mapWhose } from '@/utils/map/mapOwnerWords';
import { mapExtent } from '@/utils/map/projection';
import { SEASON_STYLES, isMonoStyle, isSeasonStyle, mapStyleById, shownStyle } from '@/utils/map/mapStyles';
import { CHRISTMAS_STYLE, christmasInviteYear, christmasWrap, isChristmasSeason, localDay, seasonEndFor } from '@/utils/map/seasonStyles';
import { designFor, shownDesign, visitedLookFrom, visitedLookOf } from '@/utils/map/mapDesign';
import { awardCardOptions, bucketCardOptions, collectionCardOptions, mapCardOptions, oneShotCardOptions, tripCardOptions } from '@/utils/shareCard/cardOptions';
import { mapPosterOptions } from '@/utils/poster/posterOptions';
import { loadRangeRecap, loadYearRecap, recapHasAnything, recapYearFor } from '@/utils/recap/recap';
import { LOOK_BACK_SHOWN_KEY, lookBackDue, ownTraveller, shownSettingFor } from '@/utils/recap/lookBacks';
import { getTrip } from '@/api/travelApi';
import { NOT_PHONE_QUERY } from '@/utils/layout/phone';
import RecapTag from '@/components/recap/RecapTag';
import AnniversaryTag from '@/components/moments/AnniversaryTag';
import TripCountdownTag from '@/components/trips/TripCountdownTag';
import TripHomeTag from '@/components/trips/TripHomeTag';
import MapTagStack from './MapTagStack';
import TrialTag from '@/components/plans/TrialTag';
import DealTag from '@/components/plans/DealTag';
import ChallengeNewsTag from '@/components/challenges/ChallengeNewsTag';
import FallingFlakes from './christmas/FallingFlakes';
import { LandmarkMarksContext } from '@/hooks/useLandmarkMarks';
import { CapitalMarksContext } from '@/hooks/useCapitalMarks';
import { UpgradeMapContext, upgradeMapOf } from '@/hooks/useUpgradeDialog';
import { MapChromeContext } from '@/hooks/useMapChrome';
import useOneShots, { OneShotsContext } from '@/hooks/useOneShots';
import { TIPS_SHOWN_KEY } from '@/utils/map/mapTips';
import { celebratesStamp, celebratesVisit, celebrationOutlineCode, completesPlace, todayDay } from '@/utils/map/celebrations';
import { preloadOutlineDetail } from '@/utils/map/countryOutline';
import { landmarkPlace } from '@/utils/map/ukNations';
import { goldCollection } from '@/utils/achievements/collections';
import { QUICK_FILL_MAX_VISITS, QUICK_FILL_SHOWN_KEY } from '@/utils/map/quickFill';
import { WELCOME_SHOWN_KEY, welcomeDue } from '@/utils/map/welcome';
import { seaPausedFor } from '@/utils/map/seaPause';
import { MAP_SHORTCUTS, shortcutKey } from '@/utils/map/mapShortcuts';
import { nextPlannedTrip, todayString } from '@/utils/offers/offerContext';
import { plannedOutlineCodes, plannedTripsByPlace, plannedTripsFor } from '@/utils/trips/plannedTrips';

const atLandmarkZoom = (zoom) => zoom >= LANDMARK_MIN_ZOOM;
// Opening a country from the map: its panel's code is fetched on the first press
const warmCountryPanel = () => CountryPanel.preload().catch(() => {});

// Which overlay is open, the selected country, the open photo, the share dialog and the
// slideshow (`{ country }`: one country's, or null for the whole map's): one reducer, so
// opening one panel closes the last. A tool from the toolbar or the phone's menu closes the
// open panel, the share dialog and the whole map's slideshow included (`fromMenu`; 22 Nov
// 2026, the user's wish: "Play my world" played over the open photo album). A country's
// slideshow plays over its ticket, leaving it there for when it closes.
// `photo` is the open photo as its list had it (shown at once, before its own reply) and
// `photoList` the list it came from ({ filters } or { photos }, with its gallery's `adverts`), for stepping through it.
// countryMap: a country opened on its own (its code), in the world map's place; pin: the pin
// panel's pin there ({ id }, or { draft } for a new one)
const initialUi = {
  panel: null,
  selectedCode: null,
  uploadCountry: null,
  photoId: null,
  photo: null,
  photoList: null,
  sharing: false,
  slideshow: null,
  countryMap: null,
  pin: null,
  // The place a trip is being planned to from its ticket (the planning panel opens for it)
  planCountry: null,
  // The panel to open again when the one opened from it closes (15 Dec 2026, the user's wishes:
  // it went back to the bare map), rather than leaving it open under it, for less on the screen:
  // { panel: 'country', code } for a ticket's "Add photos" and "Plan a trip" (BACK_FROM),
  // { panel: 'countries' } for the country list's Strings and Capital cities, { panel:
  // 'settings' } for Settings' link to Strings and its "Add photos", and { panel: 'trips' } for the trips panel's
  // "Plan a new trip"
  back: null,
};

// The panels that go back to the one they were opened from, by that one
const BACK_FROM = {
  country: ['upload', 'planTrip'],
  countries: ['strings', 'capitals'],
  settings: ['strings', 'upload'],
  trips: ['planTrip'],
};

// The longest the loading screen waits for the panels' data (a slow connection): the map
// shows then, and whatever is still on its way arrives as each panel opens
const LOADING_CAP_MS = 20000;

// The longest a celebration waits for a small place's detailed outline (one file, most under
// 10 KB, often fetched as its ticket opened): on a slow connection it opens with the usual
// outline, and the detailed one is drawn when it's here
const OUTLINE_WAIT_MS = 1000;
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// No planned trips (a share link's map)
const NO_PLANNED = new Map();

// The open panel closed (a country's forgets which country)
const withoutPanel = (state) => ({
  ...state,
  panel: null,
  selectedCode: state.panel === 'country' ? null : state.selectedCode,
  uploadCountry: null,
  planCountry: null,
  back: null,
});

// The open ticket, when the panel opening from it should come back to it
const ticketOpen = (state) => (state.panel === 'country' ? { panel: 'country', code: state.selectedCode } : null);

function uiReducer(state, action) {
  switch (action.type) {
    case 'toggle':
      return { ...state, panel: state.panel === action.panel ? null : action.panel, uploadCountry: null, planCountry: null, back: null };
    case 'open':
      return { ...state, panel: action.panel, uploadCountry: null, planCountry: null, back: null };
    case 'fromList':
      // Strings or Capital cities from the country list, or Strings from Settings' Custom design
      // (18 Dec 2026), or the upload panel from Settings' Import and download (22 Dec 2026):
      // closing it opens the list or Settings again
      return {
        ...state,
        panel: action.panel,
        uploadCountry: null,
        planCountry: null,
        back: state.panel === 'countries' || state.panel === 'settings' ? { panel: state.panel } : null,
      };
    case 'planTrip':
      // Planning a trip, in a panel of its own (15 Dec 2026, the user's wish), from a place's
      // ticket (`code`) or the trips panel: closing it opens that again
      return {
        ...state,
        panel: 'planTrip',
        planCountry: action.code || null,
        back: state.panel === 'trips' ? { panel: 'trips' } : ticketOpen(state),
      };
    case 'close':
      // `back: false` closes to the map whatever opened it (string mode, for the map's presses)
      if (action.back !== false && state.back && BACK_FROM[state.back.panel]?.includes(state.panel)) {
        const selectedCode = state.back.panel === 'country' ? state.back.code : state.selectedCode;
        return { ...state, panel: state.back.panel, selectedCode, uploadCountry: null, planCountry: null, back: null };
      }
      return { ...state, panel: null, selectedCode: state.panel === 'country' ? null : state.selectedCode, back: null };
    case 'tool':
      // From the toolbar or the phone's menu: the share dialog and the whole map's slideshow
      // replace the open panel, as another panel does
      if (action.panel === 'share') return { ...withoutPanel(state), sharing: true };
      if (action.panel === 'play') return { ...withoutPanel(state), slideshow: { country: null } };
      // The tips are a dialog of their own (tipsOpen): everything else closes
      if (action.panel === 'tips') return { ...withoutPanel(state), sharing: false, slideshow: null };
      return { ...state, panel: state.panel === action.panel ? null : action.panel, uploadCountry: null, planCountry: null, back: null };
    case 'selectCountry':
      return { ...state, panel: 'country', selectedCode: action.code, back: null };
    case 'upload':
      return { ...state, panel: 'upload', uploadCountry: action.code || null, back: action.code ? ticketOpen(state) : null };
    case 'openPhoto':
      return { ...state, photoId: action.photo.id, photo: action.photo, photoList: action.list || null };
    case 'closePhoto':
      return { ...state, photoId: null, photo: null, photoList: null };
    case 'share':
      return { ...state, sharing: action.open };
    case 'play':
      // `search`: the photo album's search ("Play these": its filters' source and title)
      return { ...state, slideshow: { country: action.country || null, search: action.search || null } };
    case 'stopPlaying':
      return { ...state, slideshow: null };
    case 'openCountryMap':
      return { ...state, countryMap: action.code, panel: null, selectedCode: null, pin: null, back: null };
    case 'closeCountryMap':
      return { ...state, countryMap: null, panel: state.panel === 'pin' ? null : state.panel, pin: null };
    case 'openPin':
      return { ...state, panel: 'pin', pin: { id: action.id } };
    case 'newPin':
      return { ...state, panel: 'pin', pin: { draft: action.draft } };
    default:
      return state;
  }
}

/**
 * The full-screen map with its toolbar and overlays: the signed-in map page, and the
 * read-only view a share link opens (`shareCode`, no `actions`; `invite`, the share reply's
 * owner's name and invite code for someone signed out: docs/API.md "Where sign-ups come from").
 * `actions` comes from useTravelMap; `settings` from useMapSettings.
 */
function MapExperience({ map, trips, role, actions = null, shareCode = null, invite = null, currentUser = null, settings, settingsLoaded = true, onChangeSetting }) {
  const navigate = useNavigate();
  const { showAntarctica } = settings;
  // The map reaches further down with Antarctica; the viewport re-fits when it's toggled
  const extent = useMemo(() => mapExtent(showAntarctica), [showAntarctica]);
  const viewport = useMapViewport({ extent });
  const [ui, dispatch] = useReducer(uiReducer, initialUi);
  // The country under the pointer: followed by the hover postcard only (MapHoverLayer)
  const [hover] = useState(() => createValueStore(null));
  const [photosVersion, setPhotosVersion] = useState(0);
  // The map shows no title of its own (the user's wish, 16 Nov 2026; its banner went on 23 Dec
  // 2026, the user: "delete this banner on the top of the map"): "Your maps" opens from the toolbar.
  // The menus slid out of the way (25 Nov 2026, the user's wish: the tab on the toolbar's left
  // edge, MenusTab; every menu leaves by its closest side, components/map/chrome/SlideAway).
  // Not saved: a reload shows them. Wide screens only: phones have the Menu stamp, so a window
  // made phone-sized shows them again.
  const [menusAway, setMenusAway] = useState(false);
  const wideScreen = useMediaQuery(NOT_PHONE_QUERY);
  const menusHidden = menusAway && wideScreen;
  const showMenus = useCallback(() => setMenusAway(false), []);
  const toggleMenus = useCallback(() => setMenusAway((away) => !away), []);
  const mapChrome = useMemo(() => ({ hidden: menusHidden, show: showMenus }), [menusHidden, showMenus]);
  // Something opened while they're hidden (a country pressed on the map: its ticket) brings them
  // back, so it doesn't open off the screen
  const openedKey = ui.panel ? `${ui.panel}:${ui.selectedCode ?? ''}:${ui.pin?.id ?? (ui.pin?.draft ? 'new' : '')}` : '';
  const openedKeyRef = useRef(openedKey);
  useEffect(() => {
    if (openedKey && openedKey !== openedKeyRef.current) setMenusAway(false);
    openedKeyRef.current = openedKey;
  }, [openedKey]);

  const canEdit = Boolean(actions) && !shareCode && canEditRole(role);
  // An unverified email address: nothing can be added or changed yet (the server refuses
  // with 403), so those controls are locked, each saying why, and the banner says how
  const mustVerify = useMustVerifyEmail() && !shareCode;
  const locked = canEdit && mustVerify;
  const canChange = canEdit && !mustVerify;
  const isOwner = !shareCode && role === 'OWNER';
  // A visitor: a viewer on someone else's map, or anyone through a share link, signed in or out
  // (2 Jan 2027, the user: "editors are part of the map so get everything only visitors get stuff
  // hidden and text changed"). Where the map's travels were "your", a visitor reads the owner's
  // name (the browser test run's finding 38: "Riley’s 2026 in travel is ready"), and a visitor
  // has no Settings (finding 40: the owner chose how the map looks)
  const visitor = Boolean(shareCode) || !canEditRole(role);
  const whose = mapWhose({ visitor, ownerName: map.ownerName });
  // The map's settings: the owner or a co-owner (19 Nov 2026)
  const canManage = !shareCode && canManageRole(role);
  // Its sharing: its editors too since 2 Jan 2027 (the user: "give editors sharing too"), so their
  // share dialog's settings are fetched as the map loads, as the owner's and co-owners' are
  const managesSharing = !shareCode && canEditRole(role);
  const canShare = Boolean(currentUser) && !shareCode;
  // Feedback is for anyone signed in, on a share link too (FeedbackPanel)
  const signedIn = Boolean(currentUser);
  const photoSource = useMemo(() => (shareCode ? { shareCode } : { mapId: map.id }), [shareCode, map.id]);
  // The map the upgrade dialog is about at a limit: its plan and tier, its owner (7 Dec 2026)
  const upgradeMap = useMemo(
    () => upgradeMapOf({ plan: map.plan, tier: map.tier, ownerName: map.ownerName, uploadRules: map.uploadRules }, { isOwner }),
    [map.plan, map.tier, map.ownerName, map.uploadRules, isOwner],
  );
  // The map's plan (the owner and editors get it; docs/API.md, "Map limits"): a locked map
  // (an extra map that isn't paid for) takes no photos, and says so on a tag under the
  // title; a map handed to its owner without a free slot is in a grace period
  const uploadRules = shareCode ? null : map.uploadRules || null;
  const mapLocked = !shareCode && Boolean(map.locked);
  const inGrace = !shareCode && !mapLocked && inTransferGrace(map);
  const planBanner = mapLocked || (inGrace && isOwner);
  const [payingForMap, setPayingForMap] = useState(false);
  // A share card being made (the stats panel's "Share a picture of my map"): its options
  const [shareCard, setShareCard] = useState(null);
  // What the award pop-up announced, while its "Share a picture" dialog is open (25 Nov 2026)
  const [awardShare, setAwardShare] = useState(null);
  // The poster dialog's options (mapPosterOptions), while it's open
  const [poster, setPoster] = useState(null);
  // The video maker (job 8): never on a share link
  const [videoMakerOpen, setVideoMakerOpen] = useState(false);
  // "Guess where I was": the map's games for friends (23 Nov 2026)
  const [guessGameOpen, setGuessGameOpen] = useState(false);
  // The flight log (23 Nov 2026): flights from boarding passes, airports collected
  const [flightLogOpen, setFlightLogOpen] = useState(false);
  // "Your year in travel" open on this year (docs/API.md "Year in travel"), or null
  const [recapYear, setRecapYear] = useState(null);
  // String mode (docs/API.md "Strings"; 23 Nov 2026, the user's wish): a press on a country
  // picks a string's end instead of opening its ticket. `{ kind, start, message, error }` (the
  // kind being tied, VISITED or PLANNED: 25 Nov 2026), or null
  const [stringMode, setStringMode] = useState(null);

  // The panels are separate downloads (lazyMapPanels.js): once the map has drawn, fetch
  // the ones this toolbar offers while the browser is idle, the country list (and a
  // country) first, so none has to load when it's opened
  useEffect(
    () =>
      preloadWhenIdle([
        'countries',
        'stats',
        'trips',
        'next',
        ...(canEdit ? ['strings'] : []),
        'timeline',
        'badges',
        'oneShots',
        ...(shareCode ? [] : ['bucket']),
        // Never a visitor's (2 Jan 2027, finding 40)
        ...(visitor ? [] : ['settings']),
        'play',
        'photos',
        ...(canEdit ? ['upload'] : []),
        ...(canShare ? ['share', 'switcher'] : []),
        ...(signedIn ? ['feedback'] : []),
        // The keyboard's / and ? (13 Dec 2026)
        'goTo',
        'shortcuts',
      ]),
    [canEdit, canShare, signedIn, shareCode, visitor],
  );

  // Every panel's data, fetched behind the loading screen before the map shows (17 Nov 2026,
  // the user's wish: the loading screen covers all of the person's travel data, so nothing
  // inside the map loads afterwards): the share settings (the owner's), the photo album's
  // and the timeline's first pages, every landmark (the country tickets' lists and the
  // pins), your map lists, every earned badge's story (8 Dec 2026, the user's wish: a badge's
  // card loaded every time it opened; utils/achievements/badgeStoryCache.js), every pin on a
  // country's own map with its visits, the flight log (with the airports when it has flights)
  // and the requests to copy travels with each one waiting on an answer (8 Dec 2026, the user's
  // choice; utils/map/pinDetailCache.js, utils/flights/flightLogCache.js,
  // utils/travelCopies/travelCopyCache.js), and every country ticket's photos and moments
  // (preloadCountryLists: fetched where the map says there are some, kept empty elsewhere;
  // viewers' and share links' photo lists, which have no counts, when a country is hovered),
  // all into the panel cache (utils/data/panelCache.js); the badges and goals come with
  // useAchievements below. Each panel then shows its data at once and refreshes quietly. The
  // map draws underneath meanwhile, and the screen lifts once they're all in, or after
  // LOADING_CAP_MS whatever is still on its way. The map as it is then (a ref, so later
  // changes to it don't start the run again).
  const userId = currentUser?.id;
  const mapNowRef = useRef(map);
  useEffect(() => {
    mapNowRef.current = map;
  }, [map]);
  const [loadedMapId, setLoadedMapId] = useState(null);
  // How many of the jobs below are in, and the badges and One Shots (their hooks, below): the
  // loading screen's bar fills with them (8 Dec 2026, the user's wish), and only the bar follows it.
  // The map's one loading screen's (MapLoading, round the map's route), else one of its own.
  const [ownLoadingProgress] = useState(createLoadingProgress);
  const loadingProgress = useMapLoadingProgress() ?? ownLoadingProgress;
  useEffect(() => {
    let left = false;
    const jobs = [
      managesSharing ? preloadSharing('maps', map.id) : null,
      // The map's saved slideshows, its editors' (the share dialog and the photo album list them; 14 Dec 2026)
      canEdit ? preloadPhotoShows(map.id) : null,
      preloadPhotoPage({ ...photoSource, ...MAP_PHOTOS }),
      // The album's folders and the country tickets' trip albums (15 Dec 2026)
      preloadPhotoGroups(photoSource),
      // The album's search: the map's photo tags (docs/API.md "Photo tags and search"; 15 Dec 2026)
      preloadPhotoTags(photoSource),
      // The timeline's moments, every page of them (utils/moments/timelineMoments.js)
      preloadMomentPage({ ...photoSource, ...TIMELINE_MOMENTS }),
      preloadLandmarks(),
      preloadBadgeStories(photoSource),
      // The bucket list (10 Dec 2026): never through a share link
      shareCode ? null : preloadBucketList(map.id),
      // A country map's pins, the flight log, and the requests to copy travels (8 Dec 2026)
      preloadPinDetails(photoSource),
      userId && !shareCode ? preloadFlightLog(map.id) : null,
      canManage ? preloadTravelCopies(map.id) : null,
      // The owner's invite link, for Settings' "A free month from you" (21 Dec 2026)
      isOwner && userId ? preloadReferral() : null,
      // Your maps, for the switcher, unless the page already has them: /map's pick of your map
      // (useDefaultMap) or the background fetch once signed in read them a moment ago, and this
      // asked for them again as the map mounted (2 Jan 2027, the browser test run's finding 3).
      // The switcher still asks again as it opens
      userId && !shareCode && !myMaps.peek(userId) ? myMaps.load(userId).catch(() => {}) : null,
      userId && !shareCode ? sharedTripList.load(userId).catch(() => {}) : null,
      preloadCountryLists(mapNowRef.current, photoSource, () => left),
    ];
    const waiting = jobs.filter(Boolean);
    loadingProgress.start(map.id, [...waiting.keys(), 'badges', 'oneShots']);
    waiting.forEach((job, key) => {
      const counted = () => {
        if (!left) loadingProgress.done(key);
      };
      Promise.resolve(job).then(counted, counted);
    });
    let cap = 0;
    const capped = new Promise((resolve) => {
      cap = window.setTimeout(resolve, LOADING_CAP_MS);
    });
    Promise.race([Promise.all(jobs), capped]).then(() => {
      if (!left) setLoadedMapId(map.id);
    });
    return () => {
      left = true;
      window.clearTimeout(cap);
    };
  }, [map.id, canManage, managesSharing, canEdit, isOwner, photoSource, userId, shareCode, loadingProgress]);

  // The bucket list's page sends you back to tick things off (`state.openPanel`, 10 Dec 2026) or
  // to the photo album (its "My photos", 16 Dec 2026), and the email about a map deleted opens
  // Your maps (`/map?open=maps`, its "Recently deleted"; 14 Dec 2026): the panel opens once the
  // loading screen lifts, once (the address loses its `?open`). A friends challenge's "Add a photo
  // of these" (docs/history/HISTORY.md job 23) opens a place's ticket (`openPanel: 'country'`, its `code`,
  // and a landmark's card with `landmarkId`) or Life's One Shots at an item (`itemKey`)
  const location = useLocation();
  const [openLandmarkId, setOpenLandmarkId] = useState(null);
  const askedPanelRef = useRef(
    shareCode
      ? null
      : ['bucket', 'photos'].includes(location.state?.openPanel)
        ? location.state.openPanel
        : location.state?.openPanel === 'country' && location.state.code
          ? { country: location.state.code, landmarkId: location.state.landmarkId ?? null }
          : location.state?.openPanel === 'oneShots'
            ? { oneShot: location.state.itemKey ?? null }
            : currentUser && new URLSearchParams(location.search).get('open') === 'maps'
              ? 'switcher'
              : null,
  );
  useEffect(() => {
    if (!askedPanelRef.current || loadedMapId !== map.id) return;
    const asked = askedPanelRef.current;
    if (asked.country) {
      setOpenLandmarkId(asked.landmarkId);
      dispatch({ type: 'selectCountry', code: asked.country });
    } else if (asked.oneShot !== undefined) {
      setOneShotFocus(asked.oneShot);
      dispatch({ type: 'open', panel: 'oneShots' });
    } else dispatch({ type: 'open', panel: asked });
    if (asked === 'switcher') navigate(location.pathname, { replace: true, state: location.state });
    askedPanelRef.current = null;
    // Once, as the map is first drawn: later changes to the address aren't asks
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loadedMapId, map.id]);

  // A country the pointer rests on: its ticket's photos and moments start loading, so it
  // opens with them (phones open a ticket at the first press, so it loads then). Never a
  // list the map reply says is empty: it's kept empty already, and the ticket checks it
  // quietly when it opens
  const hoverTimerRef = useRef(0);
  const hoverCountry = useCallback(
    (code) => {
      hover.set(code);
      window.clearTimeout(hoverTimerRef.current);
      if (!code) return;
      hoverTimerRef.current = window.setTimeout(() => {
        const lists = countryListsOf(mapNowRef.current, code);
        if (lists.photos !== 'none') preloadPhotoPage(countryPhotoFilters(photoSource, code));
        if (lists.moments !== 'none') preloadMomentPage(countryMomentFilters(photoSource, code));
      }, 250);
    },
    [hover, photoSource],
  );
  useEffect(() => () => window.clearTimeout(hoverTimerRef.current), []);

  // The map's style: the one its owner chose, for everyone who opens it, share links too
  // (docs/API.md "Map styles"; 22 Nov 2026, the user's wish), else the viewer's own. The map's
  // own design for that style, when it has one switched on (docs/API.md "Map designs"; one per
  // style), goes on top: its picture for the sea, its colours for countries, names and grid
  // A seasonal style the owner chose comes first while its season lasts, the viewer's own day
  // (docs/API.md "Seasonal map styles": the Christmas map in December and January)
  const styleId = shownStyle(map, settings.style);
  const christmas = styleId === CHRISTMAS_STYLE;
  const design = shownDesign(designFor(map, styleId));
  // The owner or a co-owner choosing it in Settings: the map's, and kept as their own too
  // (for their maps that have none, and maps whose owner never chose one). A seasonal style is
  // the map's alone, until the season ends (never a viewer's own setting, which goes on after it)
  const setMapStyle = actions?.setMapStyle;
  const setSeasonStyle = actions?.setSeasonStyle;
  const changeMapStyle = useCallback(
    (style) => {
      if (isSeasonStyle(style)) {
        setSeasonStyle?.(style, seasonEndFor(localDay()));
        return;
      }
      onChangeSetting('style', style);
      setMapStyle?.(style);
    },
    [onChangeSetting, setMapStyle, setSeasonStyle],
  );
  // The design as Settings changes it, before it's saved (MapDesignStyle follows it alone)
  const [designPreview] = useState(() => createValueStore(null));
  // How the places been to show: the map's own, in every style (docs/API.md "The visited look";
  // 25 Nov 2026, the user's wish), and Settings' changes to it before they're saved
  const visited = useMemo(
    () => visitedLookFrom({ visitedLook: map.visitedLook, visitedColour: map.visitedColour, visitedFinish: map.visitedFinish }),
    [map.visitedLook, map.visitedColour, map.visitedFinish],
  );
  const [visitedPreview] = useState(() => createValueStore(null));
  // The Christmas paper covers the visited look while the map wears it (3 Dec 2026, the user's
  // decision: their colours and finish are kept, and come back after the season)
  const shownVisited = christmas ? null : visited;
  const shownVisitedPreview = christmas ? null : visitedPreview;

  // The containers over the map are the site's atlas look, as every other page is (4 Dec 2026,
  // the user's wish: "the map itself is fine but all the containers need to match the rest of the
  // site"): on <html> while the map is open, so portalled dialogs take it too; the map's own
  // drawing keeps its look (a poster-look island: WorldMap, CountryMapView). Black and white puts
  // the grey tokens on <html> (useMapTheme), the atlas's included.
  useAtlasDocument();
  useMapTheme(styleId);
  // No scrollbars on a touch screen anywhere on the map page (index.css, :root[data-map-open])
  useMapPageDocument();
  const blackAndWhite = isMonoStyle(styleId);

  // Badges and goals (docs/API.md, "Badges and goals"): loaded with the map, and asked
  // again (debounced) after anything that might earn one: a visit changed, a batch of
  // uploads finished, a photo changed (a landmark confirmed, a country given). The server
  // awards as the owner and editors load them; what it says is new is announced once.
  const achievements = useAchievements({ mapId: shareCode ? null : map.id, shareCode });
  // Life's One Shots (24 Nov 2026, the user's wish and name): the map's ticks, and for its
  // editors what the flight log suggests, loaded with the map (docs/API.md "Life's One Shots")
  const oneShots = useOneShots({ mapId: shareCode ? null : map.id, shareCode });
  // Whether phones show the goal flag at the top left (GoalTag: an unmet goal, the tag not switched off)
  const phoneFlag = settings.showGoalTag !== false && Boolean(achievements.goals && achievements.badges && nearestGoal(achievements.goals));
  const { check: checkAchievements, dismissNews } = achievements;
  // The badges' stories kept in step with the badges (badgeStoryCache.js): on their first read,
  // any earned badge the stories fetched with the map lack (awarded by that very read) fetched
  // again; on every later read (a visit, uploads, a photo changed), all of them afresh, as what
  // earned a badge can change with the map. Per map: `reads` counts the badge reads of `source`.
  const badgeReadsRef = useRef({ source: null, reads: 0 });
  useEffect(() => {
    if (!achievements.badges) return;
    const seen = badgeReadsRef.current;
    if (seen.source !== photoSource) badgeReadsRef.current = { source: photoSource, reads: 0 };
    badgeReadsRef.current.reads += 1;
    if (badgeReadsRef.current.reads === 1) ensureBadgeStories(photoSource, earnedBadgeKeys(achievements));
    else refreshBadgeStories(photoSource);
    // Only a new read of the badges, not the goals changing
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [achievements.badges, photoSource]);
  // The loading screen lifts once the panels' data and the badges and goals are in
  const dataReady = loadedMapId === map.id && !achievements.loading && !oneShots.loading;
  // The badges and the One Shots counted in the loading bar as they come in (after the jobs'
  // effect above, which starts the count for each map)
  useEffect(() => {
    if (!achievements.loading) loadingProgress.done('badges');
  }, [achievements.loading, map.id, loadingProgress]);
  useEffect(() => {
    if (!oneShots.loading) loadingProgress.done('oneShots');
  }, [oneShots.loading, map.id, loadingProgress]);
  // Focus to the page once it lifts (nothing on it could take focus while it was up)
  useEffect(() => {
    if (dataReady && (document.activeElement === document.body || !document.activeElement)) {
      document.getElementById('main-content')?.focus({ preventScroll: true });
    }
  }, [dataReady]);
  // The welcome (WelcomeDialog; 19 Dec 2026, the user's wish: "a welcome panel that shows up after
  // the map loads for the first time for new people"): once per account (the viewer's setting
  // `welcomeShown`, set as it opens) and once a visit, for anyone signed in off a share link whose
  // account is new to the map (utils/map/welcome.js), once the loading screen has lifted and the
  // cookie pop-up is answered (it would cover it on a phone). First of the first-load dialogs:
  // "Where have you been?" and the rest wait for it, so "Start exploring" leads into them. Only
  // once the account's settings are in (`settingsLoaded`; 2 Jan 2027, the user's report), not on
  // this browser's copy of them, which may be another account's.
  const cookiesAnswered = useCookieChoiceMade();
  const welcomeWanted = welcomeDue({ signedIn, shareCode, settings });
  const [welcomeOpen, setWelcomeOpen] = useState(false);
  const [welcomeChecked, setWelcomeChecked] = useState(false);
  useEffect(() => {
    if (!dataReady || !settingsLoaded || welcomeChecked) return;
    let shown = !welcomeWanted;
    try {
      shown = shown || sessionStorage.getItem(WELCOME_SHOWN_KEY) === '1';
    } catch {
      // Storage blocked: the setting alone keeps it to once
    }
    if (shown) {
      setWelcomeChecked(true);
      return;
    }
    if (!cookiesAnswered) return;
    try {
      sessionStorage.setItem(WELCOME_SHOWN_KEY, '1');
    } catch {
      // Storage blocked: the setting alone keeps it to once
    }
    WelcomeDialog.preload().then(
      () => {
        setWelcomeOpen(true);
        onChangeSetting('welcomeShown', true);
        setWelcomeChecked(true);
      },
      () => setWelcomeChecked(true),
    );
  }, [dataReady, settingsLoaded, welcomeWanted, welcomeChecked, cookiesAnswered, onChangeSetting]);

  // "Where have you been?" (QuickFillDialog; 22 Nov 2026, the user's wish: optional, once the
  // map first loads, never on the sign-up pages): once per account (the viewer's setting
  // `countriesAsked`, set as it opens) and once a visit, for the owner or a co-owner, on a map
  // with no more than QUICK_FILL_MAX_VISITS countries on it (a new map: its birthplaces), so a
  // full map never asks. After the welcome; the tips wait for it. The country list opens it any
  // time ('later').
  const countedVisits = useMemo(() => map.visits.filter((v) => countsAsVisited(v.status)).length, [map.visits]);
  const askCountries = canManage && settings.countriesAsked !== true && countedVisits <= QUICK_FILL_MAX_VISITS;
  const [quickFill, setQuickFill] = useState(null); // 'first' | 'later' | null
  const [quickFillChecked, setQuickFillChecked] = useState(false);
  useEffect(() => {
    if (!dataReady || !welcomeChecked || welcomeOpen || quickFillChecked) return;
    let shown = !askCountries;
    if (!shown) {
      try {
        shown = sessionStorage.getItem(QUICK_FILL_SHOWN_KEY) === '1';
        if (!shown) sessionStorage.setItem(QUICK_FILL_SHOWN_KEY, '1');
      } catch {
        // Storage blocked: the setting alone keeps it to once
      }
    }
    if (shown) {
      setQuickFillChecked(true);
      return;
    }
    QuickFillDialog.preload().then(
      () => {
        setQuickFill('first');
        onChangeSetting('countriesAsked', true);
        setQuickFillChecked(true);
      },
      () => setQuickFillChecked(true),
    );
  }, [dataReady, welcomeChecked, welcomeOpen, askCountries, quickFillChecked, onChangeSetting]);

  // The celebration (CelebrationDialog; 24 Nov 2026, the user's wish): stars, the model and the
  // passport's stamp, when the viewer's own tick or confirmed photo stamps a landmark for the
  // first time, or they mark a country visited or lived in from its ticket, the country list or
  // "Where have you been?" (22 Dec 2026, the user's wish: one for each country it adds). Not
  // while `showCelebrations` is off. They queue (24 Nov 2026, the user's wish): a tick that marks
  // a new country plays the landmark's, then the country's once it's closed. Here, above the
  // tips, which wait for them; `celebrate` is further down.
  const celebrationsWanted = settings.showCelebrations !== false;
  // Each with its own number, so the next one opens afresh
  const [celebrations, setCelebrations] = useState([]);
  const celebrationCount = useRef(0);
  const celebration = celebrations[0]?.value ?? null;

  // The tips (MapTipsDialog; 17 Nov 2026, the user's wish), once the loading screen lifts:
  // once a visit, on whichever map opens first, while the viewer's `showTips` is on. Its box
  // turns the setting off without closing it. After "Where have you been?" when that opens,
  // and the celebrations of what it added (22 Dec 2026), and once the cookie pop-up is
  // answered, which would otherwise cover them on a phone (26 Nov 2026, the audit).
  const tipsWanted = settings.showTips !== false;
  const [tipsOpen, setTipsOpen] = useState(false);
  // Whether the tips have had their turn (shown, or not to show), for the Christmas pop-up below
  const [tipsSettled, setTipsSettled] = useState(false);
  useEffect(() => {
    if (!dataReady || !quickFillChecked || quickFill || celebration || !cookiesAnswered) return;
    if (!tipsWanted) {
      setTipsSettled(true);
      return;
    }
    try {
      if (sessionStorage.getItem(TIPS_SHOWN_KEY) === '1') {
        setTipsSettled(true);
        return;
      }
      sessionStorage.setItem(TIPS_SHOWN_KEY, '1');
    } catch {
      // Storage blocked: they show on each map opened instead
    }
    MapTipsDialog.preload()
      .then(
        () => setTipsOpen(true),
        () => {},
      )
      .finally(() => setTipsSettled(true));
  }, [dataReady, tipsWanted, quickFillChecked, quickFill, celebration, cookiesAnswered]);

  // "Try the Christmas theme" (ChristmasInviteDialog; 3 Dec 2026, the user's wish: a pop-up from
  // 1 December with a picture of the snowy map): in December, for the owner, a co-owner or (since
  // 2 Jan 2027, when its editors could choose the map's style) an editor, on a map not already
  // Christmassy, once a season (the viewer's setting `christmasAsked`, the year, set as it opens),
  // after the cookie pop-up, "Where have you been?" and the tips
  const christmasYear = canEdit && setSeasonStyle && !christmas ? christmasInviteYear(localDay()) : null;
  const askChristmas = christmasYear !== null && settings.christmasAsked !== christmasYear;
  const [christmasInvite, setChristmasInvite] = useState(false);
  useEffect(() => {
    if (!askChristmas || !tipsSettled || tipsOpen || quickFill || christmasInvite) return;
    ChristmasInviteDialog.preload().then(
      () => {
        setChristmasInvite(true);
        onChangeSetting('christmasAsked', christmasYear);
      },
      () => {},
    );
  }, [askChristmas, tipsSettled, tipsOpen, quickFill, christmasInvite, christmasYear, onChangeSetting]);

  // The looks back at a year of travel (YearRecapDialog; 8 Dec 2026, the user's wish: "New year
  // pop up. Review of your last years travel and stats. With a optional slide show. Same thing
  // for users birthdays.... and both will need a toggle for on and off"): in January last year's,
  // and on your birthday (your own traveller's on the map) and the six days after it the year
  // since the last one (utils/recap/lookBacks.js), while its switch is on (Settings, "Looking
  // back"), once a year each (the settings `newYearReviewShown` and `birthdayReviewShown`, set as
  // it opens) and one a visit, for anyone signed in on the map (never a share link), only when
  // the map has something in those days, after the cookie pop-up, "Where have you been?", the
  // tips and the Christmas pop-up
  const ownBirthDate = ownTraveller(map, userId)?.birthDate ?? null;
  const ownName = ownTraveller(map, userId)?.name ?? null;
  const lookBack = useMemo(
    () =>
      signedIn && !shareCode
        ? lookBackDue({
            day: localDay(),
            settings: {
              showNewYearReview: settings.showNewYearReview,
              newYearReviewShown: settings.newYearReviewShown,
              showBirthdayReview: settings.showBirthdayReview,
              birthdayReviewShown: settings.birthdayReviewShown,
            },
            traveller: ownBirthDate ? { birthDate: ownBirthDate, name: ownName } : null,
          })
        : null,
    [
      signedIn,
      shareCode,
      settings.showNewYearReview,
      settings.newYearReviewShown,
      settings.showBirthdayReview,
      settings.birthdayReviewShown,
      ownBirthDate,
      ownName,
    ],
  );
  const [lookBackOpen, setLookBackOpen] = useState(null);
  const [lookBackChecked, setLookBackChecked] = useState(false);
  const leftMapRef = useRef(false);
  useEffect(() => {
    leftMapRef.current = false;
    return () => {
      leftMapRef.current = true;
    };
  }, []);
  useEffect(() => {
    if (!lookBack || lookBackChecked || !tipsSettled || tipsOpen || quickFill || askChristmas || christmasInvite) return;
    setLookBackChecked(true);
    try {
      if (sessionStorage.getItem(LOOK_BACK_SHOWN_KEY) === '1') return;
    } catch {
      // Storage blocked: the settings alone keep each to once a year
    }
    const recap = lookBack.kind === 'newYear' ? loadYearRecap(map.id, lookBack.year) : loadRangeRecap(map.id, lookBack.from, lookBack.to);
    Promise.all([recap, YearRecapDialog.preload()]).then(
      ([found]) => {
        if (leftMapRef.current || !recapHasAnything(found)) return;
        try {
          sessionStorage.setItem(LOOK_BACK_SHOWN_KEY, '1');
        } catch {
          // Storage blocked: once a year all the same
        }
        setLookBackOpen(lookBack);
        onChangeSetting(shownSettingFor(lookBack), lookBack.shownYear);
      },
      () => {},
    );
  }, [lookBack, lookBackChecked, tipsSettled, tipsOpen, quickFill, askChristmas, christmasInvite, map.id, onChangeSetting]);
  const wantToGo = useMemo(() => map.visits.filter((v) => v.status === 'WANT_TO_GO').map((v) => v.countryCode), [map.visits]);
  const openBadges = useCallback(() => {
    dismissNews();
    dispatch({ type: 'open', panel: 'badges' });
  }, [dismissNews]);
  // The pop-up's news as a picture to post: it goes, and the dialog keeps what it said
  const shareAward = useCallback(
    (news) => {
      setAwardShare(news);
      dismissNews();
    },
    [dismissNews],
  );

  const visitsByCode = useMemo(() => Object.fromEntries(map.visits.map((v) => [v.countryCode, v.status])), [map.visits]);
  // The visits as they stand, for the celebration's handlers (below) to read
  const visitsRef = useRef(visitsByCode);
  // ...and the rows themselves, for the country list's status stamps (their dates)
  const visitRowsRef = useRef(map.visits);
  useEffect(() => {
    visitsRef.current = visitsByCode;
    visitRowsRef.current = map.visits;
  }, [visitsByCode, map.visits]);
  const visitFor = (code) => map.visits.find((v) => v.countryCode === code) || null;
  // The map's own trips: what a photo or a moment can be on (not the group trips added from other maps)
  const ownTrips = useMemo(() => trips.filter((t) => !t.linked), [trips]);
  // The trips that went to the country whose own map is open, each with its first photo there,
  // shown beside that map on wide screens (15 Dec 2026, the user's wish; utils/map/countryMapTrips.js).
  // The folders are kept from the loading screen (preloadPhotoGroups), so nothing waits.
  const countryGroups = usePhotoGroups({ ...photoSource, version: photosVersion, enabled: Boolean(ui.countryMap) });
  const tripsOnCountryMap = useMemo(() => countryMapTrips(ui.countryMap, trips, countryGroups.groups), [ui.countryMap, trips, countryGroups.groups]);
  // Travel offers (docs/API.md, "Travel offers"): a card every `adEvery` photos in the
  // country galleries and one at the end of a slideshow (null: none for this viewer), chosen
  // first for the soonest planned trip's destination. (A client-only page: today is read here.)
  const adEvery = map.ads?.every ?? null;
  const nextTrip = useMemo(() => nextPlannedTrip(trips, todayString()), [trips]);
  const offerProps = { adEvery, nextTrip, canFetchTrips: !shareCode, mapKey: `map:${map.id}` };
  // What the slideshow playing is of: the album's search, a country or the whole map
  const slideshowName = ui.slideshow
    ? ui.slideshow.search
      ? ui.slideshow.search.title
      : ui.slideshow.country
        ? COUNTRY_BY_CODE[ui.slideshow.country]?.name || ui.slideshow.country
        : map.name
    : '';
  // Planned trips on the map (utils/trips/plannedTrips.js; 22 Nov 2026, the user's wish): the
  // places they go to, outlined unless already visited, and listed on their tickets. Never
  // through a share link, which would tell anyone with it when the map's people are away.
  const plannedByPlace = useMemo(
    () => (shareCode ? NO_PLANNED : plannedTripsByPlace(trips, Boolean(map.splitUk))),
    [shareCode, trips, map.splitUk],
  );
  const plannedCodes = useMemo(() => plannedOutlineCodes(plannedByPlace, visitsByCode), [plannedByPlace, visitsByCode]);
  const planTrip = useCallback((code) => dispatch({ type: 'planTrip', code }), []);

  // my_planet's Detailed map type: names and lines at every zoom. The landmark pins follow
  // their own setting on either type (17 Nov 2026): when zoomed in (re-renders this page
  // only when the zoom crosses that line, not on every move), always, only the passport's
  // stamped ones, or off; the landmarks are fetched only when some can show
  const detailed = settings.mapType === 'detailed';
  const pinMode = settings.landmarkPins;
  const landmarkZoom = useViewportZoom(viewport, atLandmarkZoom);
  const { landmarks } = useLandmarks(null, {
    enabled: pinMode === 'always' || pinMode === 'stamped' || (pinMode === 'zoomed' && landmarkZoom),
  });
  // The passport's stamped landmarks: their pins are gold (the map's own reply, so a
  // confirmed landmark shows once the map refreshes after the photo's change)
  const stampedIds = map.stampedLandmarkIds;
  const photoStamped = useMemo(() => new Set(stampedIds || []), [stampedIds]);
  // The landmarks ticked "been here" (docs/API.md "Collecting"), and the marks the panels'
  // checklists read (an editor ticks; useLandmarkMarks)
  const tickedIds = map.tickedLandmarkIds;
  const tickedLandmarks = useMemo(() => new Set(tickedIds || []), [tickedIds]);
  // A tick stamps the passport too (23 Nov 2026, the user's decision): both pins are gold
  const stampedLandmarks = useMemo(() => new Set([...photoStamped, ...tickedLandmarks]), [photoStamped, tickedLandmarks]);
  const setLandmarkBeen = canChange ? actions?.setLandmarkBeen : null;

  // "Make your own map" for someone signed out on a share link (docs/API.md "Where sign-ups
  // come from"; 10 Dec 2026, job 3): a tag in the notes column, and a card from the foot once
  // they've opened three countries, spent a minute on the map, or seen a slideshow's end
  const inviteVisitor = Boolean(shareCode) && !currentUser;
  const {
    due: inviteDue,
    countryOpened: inviteCountryOpened,
    slideshowEnded: inviteSlideshowEnded,
    close: closeInvite,
  } = useSignUpInvite({ enabled: inviteVisitor, ready: dataReady });
  useEffect(() => {
    if (ui.panel === 'country' && ui.selectedCode) inviteCountryOpened(ui.selectedCode);
  }, [ui.panel, ui.selectedCode, inviteCountryOpened]);
  // A small place's detailed outline as its ticket opens, ready for its celebration (17 Dec
  // 2026: most are under 10 KB): marking it from there then opens the celebration at once
  useEffect(() => {
    if (ui.panel === 'country' && ui.selectedCode && canChange && celebrationsWanted) preloadOutlineDetail(ui.selectedCode);
  }, [ui.panel, ui.selectedCode, canChange, celebrationsWanted]);
  // The celebration (its state is above, with the tips). What was stamped and visited before a
  // change is read from refs, so the handlers keep their identity. -> a promise, settled once
  // they're queued
  const celebrate = useCallback(
    (...next) => {
      if (!celebrationsWanted || !next.length) return Promise.resolve();
      // The landmarks too (its name, stamp and "Been to 6 of 58"), so it opens at its size
      // (25 Nov 2026, the user's report: it grew a little as it opened), and a small place's
      // detailed outline (17 Dec 2026, the user's report: Bali was a jagged polygon), so it
      // opens with it: waited for up to OUTLINE_WAIT_MS, after which it's drawn when here
      const outlines = Promise.all(next.map(celebrationOutlineCode).filter(Boolean).map(preloadOutlineDetail));
      return Promise.all([CelebrationDialog.preload(), preloadLandmarks(), Promise.race([outlines, wait(OUTLINE_WAIT_MS)])]).then(
        () => setCelebrations((queue) => [...queue, ...next.map((value) => ({ id: (celebrationCount.current += 1), value }))]),
        () => {},
      );
    },
    [celebrationsWanted],
  );
  const closeCelebration = useCallback(() => setCelebrations((queue) => queue.slice(1)), []);
  // A country a tick marked visited (24 Nov 2026, the user's wish): dated and tied as one marked
  // by hand; set below, once those exist
  const newPlaceMarkedRef = useRef(async () => null);
  const stampedRef = useRef(stampedLandmarks);
  useEffect(() => {
    stampedRef.current = stampedLandmarks;
  }, [stampedLandmarks]);

  // A place completed (15 Dec 2026, the user's wish: "after completing all the items from a
  // country to visit ... another animation after the first animation saying you completed a
  // country. well done. share"): when a first stamp leaves none of its place's landmarks
  // unstamped (`stampedBefore`, those stamped before it), its own celebration, after the
  // landmark's. The place as the passport and the badges count it: a UK landmark's nation on a
  // map that splits the UK. Nothing when the landmarks can't be read.
  const splitUkMap = Boolean(map.splitUk);
  const completionAfter = useCallback(
    async (landmarkId, stampedBefore) => {
      try {
        const { all, inPlace } = await loadLandmarks();
        const landmark = all.find((l) => l.id === landmarkId);
        const place = landmark ? landmarkPlace(landmark, splitUkMap) : null;
        const placeLandmarks = place ? inPlace(place) : [];
        return completesPlace(landmarkId, placeLandmarks, stampedBefore) ? [{ kind: 'complete', code: place, total: placeLandmarks.length }] : [];
      } catch {
        return [];
      }
    },
    [splitUkMap],
  );

  // A tick can earn a landmark badge or reach a goal: ask, as a visit change does. `modelId`:
  // ticked on a landmark model's card (a country's own map), whose model the celebration shows
  const toggleLandmark = useMemo(
    () =>
      setLandmarkBeen
        ? async (landmarkId, been, { modelId = null } = {}) => {
            const stampedBefore = stampedRef.current;
            const firstStamp = been && celebratesStamp(landmarkId, stampedBefore);
            const visitsBefore = visitsRef.current || {};
            const answer = await setLandmarkBeen(landmarkId, been);
            checkAchievements();
            if (firstStamp) {
              // The tick marks its place visited too (docs/API.md "Collecting"): a new one is tied to
              // the place before it (never dated by itself), and celebrated after the landmark;
              // then the place completed, when it is
              const place = answer?.countryCode;
              const newPlace = place && !countsAsVisited(visitsBefore[place]) ? place : null;
              const firstVisitedOn = newPlace ? await newPlaceMarkedRef.current(newPlace) : null;
              const completed = await completionAfter(landmarkId, stampedBefore);
              celebrate(
                { kind: 'landmark', landmarkId, stampedOn: todayDay(), photoUrl: null, newPlace, modelId },
                ...(newPlace ? [{ kind: 'country', code: newPlace, status: 'VISITED', firstVisitedOn }] : []),
                ...completed,
              );
            }
            return answer;
          }
        : null,
    [setLandmarkBeen, checkAchievements, celebrate, completionAfter],
  );
  // A photo's landmark confirmed (or added by hand) in the photo viewer: its first stamp is
  // celebrated with that photo, dated as the passport dates it (when it was taken), then the
  // place completed, when it is
  const photoStampedLandmark = useCallback(
    (landmarkId, photo) => {
      const stampedBefore = stampedRef.current;
      if (!celebratesStamp(landmarkId, stampedBefore)) return;
      const taken = typeof photo?.takenAt === 'string' ? photo.takenAt.slice(0, 10) : null;
      const stamp = { kind: 'landmark', landmarkId, stampedOn: taken || todayDay(), photoUrl: photo?.thumbUrl || null, newPlace: null };
      completionAfter(landmarkId, stampedBefore).then((completed) => celebrate(stamp, ...completed));
    },
    [celebrate, completionAfter],
  );
  // Life's One Shots: a tick or a change saved (a country given is marked visited on the server,
  // so the map is read again), the badges asked again, and a first tick celebrated
  const { save: saveOneShotOnMap, remove: removeOneShotOnMap } = oneShots;
  const refreshAfterTick = actions?.refresh;
  const saveOneShot = useCallback(
    async (itemKey, body) => {
      const answer = await saveOneShotOnMap(itemKey, body);
      checkAchievements();
      if (answer?.countryCode) refreshAfterTick?.();
      if (answer?.created) {
        const tick = answer.oneShot || {};
        // Your own photo of it on the celebration, its display copy (26 Nov 2026)
        const photoUrl = tick.photo?.displayUrl || tick.photo?.thumbUrl || null;
        celebrate({ kind: 'oneShot', itemKey, seenOn: tick.seenOn || null, datePrecision: tick.datePrecision || null, countryCode: tick.countryCode || null, photoUrl });
      }
      return answer;
    },
    [saveOneShotOnMap, checkAchievements, refreshAfterTick, celebrate],
  );
  const removeOneShot = useCallback(
    async (itemKey) => {
      await removeOneShotOnMap(itemKey);
      checkAchievements();
    },
    [removeOneShotOnMap, checkAchievements],
  );
  // A country's ticket opens the panel at one item
  const [oneShotFocus, setOneShotFocus] = useState(null);
  const openOneShot = useCallback((itemKey) => {
    setOneShotFocus(itemKey);
    dispatch({ type: 'open', panel: 'oneShots' });
  }, []);
  const oneShotsHere = useMemo(() => ({ oneShots: oneShots.oneShots, open: openOneShot }), [oneShots.oneShots, openOneShot]);

  // Each tick's day too, and an editor's way to set it (2 Jan 2027, the user: ticks get a date so
  // the year in travel counts them; the landmark card's "When?")
  const tickedDates = map.tickedLandmarkDates;
  const setLandmarkDay = canChange ? actions?.setLandmarkDay : null;
  const landmarkMarks = useMemo(
    () => ({
      stamped: photoStamped,
      ticked: tickedLandmarks,
      beenOn: tickedDates || {},
      onToggle: toggleLandmark,
      onSetBeenOn: setLandmarkDay || null,
      onPhotoStamped: canChange ? photoStampedLandmark : null,
    }),
    [photoStamped, tickedLandmarks, tickedDates, toggleLandmark, setLandmarkDay, canChange, photoStampedLandmark],
  );

  // The capital cities checklist (docs/API.md "Capital cities"; 10 Dec 2026, job 19): a tick
  // marks its place visited, so a new place is tied to the place before it and celebrated (never
  // dated by itself), as a landmark's tick does; the badges are asked again
  const setCapitalBeen = canChange ? actions?.setCapitalBeen : null;
  const toggleCapital = useMemo(
    () =>
      setCapitalBeen
        ? async (capitalKey, been, options) => {
            const visitsBefore = visitsRef.current || {};
            const answer = await setCapitalBeen(capitalKey, been, options);
            checkAchievements();
            const place = been ? answer?.countryCode : null;
            if (place && !countsAsVisited(visitsBefore[place])) {
              const firstVisitedOn = await newPlaceMarkedRef.current(place);
              celebrate({ kind: 'country', code: place, status: 'VISITED', firstVisitedOn });
            }
            return answer;
          }
        : null,
    [setCapitalBeen, checkAchievements, celebrate],
  );
  const tickedCapitalKeys = map.tickedCapitalKeys;
  const capitalMarks = useMemo(() => ({ ticked: new Set(tickedCapitalKeys || []), onToggle: toggleCapital }), [tickedCapitalKeys, toggleCapital]);

  // Photos with no country: no country panel shows them, so they get their own list, for the
  // map's editors alone, who give them one (21 Dec 2026, the user's wish: a visitor has no use
  // for them), so nothing's fetched for anyone else
  const unplacedFilters = useMemo(() => ({ ...photoSource, ...UNPLACED_PHOTOS }), [photoSource]);
  const unplaced = usePhotoPage({ ...unplacedFilters, enabled: canEdit });
  const openUnplacedPhoto = useCallback(
    (photo) => dispatch({ type: 'openPhoto', photo, list: { filters: unplacedFilters } }),
    [unplacedFilters],
  );
  const unplacedCount = unplaced.photos.length;
  const unplacedMore = Boolean(unplaced.nextCursor);
  // The album opened on its "Unplaced photos", kept as its view for the visit as any view chosen
  // there is (2 Jan 2027, the browser test run's finding 16: the upload's note names them, and the
  // statistics' "Unplaced (N)" opens them there too, the user's choice, in place of the Unplaced
  // photos panel, which nothing opens now)
  const showUnplacedInAlbum = useCallback(() => {
    keepAlbumView(UNPLACED_VIEW);
    dispatch({ type: 'open', panel: 'photos' });
  }, []);

  // An upload, edit or delete: the photo lists, and the map itself, as a photo can add a
  // PHOTO visit (or turn a "want to go" country visited) and changes the stats
  const { reload: reloadUnplaced } = unplaced;
  const refreshMap = actions?.refresh;
  // A moment added, changed or deleted (a country's ticket, the bucket list): the map read again
  // (its moment pins and counts), and the timeline's kept moments fetched again behind it, so it
  // opens up to date (17 Dec 2026)
  const momentsChanged = useCallback(() => {
    refreshMap?.();
    refreshMomentPage({ ...photoSource, ...TIMELINE_MOMENTS });
  }, [refreshMap, photoSource]);
  const photosChanged = useCallback(() => {
    setPhotosVersion((v) => v + 1);
    reloadUnplaced();
    refreshMap?.();
  }, [reloadUnplaced, refreshMap]);
  // A country map's pins changed (one saved or deleted in the pin panel): its pins reload
  const [pinsVersion, setPinsVersion] = useState(0);
  const pinsChanged = useCallback(() => setPinsVersion((v) => v + 1), []);
  // The world map goes, so no pointer leaves its country: the hover postcard is cleared, or
  // it showed again on the way back (19 Nov 2026, the audit)
  const openCountryMap = useCallback(
    (code) => {
      hoverCountry(null);
      dispatch({ type: 'openCountryMap', code });
    },
    [hoverCountry],
  );
  // Back from a country's map, focus goes to the world map: the "Open country" button that
  // opened it went with its ticket, and focus was left on the page (19 Nov 2026, the audit)
  const backToWorldRef = useRef(false);
  const closeCountryMap = useCallback(() => {
    backToWorldRef.current = true;
    dispatch({ type: 'closeCountryMap' });
  }, []);
  useEffect(() => {
    if (ui.countryMap || !backToWorldRef.current) return;
    backToWorldRef.current = false;
    document.querySelector('#main-content svg[role="application"]')?.focus({ preventScroll: true });
  }, [ui.countryMap]);
  // A photo changed in the viewer (a landmark confirmed, a country given): it may have
  // earned something. Uploads ask once their batch is done (onBatchDone), not per photo.
  const photoEdited = useCallback(() => {
    photosChanged();
    checkAchievements();
  }, [photosChanged, checkAchievements]);
  // The upload panel's batch done: badges and goals asked once, and each place its photos made
  // visited celebrated, dated by its earliest photo of the batch as the server dated it (22 Dec
  // 2026, the user's wish: as the photo scan, a country's ticket and the country list celebrate a
  // new country)
  const uploadBatchDone = useCallback(
    (newPlaces = []) => {
      checkAchievements();
      celebrate(...newPlaces.map(({ code, firstVisitedOn }) => ({ kind: 'country', code, status: 'VISITED', firstVisitedOn: firstVisitedOn || null })));
    },
    [checkAchievements, celebrate],
  );

  const selectCountry = useCallback((code) => dispatch({ type: 'selectCountry', code }), []);
  const showCountry = useCallback(
    (code) => {
      const country = COUNTRY_BY_CODE[code];
      if (country) viewport.focusOn(country.pinX, country.pinY, 500);
      dispatch({ type: 'selectCountry', code });
    },
    [viewport],
  );
  // `list`: the gallery it was opened from ({ filters } of a usePhotoPage list, or { photos })
  const openPhoto = useCallback((photo, list) => dispatch({ type: 'openPhoto', photo, list }), []);
  const close = useCallback(() => dispatch({ type: 'close' }), []);
  // A visit changed by hand: then see whether it earned a badge or met a goal
  const changeVisit = actions?.setVisit;
  // A string from the place visited just before a newly visited one (24 Nov 2026, the user's
  // wish: "always from country to country in order of visit"), while the viewer shows the strings
  // and may tie them (an editor, verified); one the map has already isn't tied twice, and a
  // failure leaves it to be tied by hand
  const autoTie = canChange && settings.showStrings !== false ? (actions?.tieString ?? null) : null;
  const stringsRef = useRef(map.strings);
  useEffect(() => {
    stringsRef.current = map.strings;
  }, [map.strings]);
  const tieToPrevious = useCallback(
    (code, status, firstVisitedOn) => {
      if (!autoTie) return;
      const now = { countryCode: code, status, firstVisitedOn: firstVisitedOn || null, markedAt: new Date().toISOString() };
      const previous = previousVisitedPlace([...visitRowsRef.current.filter((v) => v.countryCode !== code), now], code);
      if (!previous || hasString(stringsRef.current, previous, code, 'VISITED')) return;
      autoTie(previous, code, 'VISITED').catch(() => {});
    },
    [autoTie],
  );
  // The planned strings the same way (25 Nov 2026, the user's wish): a place newly marked "want to
  // go" is tied to the one marked before it, in the order they were marked, while the viewer shows
  // the planned strings
  const autoTiePlanned = canChange && settings.showPlannedStrings !== false ? (actions?.tieString ?? null) : null;
  const tieToPreviousPlanned = useCallback(
    (code) => {
      if (!autoTiePlanned) return;
      const now = { countryCode: code, status: 'WANT_TO_GO', markedAt: new Date().toISOString() };
      const previous = previousPlannedPlace([...visitRowsRef.current.filter((v) => v.countryCode !== code), now], code);
      if (!previous || hasString(stringsRef.current, previous, code, 'PLANNED')) return;
      autoTiePlanned(previous, code, 'PLANNED').catch(() => {});
    },
    [autoTiePlanned],
  );
  // A country marked visited or lived in from its ticket (CountryPanel's own status control) or
  // the country list: celebrated, and tied to the place visited before it; one newly wanted is
  // tied to the place wanted before it with a planned string
  const visitMarked = useCallback(
    (code, before, status, firstVisitedOn) => {
      if (status === 'WANT_TO_GO' && before !== 'WANT_TO_GO') tieToPreviousPlanned(code);
      if (!celebratesVisit(before, status)) return;
      celebrate({ kind: 'country', code, status, firstVisitedOn: firstVisitedOn || null });
      tieToPrevious(code, status, firstVisitedOn);
    },
    [celebrate, tieToPrevious, tieToPreviousPlanned],
  );
  const setVisit = useMemo(
    () =>
      changeVisit
        ? async (...args) => {
            const answer = await changeVisit(...args);
            checkAchievements();
            return answer;
          }
        : undefined,
    [changeVisit, checkAchievements],
  );
  // A country a landmark's or a capital's tick marked visited: tied to the place visited before
  // it, as one marked by hand, and never dated by itself (14 Dec 2026, the user's wish; from 24 Nov
  // it was dated today). -> its first visit, a date it already had, else null
  useEffect(() => {
    newPlaceMarkedRef.current = async (code) => {
      const firstVisitedOn = visitRowsRef.current.find((v) => v.countryCode === code)?.firstVisitedOn || null;
      tieToPrevious(code, 'VISITED', firstVisitedOn);
      return firstVisitedOn;
    };
  }, [tieToPrevious]);
  // The country list's status stamps: a place newly visited or lived in is celebrated as from its
  // ticket once saved (24 Nov 2026, the user's wish: it gets its passport page too), and never
  // dated by itself (14 Dec 2026, the user's wish), as on its ticket. Stable, so the list's
  // memoised rows don't re-render for it
  const setVisitFromList = useMemo(
    () =>
      setVisit
        ? async (code, status, dated) => {
            const visit = visitRowsRef.current.find((v) => v.countryCode === code) || null;
            // `dated`: a bucket list tick's own day (firstVisitOfTick), for a place with no date yet
            const tickDay = status && dated && !visit?.firstVisitedOn ? dated : null;
            const answer = await setVisit(code, status, tickDay ? { firstVisitedOn: tickDay } : undefined);
            visitMarked(code, visit?.status ?? null, status, tickDay || visit?.firstVisitedOn || null);
            return answer;
          }
        : undefined,
    [setVisit, visitMarked],
  );
  // The bucket list (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): a tick is
  // celebrated (its photo, how far the list is, and "Share a picture"), then the country it was
  // in is marked if its form said so (dated by the tick's day, else as from the country list;
  // tied and celebrated as from it), the map read again (its moment pins and counts) and the badges asked again
  const bucketTicked = useCallback(
    async (answer, mark) => {
      const item = answer?.item;
      if (item) {
        const photo = (item.moment?.photos || []).find((p) => p.kind !== 'VIDEO') || null;
        celebrate({
          kind: 'bucket',
          itemId: item.id,
          title: item.title,
          countryCode: item.moment?.countryCode || item.countryCode || null,
          // Its landmark, for its model (21 Dec 2026, the user's wish: only what's its own): the
          // tick's, else the item's (ticked from another country, a mountain seen across a border)
          landmarkId: item.moment?.landmark?.id || item.landmark?.id || null,
          photoUrl: photo?.displayUrl || photo?.thumbUrl || null,
          progress: answer.progress,
          item,
        });
      }
      if (mark && setVisitFromList) await setVisitFromList(mark.code, mark.status, firstVisitOfTick(answer?.moment)).catch(() => {});
      momentsChanged();
      checkAchievements();
    },
    [celebrate, setVisitFromList, momentsChanged, checkAchievements],
  );
  const bucketChanged = useCallback(() => {
    momentsChanged();
    checkAchievements();
  }, [momentsChanged, checkAchievements]);
  // "I ticked something off my bucket list" as a picture to post (the user's wish)
  const shareBucket = useCallback((item, progress) => setShareCard(bucketCardOptions(item, progress, map)), [map]);
  // A trip's picture: its stops fetched first (GET /trips/:tripId) for the route designs' legs and
  // days (22 Dec 2026); without them (an error) the trip as the map knows it. One at a time.
  const sharingTripRef = useRef(null);
  const shareTrip = useCallback(
    async (trip) => {
      if (sharingTripRef.current) return;
      sharingTripRef.current = trip.id;
      const fresh = await getTrip(trip.id)
        .then((reply) => reply.trip ?? null)
        .catch(() => null);
      sharingTripRef.current = null;
      setShareCard(tripCardOptions({ ...trip, ...(fresh ? { stops: fresh.stops, startDate: fresh.startDate ?? trip.startDate, endDate: fresh.endDate ?? trip.endDate } : {}) }, map, design));
    },
    [map, design],
  );
  // A state's change on a country's map moved the map's visits: the world map and the badges
  // catch up (19 Nov 2026, the audit: badges were never checked after one). Each place it brought
  // that's newly visited or lived in (the country, and first a region: Hawaii) is celebrated (27
  // Nov 2026, the user's report: "I clicked visited Iowa ... The country visited animation did not
  // play"), never dated by itself (14 Dec 2026, the user's wish), as one marked by hand; the first is
  // tied to the place visited before it, as a region marked from its ticket is (its country comes untied)
  const stateVisitsChanged = useCallback(
    async (implied = []) => {
      const before = visitsRef.current || {};
      const fresh = (implied || []).filter((v) => v?.countryCode && celebratesVisit(before[v.countryCode] ?? null, v.status));
      const marked = [];
      for (const v of fresh) {
        const firstVisitedOn = v.firstVisitedOn || null;
        if (!marked.length) tieToPrevious(v.countryCode, v.status, firstVisitedOn);
        marked.push({ kind: 'country', code: v.countryCode, status: v.status, firstVisitedOn });
      }
      refreshMap?.();
      checkAchievements();
      if (marked.length) celebrate(...marked);
    },
    [tieToPrevious, refreshMap, checkAchievements, celebrate],
  );
  // "Where have you been?" saved (QuickFillDialog `onSaved`): the map read again and the badges
  // asked again, and each country it newly marked visited or lived in celebrated in turn, in the
  // order ticked (22 Dec 2026, the user's wish: "i need the celebration animations to play for
  // each country"), undated as from the country list. Queued before the dialog closes, so the
  // tips (and the pop-ups after them) wait until the last is closed.
  const quickFillSaved = useCallback(
    async (added, ticked = []) => {
      const before = visitsRef.current || {};
      const marked = ticked
        .filter(({ code, status }) => celebratesVisit(before[code] ?? null, status))
        .map(({ code, status }) => ({
          kind: 'country',
          code,
          status,
          firstVisitedOn: visitRowsRef.current.find((v) => v.countryCode === code)?.firstVisitedOn || null,
        }));
      await Promise.all([refreshMap?.(), celebrate(...marked)]);
      checkAchievements();
    },
    [refreshMap, celebrate, checkAchievements],
  );

  // A tool from the toolbar or the phone's menu: whatever was open closes (uiReducer 'tool'),
  // string mode too. 'tips' (Settings' "Show the tips", 24 Nov 2026) opens the tips, or shuts them.
  const handleToggle = useCallback(
    (panel) => {
      // Settings never opens for a visitor, whatever asks (2 Jan 2027, the browser test run's
      // finding 40; the panel's render checks too)
      if (panel === 'settings' && visitor) return;
      setStringMode(null);
      setOneShotFocus(null);
      dispatch({ type: 'tool', panel });
      setTipsOpen((open) => panel === 'tips' && !open);
    },
    [visitor],
  );

  // String mode: the first country pressed starts a string, the second ties it (and the next
  // starts afresh); a press on a string takes it off
  const tieString = actions?.tieString;
  const untieString = actions?.untieString;
  // Each place's turn in the order travelled, worked out once per change to the map's places, not
  // per string, so the map's strings and what string mode says read as the Strings list does
  // (2 Jan 2027, the browser test run's finding 10: they read in the server's code order, as
  // "Antarctica to Kosovo" for Antarctica marked after Kosovo); what's untied stays as stored
  const stringRanks = useMemo(() => travelRanks(map.visits, { splitUk: Boolean(map.splitUk) }), [map.visits, map.splitUk]);
  const pickStringEnd = useCallback(
    (code) => {
      const start = stringMode?.start;
      const kind = stringMode?.kind ?? 'VISITED';
      if (!start) return setStringMode({ kind, start: code, message: '', error: false });
      if (start === code) return setStringMode({ kind, start: null, message: `${COUNTRY_BY_CODE[code]?.name ?? code} let go.`, error: false });
      setStringMode({ kind, start: null, message: 'Tying…', error: false });
      return tieString(start, code, kind).then(
        (string) =>
          setStringMode((mode) => (mode ? { ...mode, message: `Tied ${stringLabel(travelEnds(string, stringRanks))}.`, error: false } : mode)),
        (err) => setStringMode((mode) => (mode ? { ...mode, message: err?.friendlyMessage || 'That string didn’t tie. Please try again.', error: true } : mode)),
      );
    },
    [stringMode, tieString, stringRanks],
  );
  const removeString = useCallback(
    (string) =>
      untieString(string).then(
        () => setStringMode((mode) => (mode ? { ...mode, message: 'String taken off.', error: false } : mode)),
        (err) => setStringMode((mode) => (mode ? { ...mode, message: err?.friendlyMessage || 'That string didn’t come off. Please try again.', error: true } : mode)),
      ),
    [untieString],
  );
  const endStringMode = useCallback(() => setStringMode(null), []);
  // The strings drawn: each kind unless the viewer hid it, and always the kind being tied
  const showVisitedStrings = stringMode?.kind === 'VISITED' || settings.showStrings !== false;
  const showPlannedStrings = stringMode?.kind === 'PLANNED' || settings.showPlannedStrings !== false;
  const shownStrings = useMemo(
    () => (map.strings || []).filter((string) => (stringKindOf(string) === 'PLANNED' ? showPlannedStrings : showVisitedStrings)),
    [map.strings, showVisitedStrings, showPlannedStrings],
  );
  const playCountry = useCallback((code) => dispatch({ type: 'play', country: code }), []);

  // A panel listing photos is open: the viewer is probably next
  const listsPhotos = ui.panel === 'country' || ui.panel === 'photos';
  useEffect(() => {
    if (listsPhotos) PhotoViewer.preload().catch(() => {});
  }, [listsPhotos]);

  // The map's passport, its own address or through the share link: the statistics, the
  // country list, Where to go next and the phone's menu link to it
  const passportHref = shareCode ? sharedPassportPath(shareCode) : mapPassportPath(map.id);

  // The keyboard shortcuts (utils/map/mapShortcuts.js; 13 Dec 2026, the user's idea): single keys,
  // once the map is drawn, while the viewer's setting has them on. A tool's key opens it as its
  // stamp does (and shuts it again); / opens "Go to a country", ? their list
  const shortcutsOn = settings.keyboardShortcuts !== false;
  const canSwitch = Boolean(currentUser) && !shareCode;
  const fullscreen = useFullscreen();
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [goToOpen, setGoToOpen] = useState(false);
  const runShortcut = useCallback(
    (id) => {
      if (id === 'menus') return toggleMenus();
      if (id === 'goTo') return setGoToOpen(true);
      if (id === 'help') return setShortcutsOpen(true);
      if (id === 'passport') return navigate(passportHref);
      if (id === 'fullscreen') return fullscreen.supported ? fullscreen.toggle() : undefined;
      if (id === 'switcher' && !canSwitch) return undefined;
      const tool = MAP_SHORTCUTS.find((shortcut) => shortcut.id === id)?.tool;
      return tool ? handleToggle(tool) : undefined;
    },
    [toggleMenus, navigate, passportHref, fullscreen, canSwitch, handleToggle],
  );
  // The arrows move the map whenever focus is loose and no panel is open (one scrolls with them).
  // Off from the moment / or ? is pressed, not only once its dialog is there: keys typed while its
  // code still loads would otherwise be shortcuts ("fra" going full screen)
  useMapShortcuts({ enabled: shortcutsOn && dataReady && !goToOpen && !shortcutsOpen, canMove: !ui.panel, onShortcut: runShortcut });
  // What this viewer's list leaves out: "Your maps" on a share link, full screen where there's none
  const shortcutsHidden = useMemo(
    () => [...(canSwitch ? [] : ['switcher']), ...(fullscreen.supported ? [] : ['fullscreen'])],
    [canSwitch, fullscreen.supported],
  );
  // A place chosen in "Go to a country": its ticket on the world map, the map moved to it. A
  // country's own map open goes first, without closeCountryMap's focus on the world map, which
  // would take it from the ticket's heading
  const goToPlace = useCallback(
    (code) => {
      setGoToOpen(false);
      setStringMode(null);
      dispatch({ type: 'closeCountryMap' });
      showCountry(code);
    },
    [showCountry],
  );

  const panel = (() => {
    switch (ui.panel) {
      case 'settings':
        // Never a visitor's (2 Jan 2027, finding 40). The map's look (its style, the Christmas map
        // and its swap, the visited look, its design) is its editors' as well as the owner's and
        // co-owners' (2 Jan 2027, the user: "editors and owners should have pretty much the same powers")
        return visitor ? null : (
          <SettingsPanel
            settings={settings}
            onChangeSetting={onChangeSetting}
            map={map}
            mapStyle={styleId}
            onMapStyleChange={canEdit && actions?.setMapStyle ? changeMapStyle : null}
            // The Christmas map, offered in December and January (docs/API.md "Seasonal map styles")
            seasonalStyles={canEdit && setSeasonStyle && isChristmasSeason(localDay()) ? SEASON_STYLES : undefined}
            onChristmasSwap={canEdit ? actions?.setChristmasSwapped : null}
            canEdit={canEdit}
            isOwner={isOwner}
            canManage={canManage}
            locked={mustVerify}
            onMapSaved={actions?.reload}
            onDesignChange={actions?.setDesign}
            designPreview={designPreview}
            onVisitedLookChange={canEdit ? actions?.setVisitedLook : null}
            visitedPreview={visitedPreview}
            // Gone: /map opens your main map, never starting on this one (utils/map/lastMap.js)
            onMapDeleted={() => {
              forgetMapLists();
              forgetLastMap(map.id);
              navigate(MAP_PAGE_URL, { replace: true });
            }}
            // Paying needs no verified address (26 Dec 2026, the user's decision)
            onUpgradePay={isOwner ? () => setPayingForMap('upgrade') : null}
            // The tips, any time (the toolbar's own stamp until 24 Nov 2026, the user's wish)
            onShowTips={() => handleToggle('tips')}
            // The keyboard shortcuts' list, over Settings (13 Dec 2026)
            onShowShortcuts={() => setShortcutsOpen(true)}
            // The strings' colours, from Custom design (18 Dec 2026): closing Strings comes back here
            onOpenStrings={canEdit ? () => dispatch({ type: 'fromList', panel: 'strings' }) : null}
            // Import and download's "Add photos" (closing the upload panel comes back) and "Scan a
            // folder of photos" (22 Dec 2026, the user's wish)
            onAddPhotos={canEdit ? () => dispatch({ type: 'fromList', panel: 'upload' }) : null}
            scanHref={canManage ? scanPath(map.id) : null}
            onClose={close}
          />
        );
      case 'stats':
        return (
          <StatsPanel
            stats={map.stats}
            travellers={map.travellers}
            // Collector's counts: the UN members to go open their tickets (the UK's is England's
            // on a map that splits it, where the UK has none of its own)
            visits={map.visits}
            onOpenCountry={(code) => showCountry(code === 'GB' && map.splitUk ? 'XE' : code)}
            // The capital cities ticked, and their checklist (job 19)
            capitalKeys={map.tickedCapitalKeys || []}
            onOpenCapitals={() => handleToggle('capitals')}
            unplacedCount={unplacedCount}
            unplacedMore={unplacedMore}
            // The map's editors' (21 Dec 2026, the user's wish: no visitor needs it): the album's
            // "Unplaced photos" (2 Jan 2027, the browser test run's finding 16)
            onShowUnplaced={canEdit ? showUnplacedInAlbum : undefined}
            onShowBadges={openBadges}
            // A viewer's words and card name the owner: "Share a picture of Riley’s map" (finding 38)
            whose={whose}
            // Not through a share link: the card is the map of someone who's on it
            onShareCard={shareCode ? undefined : () => setShareCard(mapCardOptions(map, design, { whose }))}
            onPoster={shareCode ? undefined : () => setPoster(mapPosterOptions(map))}
            // A video of the map, its photos or its passport (job 8): never through a share link
            onMakeVideo={shareCode ? undefined : () => setVideoMakerOpen(true)}
            onGuessGame={canEdit ? () => setGuessGameOpen(true) : undefined}
            onFlightLog={shareCode || !currentUser ? undefined : () => setFlightLogOpen(true)}
            compareHref={shareCode ? null : comparePath(map.id)}
            vsHref={shareCode || !currentUser ? null : VS_PAGE_URL}
            onYearRecap={shareCode ? undefined : () => setRecapYear(recapYearFor())}
            collected={landmarkMarks}
            passportHref={passportHref}
            onClose={close}
          />
        );
      case 'oneShots':
        return (
          <OneShotsPanel
            oneShots={oneShots}
            canEdit={canEdit}
            locked={locked}
            travellers={map.travellers}
            photoSource={photoSource}
            // A tick's new photos, uploaded from its dialog (editors who may add photos)
            uploader={
              canChange && !mapLocked
                ? { mapId: map.id, trips: ownTrips, uploadRules, photoCounts: map.photoCounts || null, videoCounts: map.videoCounts || null, isOwner, onUploaded: photosChanged }
                : null
            }
            focusKey={oneShotFocus}
            onSave={saveOneShot}
            onRemove={removeOneShot}
            // A picture of one tick to post, from its dialog: the map's own people, never a share link
            onShare={
              canEdit && !shareCode ? (item, tick, photo) => setShareCard(oneShotCardOptions(item, tick, { photo, ticks: oneShots.oneShots, map })) : null
            }
            onClose={close}
          />
        );
      case 'badges':
        return (
          <BadgesGoalsPanel
            achievements={achievements}
            canEdit={canChange}
            locked={locked}
            wantToGo={wantToGo}
            mapId={map.id}
            shareCode={shareCode}
            // A visitor's badges are worded with the owner's name (finding 38)
            whose={whose}
            // One person's badges only on a family's map: a couple travels together
            perPerson={map.groupType === 'FAMILY'}
            // A country's medal as a picture to post: the map's own people, never a share link
            onShareCollection={canEdit && !shareCode ? (collection) => setShareCard(collectionCardOptions(collection, { person: ownName })) : null}
            // An earned badge's card shares its sticker, or the medal, as the award pop-up does
            onShareBadge={
              canEdit && !shareCode
                ? (badge) => setShareCard(awardCardOptions({ type: 'badge', key: badge.key }, { badges: achievements.badges || [], map, design, person: ownName }))
                : null
            }
            onClose={close}
          />
        );
      case 'countries':
        return (
          <CountryListPanel
            visitsByCode={visitsByCode}
            canEdit={canChange}
            locked={locked}
            onChangeStatus={setVisitFromList}
            onOpenStatus={celebrationsWanted ? preloadOutlineDetail : null}
            onShowCountry={showCountry}
            // Ticking several at once: the owner and co-owners (as the first-load offer)
            onQuickFill={canManage ? () => setQuickFill('later') : null}
            // The photo scan from a folder (job 17): its own page, the owner and co-owners
            scanHref={canManage ? scanPath(map.id) : null}
            passportHref={passportHref}
            // The Strings panel, an editor's (its toolbar stamp until 24 Nov 2026, the user's
            // wish), and the capital cities checklist (job 19), for everyone who can see the map:
            // each closes back to the list (15 Dec 2026, the user's wish)
            onOpenStrings={canEdit ? () => dispatch({ type: 'fromList', panel: 'strings' }) : null}
            onOpenCapitals={() => dispatch({ type: 'fromList', panel: 'capitals' })}
            // The flight log over the list, as from the statistics (22 Dec 2026, the user's wish)
            onOpenFlightLog={shareCode || !currentUser ? null : () => setFlightLogOpen(true)}
            onClose={close}
          />
        );
      case 'bucket':
        // The map's bucket list (docs/API.md "Bucket list"; 10 Dec 2026): never through a share
        // link. Its owner alone changes it (1 Jan 2027, the user's decision): everyone else reads it
        return shareCode ? null : (
          <BucketListPanel
            mapId={map.id}
            canEdit={canEdit && isOwner}
            locked={locked}
            travellers={map.travellers}
            trips={ownTrips}
            photoSource={photoSource}
            // A tick's new photos, uploaded from its form (editors who may add photos)
            uploader={
              canChange && !mapLocked
                ? { mapId: map.id, trips: ownTrips, uploadRules, photoCounts: map.photoCounts || null, videoCounts: map.videoCounts || null, isOwner, onUploaded: photosChanged }
                : null
            }
            listHref={mapBucketListPath(map.id)}
            // A place only wished for is offered as visited too: doing the thing means you went
            visitStatusOf={(code) => {
              const status = visitFor(code)?.status ?? null;
              return status === 'WANT_TO_GO' ? null : status;
            }}
            onTicked={bucketTicked}
            onChanged={bucketChanged}
            onShare={canEdit ? shareBucket : null}
            onClose={close}
          />
        );
      case 'capitals':
        // The capital cities checklist (docs/API.md "Capital cities"; job 19): an editor ticks
        // (CapitalMarksContext), and gets what the photos suggest
        return (
          <CapitalsPanel
            tickedKeys={map.tickedCapitalKeys || []}
            mapId={shareCode ? null : map.id}
            locked={locked}
            onShowCountry={showCountry}
            onClose={close}
          />
        );
      case 'photos':
        return (
          <MapPhotosPanel
            photoSource={photoSource}
            photosVersion={photosVersion}
            // An editor's "Add photos" opens the upload panel (which says why, on a locked or unverified map)
            onAddPhotos={canEdit ? () => dispatch({ type: 'upload' }) : null}
            // The whole map's slideshow, over the album (its own stamp until 24 Nov 2026, the user's wish),
            // or the album's search's ("Play these": `{ source, title }`; 15 Dec 2026)
            onPlay={(search) => dispatch({ type: 'play', country: search?.country, search: search || null })}
            // A visitor's "Play Riley’s world" (finding 38)
            whose={whose}
            // Its editors tag photos, rename and delete tags (docs/API.md "Photo tags and search")
            canTag={canChange}
            // "Share a slideshow" of photos chosen from the album, with its own link (25 Nov 2026): editors
            showMapId={canEdit ? map.id : null}
            // The album's trip folders are named from the map's own trips (15 Dec 2026)
            trips={ownTrips}
            // Our adverts among its photos, as in the country galleries (docs/adverts/PLACEMENTS.md)
            adverts={adEvery ? { every: adEvery, slotKey: `map:${map.id}:album`, mapId: map.id } : null}
            // Its "Unplaced photos" for the editors, a photo opening where Edit gives it a country
            // (2 Jan 2027, the browser test run's finding 16; the old Unplaced photos panel went the
            // same day, the user's wish, as nothing opened it)
            onPlacePhoto={canEdit ? openUnplacedPhoto : null}
            onClose={close}
          />
        );
      case 'country':
        return ui.selectedCode ? (
          <CountryPanel
            key={ui.selectedCode}
            code={ui.selectedCode}
            openLandmarkId={openLandmarkId}
            visit={visitFor(ui.selectedCode)}
            visitOf={visitFor}
            canEdit={canChange}
            canEditTicks={isOwner}
            locked={locked}
            onSetVisit={setVisit}
            onVisitMarked={visitMarked}
            photoSource={photoSource}
            photosVersion={photosVersion}
            // Nothing fetched where the map says there's nothing (27 Nov 2026, the user's wish)
            lists={countryListsOf(map, ui.selectedCode)}
            onOpenPhoto={openPhoto}
            onPlay={playCountry}
            onAddPhotos={canChange && !mapLocked ? (code) => dispatch({ type: 'upload', code }) : null}
            // A moment's new photos, uploaded from its form (15 Dec 2026, the user's wish: two
            // boxes, "choose from albums" and "upload images")
            uploader={
              canChange && !mapLocked && !shareCode
                ? { mapId: map.id, trips: ownTrips, uploadRules, photoCounts: map.photoCounts || null, videoCounts: map.videoCounts || null, isOwner, onUploaded: photosChanged }
                : null
            }
            mapId={shareCode ? null : map.id}
            travellers={map.travellers}
            trips={ownTrips}
            plannedTrips={plannedTripsFor(plannedByPlace, ui.selectedCode)}
            onPlanTrip={canChange && actions?.addTrip ? planTrip : null}
            // A baby born there joins the map's travellers only while its kind has room (a
            // couple's map is two people: a family's has room)
            onAddTraveller={map.travellers.length < maxTravellersFor(map.groupType) ? actions?.addTraveller : undefined}
            onMomentsChanged={momentsChanged}
            {...offerProps}
            // A region's ticket opens its country's
            onOpenPlace={selectCountry}
            onOpenCountryMap={openCountryMap}
            onClose={close}
          />
        ) : null;
      case 'timeline':
        return (
          <TimelinePanel
            momentSource={photoSource}
            trips={trips}
            travellers={map.travellers}
            shareCode={shareCode}
            canEdit={canEdit}
            onOpenTool={handleToggle}
            onShowCountry={showCountry}
            onClose={close}
          />
        );
      case 'upload':
        return canEdit ? (
          <PhotoUploadPanel
            mapId={map.id}
            trips={ownTrips}
            countryCode={ui.uploadCountry}
            locked={locked}
            uploadRules={uploadRules}
            photoCounts={map.photoCounts || null}
            videoCounts={map.videoCounts || null}
            isOwner={isOwner}
            onUploaded={photosChanged}
            onBatchDone={uploadBatchDone}
            onShowUnplaced={showUnplacedInAlbum}
            onClose={close}
          />
        ) : null;
      case 'trips':
        return (
          <TripsPanel
            trips={trips}
            canEdit={canChange}
            locked={locked}
            onPlan={actions?.addTrip ? () => dispatch({ type: 'planTrip' }) : null}
            noLinks={Boolean(shareCode)}
            // The map's owner can take a group trip off it (whoever added it can too, from the trip)
            onRemoveLinked={isOwner && !mustVerify ? actions?.unlinkTrip : null}
            onFlights={canEdit ? () => setFlightLogOpen(true) : null}
            // Every trip on a page of its own (21 Dec 2026, the user's wish), never through a share link
            pageHref={shareCode ? null : mapTripsPath(map.id)}
            onClose={close}
          />
        );
      case 'planTrip':
        // A dialog over the map, as Life's One Shots' (19 Dec 2026, the user's design): drawn
        // with the other dialogs below, so the map isn't dimmed twice
        return null;
      case 'next':
        return (
          <WhereNextPanel
            visits={map.visits}
            onShowCountry={showCountry}
            passportHref={passportHref}
            canEdit={canEdit}
            onOpenCountries={() => handleToggle('countries')}
            // The trips panel's way in (its toolbar stamp went on 9 Dec 2026, the user's wish)
            onOpenTrips={() => handleToggle('trips')}
            onClose={close}
          />
        );
      case 'feedback':
        // A problem, an idea or a question (docs/API.md "Feedback"), for anyone signed in
        return currentUser ? <FeedbackPanel mapId={map.id} styleId={styleId} phone={!wideScreen} onClose={close} /> : null;
      case 'strings':
        return canEdit ? (
          <StringsPanel
            map={map}
            strings={map.strings || []}
            shown={{ VISITED: settings.showStrings !== false, PLANNED: settings.showPlannedStrings !== false }}
            onShowStrings={(kind, on) => onChangeSetting(kind === 'PLANNED' ? 'showPlannedStrings' : 'showStrings', on)}
            locked={locked}
            // Their colours are the map design's, for the map's style (as Settings' "Custom design")
            styleId={styleId}
            onDesignChange={canEdit ? actions?.setDesign : null}
            designPreview={designPreview}
            onTie={actions.tieString}
            onTieAuto={actions.tieAutoStrings}
            onUntie={actions.untieString}
            onUntieAll={actions.untieAllStrings}
            onStringMode={(kind) => {
              // To the map, never back to the country list: the map takes the presses now
              dispatch({ type: 'close', back: false });
              setStringMode({ kind, start: null, message: '', error: false });
            }}
            onClose={close}
          />
        ) : null;
      case 'switcher':
        return (
          <MapSwitcher currentMapId={map.id} userId={currentUser?.id} userName={currentUser?.name} locked={mustVerify} onClose={close} />
        );
      case 'pin':
        return ui.pin && ui.countryMap ? (
          <PinPanel
            key={ui.pin.id ?? 'new'}
            pinId={ui.pin.id ?? null}
            draft={ui.pin.draft ?? null}
            source={photoSource}
            mapId={map.id}
            canEdit={canEdit}
            locked={locked}
            // A visit's new photos, uploaded from the pin (editors who may add photos)
            uploader={
              canChange && !mapLocked
                ? { mapId: map.id, trips: ownTrips, uploadRules, photoCounts: map.photoCounts || null, videoCounts: map.videoCounts || null, isOwner, onUploaded: photosChanged }
                : null
            }
            onOpenPhoto={openPhoto}
            onCreated={(pin) => {
              pinsChanged();
              dispatch({ type: 'openPin', id: pin.id });
            }}
            onChanged={pinsChanged}
            onDeleted={() => {
              pinsChanged();
              close();
            }}
            onClose={close}
          />
        ) : null;
      default:
        return null;
    }
  })();

  return (
    // The map's own choice to show the UK as its four nations, for everything on the page
    // (the drawing, the country list, every country picker and landmark list)
    <SplitUkProvider value={Boolean(map.splitUk)}>
    {/* Kilometres or miles, for the statistics and the flight log: the viewer's setting, else
        miles for a map whose home is in the United States (24 Nov 2026, the user's wish) */}
    <DistanceUnitProvider value={distanceUnitFor(settings.distanceUnit, map.stats?.homeCountryCode)}>
    {/* Places named in their own language and script, on the map, its hover card and the
        country ticket (the viewer's setting; 13 Dec 2026, the user's wish) */}
    <OwnCountryNamesProvider value={settings.ownCountryNames === true}>
    <LandmarkMarksContext.Provider value={landmarkMarks}>
    <CapitalMarksContext.Provider value={capitalMarks}>
    <OneShotsContext.Provider value={oneShotsHere}>
    <MapChromeContext.Provider value={mapChrome}>
    <UpgradeMapContext.Provider value={upgradeMap}>
    <SiteLookContext.Provider value='atlas'>
    <div
      data-map-style={styleId}
      data-map-design={design ? '' : undefined}
      // The map page's own wrapper: the visited look's rules apply under it (utils/map/mapDesign.js
      // visitedCss), never in Settings' pictures of the styles
      data-map-page=''
      // A share link's page (the e2e tests tell it from the owner's page of the same map)
      data-share-link={shareCode ? '' : undefined}
      // The Christmas map: which places wear the paper (index.css; the map's switch round)
      data-christmas={christmas ? christmasWrap(map) : undefined}
      // Clipped, never scrollable (1 Jan 2027, the browser test run's finding 24: with Badges &
      // Goals open after adding a goal, the browser had scrolled this hidden-overflow box 12 px to
      // bring something into view, leaving a strip of sea along the bottom). overflow: clip can't
      // be scrolled by focus, scrollIntoView or a script, and shows no scrollbar; flow-root keeps
      // the new formatting context overflow: hidden gave it, so nothing inside moves
      className='relative flow-root h-dvh w-full overflow-clip bg-map-sea text-map-ink'
    >
      <MapDesignStyle design={design} preview={designPreview} visited={shownVisited} visitedPreview={shownVisitedPreview} />
      {/* Black and white (a map style): everything here in greys (data-mono-map in index.css):
          the map's drawing through the grey tokens, so a design's own colours show on it (22 Nov
          2026, the user's wish: they turned grey), and a greyscale filter over the rest and the
          pictures in the map. The photo viewer and the slideshow sit outside it, so a photo
          opened is in colour. */}
      {/* Out of reach while the loading screen is over it */}
      <div inert={!dataReady} data-mono-map={blackAndWhite ? '' : undefined} className='absolute inset-0'>
        {blackAndWhite ? <MonoPictureFilter /> : null}
        {/* The sea stands still while a menu from the menu bar is open (utils/map/seaPause.js) */}
        <MapBackground
          styleId={styleId}
          animatedSea={settings.animatedSea}
          paused={seaPausedFor(ui)}
          pictureUrl={design?.picture?.url ?? null}
        />

        <main id='main-content' tabIndex={-1} role='main' className='absolute inset-0' onPointerDownCapture={warmCountryPanel}>
          <h1 className='sr-only'>{map.name}</h1>
          {ui.countryMap ? (
            <ErrorBoundary key={ui.countryMap} fallback={<MapPanelFallback failed onClose={closeCountryMap} />}>
              {/* One loading screen in the map's place while the country's map opens, the same as
                  the map's own (14 Dec 2026, the user's wish): its code, then its states and
                  pins, each a step on it */}
              <MapLoading inMap>
              <Suspense fallback={<MapLoadingStep inMap />}>
                <CountryMapView
                  code={ui.countryMap}
                  source={photoSource}
                  canEdit={canEdit}
                  locked={locked}
                  pinsVersion={pinsVersion}
                  selectedPinId={ui.panel === 'pin' ? (ui.pin?.id ?? null) : null}
                  trips={tripsOnCountryMap}
                  noTripLinks={Boolean(shareCode)}
                  onOpenPin={(id) => dispatch({ type: 'openPin', id })}
                  onNewPin={(draft) => dispatch({ type: 'newPin', draft })}
                  onVisitsChanged={stateVisitsChanged}
                  onClose={closeCountryMap}
                  christmas={christmas}
                />
              </Suspense>
              </MapLoading>
            </ErrorBoundary>
          ) : (
          <WorldMap
            viewport={viewport}
            seaDepths={!mapStyleById(styleId).background && !design?.picture}
            visitsByCode={visitsByCode}
            plannedCodes={plannedCodes}
            momentCounts={map.momentCountsByCountry || undefined}
            momentSpots={map.momentSpots || undefined}
            showMoments={settings.showMoments}
            selectedCode={ui.panel === 'country' ? ui.selectedCode : null}
            onSelectCountry={stringMode ? pickStringEnd : selectCountry}
            strings={shownStrings}
            stringStart={stringMode?.start ?? null}
            stringKind={stringMode?.kind ?? 'VISITED'}
            onRemoveString={stringMode ? removeString : null}
            stringRanks={stringRanks}
            onHoverCountry={hoverCountry}
            showGrid={settings.showGrid || detailed}
            gridColoured={Boolean(design?.grid)}
            showGridLabels={settings.showGridLabels || detailed}
            showCountryNames={settings.showCountryNames || detailed}
            showVisited={settings.showVisited}
            showUnvisited={settings.showUnvisited}
            showAntarctica={showAntarctica}
            landmarks={landmarks}
            stampedLandmarks={stampedLandmarks}
            landmarkPins={pinMode}
            label={`${map.name}: world map`}
            visited={shownVisited}
            visitedPreview={shownVisitedPreview}
            christmas={christmas}
          />
          )}
        </main>
        {/* Snow falling on the Christmas map, while the sea's animation is on */}
        {christmas && settings.animatedSea ? <FallingFlakes /> : null}
        {/* Every piece of the page's furniture below slides off by its closest side while the
            menus are hidden (SlideAway, MenusTab) */}
        {/* "Make your own travel map, free", for someone signed out on a share link, at the top
            in the middle (a country's own map has its own header there); on a phone between the
            goal flag and the Menu stamp, wrapping onto two lines where they leave too little
            room. It closes for the visit (21 Dec 2026, the user's report: it sat under the flag
            and couldn't be closed) */}
        {inviteVisitor && !ui.countryMap ? (
          <SlideAway className='pointer-events-none absolute inset-x-0 top-3 grid justify-items-center gap-2 phone:inset-x-15' data-map-top-middle=''>
            <MakeYourOwnTag kind='map' code={invite?.code} closable className='phone:text-sm' />
          </SlideAway>
        ) : null}
        {/* On phones the column stops short of the Menu stamp at the top right (2.5rem, and a
            0.5rem gap), so a note starts level with it at the top left and never runs under it
            (14 Dec 2026, the user's report: an empty row as tall as the stamp held the year's
            recap down "for no reason" when there was no goal flag) */}
        <SlideAway className='pointer-events-none absolute left-3 top-3 grid justify-items-start gap-2 phone:right-15' data-map-tags=''>
          {mustVerify ? <VerifyEmailBanner /> : null}
          {shareCode ? null : <JoinedMapNote mapName={map.name} role={role} />}
          {planBanner ? (
            <MapPlanBanner
              locked={mapLocked}
              inGrace={inGrace}
              graceUntil={map.graceUntil}
              isOwner={isOwner}
              // Paying needs a verified address (the verify banner above says so)
              onPay={isOwner ? () => setPayingForMap('locked') : null}
            />
          ) : null}
          {/* Someone asks for copies of their travels from this map (docs/API.md, "Travel copies") */}
          {canManage ? <TravelCopyBanner mapId={map.id} /> : null}
          {/* The notes that come and go, one at a time with arrows between them (MapTagStack;
              26 Nov 2026, the audit: stacked, they covered a third of the map), the most
              pressing first. Put away while a country is open on its own, as the goal tag is:
              its header is there (5 Dec 2026: "Welcome home" covered its "World map" button
              beside a long name, Bosnia and Herzegovina's) */}
          {/* On a phone a note takes the goal flag's place at the top left, and the flag steps
              aside until the notes are closed (19 Dec 2026, the user's wish: "it's supposed to be
              in the top left over the top of the flag icon") */}
          {shareCode ? null : (
            <MapTagStack hidden={Boolean(ui.countryMap)} className='phone:order-first'>
              {/* A free trial running, on the maps the viewer owns: days left, and keeping it
                  (docs/API.md "Free trials"; 7 Dec 2026) */}
              {isOwner && signedIn ? <TrialTag key='trial' /> : null}
              {/* A special offer the account was sent, while it runs (HISTORY.md job 22) */}
              {isOwner && signedIn ? <DealTag key='deal' /> : null}
              {/* A friends challenge with news since the viewer last looked: their place, new
                  results (docs/history/HISTORY.md job 23) */}
              {signedIn ? <ChallengeNewsTag key='challenge' /> : null}
              {/* The day after a trip ends, for two weeks: "Welcome home", share it (23 Nov
                  2026, the user's wish: word of mouth). Its editors only; the map's link for
                  those who can open the sharing dialog */}
              {canEdit ? (
                <TripHomeTag
                  key='home'
                  trips={trips}
                  onSharePicture={shareTrip}
                  onShareLink={canShare ? () => dispatch({ type: 'share', open: true }) : null}
                />
              ) : null}
              {/* A moment's day come round: "10 years ago today: Our wedding" (21 Nov 2026) */}
              <AnniversaryTag key='anniversary' mapId={map.id} onOpenCountry={selectCountry} />
              {/* In December and January, the year's recap (docs/API.md "Year in travel") */}
              <RecapTag key='recap' mapId={map.id} whose={whose} onOpen={setRecapYear} />
              {/* The countdown to the next planned trip: "12 days until Japan in spring" (22 Nov
                  2026); the viewer can switch it off (`showTripCountdown`, 25 Nov 2026) */}
              {settings.showTripCountdown === false ? null : <TripCountdownTag key='countdown' trips={trips} />}
            </MapTagStack>
          )}
          {/* Last in the column, so the banners above keep their place (the map switcher opens
              below them). On phones first (17 Nov 2026): its flag sits level with the Menu
              stamp, and the banners come below it. With no flag, nothing of it on a phone, so
              the first banner takes the top row (14 Dec 2026). While a note shows, a phone has
              the note there instead (MapTagStack's `data-notes-showing`, before it; 19 Dec 2026) */}
          {/* Not while a country is open on its own: its map has the room (18 Nov 2026, the
              user's wish) */}
          {settings.showGoalTag !== false && !ui.countryMap ? (
            <div className={`grid phone:order-first phone:[[data-notes-showing]~&]:hidden ${phoneFlag ? '' : 'phone:hidden'}`} data-goal-tag-slot=''>
              <GoalTag
                goals={achievements.goals}
                badges={achievements.badges}
                whose={whose}
                onOpen={() => dispatch({ type: 'toggle', panel: 'badges' })}
                onIntent={() => preloadTool('badges')}
              />
            </div>
          ) : null}
        </SlideAway>

        {/* The tools at the top right: a column of stamps on wide screens, the "Menu"
            button on phones (MapToolbar) */}
        {/* It leaves to the right by its own width, so the tab on its left (MenusTab) stays on the
            screen's edge to bring the menus back */}
        <SlideAway className='pointer-events-none absolute right-3 top-3 z-20 grid justify-items-end' toward='right' margin={0} interactive data-map-tools=''>
          <MenusTab hidden={menusHidden} onToggle={toggleMenus} shortcut={shortcutsOn ? shortcutKey('menus') : null} />
          <div inert={menusHidden ? true : undefined} className='grid justify-items-end'>
          <MapToolbar
            // Adding photos is part of the Photos stamp's panel
            openPanel={tipsOpen ? 'tips' : ui.slideshow ? 'play' : ui.sharing ? 'share' : ui.panel === 'upload' ? 'photos' : ui.panel}
            onToggle={handleToggle}
            onIntent={preloadTool}
            canShare={canShare}
            canSwitch={canSwitch}
            // Each stamp's key in its tooltip, while the keyboard shortcuts are on
            shortcuts={shortcutsOn}
            canFeedback={signedIn}
            stats={map.stats}
            // "View passport" in the phone's menu (27 Nov 2026, the user's wish)
            passportHref={passportHref}
            // The bucket list (10 Dec 2026): on a map, never a share link
            showBucket={!shareCode}
            // Settings: never a visitor's (2 Jan 2027, the browser test run's finding 40)
            showSettings={!visitor}
          />
          </div>
        </SlideAway>

        {/* As far from the bottom as the toolbar is from the top (both 3); a country's own map
            has its own (CountryMapView) */}
        {ui.countryMap ? null : (
          <SlideAway className='pointer-events-none absolute bottom-3 right-3 grid'>
            <div className='pointer-events-auto'>
              <MapZoomControls viewport={viewport} />
            </div>
          </SlideAway>
        )}

        {/* "Like Charlie's map? Make your own": never over a panel, the photo viewer, a
            slideshow or another pop-up, nor before the cookie pop-up is answered (it sits at
            the foot too); on phones above the zoom stamps, and above the map's keyboard hint
            while that shows (MapKeyboardHint: the map focused from the keyboard, as it is once
            a ticket shut with Escape gives it back) */}
        {inviteDue && !panel && !ui.photoId && !ui.slideshow && !ui.sharing && !tipsOpen && !quickFill && !celebration && !stringMode && cookiesAnswered ? (
          <div
            className='pointer-events-none absolute inset-x-3 bottom-20 z-20 grid justify-items-center nophone:bottom-3 [[data-map-page]:has(svg.peer:focus-visible:not([data-pointer-focus]))_&]:bottom-36'
          >
            <SignUpInviteCard kind='map' from={invite?.from} code={invite?.code} onClose={closeInvite} />
          </div>
        ) : null}

        {/* String mode's tag at the foot of the map, clear of the zoom stamps */}
        {stringMode && !ui.countryMap ? (
          <div className='pointer-events-none absolute inset-x-3 bottom-20 grid justify-items-center nophone:bottom-3'>
            <StringModeTag
              kind={stringMode.kind}
              startCode={stringMode.start}
              message={stringMode.message}
              error={stringMode.error}
              onDone={endStringMode}
            />
          </div>
        ) : null}

        {/* The key hides while a panel is open: the panel covers that corner. The viewer can
            switch it off (`showMapKey`, 25 Nov 2026) */}
        {panel || ui.countryMap || settings.showMapKey === false ? null : (
          <SlideAway className='pointer-events-none absolute bottom-3 left-3 hidden nophone:grid'>
            <MapLegend
              showMoments={settings.showMoments}
              showSpots={Boolean(map.momentSpots?.some((spot) => !spot.bucketItemId))}
              showBucketSpots={Boolean(map.momentSpots?.some((spot) => spot.bucketItemId))}
              showStamps={stampedLandmarks.size > 0}
              showPlanned={plannedCodes.size > 0}
              // How the map shows the places been to (25 Nov 2026): badges, a colour or both
              visitedLook={visitedLookOf(visited)}
              christmas={christmas ? christmasWrap(map) : null}
            />
          </SlideAway>
        )}

        {/* Wide screens centre every panel on the screen, the map switcher too: the same space
            above and below (4.5rem, clear of the tags at the top and the zoom stamps at the
            bottom), and clear of the toolbar
            on the right. The wrapper has a definite height, so a panel's `nophone:max-h-full` keeps it
            on screen. On phones every panel fills the screen but for a 0.75rem margin all round, over the
            Menu stamp (17 Nov 2026, the user's wish; it started below it), and is shut with its
            own close stamp; a country's ticket fills it right to the edges (18 Nov 2026, the
            user's wish: the margin was wasted room there). The photo album has half that space
            above and below (15 Dec 2026, the user's wish: taller), over the dimmed zoom stamps, and so does Life's One Shots (the same day, the user's wish: "the same
            size as the album container"; TALL_PANELS), each always that whole height (MapPanel
            `tall`; 17 Dec 2026, the user's wish: they changed size with what they showed), and so
            does Settings (ROOMY_PANELS), so a short screen has room for its 39rem (18 Dec 2026). */}
        {/* Every panel opens over the dimmed map, as the dialogs do (22 Nov 2026, the user's
            wish), and a press on it closes the panel. On wide screens it sits under the toolbar
            (z-20), which stays bright and works, so another tool is one press away. */}
        {panel ? (
          <div
            aria-hidden='true'
            data-map-scrim=''
            onClick={close}
            // Fades while the menus are hidden, the panel sliding away over it
            className={`absolute inset-0 z-30 bg-scrim motion-safe:transition-opacity motion-safe:duration-500 nophone:z-10 ${menusHidden ? 'pointer-events-none opacity-0' : ''}`}
          />
        ) : null}
        {/* One column as wide as the room between the screen's sides (beside the toolbar), so a
            panel asking for more (Settings' 68rem on a smaller screen) is held to it rather than
            running off the screen: 19 Dec 2026. On a phone the country's panel and the photo album
            fill the screen (the album: 29 Dec 2026, the user's wish), the rest have room round them */}
        {panel ? (
          <SlideAway
            measure='[data-map-panel]'
            data-map-panels=''
            className={`pointer-events-none absolute z-30 grid grid-rows-[minmax(0,1fr)] nophone:inset-x-24 nophone:z-10 nophone:grid-cols-[minmax(0,1fr)] nophone:place-items-center ${
              ui.panel === 'country' || ui.panel === 'photos' ? 'inset-0' : 'inset-3'
            } ${ROOMY_PANELS.has(ui.panel) ? 'nophone:inset-y-9' : 'nophone:inset-y-18'}`}
          >
            {/* A panel whose code failed to arrive says so; the next panel tries afresh */}
            <ErrorBoundary key={ui.panel} fallback={<MapPanelFallback failed onClose={close} />}>
              <Suspense fallback={<MapPanelFallback panel={ui.panel} />}>{panel}</Suspense>
            </ErrorBoundary>
          </SlideAway>
        ) : null}

        {/* A badge earned or a goal reached: said once, politely */}
        <AwardNews
          news={achievements.news}
          onOpen={openBadges}
          onDismiss={dismissNews}
          // A picture to post: the map's own people, never a share link
          onShare={canEdit && !shareCode ? shareAward : null}
        />

        <MapHoverLayer
          hover={hover}
          hidden={Boolean(ui.photoId) || Boolean(ui.countryMap)}
          visitsByCode={visitsByCode}
          showPoster={settings.hoverPreview}
        />

        {ui.sharing ? (
          <MapOverlayBoundary
            onClose={() => dispatch({ type: 'share', open: false })}
            loading={<ShareLoading id={map.id} name={map.name} role={role} resource='maps' picture onClose={() => dispatch({ type: 'share', open: false })} />}
          >
            <ShareDialog
              resource='maps'
              id={map.id}
              name={map.name}
              role={role}
              travellers={map.travellers}
              // Its picture: the places been to in gold, the pinned moments (17 Dec 2026, the user's design)
              picture={{ codes: beenToCodes(map.visits), pins: map.momentSpots || null }}
              currentUserId={currentUser?.id}
              onLeft={() => {
                forgetMapLists();
                forgetLastMap(map.id);
                navigate(MAP_PAGE_URL, { replace: true });
              }}
              // Handed to someone else: as an editor, the same map with that role (at its own
              // address, as /map is now another map); gone, your own map
              onTransferred={({ stayed }) => {
                dispatch({ type: 'share', open: false });
                if (stayed) {
                  actions?.reload();
                  navigate(mapPath(map.id), { replace: true });
                } else {
                  forgetLastMap(map.id);
                  navigate(MAP_PAGE_URL, { replace: true });
                }
              }}
              onClose={() => dispatch({ type: 'share', open: false })}
            />
          </MapOverlayBoundary>
        ) : null}

        {/* Planning a trip (the `planTrip` panel): a dialog with the place's picture across its
            top (19 Dec 2026, the user's design: "it should work a lot like the one shot
            container"); closing it still goes back to the trips or the ticket that opened it */}
        {ui.panel === 'planTrip' && canChange && actions?.addTrip ? (
          <MapOverlayBoundary onClose={close}>
            <PlanTripPanel
              // Fresh for each place a trip is planned to
              key={ui.planCountry || 'new'}
              travellers={map.travellers}
              planCountry={ui.planCountry}
              onCreate={actions.addTrip}
              onClose={close}
            />
          </MapOverlayBoundary>
        ) : null}

        {welcomeOpen ? (
          <MapOverlayBoundary onClose={() => setWelcomeOpen(false)}>
            <WelcomeDialog map={map} onClose={() => setWelcomeOpen(false)} />
          </MapOverlayBoundary>
        ) : null}

        {quickFill ? (
          <MapOverlayBoundary onClose={() => setQuickFill(null)}>
            <QuickFillDialog
              mapId={map.id}
              splitUk={Boolean(map.splitUk)}
              visitsByCode={visitsByCode}
              first={quickFill === 'first'}
              onSaved={quickFillSaved}
              onClose={() => setQuickFill(null)}
            />
          </MapOverlayBoundary>
        ) : null}

        {tipsOpen ? (
          <MapOverlayBoundary onClose={() => setTipsOpen(false)}>
            <MapTipsDialog
              hideTips={!tipsWanted}
              onHideTips={(hide) => onChangeSetting('showTips', !hide)}
              posters={settings.hoverPreview}
              share={canShare}
              // Its editors change the visited look too since 2 Jan 2027; a visitor has no Settings to point to
              design={canEdit}
              settings={!visitor}
              onClose={() => setTipsOpen(false)}
            />
          </MapOverlayBoundary>
        ) : null}

        {/* The keyboard shortcuts' list (? or Settings' Help) and "Go to a country" (/) */}
        {shortcutsOpen ? (
          <MapOverlayBoundary onClose={() => setShortcutsOpen(false)}>
            <ShortcutsDialog hidden={shortcutsHidden} settings={!visitor} onClose={() => setShortcutsOpen(false)} />
          </MapOverlayBoundary>
        ) : null}
        {goToOpen ? (
          <MapOverlayBoundary onClose={() => setGoToOpen(false)}>
            <GoToCountryDialog splitUk={Boolean(map.splitUk)} onGo={goToPlace} onClose={() => setGoToOpen(false)} />
          </MapOverlayBoundary>
        ) : null}

        {christmasInvite ? (
          <MapOverlayBoundary onClose={() => setChristmasInvite(false)}>
            <ChristmasInviteDialog onTry={() => changeMapStyle(CHRISTMAS_STYLE)} onClose={() => setChristmasInvite(false)} />
          </MapOverlayBoundary>
        ) : null}

        {recapYear ? (
          <MapOverlayBoundary onClose={() => setRecapYear(null)}>
            <YearRecapDialog
              map={map}
              design={design}
              whose={whose}
              year={recapYear}
              adEvery={adEvery}
              // "Share my map's link": the year closed, the map's own sharing dialog open
              onShareLink={
                canShare
                  ? () => {
                      setRecapYear(null);
                      dispatch({ type: 'share', open: true });
                    }
                  : null
              }
              onClose={() => setRecapYear(null)}
            />
          </MapOverlayBoundary>
        ) : null}

        {/* The New Year's or a birthday's look back (utils/recap/lookBacks.js) */}
        {lookBackOpen ? (
          <MapOverlayBoundary onClose={() => setLookBackOpen(null)}>
            <YearRecapDialog
              map={map}
              design={design}
              whose={whose}
              lookBack={lookBackOpen}
              adEvery={adEvery}
              onShareLink={
                canShare
                  ? () => {
                      setLookBackOpen(null);
                      dispatch({ type: 'share', open: true });
                    }
                  : null
              }
              onClose={() => setLookBackOpen(null)}
            />
          </MapOverlayBoundary>
        ) : null}

        {awardShare ? (
          <MapOverlayBoundary onClose={() => setAwardShare(null)}>
            <AwardShareDialog news={awardShare} badges={achievements.badges || []} map={map} design={design} person={ownName} onClose={() => setAwardShare(null)} />
          </MapOverlayBoundary>
        ) : null}

        {shareCard ? (
          <MapOverlayBoundary onClose={() => setShareCard(null)}>
            <ShareCardDialog card={shareCard} title={shareCard.dialogTitle} onClose={() => setShareCard(null)} />
          </MapOverlayBoundary>
        ) : null}

        {poster ? (
          <MapOverlayBoundary onClose={() => setPoster(null)}>
            <MapPosterDialog poster={poster} onClose={() => setPoster(null)} />
          </MapOverlayBoundary>
        ) : null}

        {videoMakerOpen && !shareCode ? (
          <MapOverlayBoundary onClose={() => setVideoMakerOpen(false)}>
            <VideoMakerDialog
              map={map}
              hasPhotos={(map.stats?.photos ?? 0) > 0}
              onClose={() => setVideoMakerOpen(false)}
            />
          </MapOverlayBoundary>
        ) : null}

        {flightLogOpen ? (
          <MapOverlayBoundary onClose={() => setFlightLogOpen(false)}>
            <FlightLogDialog
              mapId={map.id}
              trips={trips}
              visitsByCode={visitsByCode}
              splitUk={Boolean(map.splitUk)}
              canEdit={canEdit}
              canAdd={canEdit && !mustVerify}
              onSetVisit={setVisit}
              onChanged={refreshMap}
              onClose={() => setFlightLogOpen(false)}
            />
          </MapOverlayBoundary>
        ) : null}

        {guessGameOpen ? (
          <MapOverlayBoundary onClose={() => setGuessGameOpen(false)}>
            <GuessGameDialog mapId={map.id} canMake={!mustVerify} onClose={() => setGuessGameOpen(false)} />
          </MapOverlayBoundary>
        ) : null}

        {payingForMap ? (
          <MapOverlayBoundary onClose={() => setPayingForMap(false)}>
            <ExtraMapDialog
              reason={payingForMap === 'upgrade' ? 'upgrade' : 'locked'}
              onClose={() => setPayingForMap(false)}
              onPaid={() => {
                setPayingForMap(false);
                forgetMapLists();
                actions?.reload();
              }}
            />
          </MapOverlayBoundary>
        ) : null}
      </div>

      {ui.photoId ? (
        <MapOverlayBoundary onClose={() => dispatch({ type: 'closePhoto' })}>
          <PhotoViewer
            photoId={ui.photoId}
            photo={ui.photo}
            list={ui.photoList}
            shareCode={shareCode}
            canEdit={canEdit}
            locked={locked}
            trips={canEdit ? ownTrips : undefined}
            onChanged={photoEdited}
            onDeleted={photosChanged}
            onClose={() => dispatch({ type: 'closePhoto' })}
          />
        </MapOverlayBoundary>
      ) : null}

      {/* Over everything, the photo viewer too (a confirmed photo is celebrated there), and
          outside Black and white's filter, so the model keeps its colours as photos do */}
      {/* One at a time, each afresh (its own focus, stars and stamp) */}
      {celebration ? (
        <MapOverlayBoundary onClose={closeCelebration}>
          <CelebrationDialog
            key={celebrations[0].id}
            celebration={celebration}
            passportHref={mapPassportPath(map.id)}
            // A bucket list item ticked off, or a place completed (its gold medal's card):
            // "Share a picture" (the map's own people)
            onShare={
              celebration.kind === 'bucket' && celebration.item && canEdit
                ? () => {
                    closeCelebration();
                    shareBucket(celebration.item, celebration.progress);
                  }
                : celebration.kind === 'complete' && canEdit && !shareCode
                  ? () => {
                      closeCelebration();
                      setShareCard(collectionCardOptions(goldCollection(celebration.code, celebration.total), { person: ownName }));
                    }
                  : null
            }
            onClose={closeCelebration}
          />
        </MapOverlayBoundary>
      ) : null}

      {ui.slideshow ? (
        <MapOverlayBoundary onClose={() => dispatch({ type: 'stopPlaying' })}>
          <Slideshow
            source={ui.slideshow.search?.source ?? photoSource}
            country={ui.slideshow.country}
            titleCards={!ui.slideshow.country && !ui.slideshow.search}
            {...offerProps}
            title={`Slideshow: ${slideshowName}`}
            // The end card's Share (19 Dec 2026, the user's wish): "Make a slideshow" with these
            // photos ticked, for the map's editors with a verified email; the photos to choose more
            // from as the country's ticket or the photo album has them
            makeShow={
              canChange
                ? {
                    mapId: map.id,
                    source: ui.slideshow.country ? countryPhotoFilters(photoSource, ui.slideshow.country) : { ...photoSource, ...MAP_PHOTOS },
                    defaultTitle: slideshowName,
                  }
                : null
            }
            onEnd={inviteVisitor ? inviteSlideshowEnded : undefined}
            onClose={() => dispatch({ type: 'stopPlaying' })}
          />
        </MapOverlayBoundary>
      ) : null}

      {/* The last thing the map's one loading screen waits on (MapLoading), the map under it */}
      {dataReady ? null : <MapLoadingStep progress={loadingProgress} />}
    </div>
    </SiteLookContext.Provider>
    </UpgradeMapContext.Provider>
    </MapChromeContext.Provider>
    </OneShotsContext.Provider>
    </CapitalMarksContext.Provider>
    </LandmarkMarksContext.Provider>
    </OwnCountryNamesProvider>
    </DistanceUnitProvider>
    </SplitUkProvider>
  );
}

export default MapExperience;
