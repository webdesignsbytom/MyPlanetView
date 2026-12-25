// The people the site gives a free membership to (3 Dec 2026, the user's wish: family, friends
// and a few people who promote the site), each set up exactly as written here. The seed
// (seed/specialAccounts.js) makes each a verified account, gives it the membership and its
// maps, and prints a new random password for each, as the seed wipes the database every run.
//
// Each account:
// - `email`, `name`: the login and the name the site shows;
// - `role` (optional): 'ADMIN' or 'DEVELOPER' (the highest: everything an admin can, the events
//   log, and the only one who can change a developer); a user when left out;
// - `membership`: `{ plan, forLife: true | months, extraMaps, reason }`, or null for none:
//   - `plan`: 'REGULAR' (Business) or 'PREMIUM' (First Class);
//   - `forLife: true`, or `months` (a whole number) for a set time;
//   - `extraMaps`: how many maps beyond the 3 free ones get the plan (0: the 3 free maps,
//     which are all on the account's plan since 25 Dec 2026);
//   - `reason`: only admins see it;
// - `maps` (optional: left out, just the account, its main map a new sign-up's, left to set
//   up): the first is the main (default) map, the rest in order. Each `{ name, groupType,
//   travellers }`, `groupType` 'SOLO', 'COUPLE' or 'FAMILY'; a traveller is a first name, or
//   `{ name, lastName, birthDate: 'YYYY-MM-DD' }`. The first traveller on every map is the
//   account holder, linked to the login.

// Business free for life, as a paying Business member has it: all 3 free maps on Business
// (24 Dec 2026, the user's wish; all three since 25 Dec 2026)
const businessForLife = (email, name) => {
  const first = name.split(' ')[0];
  return {
    email,
    name,
    membership: { plan: 'REGULAR', forLife: true, extraMaps: 0, reason: 'Business free for life' },
    maps: [{ name: `${first}'s travels`, groupType: 'SOLO', travellers: [first] }],
  };
};

export const SPECIAL_ACCOUNTS = [
  {
    email: 'chloe@myplanetview.me',
    name: 'Chloe',
    membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0, reason: 'Family: First Class for life on all three maps' },
    maps: [
      { name: "Chloe's travels", groupType: 'SOLO', travellers: ['Chloe'] },
      { name: "Chloe & Vladana's travels", groupType: 'COUPLE', travellers: ['Chloe', 'Vladana'] },
      { name: "Chloe, Vladana & Luka's travels", groupType: 'FAMILY', travellers: ['Chloe', 'Vladana', 'Luka'] },
    ],
  },
  {
    // As Chloe's membership; no family map yet, so a third map made later is First Class too
    email: 'sam@myplanetview.me',
    name: 'Sam',
    membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0, reason: 'Family: First Class for life on all three maps' },
    maps: [
      { name: "Sam's travels", groupType: 'SOLO', travellers: ['Sam'] },
      { name: "Sam & Alex's travels", groupType: 'COUPLE', travellers: ['Sam', 'Alex'] },
    ],
  },
  {
    // As Chloe's membership, with a solo map; maps made later are First Class too
    email: 'laura44b@aol.com',
    name: 'Laura',
    membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0, reason: 'First Class for life on all three maps' },
    maps: [{ name: "Laura's travels", groupType: 'SOLO', travellers: ['Laura'] }],
  },
  {
    // First Class free for life on all three maps (25 Dec 2026, the user's wish), with a solo map
    email: 'gigie@myplanetview.me',
    name: 'Gigie',
    membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0, reason: 'First Class for life on all three maps' },
    maps: [{ name: "Gigie's travels", groupType: 'SOLO', travellers: ['Gigie'] }],
  },
  businessForLife('mandy@myplanetview.me', 'Mandy'),
  businessForLife('alexbrockington@myplanetview.me', 'Alex Brockington'),
  businessForLife('vladana@myplanetview.me', 'Vladana'),
  businessForLife('benhq@myplanetview.me', 'Ben HQ'),
  businessForLife('ione@myplanetview.me', 'Ione'),
  businessForLife('chloeg@myplanetview.me', 'Chloe G'),
  businessForLife('jesssaunders@myplanetview.me', 'Jess Saunders'),
  businessForLife('harper@myplanetview.me', 'Harper'),
  businessForLife('josh@myplanetview.me', 'Josh'),
  businessForLife('indigorose@myplanetview.me', 'Indigo Rose'),
  businessForLife('mar@myplanetview.me', 'Mar'),
  businessForLife('phoenix@myplanetview.me', 'Phoenix'),
  businessForLife('asal@myplanetview.me', 'Asal'),
  businessForLife('ellab@myplanetview.me', 'Ella B'),
  businessForLife('alexb@myplanetview.me', 'Alex B'),
  businessForLife('robb@myplanetview.me', 'Rob B'),
];
