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

export const PASSPORT_COVER = Object.freeze({
  kicker: 'Passport office',
  // "Passport design" (19 Dec 2026, the user's wish: "dont call it 'the cover'")
  title: 'Passport design',
  subtitle: 'Its leather and its lettering. Everyone who opens the passport sees the colour and lettering chosen.',
});
