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
//   - `extraMaps`: how many maps besides the main one get the plan (0: the main map only;
//     every account's other two free maps are on Economy, as anyone's are);
//   - `reason`: only admins see it;
// - `maps`: the first is the main (default) map, the rest in order. Each `{ name, groupType,
//   travellers }`, `groupType` 'SOLO', 'COUPLE' or 'FAMILY'; a traveller is a first name, or
//   `{ name, lastName, birthDate: 'YYYY-MM-DD' }`. The first traveller on every map is the
//   account holder, linked to the login.

// Business free for life on the main map, as a paying Business member has it; their other two
// free maps are on Economy, as anyone's are (24 Dec 2026, the user's wish)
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
    email: 'chloe@chloe.com',
    name: 'Chloe',
    membership: { plan: 'PREMIUM', forLife: true, extraMaps: 2, reason: 'Family: First Class for life on all three maps' },
    maps: [
      { name: "Chloe's travels", groupType: 'SOLO', travellers: ['Chloe'] },
      { name: "Chloe & Vladana's travels", groupType: 'COUPLE', travellers: ['Chloe', 'Vladana'] },
      { name: "Chloe, Vladana & Luka's travels", groupType: 'FAMILY', travellers: ['Chloe', 'Vladana', 'Luka'] },
    ],
  },
  {
    // As Chloe's membership; no family map yet, so a third map made later is First Class too
    email: 'sam@sam.com',
    name: 'Sam',
    membership: { plan: 'PREMIUM', forLife: true, extraMaps: 2, reason: 'Family: First Class for life on all three maps' },
    maps: [
      { name: "Sam's travels", groupType: 'SOLO', travellers: ['Sam'] },
      { name: "Sam & Alex's travels", groupType: 'COUPLE', travellers: ['Sam', 'Alex'] },
    ],
  },
  {
    // As Chloe's membership, with a solo map; maps made later are First Class too
    email: 'laura44b@aol.com',
    name: 'Laura',
    membership: { plan: 'PREMIUM', forLife: true, extraMaps: 2, reason: 'First Class for life on all three maps' },
    maps: [{ name: "Laura's travels", groupType: 'SOLO', travellers: ['Laura'] }],
  },
  businessForLife('mandy@myplanetview.com', 'Mandy'),
  businessForLife('alexbrockington@myplanetview.com', 'Alex Brockington'),
  businessForLife('vladana@myplanetview.com', 'Vladana'),
  businessForLife('benhq@myplanetview.com', 'Ben HQ'),
  businessForLife('ione@myplanetview.com', 'Ione'),
  businessForLife('chloeg@myplanetview.com', 'Chloe G'),
  businessForLife('jesssaunders@myplanetview.com', 'Jess Saunders'),
  businessForLife('harper@myplanetview.com', 'Harper'),
  businessForLife('josh@myplanetview.com', 'Josh'),
  businessForLife('indigorose@myplanetview.com', 'Indigo Rose'),
  businessForLife('mar@myplanetview.com', 'Mar'),
  businessForLife('phoenix@myplanetview.com', 'Phoenix'),
  businessForLife('asal@myplanetview.com', 'Asal'),
  businessForLife('ellab@myplanetview.com', 'Ella B'),
  businessForLife('alexb@myplanetview.com', 'Alex B'),
  businessForLife('robb@myplanetview.com', 'Rob B'),
];
