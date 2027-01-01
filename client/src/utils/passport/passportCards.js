// The words of the cards under the passport (19 Dec 2026, the user's wish: "make these parts on
// the passport page match our cool style more"): "Travellers’ details" on the site's boarding
// pass (components/auth/BoardingPass.jsx, as the bucket list's "Add to the list" and the
// challenges' forms), and the cover's colour and lettering under a pass's header. Pure.

export const TRAVELLER_DETAILS = Object.freeze({
  kicker: 'Passport office',
  title: 'Travellers’ details',
  subtitle: 'What each traveller’s passport page shows. Add or take off travellers in the map’s settings.',
  route: { from: 'Your details', to: 'Their page' },
  stub: ['Passport office', 'Class: Traveller', 'Desk: Details'],
  stamp: ['Details', 'checked'],
});

// Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport")
export const PET_DETAILS = Object.freeze({
  kicker: 'Passport office',
  title: 'Pets',
  subtitle: 'Up to 5 pets, each with a page of its own in the passport, after the travellers.',
  route: { from: 'Your pets', to: 'Their page' },
  stub: ['Passport office', 'Class: Pet', 'Desk: Pets'],
  stamp: ['Pets', 'welcome'],
});

export const PASSPORT_COVER = Object.freeze({
  kicker: 'Passport office',
  // "Passport design" (19 Dec 2026, the user's wish: "dont call it 'the cover'")
  title: 'Passport design',
  subtitle: 'Its leather and its lettering. Everyone who opens the passport sees the colour and lettering chosen.',
});
