// Icons
import {
  FaBinoculars,
  FaCameraRetro,
  FaCity,
  FaClipboardCheck,
  FaCommentDots,
  FaCompass,
  FaHistory,
  FaListOl,
  FaMapMarkerAlt,
  FaPlaneDeparture,
  FaSuitcase,
  FaSuitcaseRolling,
  FaThumbtack,
  FaTicketAlt,
} from 'react-icons/fa';
import { IoIosStats } from 'react-icons/io';
import { IoMap, IoSettings } from 'react-icons/io5';

// Each map panel's icon and words while its code is on its way (components/map/MapPanelFallback),
// by the map page's panel id: the toolbar's icon where it has one (the album and the bucket list
// the ones their own loading pages show, so nothing changes as they take over), else one for the
// panel; any other panel the photo album's camera (FALLBACK_LOADING; 16 Dec 2026, the user's wish).
export const PANEL_LOADING = {
  settings: { Icon: IoSettings, title: 'Opening the settings…' },
  stats: { Icon: IoIosStats, title: 'Opening the statistics…' },
  oneShots: { Icon: FaBinoculars, title: 'Opening Life’s One Shots…' },
  badges: { Icon: FaSuitcase, title: 'Opening badges and goals…' },
  countries: { Icon: FaListOl, title: 'Opening the country list…' },
  bucket: { Icon: FaClipboardCheck, title: 'Opening the bucket list…' },
  capitals: { Icon: FaCity, title: 'Opening the capital cities…' },
  photos: { Icon: FaCameraRetro, title: 'Opening the album…' },
  country: { Icon: FaTicketAlt, title: 'Opening the country…' },
  timeline: { Icon: FaHistory, title: 'Opening the timeline…' },
  trips: { Icon: FaSuitcaseRolling, title: 'Opening the trips…' },
  planTrip: { Icon: FaPlaneDeparture, title: 'Opening the trip planner…' },
  next: { Icon: FaCompass, title: 'Opening where to go next…' },
  feedback: { Icon: FaCommentDots, title: 'Opening feedback…' },
  strings: { Icon: FaThumbtack, title: 'Opening the strings…' },
  switcher: { Icon: IoMap, title: 'Opening your maps…' },
  pin: { Icon: FaMapMarkerAlt, title: 'Opening the pin…' },
};
export const FALLBACK_LOADING = { Icon: FaCameraRetro, title: 'Opening…' };

// The wide panels full of pictures, with half the other panels' room above and below on wide
// screens (15 Dec 2026, the user's wishes), and always that whole height, whatever they show or
// while anything in them loads, so they never change size (17 Dec 2026, the user's wish: "they
// keep changing size depending what you do ... one fixed size which is the full size"): the
// photo album and Life's One Shots (MapPanel `tall`; MapPanelFallback the same while their code
// is on its way).
export const TALL_PANELS = new Set(['photos', 'oneShots']);

// Settings on wide screens: 68rem wide and 39rem tall whatever part shows (18 Dec 2026, the
// user's wishes: 76% of the screen was "way too wide", then "a little taller so this doesnt need
// a scrollbar"), its loading card the same (MapPanelFallback), MapPanel's `broad fixedHeight`.
export const SETTINGS_SIZE = 'nophone:h-[39rem] nophone:max-h-full nophone:w-[68rem] nophone:max-w-full';

// The Strings panel on wide screens: its picture beside the controls, 56rem wide and 39rem tall
// whichever strings show (19 Dec 2026, the user's design), its loading card the same
// (MapPanelFallback), MapPanel's `aside fixedHeight`.
export const STRINGS_SIZE = 'nophone:h-[39rem] nophone:max-h-full nophone:w-[56rem] nophone:max-w-full';

// The panels with the tall ones' room above and below (MapExperience's panel wrapper): Settings
// and the Strings panel too, so a short screen still has their 39rem.
export const ROOMY_PANELS = new Set([...TALL_PANELS, 'settings', 'strings']);

/** A panel's icon and words while it loads, the camera's for one with none of its own. */
export const panelLoading = (panel) => PANEL_LOADING[panel] ?? FALLBACK_LOADING;
