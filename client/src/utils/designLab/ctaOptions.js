// The design lab's closing banners (dev server only, /dev/design-lab; 19 Dec 2026, the user's wish:
// "add each one to the design-lab page with a link to where each of them are"): the call to action
// at the foot of a page, one entry per page that has it, each drawn by its own component
// (components/designLab/CtaSample.jsx), so a change on the site shows here too.
// `look`: which of the four looks it wears. `places`: links to where it is, each to its heading.
// Keep it in step when a page gains, loses or changes its banner.
import {
  ABOUT_PAGE_URL,
  COUNTRIES_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  FAQ_PAGE_URL,
  MAP_PAGE_URL,
  PRICING_PAGE_URL,
  countryPagePath,
  monthPagePath,
} from '@/utils/constants/routes';

export const CTA_LOOKS = Object.freeze({
  centred: 'Centred, gold mountains and a plane',
  pictureLeft: 'Photo on the left',
  pictureRight: 'Photo on the right',
  plain: 'Plain',
});

export const CTA_TYPES = [
  {
    id: 'about',
    look: 'centred',
    name: 'About',
    about:
      'The words and button in the middle, gold mountains along the bottom left and a plane on a dashed path at the right (from a laptop’s width). Signed in: “Back to your map”, “Open your map”. Signed out: “Start your map”. Component: AboutCta.',
    places: [{ label: 'The About page', to: `${ABOUT_PAGE_URL}#about-cta-title` }],
  },
  {
    id: 'guide',
    look: 'centred',
    name: 'A country guide',
    about:
      'The same look as About, its words naming the country. Signed in: “Add it to your map”, “Open your map”. Signed out: “Start your map”. The words don’t change when signed in (“free to start”). Component: CountryStartMap (centred).',
    places: [{ label: 'Every country guide, France’s here', to: `${countryPagePath('france')}#country-start-heading` }],
  },
  {
    id: 'countries',
    look: 'pictureLeft',
    name: 'The country guides’ index',
    about:
      'Virginia Falls in Nahanni fading in from the left (across the top on a phone), the button on the right. Signed in: “Back to your map”, “Open your map”. Signed out: “Start your map”. The words don’t change when signed in (“free to start”). Component: CountryStartMap (with a picture).',
    places: [{ label: 'The country guides’ index', to: `${COUNTRIES_PAGE_URL}#country-start-heading` }],
  },
  {
    id: 'faq',
    look: 'pictureLeft',
    name: 'The FAQ',
    about:
      'A sunset over the sea at Papahānaumokuākea fading in from the left, a gold compass rose on the right, two buttons under the words (“Compare the plans” too). Signed in: “Back to your map”, “Open your map”. Signed out: “Start your map”, “Start your map, free”. Component: FaqCta.',
    places: [{ label: 'The FAQ page', to: `${FAQ_PAGE_URL}#faq-cta-heading` }],
  },
  {
    id: 'pricing',
    look: 'pictureRight',
    name: 'Pricing',
    about:
      'Ha Long Bay fading in from the right, the words and button on the left. “Start mapping your world today” for everyone. Signed in the button is “See your plan”, to the account page, not the map. Signed out: “Start your map”. Component: PricingCta.',
    places: [{ label: 'The Pricing page', to: `${PRICING_PAGE_URL}#pricing-cta-heading` }],
  },
  {
    id: 'month',
    look: 'plain',
    name: 'Where to go in a month',
    about:
      'No photo or drawing: the words on the left, the button on the right. Signed in: “Back to your map”, “Open your map”. Signed out: “Start your map”. Component: CountryStartMap (plain).',
    places: [{ label: 'Every month’s page, January’s here', to: `${monthPagePath('january')}#country-start-heading` }],
  },
  {
    id: 'daily',
    look: 'plain',
    name: 'The daily landmark game',
    about:
      'The same plain look. “Collect the ones you’ve seen” for everyone. Signed in: “Open your map”. Signed out: “Start your map”. Component: DailyCta.',
    places: [{ label: 'The daily landmark game', to: `${DAILY_LANDMARK_PAGE_URL}#daily-cta-heading` }],
  },
  {
    id: 'trip',
    look: 'centred',
    name: 'A trip’s page',
    about:
      'About’s look, at the foot of every trip’s page (20 Dec 2026, the user’s wish: “a return to map cta at the bottom of a trip page”). “Back to the map”, to the trip’s own map; someone added to the trip alone gets “Back to your map”, “Open your map”. Never through a share link. Component: TripBackToMap.',
    places: [{ label: 'Every trip’s page: open one from your map’s trips', to: MAP_PAGE_URL }],
  },
];
