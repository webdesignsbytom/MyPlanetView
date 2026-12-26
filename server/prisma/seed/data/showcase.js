// The showcase account (20 Dec 2026, the user's wish: an account "with just enough countries
// coloured in to look cool ... enough tasks, bucket list items, challenges and other results
// like that to look like a well used page showing off its full range", for photos of every
// page and panel, used in promo). seed/showcase.js makes it with `npm run seed:showcase`.
// Everything here is made up.
//
// Hannah Taylor, a First Class member (paid yearly, with two extra maps), born and living in
// England, with three maps:
// - "Hannah's world" (solo, her main map): about 30 countries on every continent, the UK split
//   into its nations, about 800 photos. The photos that show on screen in the pictures (the
//   newest trips: Japan and Italy in 2026, Peru, the safari) are chosen one by one (`shots`),
//   many of them real travel photos with people in them (`people/<name>`, from the user's
//   Design Files, showcase-photos/people/: never in the repo). The rest only make the counts
//   right, so they repeat;
// - "Hannah & Ben's travels" (a couple's) and "The Taylors" (a family's, with Joel and Claire):
//   lighter, as only their passports are pictured.
// Five friends (Ben among them, Hannah's husband and the two maps' co-owner), each with years
// of trips (21 Dec 2026, the user's wish: "a rough amount of data"), fill a challenge of every
// kind, two Vs groups and the guess game's scores, and share maps and trips with her (a group
// trip among them). Her account also has gifts bought, friends invited, print shop orders, a
// map in the bin and a request for copies of the family's travels waiting on her answer.
//
// The histories are as seed/travelHistory.js takes them (its header says what's what).

// A visited place for each code, first visited on `on`
const visited = (codes, on) => codes.map((countryCode) => ({ countryCode, status: 'VISITED', firstVisitedOn: on }));

export const SHOWCASE_PASSWORD = '12345678';

// Everyone's address is made of their name (21 Dec 2026, the user's wish: so nothing looks made
// up if one shows in a picture), on the site's own domain since 26 Dec 2026, when the showcase
// went on the live site with Hannah's main map as its demo map: a Gmail address could be a real
// person's, who could reset its password and sign in as Ben, an editor of the demo map. The seed
// only ever removes an account at one of them that signs in with the showcase's password. The
// earlier addresses, which the next run removes: the first runs' (20 to 21 Dec 2026), then the
// Gmail ones until 26 Dec 2026.
export const OLD_SHOWCASE_EMAILS = Object.freeze([
  'hannah@example.com',
  'ben@example.com',
  'priya@example.com',
  'tom.walsh@example.com',
  'chloe.martin@example.com',
  'leo.fischer@example.com',
  'hannahtaylor@gmail.com',
  'bentaylor@gmail.com',
  'priyashah@gmail.com',
  'tomwalsh@gmail.com',
  'chloemartin@gmail.com',
  'leofischer@gmail.com',
]);

// The demo map (26 Dec 2026, the user's wish: "the lighter live version of Hannah"). Her main map
// is the one shared from the live site and shown in promo, so it has only photos free to show
// with no credit beside them: her photos of people, the landmark pictures below that are public
// domain or CC0, and the place pictures (each a public-domain or CC0 photo in the user's
// showcase-photos/places/ folder, used in place of the Commons one that needs its photographer
// named). Her other photos are left out and their landmarks ticked "been here" instead, so the
// passport keeps their stamps. Her other maps and her friends' keep every photo.
//
// Her landmark pictures that are public domain or CC0 (tests/showcase.test.js checks each
// against client/src/utils/map/landmarkPhotos.js):
export const HANNAH_FREE_PICTURES = Object.freeze([
  'eiffel-tower',
  'great-barrier-reef',
  'k-gari-fraser-island',
  'uluru-kata-tjuta-national-park',
  'historic-city-of-ayutthaya',
  'ha-long-bay',
  'hoi-an-ancient-town',
  'humayun-s-tomb',
  'jantar-mantar-jaipur',
  'nubian-monuments-abu-simbel',
  'macquarie-island',
  'heard-and-mcdonald-islands',
  'nz-sub-antarctic-islands-auckland-islands',
  'historic-centre-of-naples',
  'westminster-palace-and-abbey',
]);

// The place pictures: the guess game's eight, the three more her first trip abroad's moment
// shows, those her other moments, One Shots and bucket list show, then one for each trip that
// would otherwise have no photo. Every map of the showcase uses them in place of the Commons ones.
export const SHOWCASE_PLACE_PICTURES = Object.freeze([
  // The guess game
  'colosseum',
  'machu-picchu',
  'taj-mahal',
  'sydney-opera-house',
  'pyramids-of-giza',
  'golden-gate-bridge',
  'hagia-sophia',
  'santorini',
  // My first trip abroad
  'paris-banks-of-the-seine',
  'camino-de-santiago-france-saint-jacques-tower',
  'palace-of-fontainebleau',
  // Her other moments', One Shots' and bucket list's photos
  'plitvice-lakes-national-park',
  'table-mountain',
  'tikal',
  'vatnajokull-national-park',
  'ancient-thebes-luxor',
  'perito-moreno-glacier',
  'goreme-and-cappadocia',
  // A trip's one
  'works-of-gaudi-sagrada-familia',
  'old-and-new-towns-of-edinburgh',
  'amsterdam-canal-ring',
  'milford-sound',
  'tower-of-belem',
  'ait-benhaddou',
  'ingvellir-national-park',
  'west-norwegian-fjords-geirangerfjord',
  'cliffs-of-moher',
  'castles-of-king-edward-in-gwynedd',
  'old-city-of-dubrovnik',
  'old-havana',
  'antigua-guatemala',
  'vega-archipelago',
]);

export const HANNAH = {
  email: 'hannah@myplanetview.me',
  name: 'Hannah Taylor',
  mapName: 'Hannah’s world',
  // Her main map's places been to: the badge and a deep purple (23 Dec 2026, the user's pick of
  // the visited colour tests, "02b"), as the PATCH /maps/:mapId body takes them
  visitedLook: { visitedLook: 'BOTH', visitedColour: '#4c1d95' },
  traveller: {
    name: 'Hannah',
    lastName: 'Taylor',
    birthDate: '1992-05-14',
    birthCountryCode: 'GB',
    nationalityCode: 'GB',
    homeCountryCode: 'GB',
    favouriteCountryCode: 'JP',
  },
  // Her own map settings: every first-visit pop-up already seen, miles, strings hidden (the
  // pictures turn them on where they're wanted)
  mapSettings: {
    distanceUnit: 'miles',
    showTips: false,
    welcomeShown: true,
    countriesAsked: true,
    christmasAsked: 2026,
    newYearReviewShown: 2026,
    birthdayReviewShown: 2026,
    showStrings: false,
    showPlannedStrings: false,
  },
  // First Class, paid yearly: all three free maps are First Class (since 25 Dec 2026, no extra
  // maps needed for that)
  subscription: { plan: 'PREMIUM', interval: 'YEAR', extraMaps: 0, renewsOn: '2027-08-14' },
};

// --- Hannah's world ---------------------------------------------------------------------------

export const HANNAH_TRIPS = [
  {
    key: 'paris-2009',
    title: 'First trip abroad: Paris',
    description: 'A school trip, and the start of everything.',
    status: 'COMPLETED',
    startDate: '2009-07-06',
    endDate: '2009-07-10',
    per: 8,
    cover: 'eiffel-tower',
    // The Saint-Jacques Tower and a day at Fontainebleau, one photo each, for the moment's four
    // (24 Dec 2026, the user's wish: "more images in the france moments")
    stops: [{ countryCode: 'FR', placeName: 'Paris', landmark: 'eiffel-tower', sights: ['paris-banks-of-the-seine', 'palace-of-versailles'], per: 8, loose: 1, shots: ['camino-de-santiago-france-saint-jacques-tower', 'palace-of-fontainebleau'], arriveOn: '2009-07-06', leaveOn: '2009-07-10' }],
  },
  {
    key: 'barcelona-2011',
    title: 'Barcelona with the girls',
    status: 'COMPLETED',
    startDate: '2011-06-24',
    endDate: '2011-06-28',
    per: 8,
    stops: [{ countryCode: 'ES', placeName: 'Barcelona', landmark: 'works-of-gaudi-sagrada-familia', sights: ['palau-de-la-musica-and-sant-pau'], arriveOn: '2011-06-24', leaveOn: '2011-06-28' }],
    flights: [
      ['BRS', 'BCN', '2011-06-24', 'U2', 'U26219'],
      ['BCN', 'BRS', '2011-06-28', 'U2', 'U26220'],
    ],
  },
  {
    key: 'edinburgh-2012',
    title: 'Edinburgh Fringe',
    status: 'COMPLETED',
    startDate: '2012-08-10',
    endDate: '2012-08-14',
    per: 5,
    stops: [{ countryCode: 'XC', placeName: 'Edinburgh', landmark: 'old-and-new-towns-of-edinburgh', sights: ['forth-bridge'], arriveOn: '2012-08-10', leaveOn: '2012-08-14' }],
    flights: [
      ['LHR', 'EDI', '2012-08-10', 'BA', 'BA1442'],
      ['EDI', 'LHR', '2012-08-14', 'BA', 'BA1463'],
    ],
  },
  {
    key: 'amsterdam-2013',
    title: 'A long weekend in Amsterdam',
    status: 'COMPLETED',
    startDate: '2013-04-19',
    endDate: '2013-04-22',
    per: 5,
    stops: [{ countryCode: 'NL', placeName: 'Amsterdam', landmark: 'amsterdam-canal-ring', sights: ['rijksmuseum', 'kinderdijk-windmills'], arriveOn: '2013-04-19', leaveOn: '2013-04-22' }],
    flights: [
      ['LHR', 'AMS', '2013-04-19', 'KL', 'KL1000'],
      ['AMS', 'LHR', '2013-04-22', 'KL', 'KL1009'],
    ],
  },
  {
    key: 'greece-2014',
    title: 'Greek island hopping',
    description: 'Athens, Santorini and a boat to Delos. Met Ben on the ferry.',
    status: 'COMPLETED',
    startDate: '2014-07-12',
    endDate: '2014-07-26',
    per: 9,
    cover: 'santorini',
    stops: [
      { countryCode: 'GR', placeName: 'Athens', landmark: 'acropolis-of-athens', arriveOn: '2014-07-12', leaveOn: '2014-07-15' },
      { countryCode: 'GR', placeName: 'Santorini', landmark: 'santorini', arriveOn: '2014-07-15', leaveOn: '2014-07-21' },
      { countryCode: 'GR', placeName: 'Mykonos', landmark: 'delos', arriveOn: '2014-07-21', leaveOn: '2014-07-26' },
    ],
    flights: [
      ['LHR', 'ATH', '2014-07-12', 'A3', 'A3609'],
      ['JMK', 'LHR', '2014-07-26', 'BA', 'BA2595'],
    ],
  },
  {
    key: 'australia-2015',
    title: 'A year in Australia',
    description: 'A working holiday visa, a camper van and far too many flat whites.',
    status: 'COMPLETED',
    startDate: '2015-10-02',
    endDate: '2016-09-20',
    per: 9,
    cover: 'sydney-opera-house',
    stops: [
      { countryCode: 'AU', placeName: 'Sydney', landmark: 'sydney-opera-house', sights: ['greater-blue-mountains'], arriveOn: '2015-10-03', leaveOn: '2016-01-10' },
      { countryCode: 'AU', placeName: 'Queensland', landmark: 'great-barrier-reef', sights: ['k-gari-fraser-island', 'wet-tropics-of-queensland-daintree'], arriveOn: '2016-01-12', leaveOn: '2016-02-20' },
      { countryCode: 'AU', placeName: 'The Red Centre', landmark: 'uluru-kata-tjuta-national-park', arriveOn: '2016-04-02', leaveOn: '2016-04-09' },
      { countryCode: 'AU', placeName: 'Melbourne', landmark: 'royal-exhibition-building', sights: ['tasmanian-wilderness'], arriveOn: '2016-05-01', leaveOn: '2016-09-20' },
    ],
    flights: [
      ['LHR', 'SYD', '2015-10-02', 'QF', 'QF2'],
      ['SYD', 'CNS', '2016-01-12', 'QF', 'QF922'],
      ['CNS', 'AYQ', '2016-04-02', 'QF', 'QF1898'],
      ['AYQ', 'MEL', '2016-04-09', 'JQ', 'JQ669'],
    ],
  },
  {
    key: 'new-zealand-2016',
    title: 'New Zealand road trip',
    description: 'Ben flew out to meet me. Two weeks, one tiny camper.',
    status: 'COMPLETED',
    startDate: '2016-03-05',
    endDate: '2016-03-19',
    per: 6,
    stops: [
      { countryCode: 'NZ', placeName: 'Queenstown', landmark: 'milford-sound', arriveOn: '2016-03-05', leaveOn: '2016-03-12' },
      { countryCode: 'NZ', placeName: 'Tongariro', landmark: 'tongariro-national-park', arriveOn: '2016-03-13', leaveOn: '2016-03-19' },
    ],
    flights: [
      ['SYD', 'ZQN', '2016-03-05', 'QF', 'QF121'],
      ['AKL', 'SYD', '2016-03-19', 'NZ', 'NZ103'],
    ],
  },
  {
    key: 'long-way-home-2016',
    title: 'The long way home',
    description: 'Bali, Bangkok and Vietnam on the way back to London.',
    status: 'COMPLETED',
    startDate: '2016-09-21',
    endDate: '2016-10-30',
    per: 8,
    cover: 'ha-long-bay',
    stops: [
      { countryCode: 'ID', placeName: 'Bali', landmark: 'bali-subak-landscape', sights: ['borobudur-temple'], arriveOn: '2016-09-21', leaveOn: '2016-10-02' },
      { countryCode: 'TH', placeName: 'Bangkok', landmark: 'grand-palace', sights: ['historic-city-of-ayutthaya'], arriveOn: '2016-10-03', leaveOn: '2016-10-12' },
      { countryCode: 'VN', placeName: 'Hanoi', landmark: 'ha-long-bay', arriveOn: '2016-10-13', leaveOn: '2016-10-20' },
      {
        countryCode: 'VN',
        placeName: 'Hội An',
        shots: ['hoi-an-ancient-town', 'people/vn-hoian-1@hoi-an-ancient-town', 'people/vn-hoian-2@hoi-an-ancient-town', 'people/vn-hoian-3', 'people/vn-hoian-8', 'people/vn-hoian-14', 'people/vn-hoian-17'],
        arriveOn: '2016-10-20',
        leaveOn: '2016-10-29',
      },
    ],
    flights: [
      ['SYD', 'DPS', '2016-09-21', 'QF', 'QF43'],
      ['DPS', 'BKK', '2016-10-03', 'TG', 'TG432'],
      ['BKK', 'HAN', '2016-10-13', 'VN', 'VN614'],
      ['DAD', 'SGN', '2016-10-29', 'VN', 'VN135'],
      ['SGN', 'LHR', '2016-10-29', 'VN', 'VN51'],
    ],
  },
  {
    key: 'portugal-2017',
    title: 'Lisbon and Porto',
    status: 'COMPLETED',
    startDate: '2017-05-11',
    endDate: '2017-05-16',
    per: 6,
    stops: [
      { countryCode: 'PT', placeName: 'Lisbon', landmark: 'tower-of-belem', sights: ['sintra'], arriveOn: '2017-05-11', leaveOn: '2017-05-14' },
      { countryCode: 'PT', placeName: 'Porto', landmark: 'historic-centre-of-porto', arriveOn: '2017-05-14', leaveOn: '2017-05-16' },
    ],
    flights: [
      ['LGW', 'LIS', '2017-05-11', 'TP', 'TP1331'],
      ['OPO', 'LGW', '2017-05-16', 'TP', 'TP1330'],
    ],
  },
  {
    key: 'morocco-2018',
    title: 'Marrakech and the desert',
    status: 'COMPLETED',
    startDate: '2018-04-06',
    endDate: '2018-04-13',
    per: 8,
    stops: [
      { countryCode: 'MA', placeName: 'Marrakech', landmark: 'jemaa-el-fnaa', sights: ['medina-of-marrakesh'], arriveOn: '2018-04-06', leaveOn: '2018-04-09' },
      { countryCode: 'MA', placeName: 'Aït Benhaddou', landmark: 'ait-benhaddou', arriveOn: '2018-04-09', leaveOn: '2018-04-13' },
    ],
    flights: [
      ['LGW', 'RAK', '2018-04-06', 'BA', 'BA2662'],
      ['RAK', 'LGW', '2018-04-13', 'BA', 'BA2663'],
    ],
  },
  {
    key: 'iceland-2018',
    title: 'Iceland ring road',
    description: 'Midnight sun, puffins and a very small hire car.',
    status: 'COMPLETED',
    startDate: '2018-06-14',
    endDate: '2018-06-22',
    per: 10,
    stops: [{ countryCode: 'IS', placeName: 'The ring road', landmark: 'ingvellir-national-park', sights: ['vatnajokull-national-park'], arriveOn: '2018-06-14', leaveOn: '2018-06-22' }],
    flights: [
      ['LHR', 'KEF', '2018-06-14', 'FI', 'FI451'],
      ['KEF', 'LHR', '2018-06-22', 'FI', 'FI454'],
    ],
  },
  {
    key: 'india-2019',
    title: 'The Golden Triangle',
    status: 'COMPLETED',
    startDate: '2019-02-08',
    endDate: '2019-02-20',
    per: 8,
    cover: 'taj-mahal',
    stops: [
      { countryCode: 'IN', placeName: 'Delhi', landmark: 'humayun-s-tomb', sights: ['qutb-minar'], arriveOn: '2019-02-08', leaveOn: '2019-02-12' },
      { countryCode: 'IN', placeName: 'Agra', landmark: 'taj-mahal', sights: ['agra-fort'], arriveOn: '2019-02-12', leaveOn: '2019-02-15' },
      { countryCode: 'IN', placeName: 'Jaipur', landmark: 'hill-forts-of-rajasthan-amber-fort', sights: ['jantar-mantar-jaipur'], arriveOn: '2019-02-15', leaveOn: '2019-02-20' },
    ],
    flights: [
      ['LHR', 'DEL', '2019-02-08', 'AI', 'AI162'],
      ['DEL', 'LHR', '2019-02-20', 'AI', 'AI161'],
    ],
  },
  {
    key: 'norway-2019',
    title: 'Fjords by boat',
    status: 'COMPLETED',
    startDate: '2019-07-04',
    endDate: '2019-07-11',
    per: 8,
    stops: [
      { countryCode: 'NO', placeName: 'Bergen', landmark: 'bryggen', arriveOn: '2019-07-04', leaveOn: '2019-07-06' },
      { countryCode: 'NO', placeName: 'Geiranger', landmark: 'west-norwegian-fjords-geirangerfjord', sights: ['urnes-stave-church'], arriveOn: '2019-07-06', leaveOn: '2019-07-11' },
    ],
    flights: [
      ['LHR', 'BGO', '2019-07-04', 'SK', 'SK4612'],
      ['BGO', 'LHR', '2019-07-11', 'SK', 'SK4611'],
    ],
  },
  {
    key: 'ireland-2019',
    title: 'The Causeway and the Cliffs',
    status: 'COMPLETED',
    startDate: '2019-09-20',
    endDate: '2019-09-26',
    per: 6,
    stops: [
      { countryCode: 'XI', placeName: 'The Causeway Coast', landmark: 'giant-s-causeway', arriveOn: '2019-09-20', leaveOn: '2019-09-23' },
      { countryCode: 'IE', placeName: 'County Clare', landmark: 'cliffs-of-moher', arriveOn: '2019-09-23', leaveOn: '2019-09-26' },
    ],
    flights: [
      ['LHR', 'BFS', '2019-09-20', 'BA', 'BA1416'],
      ['SNN', 'LHR', '2019-09-26', 'EI', 'EI381'],
    ],
  },
  {
    key: 'wales-2021',
    title: 'Snowdonia staycation',
    status: 'COMPLETED',
    startDate: '2021-08-14',
    endDate: '2021-08-19',
    per: 6,
    stops: [{ countryCode: 'XW', placeName: 'Snowdonia', landmark: 'castles-of-king-edward-in-gwynedd', sights: ['slate-landscape-of-northwest-wales', 'pontcysyllte-aqueduct-and-canal'], arriveOn: '2021-08-14', leaveOn: '2021-08-19' }],
  },
  {
    key: 'croatia-2022',
    title: 'The Dalmatian coast',
    status: 'COMPLETED',
    startDate: '2022-05-27',
    endDate: '2022-06-04',
    per: 8,
    stops: [
      { countryCode: 'HR', placeName: 'Split', landmark: 'diocletian-s-palace-split', arriveOn: '2022-05-27', leaveOn: '2022-05-29' },
      { countryCode: 'HR', placeName: 'Plitvice', landmark: 'plitvice-lakes-national-park', arriveOn: '2022-05-29', leaveOn: '2022-05-31' },
      { countryCode: 'HR', placeName: 'Dubrovnik', landmark: 'old-city-of-dubrovnik', arriveOn: '2022-05-31', leaveOn: '2022-06-04' },
    ],
    flights: [
      ['LGW', 'SPU', '2022-05-27', 'BA', 'BA2706'],
      ['DBV', 'LGW', '2022-06-04', 'BA', 'BA2701'],
    ],
  },
  {
    key: 'egypt-2022',
    title: 'Pyramids and the Red Sea',
    status: 'COMPLETED',
    startDate: '2022-10-21',
    endDate: '2022-11-01',
    per: 7,
    cover: 'pyramids-of-giza',
    stops: [
      { countryCode: 'EG', placeName: 'Cairo', landmark: 'pyramids-of-giza', sights: ['historic-cairo'], arriveOn: '2022-10-21', leaveOn: '2022-10-24' },
      { countryCode: 'EG', placeName: 'Luxor', landmark: 'ancient-thebes-luxor', sights: ['nubian-monuments-abu-simbel'], arriveOn: '2022-10-24', leaveOn: '2022-10-28' },
      { countryCode: 'EG', placeName: 'Hurghada', shots: ['people/act-dive-2', 'people/act-dive-4'], arriveOn: '2022-10-28', leaveOn: '2022-11-01' },
    ],
    flights: [
      ['LHR', 'CAI', '2022-10-21', 'MS', 'MS778'],
      ['HRG', 'LGW', '2022-11-01', 'BA', 'BA2614'],
    ],
  },
  {
    key: 'usa-2023',
    title: 'West Coast road trip',
    status: 'COMPLETED',
    startDate: '2023-06-09',
    endDate: '2023-06-24',
    per: 8,
    cover: 'golden-gate-bridge',
    stops: [
      { countryCode: 'US', placeName: 'San Francisco', landmark: 'golden-gate-bridge', sights: ['redwood-national-and-state-parks'], arriveOn: '2023-06-09', leaveOn: '2023-06-13' },
      { countryCode: 'US', placeName: 'Yosemite', landmark: 'yosemite-national-park', arriveOn: '2023-06-13', leaveOn: '2023-06-17' },
      { countryCode: 'US', placeName: 'The Grand Canyon', landmark: 'grand-canyon-national-park', arriveOn: '2023-06-19', leaveOn: '2023-06-24' },
    ],
    flights: [
      ['LHR', 'SFO', '2023-06-09', 'BA', 'BA285'],
      ['LAS', 'LHR', '2023-06-24', 'VS', 'VS156'],
    ],
  },
  {
    // Cuba, not Canada (23 Dec 2026, the user's wish: Canada and Mexico unvisited, so North
    // America isn't one block of the visited colour on her map)
    key: 'cuba-2023',
    title: 'Havana and Viñales',
    status: 'COMPLETED',
    startDate: '2023-09-15',
    endDate: '2023-09-26',
    per: 8,
    stops: [
      { countryCode: 'CU', placeName: 'Havana', landmark: 'old-havana', arriveOn: '2023-09-15', leaveOn: '2023-09-20' },
      { countryCode: 'CU', placeName: 'Viñales', landmark: 'vinales-valley', arriveOn: '2023-09-20', leaveOn: '2023-09-26' },
    ],
    flights: [
      ['LHR', 'MAD', '2023-09-15', 'IB', 'IB3167'],
      ['MAD', 'HAV', '2023-09-15', 'IB', 'IB6621'],
      ['HAV', 'MAD', '2023-09-26', 'IB', 'IB6620'],
      ['MAD', 'LHR', '2023-09-26', 'IB', 'IB3176'],
    ],
  },
  {
    key: 'antarctica-2024',
    title: 'Antarctica from Ushuaia',
    description: 'Ten days across the Drake Passage and back. Worth every wave.',
    status: 'COMPLETED',
    startDate: '2024-01-08',
    endDate: '2024-01-24',
    per: 6,
    cover: 'perito-moreno-glacier',
    stops: [
      { countryCode: 'AR', placeName: 'El Calafate', landmark: 'perito-moreno-glacier', arriveOn: '2024-01-08', leaveOn: '2024-01-11' },
      { countryCode: 'AR', placeName: 'Ushuaia', look: 'los-alerces-national-park', loose: 3, arriveOn: '2024-01-11', leaveOn: '2024-01-12' },
      {
        countryCode: 'AQ',
        placeName: 'The Antarctic Peninsula',
        shots: ['macquarie-island@', 'heard-and-mcdonald-islands@', 'nz-sub-antarctic-islands-auckland-islands@', 'french-austral-lands-and-seas@', 'macquarie-island@', 'heard-and-mcdonald-islands@'],
        arriveOn: '2024-01-14',
        leaveOn: '2024-01-21',
      },
    ],
    flights: [
      ['LHR', 'EZE', '2024-01-07', 'BA', 'BA245'],
      ['EZE', 'FTE', '2024-01-08', 'AR', 'AR1872'],
      ['FTE', 'USH', '2024-01-11', 'AR', 'AR1894'],
      ['USH', 'EZE', '2024-01-23', 'AR', 'AR1891'],
      ['EZE', 'LHR', '2024-01-24', 'BA', 'BA244'],
    ],
  },
  {
    key: 'africa-2024',
    title: 'Safari and the Cape',
    description: 'The Serengeti in migration season, then Cape Town.',
    status: 'COMPLETED',
    startDate: '2024-08-02',
    endDate: '2024-08-19',
    per: 6,
    cover: 'people/tz-safari-1',
    link: true,
    stops: [
      {
        countryCode: 'TZ',
        placeName: 'The Serengeti',
        landmark: 'serengeti-national-park',
        shots: ['people/tz-safari-1@serengeti-national-park', 'people/tz-safari-2@serengeti-national-park', 'people/tz-safari-5@serengeti-national-park', 'people/tz-safari-9', 'people/tz-safari-14'],
        arriveOn: '2024-08-03',
        leaveOn: '2024-08-08',
      },
      { countryCode: 'TZ', placeName: 'Ngorongoro', landmark: 'ngorongoro-conservation-area', arriveOn: '2024-08-08', leaveOn: '2024-08-10' },
      { countryCode: 'TZ', placeName: 'Zanzibar', landmark: 'stone-town-of-zanzibar', arriveOn: '2024-08-10', leaveOn: '2024-08-13' },
      { countryCode: 'ZA', placeName: 'Cape Town', landmark: 'table-mountain', sights: ['robben-island'], arriveOn: '2024-08-13', leaveOn: '2024-08-19' },
    ],
    flights: [
      ['LHR', 'JRO', '2024-08-02', 'KL', 'KL569'],
      ['ZNZ', 'JNB', '2024-08-13', 'SA', 'SA187'],
      ['JNB', 'CPT', '2024-08-13', 'SA', 'SA343'],
      ['CPT', 'LHR', '2024-08-19', 'BA', 'BA58'],
    ],
  },
  {
    // Guatemala, not Mexico (23 Dec 2026, the user's wish, as Cuba for Canada above)
    key: 'guatemala-2025',
    title: 'Antigua and Tikal',
    status: 'COMPLETED',
    startDate: '2025-03-14',
    endDate: '2025-03-26',
    per: 8,
    stops: [
      { countryCode: 'GT', placeName: 'Antigua', landmark: 'antigua-guatemala', arriveOn: '2025-03-14', leaveOn: '2025-03-19' },
      { countryCode: 'GT', placeName: 'Tikal', landmark: 'tikal', arriveOn: '2025-03-19', leaveOn: '2025-03-26' },
    ],
    flights: [
      ['LHR', 'MAD', '2025-03-14', 'IB', 'IB3163'],
      ['MAD', 'GUA', '2025-03-14', 'IB', 'IB6341'],
      ['GUA', 'FRS', '2025-03-19', 'AV', 'AV7700'],
      ['FRS', 'GUA', '2025-03-26', 'AV', 'AV7703'],
      ['GUA', 'MAD', '2025-03-26', 'IB', 'IB6342'],
    ],
  },
  {
    key: 'peru-2025',
    title: 'The Inca Trail',
    description: 'Four days on foot to Machu Picchu.',
    // The people who came along who aren't on the map (the trip page's "Who went")
    companions: ['Emma Hughes', 'Raúl, our guide'],
    status: 'COMPLETED',
    startDate: '2025-08-08',
    endDate: '2025-08-20',
    per: 4,
    cover: 'people/pe-machu-4',
    stops: [
      { countryCode: 'PE', placeName: 'Lima', landmark: 'historic-centre-of-lima', arriveOn: '2025-08-08', leaveOn: '2025-08-10' },
      { countryCode: 'PE', placeName: 'Cusco', landmark: 'historic-centre-of-cusco', arriveOn: '2025-08-10', leaveOn: '2025-08-13' },
      {
        countryCode: 'PE',
        placeName: 'Machu Picchu',
        shots: ['people/pe-machu-2', 'people/pe-machu-3@machu-picchu', 'machu-picchu', 'people/pe-machu-4@machu-picchu', 'people/pe-machu-5@machu-picchu', 'people/pe-machu-8@machu-picchu', 'people/pe-machu-20@machu-picchu', 'people/pe-machu-14'],
        arriveOn: '2025-08-13',
        leaveOn: '2025-08-18',
      },
    ],
    flights: [
      ['LHR', 'LIM', '2025-08-08', 'BA', 'BA2239'],
      ['LIM', 'CUZ', '2025-08-10', 'LA', 'LA2025'],
      ['CUZ', 'LIM', '2025-08-18', 'LA', 'LA2016'],
      ['LIM', 'LHR', '2025-08-20', 'BA', 'BA2238'],
    ],
  },
  {
    key: 'turkey-2025',
    title: 'Istanbul and Cappadocia',
    status: 'COMPLETED',
    startDate: '2025-10-17',
    endDate: '2025-10-25',
    per: 8,
    cover: 'goreme-and-cappadocia',
    stops: [
      { countryCode: 'TR', placeName: 'Istanbul', landmark: 'hagia-sophia', sights: ['historic-areas-of-istanbul'], arriveOn: '2025-10-17', leaveOn: '2025-10-21' },
      { countryCode: 'TR', placeName: 'Cappadocia', landmark: 'goreme-and-cappadocia', arriveOn: '2025-10-21', leaveOn: '2025-10-25' },
    ],
    flights: [
      ['LHR', 'IST', '2025-10-17', 'TK', 'TK1980'],
      ['IST', 'NAV', '2025-10-21', 'TK', 'TK2008'],
      ['NAV', 'IST', '2025-10-25', 'TK', 'TK2011'],
      ['IST', 'LHR', '2025-10-25', 'TK', 'TK1985'],
    ],
  },
  {
    key: 'japan-2026',
    title: 'Cherry blossom in Japan',
    description: 'Two weeks of temples, ramen and the shinkansen.',
    companions: ['Sophie Wright', 'Emily Carter'],
    status: 'COMPLETED',
    startDate: '2026-03-27',
    endDate: '2026-04-09',
    cover: 'people/jp-hanami-12',
    link: true,
    stops: [
      {
        countryCode: 'JP',
        placeName: 'Tokyo',
        shots: ['people/jp-shibuya-5', 'people/jp-hanami-1', 'people/jp-shibuya-11', 'people/jp-hanami-12', 'people/jp-ramen-2', 'people/jp-hanami-7', 'people/jp-hanami-9', 'people/jp-shibuya-17', 'people/jp-ramen-15', 'people/jp-shibuya-19'],
        arriveOn: '2026-03-27',
        leaveOn: '2026-04-01',
      },
      { countryCode: 'JP', placeName: 'Hakone', shots: ['mount-fuji', 'shirakawa-go-and-gokayama'], arriveOn: '2026-04-01', leaveOn: '2026-04-02' },
      {
        countryCode: 'JP',
        placeName: 'Kyoto',
        landmark: 'historic-monuments-of-ancient-kyoto',
        shots: ['historic-monuments-of-ancient-kyoto', 'people/jp-kimono-2@historic-monuments-of-ancient-kyoto', 'people/jp-kimono-6', 'people/jp-kimono-10@historic-monuments-of-ancient-kyoto', 'people/jp-inari-13', 'people/jp-inari-8', 'people/jp-kimono-17', 'people/jp-ramen-9', 'historic-monuments-of-ancient-nara'],
        arriveOn: '2026-04-02',
        leaveOn: '2026-04-06',
      },
      { countryCode: 'JP', placeName: 'Himeji', landmark: 'himeji-castle', shots: ['himeji-castle'], arriveOn: '2026-04-06', leaveOn: '2026-04-07' },
      { countryCode: 'JP', placeName: 'Hiroshima', landmark: 'hiroshima-peace-memorial', shots: ['hiroshima-peace-memorial', 'itsukushima-shrine'], arriveOn: '2026-04-07', leaveOn: '2026-04-09' },
    ],
    flights: [
      ['LHR', 'HND', '2026-03-27', 'JL', 'JL42'],
      ['KIX', 'LHR', '2026-04-09', 'BA', 'BA20'],
    ],
  },
  {
    key: 'italy-2026',
    title: 'Italian autumn',
    description: 'Rome, Florence, Venice, the Cinque Terre and the Amalfi Coast.',
    status: 'COMPLETED',
    startDate: '2026-09-18',
    endDate: '2026-10-06',
    cover: 'people/it-venice-6',
    link: true,
    stops: [
      {
        countryCode: 'IT',
        placeName: 'Rome',
        landmark: 'colosseum',
        shots: ['colosseum', 'people/it-colosseum-2@colosseum', 'people/it-trevi-19@historic-centre-of-rome', 'people/it-food-9', 'people/it-colosseum-4@colosseum', 'historic-centre-of-rome', 'people/it-trevi-3@historic-centre-of-rome', 'people/it-colosseum-1@colosseum', 'people/it-food-13', 'people/it-trevi-14@historic-centre-of-rome', 'appian-way', 'people/it-colosseum-7@colosseum'],
        arriveOn: '2026-09-18',
        leaveOn: '2026-09-22',
      },
      {
        countryCode: 'IT',
        placeName: 'Florence',
        landmark: 'historic-centre-of-florence',
        shots: ['historic-centre-of-florence', 'medici-villas-and-gardens-boboli', 'people/it-food-5', 'piazza-del-duomo-pisa', 'san-gimignano', 'val-d-orcia', 'historic-centre-of-siena'],
        arriveOn: '2026-09-22',
        leaveOn: '2026-09-25',
      },
      {
        countryCode: 'IT',
        placeName: 'Venice',
        landmark: 'venice-and-its-lagoon',
        shots: ['people/it-venice-6@venice-and-its-lagoon', 'venice-and-its-lagoon', 'people/it-venice-5@venice-and-its-lagoon', 'people/it-food-10', 'people/it-venice-15@venice-and-its-lagoon', 'people/it-venice-20@venice-and-its-lagoon'],
        arriveOn: '2026-09-25',
        leaveOn: '2026-09-28',
      },
      {
        countryCode: 'IT',
        placeName: 'The Cinque Terre',
        landmark: 'portovenere-and-cinque-terre',
        shots: ['portovenere-and-cinque-terre', 'people/it-cinqueterre-20@portovenere-and-cinque-terre', 'people/it-cinqueterre-5', 'people/it-food-17', 'people/it-cinqueterre-4'],
        arriveOn: '2026-09-28',
        leaveOn: '2026-10-01',
      },
      {
        countryCode: 'IT',
        placeName: 'The Amalfi Coast',
        landmark: 'amalfi-coast',
        shots: ['amalfi-coast', 'people/it-positano-5@amalfi-coast', 'people/it-positano-18', 'people/it-food-20', 'people/it-positano-13', 'historic-centre-of-naples', 'people/it-positano-1', 'pompeii-and-herculaneum', 'people/it-positano-14'],
        arriveOn: '2026-10-01',
        leaveOn: '2026-10-06',
      },
    ],
    flights: [
      ['LHR', 'FCO', '2026-09-18', 'BA', 'BA548'],
      ['NAP', 'LHR', '2026-10-06', 'BA', 'BA2609'],
    ],
  },
  {
    key: 'norway-2026',
    title: 'Northern lights in Tromsø',
    description: 'Chasing the aurora above the Arctic Circle.',
    status: 'ACTIVE',
    startDate: '2026-12-15',
    endDate: '2026-12-22',
    stops: [
      { countryCode: 'NO', placeName: 'Tromsø', shots: ['vega-archipelago@', 'rock-art-of-alta@', 'r-ros-mining-town@'], arriveOn: '2026-12-15', leaveOn: '2026-12-18' },
      { countryCode: 'NO', placeName: 'The Lofoten Islands', arriveOn: '2026-12-18', leaveOn: '2026-12-22' },
    ],
    flights: [['LHR', 'TOS', '2026-12-15', 'SK', 'SK4613']],
  },
  {
    key: 'korea-japan-2027',
    title: 'Seoul and Tokyo',
    status: 'PLANNED',
    startDate: '2027-04-02',
    endDate: '2027-04-16',
    stops: [
      { countryCode: 'KR', placeName: 'Seoul', landmark: 'gyeongbokgung-palace', arriveOn: '2027-04-02', leaveOn: '2027-04-08' },
      { countryCode: 'JP', placeName: 'Tokyo', arriveOn: '2027-04-08', leaveOn: '2027-04-16' },
    ],
  },
  {
    key: 'sweden-2027',
    title: 'Midsummer in Sweden',
    status: 'PLANNED',
    startDate: '2027-06-17',
    endDate: '2027-06-24',
    stops: [{ countryCode: 'SE', placeName: 'Stockholm', landmark: 'drottningholm-palace', arriveOn: '2027-06-17', leaveOn: '2027-06-24' }],
  },
  {
    key: 'brazil-someday',
    title: 'Carnival in Rio',
    status: 'PLANNED',
    stops: [{ countryCode: 'BR', placeName: 'Rio de Janeiro', landmark: 'christ-the-redeemer' }],
  },
  {
    // A leaving day only, no return yet ("From 8 Oct 2027")
    key: 'jordan-2027',
    title: 'Petra and the Dead Sea',
    status: 'PLANNED',
    startDate: '2027-10-08',
    stops: [
      { countryCode: 'JO', placeName: 'Petra', landmark: 'petra' },
      { countryCode: 'JO', placeName: 'The Dead Sea' },
    ],
  },
];

// Photos with no trip: home in England over the years, and two with no country
export const HANNAH_LOOSE_PHOTOS = [
  { countryCode: 'XE', landmark: 'tower-of-london', count: 8, on: '2014-09-14', caption: 'New in London' },
  { countryCode: 'XE', landmark: 'westminster-palace-and-abbey', count: 8, on: '2017-11-05' },
  { countryCode: 'XE', landmark: 'maritime-greenwich', count: 6, on: '2018-05-19' },
  { countryCode: 'XE', landmark: 'kew-gardens', count: 8, on: '2020-06-28' },
  { countryCode: 'XE', landmark: 'stonehenge', count: 6, on: '2021-06-21', caption: 'Solstice at the stones' },
  { countryCode: 'XE', landmark: 'city-of-bath', count: 8, on: '2022-03-12' },
  { countryCode: 'XE', landmark: 'jurassic-coast', count: 9, on: '2023-08-05' },
  { countryCode: 'XE', landmark: 'lake-district', count: 8, on: '2024-05-25' },
  { countryCode: 'XE', landmark: 'canterbury-cathedral', count: 5, on: '2025-04-19' },
  { countryCode: 'XE', placeName: 'London', look: 'westminster-palace-and-abbey', count: 6, on: '2026-07-11', caption: 'Summer in London' },
  { countryCode: null, look: 'great-barrier-reef', count: 2, on: '2016-01-11', caption: 'From the plane window' },
  { countryCode: null, look: 'west-norwegian-fjords-geirangerfjord', count: 2, on: '2019-07-04', caption: 'Somewhere over the North Sea' },
];

// Lived in, a region, and the places she wants to go (the planned trips' places aren't
// written: the map draws them from the trips)
export const HANNAH_VISITS = [
  { countryCode: 'XE', status: 'LIVED', firstVisitedOn: '1992-05-14', notes: 'Born in Bristol, London since 2014.' },
  { countryCode: 'AU', status: 'LIVED', firstVisitedOn: '2015-10-03', notes: 'A year in Sydney and Melbourne.' },
  { countryCode: 'XB', status: 'VISITED', firstVisitedOn: '2016-09-21', notes: 'Rice terraces and the best sunsets.' },
  { countryCode: 'CL', status: 'WANT_TO_GO', notes: 'Torres del Paine, one day.' },
  { countryCode: 'JO', status: 'WANT_TO_GO', notes: 'Petra by candlelight.' },
  { countryCode: 'CR', status: 'WANT_TO_GO' },
  { countryCode: 'NP', status: 'WANT_TO_GO', notes: 'Everest base camp.' },
];

export const HANNAH_TICKS = [
  { landmark: 'alhambra', on: '2011-06-27' },
  { landmark: 'mont-saint-michel', on: '2013-08-17' },
  { landmark: 'blenheim-palace', on: '2020-09-12' },
  { landmark: 'frontiers-of-the-roman-empire-hadrian-s-wall', on: '2021-05-02' },
  { landmark: 'piazza-del-duomo-pisa', on: '2026-09-23' },
];

export const HANNAH_CAPITALS = [
  'London', 'Edinburgh', 'Cardiff', 'Belfast', 'Dublin', 'Paris', 'Amsterdam', 'Athens', 'Lisbon', 'Reykjavík', 'New Delhi',
  'Oslo', 'Cairo', 'Bangkok', 'Hanoi', 'Buenos Aires', 'Cape Town', 'Havana', 'Lima', 'Tokyo', 'Rome', 'Canberra',
];

// Life's One Shots. `photos`: picks of the trip's photos (`picture` or `landmark`)
export const HANNAH_ONE_SHOTS = [
  { itemKey: 'kangaroo', seenOn: '2015-11-07', countryCode: 'AU', trip: 'australia-2015' },
  { itemKey: 'koala', seenOn: '2015-12-19', countryCode: 'AU', trip: 'australia-2015' },
  { itemKey: 'coral-reef', seenOn: '2016-01-20', countryCode: 'AU', trip: 'australia-2015', photos: { landmark: 'great-barrier-reef' } },
  { itemKey: 'humpback-whale', seenOn: '2016-07-14', countryCode: 'AU', trip: 'australia-2015' },
  { itemKey: 'sand-dunes', seenOn: '2018-04-10', countryCode: 'MA', trip: 'morocco-2018' },
  { itemKey: 'desert-camp', seenOn: '2018-04-10', countryCode: 'MA', trip: 'morocco-2018', notes: 'Mint tea under more stars than I knew existed.' },
  { itemKey: 'geyser', seenOn: '2018-06-15', countryCode: 'IS', trip: 'iceland-2018' },
  { itemKey: 'puffin', seenOn: '2018-06-16', countryCode: 'IS', trip: 'iceland-2018' },
  { itemKey: 'black-sand-beach', seenOn: '2018-06-17', countryCode: 'IS', trip: 'iceland-2018' },
  { itemKey: 'midnight-sun', seenOn: '2018-06-21', countryCode: 'IS', trip: 'iceland-2018' },
  { itemKey: 'iceland-ring-road', seenOn: '2018-06-22', countryCode: 'IS', trip: 'iceland-2018', photos: { landmark: 'vatnajokull-national-park' } },
  { itemKey: 'fjord', seenOn: '2019-07-07', countryCode: 'NO', trip: 'norway-2019', photos: { landmark: 'west-norwegian-fjords-geirangerfjord' } },
  { itemKey: 'nile-cruise', seenOn: '2022-10-26', countryCode: 'EG', trip: 'egypt-2022', photos: { landmark: 'ancient-thebes-luxor' } },
  { itemKey: 'calving-glacier', seenOn: '2024-01-09', countryCode: 'AR', trip: 'antarctica-2024', photos: { landmark: 'perito-moreno-glacier' } },
  { itemKey: 'drake-passage', seenOn: '2024-01-13', countryCode: 'AQ', trip: 'antarctica-2024' },
  { itemKey: 'icebergs', seenOn: '2024-01-15', countryCode: 'AQ', trip: 'antarctica-2024', photos: { picture: 'heard-and-mcdonald-islands' } },
  { itemKey: 'antarctic-circle', seenOn: '2024-01-17', countryCode: 'AQ', trip: 'antarctica-2024' },
  { itemKey: 'great-migration', seenOn: '2024-08-05', countryCode: 'TZ', trip: 'africa-2024', photos: [{ picture: 'people/tz-safari-1' }, { picture: 'people/tz-safari-9' }] },
  { itemKey: 'lion', seenOn: '2024-08-04', countryCode: 'TZ', trip: 'africa-2024', photos: { picture: 'people/tz-safari-5' } },
  { itemKey: 'african-elephant', seenOn: '2024-08-06', countryCode: 'TZ', trip: 'africa-2024', photos: { picture: 'people/tz-safari-2' } },
  { itemKey: 'giraffe', seenOn: '2024-08-04', countryCode: 'TZ', trip: 'africa-2024' },
  { itemKey: 'zebra', seenOn: '2024-08-05', countryCode: 'TZ', trip: 'africa-2024' },
  { itemKey: 'wildebeest', seenOn: '2024-08-05', countryCode: 'TZ', trip: 'africa-2024' },
  { itemKey: 'hippo', seenOn: '2024-08-09', countryCode: 'TZ', trip: 'africa-2024' },
  { itemKey: 'toucan', seenOn: '2025-03-22', countryCode: 'GT', trip: 'guatemala-2025' },
  { itemKey: 'andean-condor', seenOn: '2025-08-13', countryCode: 'PE', trip: 'peru-2025' },
  { itemKey: 'llama', seenOn: '2025-08-15', countryCode: 'PE', trip: 'peru-2025', photos: { picture: 'people/pe-machu-20' } },
  { itemKey: 'inca-trail', seenOn: '2025-08-17', countryCode: 'PE', trip: 'peru-2025', photos: [{ picture: 'people/pe-machu-4' }, { picture: 'people/pe-machu-3' }] },
  { itemKey: 'hot-air-balloon', seenOn: '2025-10-22', countryCode: 'TR', trip: 'turkey-2025', photos: { landmark: 'goreme-and-cappadocia' } },
  { itemKey: 'cherry-blossom', seenOn: '2026-03-29', countryCode: 'JP', trip: 'japan-2026', photos: [{ picture: 'people/jp-hanami-12' }, { picture: 'people/jp-hanami-1' }] },
  { itemKey: 'shinkansen', seenOn: '2026-04-02', countryCode: 'JP', trip: 'japan-2026' },
  { itemKey: 'northern-lights', seenOn: '2026-12-16', countryCode: 'NO', trip: 'norway-2026', notes: 'Green, then pink, right over the harbour.', photos: { picture: 'vega-archipelago' } },
];

export const HANNAH_MOMENTS = [
  { kind: 'BORN', title: 'Born in Bristol', happenedOn: '1992-05-14', countryCode: 'XE', placeName: 'Bristol' },
  { kind: 'FIRST_TRIP', title: 'My first trip abroad', text: 'Fifteen, a school coach and the Eiffel Tower.', happenedOn: '2009-07-06', countryCode: 'FR', landmark: 'eiffel-tower', trip: 'paris-2009', photos: [{ landmark: 'eiffel-tower', trip: 'paris-2009' }, { landmark: 'paris-banks-of-the-seine', trip: 'paris-2009' }, { landmark: 'camino-de-santiago-france-saint-jacques-tower', trip: 'paris-2009' }, { landmark: 'palace-of-fontainebleau', trip: 'paris-2009' }] },
  { kind: 'SHOW', title: 'Flamenco in the Gothic Quarter', happenedOn: '2011-06-26', countryCode: 'ES', placeName: 'Barcelona', trip: 'barcelona-2011' },
  { kind: 'GRADUATED', title: 'Graduated from Manchester', happenedOn: '2013-07-12', countryCode: 'XE', placeName: 'Manchester' },
  { kind: 'MOVED_HERE', title: 'Moved to London', happenedOn: '2014-09-01', datePrecision: 'MONTH', countryCode: 'XE', placeName: 'London' },
  { kind: 'MET_SOMEONE', title: 'Met Ben on the ferry to Santorini', happenedOn: '2014-07-15', countryCode: 'GR', landmark: 'santorini', trip: 'greece-2014', photos: { landmark: 'santorini', trip: 'greece-2014' } },
  { kind: 'MOVED_HERE', title: 'Off to Sydney for a year', happenedOn: '2015-10-03', countryCode: 'AU', placeName: 'Sydney', trip: 'australia-2015', photos: { landmark: 'sydney-opera-house', trip: 'australia-2015' } },
  { kind: 'ENGAGEMENT', title: 'Engaged at Uluru', happenedOn: '2016-04-05', countryCode: 'AU', landmark: 'uluru-kata-tjuta-national-park', trip: 'australia-2015', spot: { latitude: -25.3444, longitude: 131.0369, shared: true }, photos: { landmark: 'uluru-kata-tjuta-national-park', trip: 'australia-2015' } },
  { kind: 'WEDDING', title: 'Married in the Cotswolds', happenedOn: '2017-06-17', countryCode: 'XE', placeName: 'The Cotswolds' },
  { kind: 'SAW_OR_DID', title: 'A night in the desert', happenedOn: '2018-04-08', countryCode: 'MA', placeName: 'Merzouga', trip: 'morocco-2018', hidden: true },
  { kind: 'NEW_JOB', title: 'New job, more holiday', happenedOn: '2019-01-07', countryCode: 'XE', placeName: 'London' },
  { kind: 'HIKE', title: 'Plitvice boardwalks', happenedOn: '2022-05-30', countryCode: 'HR', landmark: 'plitvice-lakes-national-park', trip: 'croatia-2022', photos: { landmark: 'plitvice-lakes-national-park', trip: 'croatia-2022' } },
  { kind: 'DIVE', title: 'First dive in the Red Sea', happenedOn: '2022-10-30', countryCode: 'EG', placeName: 'Hurghada', trip: 'egypt-2022', peopleMet: ['Karim, our dive guide'], photos: [{ picture: 'people/act-dive-2' }, { picture: 'people/act-dive-4' }] },
  { kind: 'SAFARI', title: 'Dawn game drive', text: 'A lioness walked right past the jeep.', happenedOn: '2024-08-05', countryCode: 'TZ', landmark: 'serengeti-national-park', trip: 'africa-2024', peopleMet: ['Joseph'], photos: [{ picture: 'people/tz-safari-1' }, { picture: 'people/tz-safari-14' }] },
  { kind: 'HIKE', title: 'Up Table Mountain', happenedOn: '2024-08-15', countryCode: 'ZA', landmark: 'table-mountain', trip: 'africa-2024', photos: { landmark: 'table-mountain', trip: 'africa-2024' } },
  { kind: 'TOUR', title: 'Tikal at sunrise', happenedOn: '2025-03-21', countryCode: 'GT', landmark: 'tikal', trip: 'guatemala-2025', photos: { landmark: 'tikal', trip: 'guatemala-2025' } },
  { kind: 'HIKE', title: 'Dead Woman’s Pass', text: '4,215 metres. I may have cried.', happenedOn: '2025-08-15', countryCode: 'PE', placeName: 'The Inca Trail', trip: 'peru-2025', peopleMet: ['Rosa', 'Diego'], photos: { picture: 'people/pe-machu-3' } },
  { kind: 'SAW_OR_DID', title: 'Sunrise over Machu Picchu', happenedOn: '2025-08-17', countryCode: 'PE', landmark: 'machu-picchu', trip: 'peru-2025', photos: [{ picture: 'people/pe-machu-4' }, { picture: 'people/pe-machu-8' }] },
  { kind: 'MEAL', title: 'Ramen at midnight', happenedOn: '2026-03-29', countryCode: 'JP', placeName: 'Tokyo', trip: 'japan-2026', photos: [{ picture: 'people/jp-ramen-9' }, { picture: 'people/jp-ramen-2' }, { picture: 'people/jp-ramen-15' }] },
  { kind: 'CELEBRATION', title: 'Hanami in Ueno Park', happenedOn: '2026-03-30', countryCode: 'JP', placeName: 'Tokyo', trip: 'japan-2026', photos: [{ picture: 'people/jp-hanami-12' }, { picture: 'people/jp-hanami-1' }, { picture: 'people/jp-hanami-9' }, { picture: 'people/jp-hanami-7' }] },
  { kind: 'SAW_OR_DID', title: 'Temples in kimono', text: 'Hired kimono for the day, from Kiyomizu-dera to the Golden Pavilion.', happenedOn: '2026-04-03', countryCode: 'JP', placeName: 'Kyoto', landmark: 'historic-monuments-of-ancient-kyoto', trip: 'japan-2026', photos: [{ picture: 'people/jp-kimono-10' }, { picture: 'people/jp-kimono-17' }, { picture: 'people/jp-kimono-2' }, { picture: 'people/jp-kimono-6' }] },
  { kind: 'TOUR', title: 'Fushimi Inari after dark', happenedOn: '2026-04-04', countryCode: 'JP', placeName: 'Kyoto', trip: 'japan-2026', photos: [{ picture: 'people/jp-inari-8' }, { picture: 'people/jp-inari-13' }] },
  { kind: 'TOUR', title: 'Under the Colosseum', happenedOn: '2026-09-19', countryCode: 'IT', landmark: 'colosseum', trip: 'italy-2026', spot: { latitude: 41.8902, longitude: 12.4922, shared: true }, photos: [{ picture: 'people/it-colosseum-2' }, { picture: 'people/it-colosseum-4' }] },
  { kind: 'MEAL', title: 'Best carbonara of my life', happenedOn: '2026-09-20', countryCode: 'IT', placeName: 'Trastevere', trip: 'italy-2026', photos: [{ picture: 'people/it-food-9' }, { picture: 'people/it-food-13' }] },
  { kind: 'SAW_OR_DID', title: 'A gondola at golden hour', happenedOn: '2026-09-26', countryCode: 'IT', landmark: 'venice-and-its-lagoon', trip: 'italy-2026', photos: [{ picture: 'people/it-venice-6' }, { picture: 'people/it-venice-15' }] },
  { kind: 'BEACH', title: 'A lazy day in Positano', happenedOn: '2026-10-03', countryCode: 'IT', landmark: 'amalfi-coast', trip: 'italy-2026', photos: [{ picture: 'people/it-positano-18' }, { picture: 'people/it-positano-1' }] },
  { kind: 'SAW_OR_DID', title: 'The northern lights, finally', happenedOn: '2026-12-16', countryCode: 'NO', placeName: 'Tromsø', trip: 'norway-2026', photos: { picture: 'vega-archipelago' } },
];

export const HANNAH_BUCKET_LIST = [
  { title: 'Snorkel the Great Barrier Reef', countryCode: 'AU', landmark: 'great-barrier-reef', tick: { happenedOn: '2016-01-20', trip: 'australia-2015', photos: { landmark: 'great-barrier-reef' } } },
  { title: 'Safari in the Serengeti', countryCode: 'TZ', landmark: 'serengeti-national-park', tick: { happenedOn: '2024-08-05', trip: 'africa-2024', photos: [{ picture: 'people/tz-safari-2' }, { picture: 'people/tz-safari-5' }] } },
  { title: 'Walk the Inca Trail to Machu Picchu', countryCode: 'PE', landmark: 'machu-picchu', tick: { happenedOn: '2025-08-17', trip: 'peru-2025', text: 'Four days, one sunrise, worth it.', photos: [{ picture: 'people/pe-machu-5' }, { picture: 'people/pe-machu-20' }] } },
  { title: 'A hot air balloon over Cappadocia', countryCode: 'TR', landmark: 'goreme-and-cappadocia', tick: { happenedOn: '2025-10-22', trip: 'turkey-2025', photos: { landmark: 'goreme-and-cappadocia' } } },
  { title: 'Cherry blossom season in Japan', countryCode: 'JP', tick: { happenedOn: '2026-03-30', trip: 'japan-2026', photos: [{ picture: 'people/jp-hanami-1' }, { picture: 'people/jp-hanami-12' }] } },
  { title: 'Ride a gondola in Venice', countryCode: 'IT', landmark: 'venice-and-its-lagoon', tick: { happenedOn: '2026-09-26', trip: 'italy-2026', photos: [{ picture: 'people/it-venice-20' }, { picture: 'people/it-venice-6' }] } },
  { title: 'See the northern lights', countryCode: 'NO', tick: { happenedOn: '2026-12-16', trip: 'norway-2026', text: 'Three nights of cloud, then this.', photos: { picture: 'vega-archipelago' } } },
  { title: 'Carnival in Rio', countryCode: 'BR', landmark: 'christ-the-redeemer' },
  { title: 'Midsummer in Sweden', countryCode: 'SE', notes: 'Flower crowns and a lake.' },
  { title: 'Petra by candlelight', countryCode: 'JO', landmark: 'petra' },
  { title: 'Everest base camp', countryCode: 'NP', landmark: 'sagarmatha-national-park' },
  { title: 'See the Galápagos', countryCode: 'EC' },
  { title: 'Ride the Trans-Siberian railway' },
];

export const HANNAH_SHOWS = [
  { title: 'Italian autumn', seconds: 5, order: 'taken', from: { trip: 'italy-2026' } },
  { title: 'Cherry blossom in Japan', seconds: 5, order: 'taken', from: { trip: 'japan-2026' } },
  { title: 'Safari and the Cape', seconds: 5, order: 'taken', from: { trip: 'africa-2024' } },
  { title: 'The Inca Trail', seconds: 5, order: 'taken', from: { trip: 'peru-2025' } },
  { title: 'A year in Australia', seconds: 3, order: 'taken', from: { country: 'AU' } },
  { title: 'Ten years of travel', seconds: 8, order: 'chosen', from: { every: 9 }, max: 60 },
];

export const HANNAH_GUESS_GAME = {
  title: 'Guess where Hannah was',
  landmarks: ['colosseum', 'machu-picchu', 'taj-mahal', 'sydney-opera-house', 'pyramids-of-giza', 'golden-gate-bridge', 'hagia-sophia', 'santorini'],
  // Rounds that stand in, in this order, for those with no photo on the demo map yet (their place
  // pictures still to come): landmarks with free pictures of their own
  fillIns: ['eiffel-tower', 'uluru-kata-tjuta-national-park', 'westminster-palace-and-abbey', 'ha-long-bay', 'nubian-monuments-abu-simbel', 'great-barrier-reef', 'humayun-s-tomb', 'historic-centre-of-naples'],
  // Friends' finished plays, each round's points (the score is their sum)
  plays: [
    { name: 'Chloe', points: [1000, 1000, 812, 1000, 1000, 764, 1000, 1000] },
    { name: 'Ben', points: [1000, 1000, 1000, 620, 1000, 1000, 455, 1000] },
    { name: 'Priya', points: [1000, 702, 1000, 1000, 389, 1000, 1000, 640] },
    { name: 'Mum', points: [1000, 418, 1000, 233, 1000, 517, 600, 0] },
    { name: 'Tom', points: [602, 1000, 0, 1000, 311, 1000, 1000, 120] },
  ],
};

export const HANNAH_POSTCARDS = [
  { kind: 'LANDMARK', countryCode: 'PE', landmark: 'machu-picchu', style: 'classic', frontFont: 'block', messageFont: 'script', message: 'Made it! Four days of walking and my legs have officially resigned. Worth every step.', toName: 'Mum', fromName: 'Hannah', sentOn: '2025-08-17' },
  { kind: 'COUNTRY', countryCode: 'JP', style: 'vintage', frontFont: 'serif', messageFont: 'pen', message: 'Cherry blossom everywhere and I have eaten ramen for breakfast. Twice. Miss you!', toName: 'Ben', fromName: 'Hannah', sentOn: '2026-03-30' },
  // Its own words on the front (the ribbon, the big name, the line under it)
  { kind: 'LANDMARK', countryCode: 'IT', landmark: 'colosseum', style: 'airmail', frontFont: 'comic', messageFont: 'typed', frontLines: ['Ciao from', 'Roma', 'Gelato count: 9'], message: 'Rome is ridiculous. Gelato count: 9. The Colosseum underground was unreal.', toName: 'Priya', fromName: 'Hannah', sentOn: '2026-09-20' },
  { kind: 'COUNTRY', countryCode: 'NO', style: 'night', frontFont: 'serif', messageFont: 'letter', message: 'Minus twelve and the sky just turned green. I may never come home.', toName: 'Mum and Dad', fromName: 'Hannah', sentOn: '2026-12-16' },
];

// Pins on the country maps. A visit's `photos`: its trip's photos by picture
export const HANNAH_PINS = [
  {
    countryCode: 'IT',
    name: 'Da Enzo al 29',
    notes: 'Trastevere. Book ahead, order the carbonara.',
    latitude: 41.8885,
    longitude: 12.4769,
    hidden: false,
    visits: [{ visitedOn: '2026-09-20', notes: 'Carbonara and a carafe of the house white.', photos: { trip: 'italy-2026', pictures: ['people/it-food-9', 'people/it-food-13'] } }],
  },
  {
    countryCode: 'JP',
    name: 'Ramen in Shibuya',
    latitude: 35.6609,
    longitude: 139.7006,
    hidden: false,
    visits: [{ visitedOn: '2026-03-29', photos: { trip: 'japan-2026', pictures: ['people/jp-ramen-9'] } }],
  },
  {
    countryCode: 'PE',
    name: 'Café in San Blas',
    notes: 'Coca tea before the trail.',
    latitude: -13.5159,
    longitude: -71.9773,
    hidden: true,
    visits: [{ visitedOn: '2025-08-11' }],
  },
];

// The states on her country maps
export const HANNAH_STATES = {
  US: ['US-CA', 'US-NV', 'US-AZ', 'US-UT'],
  AU: ['AUS-2654', 'AU-QLD', 'AU-NT', 'AU-VIC', 'AU-TAS'],
  JP: ['JP-13', 'JP-14', 'JP-26', 'JP-29', 'JP-28', 'JP-34', 'JP-27'],
  IT: ['IT-RM', 'IT-FI', 'IT-PI', 'IT-SI', 'IT-VE', 'IT-SP', 'IT-SA', 'IT-NA'],
};

export const HANNAH_GOALS = [
  { kind: 'COUNTRY_COUNT', title: '40 countries by 35', target: 40, deadline: '2027-05-14' },
  { kind: 'COUNTRY_LIST', title: 'Next on the list', countryCodes: ['BR', 'SE', 'KR', 'JO', 'NP'] },
  { kind: 'REGION', region: 'british-isles' },
  { kind: 'REGION', region: 'southeast-asia' },
  { kind: 'LANDMARK_COUNT', target: 100 },
];

// The strings, planned so they never tangle: three lines out from home (south through
// Africa, east through Asia to Oceania, west through the Americas to Antarctica), each place
// on at most two, none among Europe's small countries; and three planned
export const HANNAH_STRINGS = {
  visited: [
    ['XE', 'MA'], ['MA', 'EG'], ['EG', 'TZ'], ['TZ', 'ZA'],
    ['XE', 'IN'], ['IN', 'TH'], ['TH', 'VN'], ['VN', 'ID'], ['ID', 'AU'], ['AU', 'NZ'],
    ['XE', 'IS'], ['IS', 'US'], ['US', 'CU'], ['CU', 'GT'], ['GT', 'PE'], ['PE', 'AR'], ['AR', 'AQ'],
  ],
  planned: [['XE', 'SE'], ['JP', 'KR'], ['PE', 'BR'], ['EG', 'JO']],
};

// Tags by picture (the first that a photo's picture starts with)
export const SHOWCASE_PHOTO_TAGS = [
  ['people/jp-hanami-7', ['food', 'cherry blossom']],
  ['people/jp-hanami', ['cherry blossom']],
  ['people/it-food', ['food']],
  ['people/jp-ramen', ['food']],
  ['people/it-positano', ['beach']],
  ['people/it-cinqueterre', ['beach']],
  ['people/tz-safari', ['wildlife', 'safari']],
  ['people/act-dive', ['diving']],
  ['people/vn-hoian', ['night']],
  ['people/jp-shibuya', ['city']],
  ['people/pe-machu', ['hiking']],
  ['people/jp-inari', ['temples']],
  ['people/jp-kimono', ['temples']],
  ['people/it-venice', ['boats']],
  ['serengeti', ['wildlife', 'safari']],
  ['ngorongoro', ['wildlife', 'safari']],
  ['great-barrier-reef', ['diving', 'beach']],
  ['santorini', ['beach', 'sunset']],
  ['amalfi-coast', ['beach']],
  ['table-mountain', ['hiking']],
  ['machu-picchu', ['hiking']],
  ['mount-fuji', ['mountains']],
  ['vinales', ['hiking']],
  ['yosemite', ['hiking']],
  ['grand-canyon', ['hiking']],
  ['milford-sound', ['mountains']],
  ['west-norwegian-fjords', ['mountains']],
  ['vega-archipelago', ['northern lights']],
  ['rock-art-of-alta', ['northern lights']],
  ['historic-monuments-of-ancient-kyoto', ['temples']],
  ['grand-palace', ['temples']],
  ['historic-centre-of-florence', ['city']],
  ['historic-centre-of-rome', ['city']],
];

export const HANNAH_HISTORY = {
  trips: HANNAH_TRIPS,
  loosePhotos: HANNAH_LOOSE_PHOTOS,
  visits: HANNAH_VISITS,
  ticks: HANNAH_TICKS,
  capitals: HANNAH_CAPITALS,
  oneShots: HANNAH_ONE_SHOTS,
  moments: HANNAH_MOMENTS,
  bucketList: HANNAH_BUCKET_LIST,
  shows: HANNAH_SHOWS,
  guessGame: HANNAH_GUESS_GAME,
  postcards: HANNAH_POSTCARDS,
  pins: HANNAH_PINS,
  states: HANNAH_STATES,
  goals: HANNAH_GOALS,
  strings: HANNAH_STRINGS,
  photoTags: SHOWCASE_PHOTO_TAGS,
};

// Ben on Hannah's couple's and family maps (his own login, a friend below)
export const BEN_TRAVELLER = { name: 'Ben', lastName: 'Taylor', birthDate: '1990-09-02', birthCountryCode: 'GB', nationalityCode: 'GB', homeCountryCode: 'GB', favouriteCountryCode: 'NZ' };

// --- Hannah & Ben's travels (a couple's) --------------------------------------------------------

export const COUPLE_MAP = {
  name: 'Hannah & Ben’s travels',
  passportColour: 'NAVY',
  travellers: ['hannah', 'ben'],
  history: {
    trips: [
      {
        key: 'greece-2014',
        title: 'Where it started: Santorini',
        status: 'COMPLETED',
        startDate: '2014-07-15',
        endDate: '2014-07-26',
        per: 6,
        stops: [
          { countryCode: 'GR', placeName: 'Santorini', landmark: 'santorini', arriveOn: '2014-07-15', leaveOn: '2014-07-21' },
          { countryCode: 'GR', placeName: 'Mykonos', landmark: 'delos', arriveOn: '2014-07-21', leaveOn: '2014-07-26' },
        ],
      },
      {
        key: 'new-zealand-2016',
        title: 'New Zealand road trip',
        status: 'COMPLETED',
        startDate: '2016-03-05',
        endDate: '2016-03-19',
        per: 7,
        stops: [
          { countryCode: 'NZ', placeName: 'Queenstown', landmark: 'milford-sound', arriveOn: '2016-03-05', leaveOn: '2016-03-12' },
          { countryCode: 'NZ', placeName: 'Tongariro', landmark: 'tongariro-national-park', arriveOn: '2016-03-13', leaveOn: '2016-03-19' },
        ],
      },
      {
        key: 'honeymoon-2017',
        title: 'Honeymoon in Bali',
        status: 'COMPLETED',
        startDate: '2017-06-20',
        endDate: '2017-07-02',
        per: 8,
        stops: [{ countryCode: 'ID', placeName: 'Ubud', landmark: 'bali-subak-landscape', sights: ['borobudur-temple'], arriveOn: '2017-06-20', leaveOn: '2017-07-02' }],
      },
      {
        key: 'norway-2019',
        title: 'Fjords by boat',
        status: 'COMPLETED',
        startDate: '2019-07-04',
        endDate: '2019-07-11',
        per: 6,
        stops: [
          { countryCode: 'NO', placeName: 'Bergen', landmark: 'bryggen', arriveOn: '2019-07-04', leaveOn: '2019-07-06' },
          { countryCode: 'NO', placeName: 'Geiranger', landmark: 'west-norwegian-fjords-geirangerfjord', arriveOn: '2019-07-06', leaveOn: '2019-07-11' },
        ],
      },
      {
        key: 'egypt-2022',
        title: 'Five years on the Nile',
        status: 'COMPLETED',
        startDate: '2022-10-21',
        endDate: '2022-10-28',
        per: 6,
        stops: [
          { countryCode: 'EG', placeName: 'Cairo', landmark: 'pyramids-of-giza', arriveOn: '2022-10-21', leaveOn: '2022-10-24' },
          { countryCode: 'EG', placeName: 'Luxor', landmark: 'ancient-thebes-luxor', arriveOn: '2022-10-24', leaveOn: '2022-10-28' },
        ],
      },
      {
        key: 'usa-2023',
        title: 'West Coast road trip',
        status: 'COMPLETED',
        startDate: '2023-06-09',
        endDate: '2023-06-24',
        per: 6,
        stops: [
          { countryCode: 'US', placeName: 'San Francisco', landmark: 'golden-gate-bridge', arriveOn: '2023-06-09', leaveOn: '2023-06-13' },
          { countryCode: 'US', placeName: 'Yosemite', landmark: 'yosemite-national-park', arriveOn: '2023-06-13', leaveOn: '2023-06-17' },
          { countryCode: 'US', placeName: 'The Grand Canyon', landmark: 'grand-canyon-national-park', arriveOn: '2023-06-19', leaveOn: '2023-06-24' },
        ],
      },
      {
        key: 'italy-2026',
        title: 'Italian autumn',
        status: 'COMPLETED',
        startDate: '2026-09-18',
        endDate: '2026-09-28',
        per: 4,
        stops: [
          { countryCode: 'IT', placeName: 'Rome', landmark: 'colosseum', sights: ['historic-centre-of-rome'], arriveOn: '2026-09-18', leaveOn: '2026-09-22' },
          { countryCode: 'IT', placeName: 'Venice', landmark: 'venice-and-its-lagoon', arriveOn: '2026-09-25', leaveOn: '2026-09-28' },
        ],
        // Ben's flights in the friends' flights challenge (his challenges count this map)
        flights: [
          ['LHR', 'FCO', '2026-09-18', 'BA', 'BA548'],
          ['VCE', 'LHR', '2026-09-28', 'BA', 'BA2589'],
        ],
      },
    ],
    loosePhotos: [
      { countryCode: 'XE', landmark: 'westminster-palace-and-abbey', count: 6, on: '2017-06-17', caption: 'Wedding day' },
      { countryCode: 'XC', landmark: 'old-and-new-towns-of-edinburgh', count: 6, on: '2021-10-09' },
      { countryCode: 'AU', landmark: 'uluru-kata-tjuta-national-park', count: 5, on: '2016-04-05' },
    ],
    visits: [{ countryCode: 'XE', status: 'LIVED', firstVisitedOn: '1990-01-01', notes: 'Home.' }, { countryCode: 'XB', status: 'VISITED', firstVisitedOn: '2017-06-20' }],
    moments: [
      { kind: 'MET_SOMEONE', title: 'We met on the ferry to Santorini', happenedOn: '2014-07-15', countryCode: 'GR', landmark: 'santorini', trip: 'greece-2014', photos: { landmark: 'santorini', trip: 'greece-2014' } },
      { kind: 'ENGAGEMENT', title: 'Engaged at Uluru', happenedOn: '2016-04-05', countryCode: 'AU', landmark: 'uluru-kata-tjuta-national-park', photos: { landmark: 'uluru-kata-tjuta-national-park' } },
      { kind: 'WEDDING', title: 'Our wedding', happenedOn: '2017-06-17', countryCode: 'XE', placeName: 'The Cotswolds', photos: { landmark: 'westminster-palace-and-abbey' } },
      { kind: 'ANNIVERSARY', title: 'Five years married', happenedOn: '2022-10-26', countryCode: 'EG', landmark: 'ancient-thebes-luxor', trip: 'egypt-2022', photos: { landmark: 'ancient-thebes-luxor', trip: 'egypt-2022' } },
    ],
    oneShots: [
      { itemKey: 'nile-cruise', seenOn: '2022-10-26', countryCode: 'EG', trip: 'egypt-2022' },
      { itemKey: 'fjord', seenOn: '2019-07-07', countryCode: 'NO', trip: 'norway-2019' },
      { itemKey: 'pacific-coast-highway', seenOn: '2023-06-12', countryCode: 'US', trip: 'usa-2023' },
    ],
    capitals: ['London', 'Edinburgh', 'Athens', 'Oslo', 'Cairo', 'Rome'],
    goals: [{ kind: 'COUNTRY_COUNT', title: '20 countries together', target: 20 }],
    photoTags: SHOWCASE_PHOTO_TAGS,
  },
};

// --- The Taylors (a family's) -------------------------------------------------------------------

export const FAMILY_MAP = {
  name: 'The Taylors',
  passportColour: 'GREEN',
  travellers: ['hannah', 'ben', 'joel', 'claire'],
  children: {
    joel: { name: 'Joel', lastName: 'Taylor', birthDate: '2018-02-03', birthCountryCode: 'GB', nationalityCode: 'GB', homeCountryCode: 'GB', favouriteCountryCode: 'TZ' },
    claire: { name: 'Claire', lastName: 'Taylor', birthDate: '2021-03-19', birthCountryCode: 'GB', nationalityCode: 'GB', homeCountryCode: 'GB', favouriteCountryCode: 'JP' },
  },
  history: {
    trips: [
      {
        key: 'cornwall-2019',
        title: 'Joel’s first holiday',
        status: 'COMPLETED',
        startDate: '2019-08-10',
        endDate: '2019-08-17',
        per: 7,
        who: ['hannah', 'ben', 'joel'],
        stops: [{ countryCode: 'XE', placeName: 'Cornwall', landmark: 'cornwall-and-west-devon-mining-landscape', sights: ['jurassic-coast'], arriveOn: '2019-08-10', leaveOn: '2019-08-17' }],
      },
      {
        key: 'lakes-2022',
        title: 'The Lake District',
        status: 'COMPLETED',
        startDate: '2022-07-23',
        endDate: '2022-07-30',
        per: 7,
        stops: [{ countryCode: 'XE', placeName: 'Windermere', landmark: 'lake-district', arriveOn: '2022-07-23', leaveOn: '2022-07-30' }],
      },
      {
        key: 'paris-2023',
        title: 'Paris at Easter',
        status: 'COMPLETED',
        startDate: '2023-04-06',
        endDate: '2023-04-10',
        per: 6,
        stops: [{ countryCode: 'FR', placeName: 'Paris', landmark: 'eiffel-tower', sights: ['palace-of-versailles'], arriveOn: '2023-04-06', leaveOn: '2023-04-10' }],
      },
      {
        key: 'africa-2024',
        title: 'Safari and the Cape',
        status: 'COMPLETED',
        startDate: '2024-08-02',
        endDate: '2024-08-19',
        per: 6,
        stops: [
          { countryCode: 'TZ', placeName: 'The Serengeti', landmark: 'serengeti-national-park', arriveOn: '2024-08-03', leaveOn: '2024-08-08' },
          { countryCode: 'ZA', placeName: 'Cape Town', landmark: 'table-mountain', arriveOn: '2024-08-13', leaveOn: '2024-08-19' },
        ],
      },
      {
        key: 'portugal-2025',
        title: 'Beach week in the Algarve',
        status: 'COMPLETED',
        startDate: '2025-07-19',
        endDate: '2025-07-26',
        per: 6,
        stops: [{ countryCode: 'PT', placeName: 'Lisbon', landmark: 'tower-of-belem', sights: ['sintra'], arriveOn: '2025-07-19', leaveOn: '2025-07-26' }],
      },
      {
        key: 'japan-2026',
        title: 'Japan with the kids',
        status: 'COMPLETED',
        startDate: '2026-03-27',
        endDate: '2026-04-09',
        per: 5,
        stops: [
          { countryCode: 'JP', placeName: 'Kyoto', landmark: 'historic-monuments-of-ancient-kyoto', arriveOn: '2026-04-02', leaveOn: '2026-04-06' },
          { countryCode: 'JP', placeName: 'Hiroshima', landmark: 'itsukushima-shrine', arriveOn: '2026-04-07', leaveOn: '2026-04-09' },
        ],
      },
    ],
    loosePhotos: [{ countryCode: 'XW', landmark: 'castles-of-king-edward-in-gwynedd', count: 6, on: '2021-08-15' }],
    visits: [{ countryCode: 'XE', status: 'LIVED', firstVisitedOn: '2018-02-03', notes: 'Home.' }],
    moments: [
      { kind: 'BORN', title: 'Joel was born', happenedOn: '2018-02-03', countryCode: 'XE', placeName: 'London', who: ['joel'] },
      { kind: 'FIRST_TRIP', title: 'Joel’s first holiday', happenedOn: '2019-08-10', countryCode: 'XE', placeName: 'Cornwall', trip: 'cornwall-2019', who: ['joel'] },
      { kind: 'BORN', title: 'Claire was born', happenedOn: '2021-03-19', countryCode: 'XE', placeName: 'London', who: ['claire'] },
      { kind: 'SAFARI', title: 'Joel’s first lion', happenedOn: '2024-08-05', countryCode: 'TZ', landmark: 'serengeti-national-park', trip: 'africa-2024', photos: { landmark: 'serengeti-national-park', trip: 'africa-2024' } },
    ],
    oneShots: [
      { itemKey: 'lion', seenOn: '2024-08-04', countryCode: 'TZ', trip: 'africa-2024' },
      { itemKey: 'giraffe', seenOn: '2024-08-04', countryCode: 'TZ', trip: 'africa-2024' },
      { itemKey: 'cherry-blossom', seenOn: '2026-04-03', countryCode: 'JP', trip: 'japan-2026' },
    ],
    photoTags: SHOWCASE_PHOTO_TAGS,
  },
};

// --- Friends ------------------------------------------------------------------------------------

// Lived in: a place written out as home
const home = (countryCode, firstVisitedOn, notes) => ({ countryCode, status: 'LIVED', firstVisitedOn, notes });

// A friend's stop: `sights` are the other landmarks photographed there
const stop = (countryCode, placeName, landmark, arriveOn, leaveOn, sights) => ({ countryCode, placeName, landmark, arriveOn, leaveOn, ...(sights ? { sights } : {}) });

// A friend's trip, done: four photos of each landmark (the friends aren't pictured, so their
// photos may be the same as anyone's), flights `[from, to, on, airline]` with a number made up
const friendTrip = (key, title, startDate, endDate, stops, flights = [], more = {}) => ({
  key,
  title,
  status: 'COMPLETED',
  startDate,
  endDate,
  per: 4,
  stops,
  flights: flights.map(([from, to, on, airline], i) => [from, to, on, airline, `${airline}${100 + ((key.length * 37 + i * 211) % 800)}`]),
  ...more,
});

// Each a login and a map of their own (as seed/travelHistory.js takes a history), with enough
// to fill the challenges, the Vs groups and the guess game: trips through the years and in 2026,
// flights, capitals, One Shots, a bucket list with things ticked off. Ben's challenges count the
// couple's map (his photos with Hannah are there), his Vs place his own map.
// `subscription`: a paying friend's plan, made up as Hannah's is.
export const FRIENDS = [
  {
    key: 'ben',
    email: 'bentaylor@myplanetview.me',
    name: 'Ben Taylor',
    mapName: 'Ben’s map',
    history: {
      trips: [
        friendTrip('prague-2017', 'Stag do in Prague', '2017-05-12', '2017-05-15', [stop('CZ', 'Prague', 'prague-castle', '2017-05-12', '2017-05-15', ['historic-centre-of-prague'])], [
          ['LHR', 'PRG', '2017-05-12', 'BA'],
          ['PRG', 'LHR', '2017-05-15', 'BA'],
        ]),
        friendTrip('berlin-2018', 'Berlin with the lads', '2018-10-05', '2018-10-08', [stop('DE', 'Berlin', 'brandenburg-gate', '2018-10-05', '2018-10-08')], [
          ['LHR', 'BER', '2018-10-05', 'BA'],
          ['BER', 'LHR', '2018-10-08', 'BA'],
        ]),
        friendTrip('new-york-2022', 'Work trip to New York', '2022-03-14', '2022-03-18', [stop('US', 'New York', 'statue-of-liberty', '2022-03-14', '2022-03-18')], [
          ['LHR', 'JFK', '2022-03-14', 'BA'],
          ['JFK', 'LHR', '2022-03-18', 'VS'],
        ]),
        friendTrip('austria-2024', 'Ski trip in Austria', '2024-02-10', '2024-02-17', [stop('AT', 'Hallstatt', 'hallstatt-dachstein-salzkammergut', '2024-02-10', '2024-02-17', ['historic-centre-of-salzburg'])], [
          ['LHR', 'MUC', '2024-02-10', 'LH'],
          ['MUC', 'LHR', '2024-02-17', 'LH'],
        ]),
        friendTrip('portugal-2025', 'Golf in the Algarve', '2025-04-24', '2025-04-28', [stop('PT', 'Lisbon', 'tower-of-belem', '2025-04-24', '2025-04-28')], [
          ['LGW', 'LIS', '2025-04-24', 'TP'],
          ['LIS', 'LGW', '2025-04-28', 'TP'],
        ]),
        { key: 'dublin-2027', title: 'Lads’ trip to Dublin', status: 'PLANNED', startDate: '2027-03-05', endDate: '2027-03-08', stops: [{ countryCode: 'IE', placeName: 'Dublin', landmark: 'bru-na-boinne', arriveOn: '2027-03-05', leaveOn: '2027-03-08' }] },
      ],
      visits: [home('XE', '1990-09-02', 'Born in Leeds, London since 2012.'), ...visited(['FR', 'ES', 'NL', 'GR', 'NZ', 'AU', 'ID', 'NO', 'EG', 'TZ', 'ZA', 'JP', 'IT'], '2014-07-15')],
      capitals: ['London', 'Edinburgh', 'Paris', 'Madrid', 'Amsterdam', 'Athens', 'Prague', 'Berlin', 'Vienna', 'Lisbon', 'Oslo', 'Cairo', 'Rome', 'Tokyo', 'Washington, D.C.'],
      oneShots: [
        { itemKey: 'lion', seenOn: '2024-08-04', countryCode: 'TZ' },
        { itemKey: 'african-elephant', seenOn: '2024-08-06', countryCode: 'TZ' },
        { itemKey: 'giraffe', seenOn: '2024-08-04', countryCode: 'TZ' },
        { itemKey: 'nile-cruise', seenOn: '2022-10-26', countryCode: 'EG' },
        { itemKey: 'shinkansen', seenOn: '2026-04-02', countryCode: 'JP' },
      ],
      bucketList: [
        { title: 'Ski in the Alps', countryCode: 'AT', tick: { happenedOn: '2024-02-12', trip: 'austria-2024' } },
        { title: 'See the Pyramids', countryCode: 'EG', landmark: 'pyramids-of-giza', tick: { happenedOn: '2022-10-22' } },
        { title: 'Watch a Grand Prix at Silverstone', countryCode: 'XE', tick: { happenedOn: '2023-07-09' } },
        { title: 'Dive the Great Barrier Reef', countryCode: 'AU', landmark: 'great-barrier-reef' },
        { title: 'A pint of Guinness in Dublin', countryCode: 'IE' },
      ],
    },
  },
  {
    key: 'priya',
    email: 'priyashah@myplanetview.me',
    name: 'Priya Shah',
    mapName: 'Priya’s passport',
    history: {
      trips: [
        friendTrip(
          'india-2018',
          'Diwali with the family',
          '2018-11-02',
          '2018-11-14',
          [stop('IN', 'Delhi', 'qutb-minar', '2018-11-02', '2018-11-08'), stop('IN', 'Agra', 'taj-mahal', '2018-11-08', '2018-11-14', ['agra-fort'])],
          [
            ['LHR', 'DEL', '2018-11-02', 'AI'],
            ['DEL', 'LHR', '2018-11-14', 'AI'],
          ],
        ),
        friendTrip(
          'sri-lanka-2019',
          'Sri Lanka by train',
          '2019-01-05',
          '2019-01-19',
          [stop('LK', 'Kandy', 'sacred-city-of-kandy', '2019-01-05', '2019-01-12', ['sigiriya']), stop('LK', 'Galle', 'galle-fort', '2019-01-12', '2019-01-19')],
          [
            ['LHR', 'CMB', '2019-01-05', 'UL'],
            ['CMB', 'LHR', '2019-01-19', 'UL'],
          ],
        ),
        friendTrip(
          'singapore-2022',
          'Singapore and Kuala Lumpur',
          '2022-11-10',
          '2022-11-20',
          [stop('SG', 'Singapore', 'marina-bay-sands', '2022-11-10', '2022-11-16', ['singapore-botanic-gardens']), stop('MY', 'Kuala Lumpur', 'petronas-towers', '2022-11-16', '2022-11-20')],
          [
            ['LHR', 'SIN', '2022-11-10', 'SQ'],
            ['SIN', 'KUL', '2022-11-16', 'MH'],
            ['KUL', 'LHR', '2022-11-20', 'MH'],
          ],
        ),
        friendTrip('dubai-2024', 'New Year in Dubai', '2024-12-28', '2025-01-03', [stop('AE', 'Dubai', 'burj-khalifa', '2024-12-28', '2025-01-03', ['sheikh-zayed-grand-mosque'])], [
          ['LHR', 'DXB', '2024-12-28', 'EK'],
          ['DXB', 'LHR', '2025-01-03', 'EK'],
        ]),
        friendTrip('amsterdam-2026', 'Work trip to Amsterdam', '2026-03-04', '2026-03-06', [stop('NL', 'Amsterdam', 'rijksmuseum', '2026-03-04', '2026-03-06', ['amsterdam-canal-ring'])], [
          ['LHR', 'AMS', '2026-03-04', 'KL'],
          ['AMS', 'LHR', '2026-03-06', 'KL'],
        ]),
        friendTrip('spain-2026', 'Seville in spring', '2026-04-10', '2026-04-15', [stop('ES', 'Seville', 'seville-cathedral-and-alcazar', '2026-04-10', '2026-04-15', ['alhambra'])], [
          ['LHR', 'SVQ', '2026-04-10', 'IB'],
          ['AGP', 'LHR', '2026-04-15', 'IB'],
        ]),
        friendTrip('vienna-2026', 'Vienna for a concert', '2026-05-14', '2026-05-17', [stop('AT', 'Vienna', 'historic-centre-of-vienna', '2026-05-14', '2026-05-17', ['schonbrunn-palace'])], [
          ['LHR', 'VIE', '2026-05-14', 'OS'],
          ['VIE', 'LHR', '2026-05-17', 'OS'],
        ]),
        friendTrip('greece-2026', 'Crete', '2026-09-05', '2026-09-12', [stop('GR', 'Crete', 'minoan-palaces-knossos', '2026-09-05', '2026-09-12', ['acropolis-of-athens', 'delphi'])], [
          ['LHR', 'HER', '2026-09-05', 'A3'],
          ['HER', 'LHR', '2026-09-12', 'A3'],
        ]),
        friendTrip('morocco-2026', 'Fez and Chefchaouen', '2026-10-24', '2026-10-29', [stop('MA', 'Fez', 'medina-of-fez', '2026-10-24', '2026-10-29', ['volubilis'])], [
          ['LGW', 'FEZ', '2026-10-24', 'FR'],
          ['FEZ', 'LGW', '2026-10-29', 'FR'],
        ]),
        friendTrip(
          'india-2026',
          'Diwali in Amritsar',
          '2026-11-06',
          '2026-11-16',
          [stop('IN', 'Amritsar', 'golden-temple', '2026-11-06', '2026-11-10'), stop('IN', 'Agra', 'taj-mahal', '2026-11-10', '2026-11-16', ['fatehpur-sikri'])],
          [
            ['LHR', 'ATQ', '2026-11-06', 'AI'],
            ['DEL', 'LHR', '2026-11-16', 'AI'],
          ],
        ),
        // A group trip: Hannah and Chloe are on it, and Hannah has it on her own map too
        {
          key: 'marrakech-2027',
          title: 'Priya’s 35th in Marrakech',
          description: 'Rooftop dinners, the souks and a hammam. Everyone’s coming.',
          status: 'PLANNED',
          startDate: '2027-05-21',
          endDate: '2027-05-25',
          stops: [{ countryCode: 'MA', placeName: 'Marrakech', landmark: 'medina-of-marrakesh', arriveOn: '2027-05-21', leaveOn: '2027-05-25' }],
        },
      ],
      visits: [home('XE', '1991-03-08', 'London born and bred.'), ...visited(['XC', 'IE', 'FR', 'IT', 'PT', 'NL', 'BE', 'DE', 'CH', 'AT', 'US', 'CA', 'TH'], '2012-06-01')],
      ticks: [{ landmark: 'eiffel-tower', on: '2015-05-02' }],
      capitals: [
        'London', 'Edinburgh', 'Dublin', 'Paris', 'Rome', 'Lisbon', 'Amsterdam', 'Brussels', 'Berlin', 'Bern', 'Vienna',
        'Madrid', 'Athens', 'New Delhi', 'Colombo', 'Singapore', 'Kuala Lumpur', 'Abu Dhabi', 'Bangkok', 'Ottawa', 'Washington, D.C.',
      ],
      oneShots: [
        { itemKey: 'peacock', seenOn: '2018-11-09', countryCode: 'IN', trip: 'india-2018' },
        { itemKey: 'asian-elephant', seenOn: '2019-01-10', countryCode: 'LK', trip: 'sri-lanka-2019' },
        { itemKey: 'desert-camp', seenOn: '2024-12-30', countryCode: 'AE', trip: 'dubai-2024' },
      ],
      moments: [
        { kind: 'MEAL', title: 'Street food in Old Delhi', happenedOn: '2018-11-04', countryCode: 'IN', placeName: 'Delhi', trip: 'india-2018' },
        { kind: 'BEACH', title: 'Balos lagoon', happenedOn: '2026-09-08', countryCode: 'GR', placeName: 'Crete', trip: 'greece-2026' },
        { kind: 'CELEBRATION', title: 'Diwali at the Golden Temple', happenedOn: '2026-11-08', countryCode: 'IN', landmark: 'golden-temple', trip: 'india-2026', photos: { landmark: 'golden-temple', trip: 'india-2026' } },
      ],
      bucketList: [
        { title: 'The Taj Mahal at sunrise', countryCode: 'IN', landmark: 'taj-mahal', tick: { happenedOn: '2018-11-09', trip: 'india-2018' } },
        { title: 'The Alhambra at sunset', countryCode: 'ES', landmark: 'alhambra', tick: { happenedOn: '2026-04-13', trip: 'spain-2026' } },
        { title: 'Diwali at the Golden Temple', countryCode: 'IN', landmark: 'golden-temple', tick: { happenedOn: '2026-11-08', trip: 'india-2026' } },
        { title: 'Float in the Dead Sea', countryCode: 'JO' },
        { title: 'See the northern lights', countryCode: 'IS' },
        { title: 'Safari in Kenya', countryCode: 'KE', landmark: 'maasai-mara' },
      ],
    },
  },
  {
    key: 'tom',
    email: 'tomwalsh@myplanetview.me',
    name: 'Tom Walsh',
    mapName: 'Tom’s travels',
    history: {
      trips: [
        friendTrip('berlin-2016', 'Berlin weekend', '2016-03-11', '2016-03-14', [stop('DE', 'Berlin', 'brandenburg-gate', '2016-03-11', '2016-03-14')], [
          ['LHR', 'BER', '2016-03-11', 'BA'],
          ['BER', 'LHR', '2016-03-14', 'BA'],
        ]),
        friendTrip('new-york-2017', 'New York for my 30th', '2017-10-12', '2017-10-17', [stop('US', 'New York', 'statue-of-liberty', '2017-10-12', '2017-10-17')], [
          ['LHR', 'JFK', '2017-10-12', 'VS'],
          ['JFK', 'LHR', '2017-10-17', 'VS'],
        ]),
        friendTrip(
          'budapest-2018',
          'Budapest and Vienna',
          '2018-05-04',
          '2018-05-10',
          [stop('HU', 'Budapest', 'buda-castle', '2018-05-04', '2018-05-07', ['budapest-banks-of-the-danube']), stop('AT', 'Vienna', 'historic-centre-of-vienna', '2018-05-07', '2018-05-10')],
          [
            ['LHR', 'BUD', '2018-05-04', 'W6'],
            ['VIE', 'LHR', '2018-05-10', 'OS'],
          ],
        ),
        friendTrip('bangkok-2019', 'Bangkok and the islands', '2019-02-08', '2019-02-20', [stop('TH', 'Bangkok', 'grand-palace', '2019-02-08', '2019-02-20', ['historic-city-of-ayutthaya'])], [
          ['LHR', 'BKK', '2019-02-08', 'TG'],
          ['BKK', 'LHR', '2019-02-20', 'TG'],
        ]),
        friendTrip('krakow-2022', 'Kraków', '2022-11-18', '2022-11-21', [stop('PL', 'Kraków', 'historic-centre-of-krakow', '2022-11-18', '2022-11-21', ['wieliczka-salt-mine'])], [
          ['LHR', 'KRK', '2022-11-18', 'BA'],
          ['KRK', 'LHR', '2022-11-21', 'BA'],
        ]),
        friendTrip('mexico-2024', 'Yucatán road trip', '2024-03-01', '2024-03-12', [stop('MX', 'The Yucatán', 'chichen-itza', '2024-03-01', '2024-03-12')], [
          ['LGW', 'CUN', '2024-03-01', 'BA'],
          ['CUN', 'LGW', '2024-03-12', 'BA'],
        ]),
        friendTrip('iceland-2026', 'Reykjavík weekend', '2026-02-20', '2026-02-23', [stop('IS', 'Reykjavík', 'ingvellir-national-park', '2026-02-20', '2026-02-23')], [
          ['LHR', 'KEF', '2026-02-20', 'FI'],
          ['KEF', 'LHR', '2026-02-23', 'FI'],
        ]),
        friendTrip('croatia-2026', 'Dubrovnik stag do', '2026-09-11', '2026-09-14', [stop('HR', 'Dubrovnik', 'old-city-of-dubrovnik', '2026-09-11', '2026-09-14', ['diocletian-s-palace-split'])], [
          ['LGW', 'DBV', '2026-09-11', 'BA'],
          ['DBV', 'LGW', '2026-09-14', 'BA'],
        ]),
        friendTrip('copenhagen-2026', 'Christmas in Copenhagen', '2026-12-04', '2026-12-07', [stop('DK', 'Copenhagen', 'tivoli-gardens', '2026-12-04', '2026-12-07', ['kronborg-castle'])], [
          ['LHR', 'CPH', '2026-12-04', 'SK'],
          ['CPH', 'LHR', '2026-12-07', 'SK'],
        ]),
        { key: 'rome-2027', title: 'Rome for the Six Nations', status: 'PLANNED', startDate: '2027-03-12', endDate: '2027-03-15', stops: [{ countryCode: 'IT', placeName: 'Rome', landmark: 'colosseum', arriveOn: '2027-03-12', leaveOn: '2027-03-15' }] },
      ],
      visits: [home('XE', '1990-06-30', 'Manchester, then London.'), ...visited(['XW', 'XC', 'XI', 'IE', 'FR', 'ES', 'PT', 'NL', 'BE', 'CH', 'IT', 'NO', 'SE', 'CZ'], '2008-06-01')],
      capitals: [
        'London', 'Cardiff', 'Edinburgh', 'Belfast', 'Dublin', 'Paris', 'Madrid', 'Lisbon', 'Amsterdam', 'Brussels', 'Bern', 'Rome', 'Oslo',
        'Stockholm', 'Prague', 'Berlin', 'Washington, D.C.', 'Budapest', 'Vienna', 'Bangkok', 'Warsaw', 'Mexico City', 'Reykjavík', 'Zagreb', 'Copenhagen',
      ],
      oneShots: [
        { itemKey: 'skydive', seenOn: '2019-02-15', countryCode: 'TH', trip: 'bangkok-2019' },
        { itemKey: 'northern-lights', seenOn: '2026-02-21', countryCode: 'IS', trip: 'iceland-2026' },
        { itemKey: 'geyser', seenOn: '2026-02-22', countryCode: 'IS', trip: 'iceland-2026' },
      ],
      moments: [{ kind: 'CELEBRATION', title: 'The stag do', happenedOn: '2026-09-12', countryCode: 'HR', landmark: 'old-city-of-dubrovnik', trip: 'croatia-2026', photos: { landmark: 'old-city-of-dubrovnik', trip: 'croatia-2026' } }],
      bucketList: [
        { title: 'See the northern lights', countryCode: 'IS', tick: { happenedOn: '2026-02-21', trip: 'iceland-2026' } },
        { title: 'Swim off the walls of Dubrovnik', countryCode: 'HR', landmark: 'old-city-of-dubrovnik', tick: { happenedOn: '2026-09-12', trip: 'croatia-2026' } },
        { title: 'England at Twickenham', countryCode: 'XE', tick: { happenedOn: '2024-03-16' } },
        { title: 'Drive Route 66', countryCode: 'US' },
        { title: 'Rome for the Six Nations', countryCode: 'IT', landmark: 'colosseum' },
      ],
    },
  },
  {
    key: 'chloe',
    email: 'chloemartin@myplanetview.me',
    name: 'Chloe Martin',
    mapName: 'Chloe’s world',
    history: {
      trips: [
        friendTrip(
          'australia-2018',
          'Six weeks in Australia',
          '2017-12-20',
          '2018-01-30',
          [stop('AU', 'Sydney', 'sydney-opera-house', '2017-12-21', '2018-01-05', ['greater-blue-mountains']), stop('AU', 'Cairns', 'great-barrier-reef', '2018-01-06', '2018-01-29')],
          [
            ['LHR', 'SYD', '2017-12-20', 'QF'],
            ['SYD', 'CNS', '2018-01-06', 'QF'],
            ['CNS', 'SYD', '2018-01-29', 'QF'],
            ['SYD', 'LHR', '2018-01-30', 'QF'],
          ],
        ),
        friendTrip(
          'vietnam-2019',
          'Vietnam and Cambodia',
          '2019-02-01',
          '2019-02-20',
          [
            stop('VN', 'Hạ Long Bay', 'ha-long-bay', '2019-02-02', '2019-02-07'),
            stop('VN', 'Hội An', 'hoi-an-ancient-town', '2019-02-07', '2019-02-12'),
            stop('KH', 'Siem Reap', 'angkor-wat', '2019-02-12', '2019-02-19'),
          ],
          [
            ['LHR', 'HAN', '2019-02-01', 'VN'],
            ['SAI', 'LHR', '2019-02-20', 'VN'],
          ],
        ),
        friendTrip('kenya-2021', 'Safari in the Maasai Mara', '2021-08-10', '2021-08-20', [stop('KE', 'The Maasai Mara', 'maasai-mara', '2021-08-11', '2021-08-19')], [
          ['LHR', 'NBO', '2021-08-10', 'KQ'],
          ['NBO', 'LHR', '2021-08-20', 'KQ'],
        ]),
        friendTrip('nepal-2022', 'Everest base camp', '2022-04-05', '2022-04-25', [stop('NP', 'The Khumbu', 'sagarmatha-national-park', '2022-04-07', '2022-04-23')], [
          ['LHR', 'KTM', '2022-04-05', 'QR'],
          ['KTM', 'LHR', '2022-04-25', 'QR'],
        ]),
        friendTrip('lisbon-2026', 'A weekend in Lisbon', '2026-02-13', '2026-02-16', [stop('PT', 'Lisbon', 'tower-of-belem', '2026-02-13', '2026-02-16', ['sintra'])], [
          ['LGW', 'LIS', '2026-02-13', 'TP'],
          ['LIS', 'LGW', '2026-02-16', 'TP'],
        ]),
        friendTrip(
          'peru-2026',
          'Peru and Bolivia',
          '2026-05-02',
          '2026-05-18',
          [stop('PE', 'Cusco', 'machu-picchu', '2026-05-03', '2026-05-11', ['historic-centre-of-cusco']), stop('BO', 'Salar de Uyuni', 'salar-de-uyuni', '2026-05-12', '2026-05-17')],
          [
            ['LHR', 'LIM', '2026-05-02', 'BA'],
            ['LIM', 'CUZ', '2026-05-03', 'LA'],
            ['CUZ', 'LPB', '2026-05-11', 'OB'],
            ['LPB', 'LIM', '2026-05-17', 'LA'],
            ['LIM', 'LHR', '2026-05-18', 'BA'],
          ],
        ),
        friendTrip('jordan-2026', 'Petra and Wadi Rum', '2026-10-10', '2026-10-16', [stop('JO', 'Petra', 'petra', '2026-10-10', '2026-10-16', ['wadi-rum'])], [
          ['LHR', 'AMM', '2026-10-10', 'RJ'],
          ['AQJ', 'LHR', '2026-10-16', 'RJ'],
        ]),
        friendTrip('germany-2026', 'Christmas markets', '2026-12-04', '2026-12-07', [stop('DE', 'Cologne', 'cologne-cathedral', '2026-12-04', '2026-12-07')], [
          ['LHR', 'CGN', '2026-12-04', 'EW'],
          ['CGN', 'LHR', '2026-12-07', 'EW'],
        ]),
        { key: 'uganda-2027', title: 'Gorillas in Uganda', status: 'PLANNED', startDate: '2027-08-14', endDate: '2027-08-24', stops: [{ countryCode: 'UG', placeName: 'Bwindi', arriveOn: '2027-08-14', leaveOn: '2027-08-24' }] },
      ],
      visits: [home('XE', '1993-08-21', 'Brighton, then London.'), ...visited(['XC', 'FR', 'ES', 'IT', 'GR', 'HR', 'NL', 'BE', 'CH', 'AT', 'CZ', 'HU', 'TR', 'EG', 'ZA', 'IN', 'TH', 'NZ', 'DE'], '2014-06-01')],
      ticks: [
        { landmark: 'pyramids-of-giza', on: '2017-03-04' },
        { landmark: 'table-mountain', on: '2015-11-10' },
      ],
      capitals: ['London', 'Edinburgh', 'Paris', 'Madrid', 'Rome', 'Athens', 'Amsterdam', 'Brussels', 'Vienna', 'Prague', 'Budapest', 'Berlin', 'Lisbon', 'Cairo', 'Nairobi', 'Kathmandu', 'Hanoi', 'Lima', 'La Paz', 'Amman'],
      oneShots: [
        { itemKey: 'kangaroo', seenOn: '2017-12-28', countryCode: 'AU', trip: 'australia-2018' },
        { itemKey: 'koala', seenOn: '2018-01-02', countryCode: 'AU', trip: 'australia-2018' },
        { itemKey: 'coral-reef', seenOn: '2018-01-10', countryCode: 'AU', trip: 'australia-2018' },
        { itemKey: 'lion', seenOn: '2021-08-12', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'leopard', seenOn: '2021-08-13', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'cheetah', seenOn: '2021-08-14', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'african-elephant', seenOn: '2021-08-12', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'rhino', seenOn: '2021-08-16', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'zebra', seenOn: '2021-08-12', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'wildebeest', seenOn: '2021-08-15', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'giraffe', seenOn: '2021-08-13', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'hippo', seenOn: '2021-08-17', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'great-migration', seenOn: '2021-08-15', countryCode: 'KE', trip: 'kenya-2021' },
        { itemKey: 'everest-base-camp', seenOn: '2022-04-18', countryCode: 'NP', trip: 'nepal-2022' },
        { itemKey: 'andean-condor', seenOn: '2026-05-05', countryCode: 'PE', trip: 'peru-2026' },
        { itemKey: 'llama', seenOn: '2026-05-07', countryCode: 'PE', trip: 'peru-2026' },
        { itemKey: 'flamingo', seenOn: '2026-05-14', countryCode: 'BO', trip: 'peru-2026' },
        { itemKey: 'salt-flat-mirror', seenOn: '2026-05-15', countryCode: 'BO', trip: 'peru-2026' },
      ],
      moments: [
        { kind: 'SAFARI', title: 'The river crossing', happenedOn: '2021-08-15', countryCode: 'KE', landmark: 'maasai-mara', trip: 'kenya-2021', photos: { landmark: 'maasai-mara', trip: 'kenya-2021' } },
        { kind: 'HIKE', title: 'Everest base camp, finally', happenedOn: '2022-04-18', countryCode: 'NP', landmark: 'sagarmatha-national-park', trip: 'nepal-2022', photos: { landmark: 'sagarmatha-national-park', trip: 'nepal-2022' } },
      ],
      bucketList: [
        { title: 'Everest base camp', countryCode: 'NP', landmark: 'sagarmatha-national-park', tick: { happenedOn: '2022-04-18', trip: 'nepal-2022' } },
        { title: 'Machu Picchu', countryCode: 'PE', landmark: 'machu-picchu', tick: { happenedOn: '2026-05-08', trip: 'peru-2026' } },
        { title: 'The salt flats at sunrise', countryCode: 'BO', landmark: 'salar-de-uyuni', tick: { happenedOn: '2026-05-15', trip: 'peru-2026' } },
        { title: 'Petra by night', countryCode: 'JO', landmark: 'petra', tick: { happenedOn: '2026-10-12', trip: 'jordan-2026' } },
        { title: 'Christmas markets in Cologne', countryCode: 'DE', landmark: 'cologne-cathedral', tick: { happenedOn: '2026-12-05', trip: 'germany-2026' } },
        { title: 'Gorillas in Uganda', countryCode: 'UG' },
        { title: 'Antarctica', countryCode: 'AQ' },
      ],
    },
  },
  {
    key: 'leo',
    email: 'leofischer@myplanetview.me',
    name: 'Leo Fischer',
    mapName: 'Leo’s map',
    // He joined with Hannah's invite code and pays for Business (her free month)
    subscription: { plan: 'REGULAR', interval: 'MONTH', since: '2026-04-02' },
    history: {
      trips: [
        friendTrip(
          'usa-2019',
          'National parks road trip',
          '2019-08-02',
          '2019-08-18',
          [
            stop('US', 'San Francisco', 'golden-gate-bridge', '2019-08-02', '2019-08-05'),
            stop('US', 'Yellowstone', 'yellowstone-national-park', '2019-08-06', '2019-08-11'),
            stop('US', 'The Grand Canyon', 'grand-canyon-national-park', '2019-08-12', '2019-08-17'),
          ],
          [
            ['HAM', 'SFO', '2019-08-02', 'LH'],
            ['LAS', 'HAM', '2019-08-18', 'LH'],
          ],
        ),
        friendTrip(
          'scandinavia-2023',
          'Copenhagen and Stockholm',
          '2023-06-20',
          '2023-06-27',
          [stop('DK', 'Copenhagen', 'tivoli-gardens', '2023-06-20', '2023-06-23'), stop('SE', 'Stockholm', 'drottningholm-palace', '2023-06-23', '2023-06-27', ['visby'])],
          [
            ['LHR', 'CPH', '2023-06-20', 'SK'],
            ['ARN', 'LHR', '2023-06-27', 'SK'],
          ],
        ),
        friendTrip('zermatt-2025', 'Ski week in Zermatt', '2025-02-08', '2025-02-15', [stop('CH', 'Zermatt', 'matterhorn', '2025-02-08', '2025-02-15', ['jungfrau-aletsch'])], [
          ['LHR', 'GVA', '2025-02-08', 'LX'],
          ['GVA', 'LHR', '2025-02-15', 'LX'],
        ]),
        friendTrip('italy-2026', 'Lake Como', '2026-06-12', '2026-06-16', [stop('IT', 'Milan', 'santa-maria-delle-grazie-the-last-supper', '2026-06-12', '2026-06-16', ['crespi-d-adda'])], [
          ['LHR', 'MXP', '2026-06-12', 'BA'],
          ['MXP', 'LHR', '2026-06-16', 'BA'],
        ]),
        { key: 'japan-2027', title: 'Japan in spring', status: 'PLANNED', startDate: '2027-03-25', endDate: '2027-04-08', stops: [{ countryCode: 'JP', placeName: 'Tokyo', landmark: 'mount-fuji', arriveOn: '2027-03-25', leaveOn: '2027-04-08' }] },
      ],
      visits: [home('DE', '1994-04-11', 'Hamburg, where I grew up.'), home('XE', '2019-09-01', 'London since 2019.'), ...visited(['AT', 'FR', 'IT', 'ES', 'NL', 'NO', 'PL', 'CZ'], '2010-06-01')],
      capitals: ['Berlin', 'London', 'Vienna', 'Paris', 'Rome', 'Madrid', 'Amsterdam', 'Oslo', 'Warsaw', 'Prague', 'Copenhagen', 'Stockholm', 'Bern', 'Washington, D.C.'],
      oneShots: [
        { itemKey: 'geyser', seenOn: '2019-08-07', countryCode: 'US', trip: 'usa-2019' },
        { itemKey: 'bison', seenOn: '2019-08-07', countryCode: 'US', trip: 'usa-2019' },
        { itemKey: 'grizzly-bear', seenOn: '2019-08-08', countryCode: 'US', trip: 'usa-2019' },
        { itemKey: 'bald-eagle', seenOn: '2019-08-09', countryCode: 'US', trip: 'usa-2019' },
        { itemKey: 'glacier-express', seenOn: '2025-02-08', countryCode: 'CH', trip: 'zermatt-2025' },
        { itemKey: 'ibex', seenOn: '2025-02-11', countryCode: 'CH', trip: 'zermatt-2025' },
      ],
      bucketList: [
        { title: 'See Old Faithful', countryCode: 'US', landmark: 'yellowstone-national-park', tick: { happenedOn: '2019-08-07', trip: 'usa-2019' } },
        { title: 'Ski under the Matterhorn', countryCode: 'CH', landmark: 'matterhorn', tick: { happenedOn: '2025-02-10', trip: 'zermatt-2025' } },
        { title: 'Lake Como by boat', countryCode: 'IT', tick: { happenedOn: '2026-06-14', trip: 'italy-2026' } },
        { title: 'Cherry blossom in Japan', countryCode: 'JP' },
        { title: 'Cycle the Danube', countryCode: 'AT' },
      ],
    },
  },
];

// The access Hannah's maps and trips give, and what her friends share with her: her own map to
// Ben (an editor), Priya and Chloe (viewers), an invite her mum hasn't accepted yet; Priya's,
// Chloe's (as an editor) and Tom's maps shared with her. `trips`: a trip on `on`'s map shared
// with `with`; `addToMap`, the trip on that person's own map too (a group trip)
export const SHOWCASE_SHARING = {
  mainMap: [
    { friend: 'ben', role: 'EDITOR' },
    { friend: 'priya', role: 'VIEWER' },
    { friend: 'chloe', role: 'VIEWER' },
  ],
  invites: [{ email: 'sueclarke@myplanetview.me', role: 'VIEWER' }],
  sharedWithHannah: [
    { friend: 'priya', role: 'VIEWER' },
    { friend: 'chloe', role: 'EDITOR' },
    { friend: 'tom', role: 'VIEWER' },
  ],
  trips: [
    { on: 'hannah', trip: 'korea-japan-2027', with: 'ben', role: 'EDITOR' },
    { on: 'chloe', trip: 'jordan-2026', with: 'hannah', role: 'VIEWER' },
    { on: 'priya', trip: 'marrakech-2027', with: 'hannah', role: 'EDITOR', addToMap: true },
    { on: 'priya', trip: 'marrakech-2027', with: 'chloe', role: 'EDITOR' },
  ],
};

// Friends challenges (docs/API.md "Friends challenges"): one of every kind, what each counts and
// where it stands (running, starting in 2027, in its final count, settled), started by Hannah
// and by her friends. Each counts the map of each person in it (`people`, the starter `by`
// among them): Hannah's main map, the couple's for Ben, each other friend's own.
// `proofs`: each person's photos added to a results or list challenge (a pick of their
// counting map's photos: `trip`, and `picture`, `landmark` or `index`; `amount` a result's
// number, `item` a list's thing by its place; `fresh`, added in the last day).
// `news`: what changed since Hannah last looked (her friends' counts before, `gains`, and her
// place before, `rankBefore`), else she's seen it all. `resultSeen`: she's seen how a settled
// one ended (else the win's celebration shows once, on its page).
export const SHOWCASE_CHALLENGES = [
  {
    title: 'Most countries in 2026',
    measure: 'COUNTRIES',
    startsOn: '2026-01-01',
    endsOn: '2026-12-31',
    by: 'hannah',
    people: ['hannah', 'ben', 'priya', 'tom', 'chloe', 'leo'],
    code: 'HAN2-CTRY-2K26',
    createdOn: '2025-12-28',
    news: { gains: { priya: 1 } },
  },
  {
    title: 'New countries this year',
    measure: 'NEW_COUNTRIES',
    startsOn: '2026-01-01',
    endsOn: '2026-12-31',
    by: 'chloe',
    people: ['chloe', 'hannah', 'priya', 'tom', 'leo'],
    code: 'CHR2-NEWC-TRY6',
    createdOn: '2026-01-03',
  },
  {
    title: 'Autumn landmarks',
    measure: 'LANDMARKS',
    startsOn: '2026-09-01',
    endsOn: '2026-11-30',
    target: 10,
    by: 'hannah',
    people: ['hannah', 'priya', 'chloe', 'tom'],
    code: 'HAN2-AWTM-MRKS',
    createdOn: '2026-08-25',
    resultSeen: false,
  },
  {
    title: 'Spring flights',
    measure: 'FLIGHTS',
    startsOn: '2026-03-01',
    endsOn: '2026-05-31',
    by: 'priya',
    people: ['priya', 'hannah', 'chloe'],
    code: 'PRY2-SPRN-GF7Y',
    createdOn: '2026-02-24',
    resultSeen: true,
  },
  {
    title: 'Most flights in 2026',
    measure: 'FLIGHTS',
    startsOn: '2026-01-01',
    endsOn: '2026-12-31',
    by: 'ben',
    people: ['ben', 'hannah', 'priya', 'tom', 'chloe', 'leo'],
    code: 'BEN2-FTYS-2K26',
    createdOn: '2026-01-02',
  },
  {
    title: 'Miles before Christmas',
    measure: 'DISTANCE',
    startsOn: '2026-10-01',
    endsOn: '2026-12-20',
    by: 'hannah',
    people: ['hannah', 'priya', 'chloe', 'tom'],
    code: 'HAN2-MXMS-6NW8',
    createdOn: '2026-09-26',
    news: { gains: { chloe: 1000 }, rankBefore: 2 },
  },
  {
    title: 'Heritage hunters',
    measure: 'WORLD_HERITAGE',
    photosOnly: true,
    by: 'priya',
    people: ['priya', 'hannah', 'chloe', 'ben', 'leo'],
    code: 'PRY2-WHS8-HNTR',
    createdOn: '2025-06-14',
  },
  {
    title: 'Capital collectors',
    measure: 'CAPITALS',
    by: 'tom',
    people: ['tom', 'hannah', 'priya', 'chloe', 'leo', 'ben'],
    code: 'TMW2-CAPS-2C8T',
    createdOn: '2025-09-01',
  },
  {
    title: 'Wildlife spotters',
    measure: 'ONE_SHOTS',
    oneShotList: 'WILDLIFE',
    target: 20,
    by: 'hannah',
    people: ['hannah', 'chloe', 'priya', 'leo'],
    code: 'HAN2-W8DS-PTTR',
    createdOn: '2025-11-15',
  },
  {
    title: 'Bucket list race',
    measure: 'BUCKET_LIST',
    startsOn: '2026-01-01',
    endsOn: '2026-12-31',
    by: 'hannah',
    people: ['hannah', 'chloe', 'priya', 'leo'],
    code: 'HAN2-BKTR-ACE6',
    createdOn: '2025-12-30',
  },
  {
    title: 'Most days away in 2027',
    measure: 'DAYS_AWAY',
    startsOn: '2027-01-01',
    endsOn: '2027-12-31',
    by: 'leo',
    people: ['leo', 'hannah', 'ben', 'chloe'],
    code: 'X2EN-DAYS-2K27',
    createdOn: null,
  },
  {
    title: 'Gelato count',
    measure: 'OWN_RESULTS',
    resultName: 'gelatos',
    startsOn: '2026-06-01',
    endsOn: '2026-12-31',
    by: 'leo',
    people: ['leo', 'hannah', 'ben', 'priya'],
    code: 'GEXA-T8CN-T2K6',
    createdOn: '2026-05-28',
    proofs: {
      hannah: [
        { trip: 'italy-2026', picture: 'people/it-food-13', amount: 4, note: 'Pistachio, stracciatella and two I can’t spell.' },
        { trip: 'italy-2026', picture: 'people/it-food-10', amount: 3, note: 'Venice. It was hot, it counts.' },
        { trip: 'italy-2026', picture: 'people/it-food-20', amount: 2, note: 'Amalfi lemon.' },
      ],
      leo: [
        { trip: 'italy-2026', index: 0, amount: 3 },
        { trip: 'italy-2026', index: 4, amount: 2, note: 'By the lake.' },
      ],
      ben: [{ trip: 'italy-2026', index: 2, amount: 6, note: 'Hannah had a few of these.' }],
      priya: [{ trip: 'greece-2026', index: 1, amount: 2, note: 'Greek frozen yoghurt counts.' }],
    },
  },
  {
    title: '2026 travel bingo',
    measure: 'CHECKLIST',
    startsOn: '2026-01-01',
    endsOn: '2026-12-31',
    items: [
      { title: 'Cherry blossom', oneShotKey: 'cherry-blossom' },
      { title: 'The northern lights', oneShotKey: 'northern-lights' },
      'Pasta in Italy',
      'A temple or shrine',
      'Swim in the sea',
      'A walled old town',
      'A mountain top',
      'A Christmas market',
      'A night on a train',
    ],
    by: 'hannah',
    people: ['hannah', 'chloe', 'priya', 'tom', 'ben'],
    code: 'HAN2-BNG8-2K26',
    createdOn: '2025-12-29',
    proofs: {
      hannah: [
        { item: 2, trip: 'italy-2026', picture: 'people/it-food-9', note: 'Carbonara in Trastevere.' },
        { item: 3, trip: 'japan-2026', picture: 'people/jp-inari-8' },
        { item: 4, trip: 'italy-2026', picture: 'people/it-positano-18', note: 'Positano, freezing and worth it.' },
      ],
      chloe: [
        { item: 6, trip: 'peru-2026', landmark: 'machu-picchu' },
        { item: 5, trip: 'peru-2026', landmark: 'historic-centre-of-cusco' },
        { item: 7, trip: 'germany-2026', landmark: 'cologne-cathedral', note: 'Glühwein in hand.' },
      ],
      priya: [
        { item: 4, trip: 'greece-2026', landmark: 'minoan-palaces-knossos' },
        { item: 5, trip: 'morocco-2026', landmark: 'medina-of-fez' },
        { item: 3, trip: 'india-2026', landmark: 'golden-temple', note: 'Diwali at the Golden Temple.', fresh: true },
      ],
      tom: [
        { item: 5, trip: 'croatia-2026', landmark: 'old-city-of-dubrovnik' },
        { item: 4, trip: 'croatia-2026', landmark: 'diocletian-s-palace-split' },
        { item: 7, trip: 'copenhagen-2026', landmark: 'tivoli-gardens' },
      ],
      ben: [{ item: 2, trip: 'italy-2026', landmark: 'colosseum' }],
    },
    news: { gains: { priya: 1 } },
  },
];

// Vs mode: the whole crew, and Chloe's head to head with Hannah (two people: the comparison
// laid out side by side). Each counts their own map
export const SHOWCASE_VS_GROUPS = [
  { title: 'The travel crew', code: 'HAN2-CREW-VS22', by: 'hannah', people: ['hannah', 'ben', 'priya', 'tom', 'chloe', 'leo'] },
  { title: 'Hannah vs Chloe', code: 'CHR2-VSHN-NAH8', by: 'chloe', people: ['chloe', 'hannah'] },
];

// --- Hannah's account: gifts, invites, the print shop, the bin ------------------------------------

// Gifts she bought: a year of Business for her mum, not used yet, and a year of First Class for
// Chloe's birthday, which Chloe has redeemed
export const HANNAH_GIFTS = [
  { plan: 'REGULAR', months: 12, toName: 'Mum', message: 'Happy Christmas! Now you can map every cruise you’ve ever been on.', paidOn: '2026-12-02' },
  { plan: 'PREMIUM', months: 12, toName: 'Chloe', message: 'Happy birthday! Go and see the world.', paidOn: '2026-02-10', redeemedBy: 'chloe', redeemedOn: '2026-02-14' },
];

// "Invite a friend": Leo and Tom signed up with her code, and Leo pays (her month's credit)
export const HANNAH_INVITES = { joined: ['leo', 'tom'], paid: [{ friend: 'leo', on: '2026-04-02' }] };

const HOME_ADDRESS = { name: 'Hannah Taylor', address1: '14 Elm Grove', city: 'London', zip: 'SE15 4QT', countryCode: 'GB' };
const MUM_ADDRESS = { name: 'Sue Clarke', address1: '3 Chapel Lane', address2: 'Redland', city: 'Bristol', zip: 'BS6 7AB', countryCode: 'GB' };

// Her print shop orders (one being printed, two posted), `size` and `frame` naming the variant
export const HANNAH_SHOP_ORDERS = [
  { productKey: 'canvas', size: '16″ × 20″', quantity: 1, status: 'SHIPPED', paidOn: '2026-04-20', shippedOn: '2026-04-24', recipient: HOME_ADDRESS, carrier: 'Royal Mail', trackingNumber: 'RM389104762GB' },
  { productKey: 'framed-poster', size: '50 × 70 cm', frame: 'oak', quantity: 1, status: 'SHIPPED', paidOn: '2026-10-12', shippedOn: '2026-10-16', recipient: HOME_ADDRESS, carrier: 'Royal Mail', trackingNumber: 'RM482910375GB' },
  { productKey: 'mug', size: '11 oz', layout: 'wrap', quantity: 2, status: 'SENT', paidOn: '2026-12-12', recipient: MUM_ADDRESS, giftNote: 'Merry Christmas, Mum! Two of my favourite trips, one for each hand. H x' },
];

// A map she deleted, still in the bin ("Recently deleted" in Your maps)
export const HANNAH_BINNED_MAP = { name: 'Hen do ideas', binnedDaysAgo: 6 };

// Ben asking for copies of the family's safari on his own map, waiting on Hannah's answer
export const SHOWCASE_TRAVEL_COPY = { trip: 'africa-2024', by: 'ben' };
