// Dev only (the design lab, pages/dev/DesignLabPage.jsx): the FAQ page's group of questions, drawn
// several ways (22 Dec 2026, the user's wish: "can we do some redesigns on the dev page for the faq
// panels"). The first is the panel as it is now; the one the user picks will say (now).

export const FAQ_PANEL_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it is now',
    about: 'The questions as they are now: cream rows with a ring and an arrow, the answer on lighter paper under a dashed line.',
  },
  {
    id: 'tickets',
    name: 'Slim tickets',
    about: 'Each question a slim ticket as the side lists’ and Settings’: its number on a stub behind a punched perforation, the question, an arrow. Open, its edge the brighter gold and the answer under a dashed line on the ticket.',
  },
  {
    id: 'numbered',
    name: 'Numbered list',
    about: 'No boxes: each question beside a big gold number, between dashed gold lines, a plus that turns to a minus. The answer reads straight on the navy, set in under the question.',
  },
  {
    id: 'split',
    name: 'Questions and answer side by side',
    about: 'The questions down the left as the topics’ pills, the one open burgundy; its answer on the right on a cream note. On a phone the answer opens under its question.',
  },
  {
    id: 'rail',
    name: 'Navy rows with a rail',
    about: 'Every question a navy row with a fine gold edge, no cream at all; the open one with a burgundy rail down its left and its answer on the navy.',
  },
  {
    id: 'index',
    name: 'Index cards',
    about: 'Each question a cream index card with a burgundy line along its top, tilted a little one way then the other; the answer on the card’s ruled lines.',
  },
  {
    id: 'stamps',
    name: 'Q and A stamps',
    about: 'The cream rows as now, each question with a tilted gold “Q” rubber stamp; the answer opens beside a burgundy “A” stamp.',
  },
]);
