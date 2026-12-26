// The design lab's closing banners (dev server only, /dev/design-lab; 19 Dec 2026, the user's wish:
// "add each one to the design-lab page with a link to where each of them are"): the call to action
// at the foot of a page, one entry per page that has it, each drawn by its own component
// (components/designLab/CtaSample.jsx), so a change on the site shows here too.
// `look`: which look it wears (one since 20 Dec 2026, the user's wish: the Pricing page's "photo on
// the right" as the "Choose your travel class" ticket, for every banner back to the map).
// `places`: links to where it is, each to its heading.
// Keep it in step when a page gains, loses or changes its banner.
import {
  ABOUT_PAGE_URL,
  TRAVEL_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  FAQ_PAGE_URL,
  MAP_PAGE_URL,
  PRICING_PAGE_URL,
  TRIPS_PAGE_URL,
  VS_PAGE_URL,
  monthPagePath,
} from '@/utils/constants/routes';
import { countryPagePath } from '@/utils/countries/countryPages';

export const CTA_LOOKS = Object.freeze({
  ticket: 'A ticket, its photo on the right (on top on a phone) behind a dashed perforation',
});

// Every banner back to the map has the same photo, a compass on an old map
const MAP_PHOTO = 'A compass on an old map on the right (across the top on a phone).';

export const CTA_TYPES = [
  {
    id: 'about',
    look: 'ticket',
    name: 'About',
    about: `${MAP_PHOTO} Signed in: “Back to your map”, “Open your map”. Signed out: “Start your map”. Component: AboutCta.`,
    places: [{ label: 'The About page', to: `${ABOUT_PAGE_URL}#about-cta-title` }],
  },
  {
    id: 'guide',
    look: 'ticket',
    name: 'A country guide',
    about: `${MAP_PHOTO} Its words name the country. Signed in: “Add it to your map”, “Open your map”. Signed out: “Start your map”. The words don’t change when signed in (“free to start”). Component: CountryStartMap.`,
    places: [{ label: 'Every country guide, France’s here', to: `${countryPagePath('france')}#country-start-heading` }],
  },
  {
    id: 'countries',
    look: 'ticket',
    name: 'The country guides’ index',
    about: `${MAP_PHOTO} Signed in: “Back to your map”, “Open your map”. Signed out: “Start your map”. The words don’t change when signed in (“free to start”). Component: CountryStartMap.`,
    places: [{ label: 'The country guides’ index', to: `${TRAVEL_PAGE_URL}#country-start-heading` }],
  },
  {
    id: 'faq',
    look: 'ticket',
    name: 'The FAQ',
    about: `${MAP_PHOTO} Two buttons (“Compare plans” too). Signed in: “Back to your map”, “Open map”. Signed out: “Start your map”, “Start your free map”. Component: FaqCta.`,
    places: [{ label: 'The FAQ page', to: `${FAQ_PAGE_URL}#faq-cta-heading` }],
  },
  {
    id: 'pricing',
    look: 'ticket',
    name: 'Pricing',
    about:
      'Ha Long Bay on the right, as its button goes to the plans, not the map. “Start mapping your world today” for everyone. Signed in the button is “See your plan”, to the account page. Signed out: “Start your map”. Component: PricingCta.',
    places: [{ label: 'The Pricing page', to: `${PRICING_PAGE_URL}#pricing-cta-heading` }],
  },
  {
    id: 'month',
    look: 'ticket',
    name: 'Where to go in a month',
    about: `${MAP_PHOTO} Signed in: “Back to your map”, “Open your map”. Signed out: “Start your map”. Component: CountryStartMap.`,
    places: [{ label: 'Every month’s page, January’s here', to: `${monthPagePath('january')}#country-start-heading` }],
  },
  {
    id: 'daily',
    look: 'ticket',
    name: 'The daily landmark game',
    about: `The United States’ map with its landmark models on the right (across the top on a phone). “Collect the ones you’ve seen” for everyone. Signed in: “Open your map”. Signed out: “Start your map”. Component: DailyCta.`,
    places: [{ label: 'The daily landmark game', to: `${DAILY_LANDMARK_PAGE_URL}#daily-cta-heading` }],
  },
  {
    id: 'trip',
    look: 'ticket',
    name: 'A trip’s page',
    about: `${MAP_PHOTO} At the foot of every trip’s page. “Back to the map”, to the trip’s own map; someone added to the trip alone gets “Back to your map”, “Open your map”. Never through a share link. Component: TripBackToMap.`,
    places: [{ label: 'Every trip’s page: open one from your map’s trips', to: MAP_PAGE_URL }],
  },
  {
    id: 'trips',
    look: 'ticket',
    name: 'A map’s trips page',
    about: `${MAP_PHOTO} Under the trips’ tickets, once they’re in (21 Dec 2026). “Back to the map”, to the trips’ own map; /map from your own map’s page, /trips. Component: TripsBackToMap.`,
    places: [{ label: 'Your map’s trips', to: `${TRIPS_PAGE_URL}#trips-back-to-map-title` }],
  },
  {
    id: 'vs',
    look: 'ticket',
    name: 'Vs mode',
    about: `${MAP_PHOTO} At the foot of Vs mode’s page and of each comparison’s (21 Dec 2026). Vs mode’s page: “Back to your map”, “Open your map”. A comparison’s: “Back to the map”, to the map that counts for you there (“Back to your map” when none does). Component: VsBackToMap.`,
    places: [{ label: 'Vs mode’s page', to: `${VS_PAGE_URL}#vs-back-to-map-title` }],
  },
];
