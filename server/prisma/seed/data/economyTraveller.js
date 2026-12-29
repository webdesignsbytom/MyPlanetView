// The Economy traveller's history (29 Dec 2026, the user's wish: "a seed account, for a free
// account ... well filled out. 15 countries visited. 30 max photos on each. plenty of stuff
// filled out ... one shots, challenges, bucket list"). seed/economyTraveller.js turns it into
// rows on economy@gmail.com's map, an Economy account (seed/users.js), local database only.
// Everything here is made up.
//
// The shape is the heavy traveller's (data/heavyTraveller.js describes it), kept to what an
// Economy map can hold: exactly 30 photos in each of the 15 countries she's been to (the plan's
// cap, so every country shows as full), a few with no country, two saved slideshows (the
// plan's two), and country postcards only (a landmark's card is a paid plan's).

export const ECONOMY_TRAVELLER = {
  email: 'economy@gmail.com',
  mapName: "Ella's travels",
  traveller: {
    name: 'Ella',
    lastName: 'Brooks',
    birthDate: '1993-06-02',
    birthCountryCode: 'GB',
    nationalityCode: 'GB',
    homeCountryCode: 'GB',
    favouriteCountryCode: 'JP',
  },
};

// The countries she's been to: each holds exactly ECONOMY_PHOTOS_PER_COUNTRY photos
export const ECONOMY_COUNTRIES = ['GB', 'IE', 'FR', 'ES', 'PT', 'IT', 'GR', 'HR', 'NL', 'CZ', 'IS', 'MA', 'TH', 'JP', 'US'];
export const ECONOMY_PHOTOS_PER_COUNTRY = 30;

export const ECONOMY_TRIPS = [
  {
    key: 'barcelona-2016',
    title: 'Barcelona with the girls',
    description: 'Our first trip together after uni.',
    status: 'COMPLETED',
    startDate: '2016-05-20',
    endDate: '2016-05-24',
    per: 4,
    companions: ['Jess', 'Amira'],
    stops: [
      { countryCode: 'ES', placeName: 'Barcelona', landmark: 'works-of-gaudi-sagrada-familia', sights: ['palau-de-la-musica-and-sant-pau'], loose: 2, arriveOn: '2016-05-20', leaveOn: '2016-05-24' },
    ],
    flights: [
      ['MAN', 'BCN', '2016-05-20', 'U2', 'U22145'],
      ['BCN', 'MAN', '2016-05-24', 'U2', 'U22146'],
    ],
  },
  {
    key: 'paris-2017',
    title: 'A long weekend in Paris',
    status: 'COMPLETED',
    startDate: '2017-03-10',
    endDate: '2017-03-13',
    per: 3,
    cover: 'eiffel-tower',
    stops: [
      { countryCode: 'FR', placeName: 'Paris', landmark: 'eiffel-tower', sights: ['paris-banks-of-the-seine', 'palace-of-versailles'], arriveOn: '2017-03-10', leaveOn: '2017-03-13' },
    ],
    flights: [
      ['MAN', 'CDG', '2017-03-10', 'AF', 'AF1069'],
      ['CDG', 'MAN', '2017-03-13', 'AF', 'AF1068'],
    ],
  },
  {
    key: 'interrail-2018',
    title: 'Interrail: Amsterdam to Prague',
    description: 'Two weeks of trains, hostels and far too many pastries.',
    status: 'COMPLETED',
    startDate: '2018-07-14',
    endDate: '2018-07-27',
    per: 3,
    companions: ['Jess'],
    stops: [
      { countryCode: 'NL', placeName: 'Amsterdam', landmark: 'amsterdam-canal-ring', sights: ['rijksmuseum', 'kinderdijk-windmills'], loose: 2, arriveOn: '2018-07-14', leaveOn: '2018-07-18' },
      { countryCode: 'CZ', placeName: 'Prague', landmark: 'historic-centre-of-prague', sights: ['prague-castle'], loose: 2, arriveOn: '2018-07-19', leaveOn: '2018-07-23' },
      { countryCode: 'CZ', landmark: 'cesky-krumlov', per: 4, arriveOn: '2018-07-23', leaveOn: '2018-07-27' },
    ],
    flights: [
      ['MAN', 'AMS', '2018-07-14', 'KL', 'KL1070'],
      ['PRG', 'MAN', '2018-07-27', 'LS', 'LS876'],
    ],
  },
  {
    key: 'greece-2018',
    title: 'Island hopping',
    description: 'Ferries, ruins and a sunset everyone else was also watching.',
    status: 'COMPLETED',
    startDate: '2018-09-01',
    endDate: '2018-09-12',
    per: 4,
    cover: 'santorini',
    hidden: true,
    stops: [
      { countryCode: 'GR', placeName: 'Athens', landmark: 'acropolis-of-athens', arriveOn: '2018-09-01', leaveOn: '2018-09-03' },
      { countryCode: 'GR', landmark: 'santorini', loose: 3, arriveOn: '2018-09-03', leaveOn: '2018-09-07' },
      { countryCode: 'GR', placeName: 'Mykonos', landmark: 'delos', per: 3, unconfirmed: true, arriveOn: '2018-09-07', leaveOn: '2018-09-10' },
      { countryCode: 'GR', landmark: 'delphi', per: 3, loose: 0, arriveOn: '2018-09-10', leaveOn: '2018-09-12' },
    ],
    flights: [
      ['MAN', 'ATH', '2018-09-01', 'A3', 'A3605'],
      ['ATH', 'MAN', '2018-09-12', 'A3', 'A3606'],
    ],
  },
  {
    key: 'lisbon-porto-2019',
    title: 'Lisbon and Porto',
    status: 'COMPLETED',
    startDate: '2019-04-18',
    endDate: '2019-04-25',
    per: 4,
    stops: [
      { countryCode: 'PT', placeName: 'Lisbon', landmark: 'tower-of-belem', sights: ['sintra'], loose: 2, arriveOn: '2019-04-18', leaveOn: '2019-04-22' },
      { countryCode: 'PT', placeName: 'Porto', landmark: 'historic-centre-of-porto', sights: ['alto-douro-wine-region'], loose: 2, arriveOn: '2019-04-22', leaveOn: '2019-04-25' },
    ],
    flights: [
      ['MAN', 'LIS', '2019-04-18', 'TP', 'TP1319'],
      ['OPO', 'MAN', '2019-04-25', 'FR', 'FR3152'],
    ],
  },
  {
    key: 'iceland-2019',
    title: 'Iceland in November',
    description: 'Four nights of looking up.',
    status: 'COMPLETED',
    startDate: '2019-11-22',
    endDate: '2019-11-27',
    per: 5,
    stops: [
      { countryCode: 'IS', placeName: 'Reykjavík', landmark: 'ingvellir-national-park', loose: 3, arriveOn: '2019-11-22', leaveOn: '2019-11-25' },
      { countryCode: 'IS', landmark: 'vatnajokull-national-park', per: 6, loose: 2, arriveOn: '2019-11-25', leaveOn: '2019-11-27' },
    ],
    flights: [
      ['MAN', 'KEF', '2019-11-22', 'FI', 'FI441'],
      ['KEF', 'MAN', '2019-11-27', 'FI', 'FI440'],
    ],
  },
  {
    key: 'thailand-2020',
    title: 'Thailand, just before everything closed',
    status: 'COMPLETED',
    startDate: '2020-02-08',
    endDate: '2020-02-22',
    per: 5,
    stops: [
      { countryCode: 'TH', placeName: 'Bangkok', landmark: 'grand-palace', sights: ['historic-city-of-ayutthaya'], loose: 2, arriveOn: '2020-02-08', leaveOn: '2020-02-12' },
      { countryCode: 'TH', landmark: 'sukhothai', arriveOn: '2020-02-12', leaveOn: '2020-02-15' },
      { countryCode: 'TH', landmark: 'khao-yai-forest-complex', arriveOn: '2020-02-15', leaveOn: '2020-02-18' },
      { countryCode: 'TH', placeName: 'Koh Lanta', look: 'khao-yai-forest-complex', loose: 6, arriveOn: '2020-02-18', leaveOn: '2020-02-22' },
    ],
    flights: [
      ['MAN', 'DXB', '2020-02-08', 'EK', 'EK18'],
      ['DXB', 'BKK', '2020-02-08', 'EK', 'EK384'],
      ['BKK', 'DXB', '2020-02-22', 'EK', 'EK385'],
      ['DXB', 'MAN', '2020-02-22', 'EK', 'EK17'],
    ],
  },
  {
    key: 'staycation-2020',
    title: 'The summer we stayed home',
    status: 'COMPLETED',
    startDate: '2020-07-18',
    endDate: '2020-07-25',
    per: 4,
    stops: [
      { countryCode: 'GB', landmark: 'lake-district', arriveOn: '2020-07-18', leaveOn: '2020-07-21' },
      { countryCode: 'GB', placeName: 'Edinburgh', landmark: 'old-and-new-towns-of-edinburgh', arriveOn: '2020-07-21', leaveOn: '2020-07-25' },
    ],
    flights: [],
  },
  {
    key: 'ireland-2021',
    title: 'The Wild Atlantic Way',
    description: 'A hire car, a ferry and rain every single day. Loved it.',
    status: 'COMPLETED',
    startDate: '2021-08-07',
    endDate: '2021-08-14',
    per: 5,
    companions: ['Dan'],
    stops: [
      { countryCode: 'IE', placeName: 'Dublin', landmark: 'bru-na-boinne', per: 4, arriveOn: '2021-08-07', leaveOn: '2021-08-09' },
      { countryCode: 'IE', landmark: 'cliffs-of-moher', loose: 2, arriveOn: '2021-08-09', leaveOn: '2021-08-12' },
      { countryCode: 'IE', landmark: 'skellig-michael', arriveOn: '2021-08-12', leaveOn: '2021-08-14' },
    ],
    flights: [],
  },
  {
    key: 'amsterdam-2022',
    title: 'Amsterdam in tulip season',
    status: 'COMPLETED',
    startDate: '2022-04-15',
    endDate: '2022-04-18',
    per: 4,
    companions: ['Dan'],
    stops: [
      { countryCode: 'NL', placeName: 'Amsterdam', landmark: 'amsterdam-canal-ring', sights: ['rijksmuseum'], loose: 2, arriveOn: '2022-04-15', leaveOn: '2022-04-17' },
      { countryCode: 'NL', landmark: 'kinderdijk-windmills', arriveOn: '2022-04-17', leaveOn: '2022-04-18' },
    ],
    flights: [
      ['MAN', 'AMS', '2022-04-15', 'KL', 'KL1084'],
      ['AMS', 'MAN', '2022-04-18', 'KL', 'KL1085'],
    ],
  },
  {
    key: 'croatia-2022',
    title: 'Down the Croatian coast',
    status: 'COMPLETED',
    startDate: '2022-06-10',
    endDate: '2022-06-20',
    per: 4,
    companions: ['Dan'],
    cover: 'old-city-of-dubrovnik',
    stops: [
      { countryCode: 'HR', placeName: 'Split', landmark: 'diocletian-s-palace-split', sights: ['historic-city-of-trogir'], loose: 2, arriveOn: '2022-06-10', leaveOn: '2022-06-14' },
      { countryCode: 'HR', landmark: 'plitvice-lakes-national-park', per: 5, arriveOn: '2022-06-14', leaveOn: '2022-06-16' },
      { countryCode: 'HR', landmark: 'old-city-of-dubrovnik', per: 5, loose: 2, arriveOn: '2022-06-16', leaveOn: '2022-06-20' },
    ],
    flights: [
      ['MAN', 'SPU', '2022-06-10', 'LS', 'LS1213'],
      ['DBV', 'MAN', '2022-06-20', 'LS', 'LS1218'],
    ],
  },
  {
    key: 'italy-2023',
    title: 'Rome, Florence and the Amalfi coast',
    description: 'Thirty, and celebrating it properly.',
    status: 'COMPLETED',
    startDate: '2023-05-26',
    endDate: '2023-06-06',
    per: 4,
    companions: ['Dan'],
    cover: 'colosseum',
    link: true,
    stops: [
      { countryCode: 'IT', placeName: 'Rome', landmark: 'colosseum', sights: ['historic-centre-of-rome'], loose: 2, arriveOn: '2023-05-26', leaveOn: '2023-05-30' },
      { countryCode: 'IT', placeName: 'Florence', landmark: 'historic-centre-of-florence', sights: ['piazza-del-duomo-pisa'], loose: 0, arriveOn: '2023-05-30', leaveOn: '2023-06-02' },
      { countryCode: 'IT', landmark: 'pompeii-and-herculaneum', tick: true, arriveOn: '2023-06-02', leaveOn: '2023-06-02' },
      { countryCode: 'IT', landmark: 'amalfi-coast', per: 5, loose: 2, arriveOn: '2023-06-02', leaveOn: '2023-06-06' },
    ],
    flights: [
      ['MAN', 'FCO', '2023-05-26', 'FR', 'FR1102'],
      ['NAP', 'MAN', '2023-06-06', 'LS', 'LS1490'],
    ],
  },
  {
    key: 'morocco-2023',
    title: 'Marrakesh and the desert',
    status: 'COMPLETED',
    startDate: '2023-10-20',
    endDate: '2023-10-28',
    per: 5,
    companions: ['Jess', 'Amira'],
    stops: [
      { countryCode: 'MA', placeName: 'Marrakesh', landmark: 'jemaa-el-fnaa', sights: ['medina-of-marrakesh'], loose: 2, arriveOn: '2023-10-20', leaveOn: '2023-10-23' },
      { countryCode: 'MA', landmark: 'ait-benhaddou', loose: 2, arriveOn: '2023-10-23', leaveOn: '2023-10-24' },
      { countryCode: 'MA', placeName: 'Merzouga', look: 'ait-benhaddou', loose: 5, arriveOn: '2023-10-24', leaveOn: '2023-10-26' },
      { countryCode: 'MA', placeName: 'Essaouira', landmark: 'medina-of-essaouira', arriveOn: '2023-10-26', leaveOn: '2023-10-28' },
    ],
    flights: [
      ['MAN', 'RAK', '2023-10-20', 'FR', 'FR2843'],
      ['RAK', 'MAN', '2023-10-28', 'FR', 'FR2844'],
    ],
  },
  {
    key: 'japan-2024',
    title: 'Two weeks in Japan',
    description: 'Cherry blossom season, by train from Tokyo to Hiroshima.',
    status: 'COMPLETED',
    startDate: '2024-03-28',
    endDate: '2024-04-11',
    per: 4,
    companions: ['Dan'],
    cover: 'historic-monuments-of-ancient-kyoto',
    link: true,
    stops: [
      { countryCode: 'JP', placeName: 'Nikko', landmark: 'shrines-and-temples-of-nikko', per: 3, loose: 0, arriveOn: '2024-03-28', leaveOn: '2024-03-31' },
      { countryCode: 'JP', placeName: 'Hakone', landmark: 'mount-fuji', arriveOn: '2024-03-31', leaveOn: '2024-04-02' },
      { countryCode: 'JP', placeName: 'Kyoto', landmark: 'historic-monuments-of-ancient-kyoto', sights: ['historic-monuments-of-ancient-nara'], loose: 2, arriveOn: '2024-04-02', leaveOn: '2024-04-06' },
      { countryCode: 'JP', landmark: 'himeji-castle', tick: true, arriveOn: '2024-04-06', leaveOn: '2024-04-06' },
      { countryCode: 'JP', landmark: 'kii-mountains-sacred-sites-kumano', per: 3, loose: 2, arriveOn: '2024-04-06', leaveOn: '2024-04-08' },
      { countryCode: 'JP', placeName: 'Hiroshima', landmark: 'hiroshima-peace-memorial', sights: ['itsukushima-shrine'], per: 3, loose: 0, arriveOn: '2024-04-08', leaveOn: '2024-04-11' },
    ],
    flights: [
      ['LHR', 'HND', '2024-03-28', 'JL', 'JL44'],
      ['HND', 'LHR', '2024-04-11', 'JL', 'JL43'],
    ],
  },
  {
    key: 'new-york-2024',
    title: 'New York at Christmas',
    status: 'COMPLETED',
    startDate: '2024-12-05',
    endDate: '2024-12-09',
    per: 5,
    companions: ['Dan'],
    stops: [
      { countryCode: 'US', placeName: 'New York', landmark: 'statue-of-liberty', loose: 3, arriveOn: '2024-12-05', leaveOn: '2024-12-08' },
      { countryCode: 'US', placeName: 'Philadelphia', landmark: 'independence-hall', per: 3, arriveOn: '2024-12-08', leaveOn: '2024-12-09' },
    ],
    flights: [
      ['MAN', 'JFK', '2024-12-05', 'VS', 'VS127'],
      ['JFK', 'MAN', '2024-12-09', 'VS', 'VS128'],
    ],
  },
  {
    key: 'andalusia-2025',
    title: 'Andalusia in spring',
    status: 'COMPLETED',
    startDate: '2025-04-10',
    endDate: '2025-04-17',
    per: 4,
    companions: ['Dan'],
    stops: [
      { countryCode: 'ES', placeName: 'Granada', landmark: 'alhambra', loose: 2, arriveOn: '2025-04-10', leaveOn: '2025-04-13' },
      { countryCode: 'ES', placeName: 'Seville', landmark: 'seville-cathedral-and-alcazar', loose: 2, arriveOn: '2025-04-13', leaveOn: '2025-04-16' },
      { countryCode: 'ES', placeName: 'Córdoba', landmark: 'historic-centre-of-cordoba', per: 3, arriveOn: '2025-04-16', leaveOn: '2025-04-17' },
    ],
    flights: [
      ['MAN', 'AGP', '2025-04-10', 'FR', 'FR8164'],
      ['SVQ', 'MAN', '2025-04-17', 'FR', 'FR8165'],
    ],
  },
  {
    key: 'iceland-2025',
    title: 'Iceland again: the summer ring road',
    status: 'COMPLETED',
    startDate: '2025-06-20',
    endDate: '2025-06-28',
    per: 4,
    companions: ['Dan'],
    stops: [
      { countryCode: 'IS', placeName: 'Reykjavík', look: 'ingvellir-national-park', loose: 2, arriveOn: '2025-06-20', leaveOn: '2025-06-21' },
      { countryCode: 'IS', landmark: 'ingvellir-national-park', arriveOn: '2025-06-21', leaveOn: '2025-06-23' },
      { countryCode: 'IS', landmark: 'vatnajokull-national-park', per: 5, loose: 2, arriveOn: '2025-06-23', leaveOn: '2025-06-28' },
    ],
    flights: [
      ['MAN', 'KEF', '2025-06-20', 'FI', 'FI441'],
      ['KEF', 'MAN', '2025-06-28', 'FI', 'FI440'],
    ],
  },
  {
    key: 'california-2025',
    title: 'California and the canyons',
    description: 'San Francisco to the Grand Canyon in a very small hire car.',
    status: 'COMPLETED',
    startDate: '2025-08-02',
    endDate: '2025-08-16',
    per: 4,
    companions: ['Dan'],
    cover: 'golden-gate-bridge',
    stops: [
      { countryCode: 'US', placeName: 'San Francisco', landmark: 'golden-gate-bridge', loose: 2, arriveOn: '2025-08-02', leaveOn: '2025-08-06' },
      { countryCode: 'US', landmark: 'yosemite-national-park', per: 5, arriveOn: '2025-08-06', leaveOn: '2025-08-09' },
      { countryCode: 'US', placeName: 'Las Vegas', arriveOn: '2025-08-09', leaveOn: '2025-08-12' },
      { countryCode: 'US', landmark: 'grand-canyon-national-park', loose: 2, arriveOn: '2025-08-12', leaveOn: '2025-08-16' },
    ],
    flights: [
      ['LHR', 'SFO', '2025-08-02', 'BA', 'BA285'],
      ['LAS', 'LHR', '2025-08-16', 'VS', 'VS156'],
    ],
  },
  {
    key: 'paris-2026',
    title: 'Paris for my birthday',
    status: 'COMPLETED',
    startDate: '2026-05-30',
    endDate: '2026-06-03',
    per: 4,
    companions: ['Dan'],
    stops: [
      { countryCode: 'FR', placeName: 'Paris', landmark: 'eiffel-tower', loose: 2, arriveOn: '2026-05-30', leaveOn: '2026-06-01' },
      { countryCode: 'FR', landmark: 'mont-saint-michel', loose: 0, arriveOn: '2026-06-01', leaveOn: '2026-06-01' },
      { countryCode: 'FR', placeName: 'Paris', landmark: 'paris-banks-of-the-seine', per: 3, loose: 1, arriveOn: '2026-06-01', leaveOn: '2026-06-03' },
    ],
    flights: [
      ['MAN', 'CDG', '2026-05-30', 'AF', 'AF1069'],
      ['CDG', 'MAN', '2026-06-03', 'AF', 'AF1068'],
    ],
  },
  {
    key: 'prague-2026',
    title: 'Christmas markets in Prague',
    status: 'COMPLETED',
    startDate: '2026-12-04',
    endDate: '2026-12-07',
    per: 4,
    companions: ['Dan'],
    stops: [
      { countryCode: 'CZ', placeName: 'Prague', landmark: 'historic-centre-of-prague', sights: ['prague-castle'], loose: 2, arriveOn: '2026-12-04', leaveOn: '2026-12-06' },
      { countryCode: 'CZ', landmark: 'kutna-hora', per: 5, loose: 2, arriveOn: '2026-12-06', leaveOn: '2026-12-07' },
    ],
    flights: [
      ['MAN', 'PRG', '2026-12-04', 'LS', 'LS875'],
      ['PRG', 'MAN', '2026-12-07', 'LS', 'LS876'],
    ],
  },
  // Planned: one with its days, one with none yet
  {
    key: 'norway-2027',
    title: 'Fjords and the northern lights',
    status: 'PLANNED',
    startDate: '2027-02-13',
    endDate: '2027-02-20',
    companions: ['Dan'],
    stops: [
      { countryCode: 'NO', placeName: 'Tromsø', arriveOn: '2027-02-13', leaveOn: '2027-02-17' },
      { countryCode: 'NO', landmark: 'west-norwegian-fjords-geirangerfjord', arriveOn: '2027-02-17', leaveOn: '2027-02-20' },
    ],
    flights: [],
  },
  {
    key: 'vietnam-someday',
    title: 'Vietnam, one day',
    status: 'PLANNED',
    startDate: null,
    endDate: null,
    stops: [
      { countryCode: 'VN', placeName: 'Hanoi' },
      { countryCode: 'VN', landmark: 'ha-long-bay' },
    ],
    flights: [],
  },
];

// Photos on no trip: weekends and day trips. `on` is the first day (a photo a day after it);
// without `landmark`, no position (`look` the picture)
export const ECONOMY_LOOSE_PHOTOS = [
  // At home
  { countryCode: 'GB', landmark: 'stonehenge', count: 4, on: '2017-06-21', caption: 'Solstice sunrise' },
  { countryCode: 'GB', landmark: 'city-of-bath', count: 4, on: '2018-02-17' },
  { countryCode: 'GB', landmark: 'tower-of-london', count: 4, on: '2021-04-03' },
  { countryCode: 'GB', landmark: 'giant-s-causeway', count: 4, on: '2022-05-28' },
  { countryCode: 'GB', landmark: 'jurassic-coast', count: 3, on: '2023-09-09' },
  { countryCode: 'GB', placeName: 'Manchester', look: 'saltaire', count: 1, on: '2024-01-01' },
  // Weekends away
  { countryCode: 'GR', landmark: 'old-town-of-corfu', count: 6, on: '2016-08-20' },
  { countryCode: 'GR', landmark: 'medieval-city-of-rhodes', count: 5, on: '2024-07-06' },
  { countryCode: 'ES', landmark: 'serra-de-tramuntana', count: 4, on: '2017-08-19' },
  { countryCode: 'IE', placeName: 'Dublin', look: 'bru-na-boinne', count: 6, on: '2017-11-18' },
  { countryCode: 'IE', landmark: 'cliffs-of-moher', count: 6, on: '2024-06-15', caption: 'Sinéad’s wedding weekend' },
  { countryCode: 'FR', landmark: 'nice-winter-resort-of-the-riviera', count: 6, on: '2019-07-13' },
  { countryCode: 'PT', landmark: 'laurisilva-of-madeira', count: 6, on: '2022-02-19' },
  { countryCode: 'PT', landmark: 'sintra', count: 4, on: '2024-02-10' },
  { countryCode: 'IT', landmark: 'city-of-verona', count: 4, on: '2021-10-02' },
  { countryCode: 'HR', landmark: 'euphrasian-basilica-porec', count: 7, on: '2025-09-13' },
  { countryCode: 'NL', landmark: 'rietveld-schroder-house', count: 4, on: '2019-09-14' },
  // Unplaced: no country, no position (the "Unplaced photos" panel)
  { countryCode: null, look: 'santorini', count: 2, on: '2018-09-12', caption: 'From the plane window' },
  { countryCode: null, look: 'mount-fuji', count: 1, on: '2024-04-11', caption: 'Somewhere over Siberia' },
];

// The places beside the trips' and the photos': home, and where she wants to go
export const ECONOMY_VISITS = [
  { countryCode: 'GB', status: 'LIVED', firstVisitedOn: '1993-06-02', notes: 'Manchester born and bred.' },
  { countryCode: 'NO', status: 'WANT_TO_GO', notes: 'Booked for February!' },
  { countryCode: 'VN', status: 'WANT_TO_GO' },
  { countryCode: 'PE', status: 'WANT_TO_GO', notes: 'Machu Picchu before I’m 40.' },
  { countryCode: 'NZ', status: 'WANT_TO_GO' },
  { countryCode: 'CA', status: 'WANT_TO_GO' },
  { countryCode: 'KE', status: 'WANT_TO_GO', notes: 'A safari, one day.' },
];

// Landmarks ticked "been here" with no photo (besides the trips' `tick` stops), and when
export const ECONOMY_TICKS = [
  { landmark: 'canterbury-cathedral', on: '2016-04-02' },
  { landmark: 'blenheim-palace', on: '2019-06-01' },
  { landmark: 'westminster-palace-and-abbey', on: '2021-04-03' },
  { landmark: 'historic-centre-of-siena', on: '2023-05-31' },
];

// Capital cities ticked "been here", by name (server/src/data/capitals.json)
export const ECONOMY_CAPITALS = ['London', 'Edinburgh', 'Belfast', 'Dublin', 'Paris', 'Lisbon', 'Rome', 'Athens', 'Amsterdam', 'Prague', 'Reykjavík', 'Bangkok', 'Tokyo'];

// Life's One Shots. `photos` only where the item is the place photographed (never an animal)
export const ECONOMY_ONE_SHOTS = [
  { itemKey: 'geyser', seenOn: '2019-11-23', countryCode: 'IS', trip: 'iceland-2019' },
  { itemKey: 'northern-lights', seenOn: '2019-11-24', countryCode: 'IS', trip: 'iceland-2019', notes: 'Third night of trying. Worth the frostbite.' },
  { itemKey: 'ice-cave', seenOn: '2019-11-26', countryCode: 'IS', trip: 'iceland-2019', photos: { landmark: 'vatnajokull-national-park', count: 2 } },
  { itemKey: 'asian-elephant', seenOn: '2020-02-16', countryCode: 'TH', trip: 'thailand-2020' },
  { itemKey: 'puffin', seenOn: '2021-08-13', countryCode: 'IE', trip: 'ireland-2021', notes: 'Hundreds of them on Skellig Michael.' },
  { itemKey: 'tulip-fields', seenOn: '2022-04-16', countryCode: 'NL', trip: 'amsterdam-2022' },
  { itemKey: 'dolphin', seenOn: '2022-06-18', countryCode: 'HR', trip: 'croatia-2022' },
  { itemKey: 'sand-dunes', seenOn: '2023-10-25', countryCode: 'MA', trip: 'morocco-2023' },
  { itemKey: 'milky-way', seenOn: '2023-10-25', countryCode: 'MA', trip: 'morocco-2023' },
  { itemKey: 'shinkansen', seenOn: '2024-04-02', countryCode: 'JP', trip: 'japan-2024' },
  { itemKey: 'cherry-blossom', seenOn: '2024-04-03', countryCode: 'JP', trip: 'japan-2024' },
  { itemKey: 'kumano-kodo', seenOn: '2024-04-07', countryCode: 'JP', trip: 'japan-2024', photos: { landmark: 'kii-mountains-sacred-sites-kumano', count: 2 } },
  { itemKey: 'midnight-sun', seenOn: '2025-06-21', countryCode: 'IS', trip: 'iceland-2025' },
  { itemKey: 'black-sand-beach', seenOn: '2025-06-22', countryCode: 'IS', trip: 'iceland-2025' },
  { itemKey: 'icebergs', seenOn: '2025-06-25', countryCode: 'IS', trip: 'iceland-2025' },
  { itemKey: 'pacific-coast-highway', seenOn: '2025-08-05', countryCode: 'US', trip: 'california-2025', datePrecision: 'MONTH' },
  { itemKey: 'route-66', seenOn: '2025-08-11', countryCode: 'US', trip: 'california-2025' },
];

// The timeline. `photos`: { landmark | look, trip, count } of the map's own photos
export const ECONOMY_MOMENTS = [
  { kind: 'BORN', title: 'Born in Manchester', happenedOn: '1993-06-02', countryCode: 'GB', placeName: 'Manchester' },
  { kind: 'GRADUATED', title: 'Graduated from Leeds', happenedOn: '2015-07-15', countryCode: 'GB', placeName: 'Leeds' },
  { kind: 'FIRST_TRIP', title: 'The first trip with the girls', text: 'Jess, Amira and me, and a very small Airbnb.', happenedOn: '2016-05-20', countryCode: 'ES', landmark: 'works-of-gaudi-sagrada-familia', trip: 'barcelona-2016', photos: { landmark: 'works-of-gaudi-sagrada-familia', trip: 'barcelona-2016', count: 2 } },
  { kind: 'NEW_JOB', title: 'Started at the design studio', happenedOn: '2016-09-05', countryCode: 'GB', placeName: 'Manchester' },
  { kind: 'TOUR', title: 'Kinderdijk by bike', happenedOn: '2018-07-16', countryCode: 'NL', landmark: 'kinderdijk-windmills', trip: 'interrail-2018', photos: { landmark: 'kinderdijk-windmills', trip: 'interrail-2018', count: 2 } },
  { kind: 'BEACH', title: 'Sunset in Oia', happenedOn: '2018-09-05', countryCode: 'GR', landmark: 'santorini', trip: 'greece-2018', photos: { landmark: 'santorini', trip: 'greece-2018', count: 2 } },
  { kind: 'MEAL', title: 'Pastéis de nata at Belém', happenedOn: '2019-04-19', countryCode: 'PT', landmark: 'tower-of-belem', trip: 'lisbon-porto-2019' },
  { kind: 'SAW_OR_DID', title: 'The northern lights over Þingvellir', text: 'Green, then pink, then gone.', peopleMet: ['Gunnar, our guide'], happenedOn: '2019-11-24', countryCode: 'IS', landmark: 'ingvellir-national-park', trip: 'iceland-2019', photos: { landmark: 'ingvellir-national-park', trip: 'iceland-2019', count: 2 } },
  { kind: 'TOUR', title: 'Ayutthaya by bike', happenedOn: '2020-02-10', countryCode: 'TH', landmark: 'historic-city-of-ayutthaya', trip: 'thailand-2020', photos: { landmark: 'historic-city-of-ayutthaya', trip: 'thailand-2020', count: 2 } },
  { kind: 'SAW_OR_DID', title: 'The karaoke bar on Khao San Road', happenedOn: '2020-02-11', countryCode: 'TH', placeName: 'Bangkok', trip: 'thailand-2020', hidden: true },
  { kind: 'MET_SOMEONE', title: 'Met Dan', happenedOn: '2020-10-10', countryCode: 'GB', placeName: 'Manchester' },
  { kind: 'HIKE', title: 'The cliff path at Moher', happenedOn: '2021-08-10', countryCode: 'IE', landmark: 'cliffs-of-moher', trip: 'ireland-2021', photos: { landmark: 'cliffs-of-moher', trip: 'ireland-2021', count: 2 } },
  { kind: 'DIVE', title: 'My first dive, off Brač', peopleMet: ['Marko, the instructor'], happenedOn: '2022-06-12', countryCode: 'HR', placeName: 'Bol, Brač', trip: 'croatia-2022' },
  { kind: 'MEAL', title: 'Cacio e pepe in Trastevere', happenedOn: '2023-05-27', countryCode: 'IT', placeName: 'Rome', trip: 'italy-2023' },
  { kind: 'CELEBRATION', title: 'Thirty on the Amalfi coast', happenedOn: '2023-06-02', countryCode: 'IT', landmark: 'amalfi-coast', trip: 'italy-2023', photos: { landmark: 'amalfi-coast', trip: 'italy-2023', count: 3 } },
  { kind: 'TOUR', title: 'A night in the Sahara', text: 'Camels at sunset, a drum circle, a million stars.', happenedOn: '2023-10-24', countryCode: 'MA', placeName: 'Merzouga', trip: 'morocco-2023', photos: { look: 'ait-benhaddou', trip: 'morocco-2023', count: 2 } },
  { kind: 'HIKE', title: 'Two days on the Kumano Kodo', happenedOn: '2024-04-07', countryCode: 'JP', landmark: 'kii-mountains-sacred-sites-kumano', trip: 'japan-2024', photos: { landmark: 'kii-mountains-sacred-sites-kumano', trip: 'japan-2024', count: 3 } },
  { kind: 'SHOW', title: 'The Rockettes at Radio City', happenedOn: '2024-12-07', countryCode: 'US', placeName: 'New York', trip: 'new-york-2024' },
  { kind: 'MEAL', title: 'A tapas crawl in Seville', happenedOn: '2025-04-14', countryCode: 'ES', placeName: 'Seville', trip: 'andalusia-2025' },
  { kind: 'ENGAGEMENT', title: 'Dan proposed at the Grand Canyon', text: 'He’d carried the ring for three states.', happenedOn: '2025-08-14', countryCode: 'US', landmark: 'grand-canyon-national-park', trip: 'california-2025', photos: { landmark: 'grand-canyon-national-park', trip: 'california-2025', count: 2 } },
  { kind: 'CELEBRATION', title: 'My birthday in Paris', happenedOn: '2026-06-02', countryCode: 'FR', landmark: 'eiffel-tower', trip: 'paris-2026', photos: { landmark: 'eiffel-tower', trip: 'paris-2026', count: 2 } },
  { kind: 'MEAL', title: 'Svařák in the Old Town Square', happenedOn: '2026-12-05', countryCode: 'CZ', landmark: 'historic-centre-of-prague', trip: 'prague-2026', photos: { landmark: 'historic-centre-of-prague', trip: 'prague-2026', count: 1 } },
];

// The bucket list, in its order; a `tick` is ticked off (a moment of its own)
export const ECONOMY_BUCKET_LIST = [
  { title: 'See the northern lights', countryCode: 'IS', tick: { happenedOn: '2019-11-24', trip: 'iceland-2019', text: 'Iceland, November 2019.', photos: { landmark: 'ingvellir-national-park', trip: 'iceland-2019', count: 1 } } },
  { title: 'Cherry blossom in Kyoto', countryCode: 'JP', landmark: 'historic-monuments-of-ancient-kyoto', tick: { happenedOn: '2024-04-03', trip: 'japan-2024', photos: { landmark: 'historic-monuments-of-ancient-kyoto', trip: 'japan-2024', count: 2 } } },
  { title: 'Watch the sunset in Santorini', countryCode: 'GR', landmark: 'santorini', tick: { happenedOn: '2018-09-05', trip: 'greece-2018', photos: { landmark: 'santorini', trip: 'greece-2018', count: 1 } } },
  { title: 'Stand at the edge of the Grand Canyon', countryCode: 'US', landmark: 'grand-canyon-national-park', tick: { happenedOn: '2025-08-13', trip: 'california-2025', photos: { landmark: 'grand-canyon-national-park', trip: 'california-2025', count: 1 } } },
  { title: 'Sleep under the stars in the Sahara', countryCode: 'MA', tick: { happenedOn: '2023-10-24', trip: 'morocco-2023', photos: { look: 'ait-benhaddou', trip: 'morocco-2023', count: 1 } } },
  { title: 'Ha Long Bay on a junk boat', countryCode: 'VN', landmark: 'ha-long-bay' },
  { title: 'Machu Picchu', countryCode: 'PE', landmark: 'machu-picchu' },
  { title: 'Sail the Norwegian fjords', countryCode: 'NO', landmark: 'west-norwegian-fjords-geirangerfjord' },
  { title: 'Get married somewhere sunny', notes: 'Dan wants Greece, I want Lake Como.' },
  { title: 'Swim with sea turtles' },
  { title: 'Ride the Trans-Siberian railway' },
];

// Saved slideshows: Economy keeps two
export const ECONOMY_SHOWS = [
  { title: 'Japan 2024', seconds: 5, order: 'taken', from: { trip: 'japan-2024' } },
  { title: 'My favourite photos', seconds: 5, order: 'chosen', from: { every: 7 }, max: 60 },
];

// "Guess where I was": one photo of each landmark, in this order
export const ECONOMY_GUESS_GAME = {
  title: 'Guess where Ella was',
  landmarks: ['eiffel-tower', 'colosseum', 'santorini', 'golden-gate-bridge', 'grand-palace', 'mount-fuji', 'old-city-of-dubrovnik', 'cliffs-of-moher'],
};

// Postcards sent: country cards only (a landmark's or a photo's card is a paid plan's)
export const ECONOMY_POSTCARDS = [
  { kind: 'COUNTRY', countryCode: 'IS', style: 'night', message: 'Saw the northern lights tonight! Three nights of trying and it was worth every minute in the cold.', toName: 'Mum', fromName: 'Ella', sentOn: '2019-11-24' },
  { kind: 'COUNTRY', countryCode: 'MA', style: 'airmail', message: 'Slept in the desert last night. Sand in everything. Amira rode a camel backwards.', toName: 'Nan', fromName: 'Ella', sentOn: '2023-10-25' },
  { kind: 'COUNTRY', countryCode: 'JP', style: 'vintage', message: 'Cherry blossom everywhere and the trains are never late. I may not come back.', toName: 'Jess', fromName: 'Ella', sentOn: '2024-04-03' },
  { kind: 'COUNTRY', countryCode: 'CZ', style: 'classic', message: 'Christmas markets, mulled wine, frozen fingers. Bringing you a gingerbread heart.', toName: 'Dad', fromName: 'Ella', sentOn: '2026-12-05' },
];

// Pins on the country maps. A visit's `photos` are `count` of that trip's photos with no position
export const ECONOMY_PINS = [
  {
    countryCode: 'IT',
    name: 'Da Enzo al 29',
    notes: 'The best carbonara of the trip. Queue early.',
    latitude: 41.8887,
    longitude: 12.4776,
    hidden: false,
    visits: [{ visitedOn: '2023-05-27', notes: 'Worth the hour in the queue.', photos: { trip: 'italy-2023', count: 1 } }],
  },
  {
    countryCode: 'CZ',
    name: 'Café Louvre',
    latitude: 50.0819,
    longitude: 14.4183,
    hidden: false,
    visits: [
      { visitedOn: '2018-07-20', notes: 'Breakfast on the interrail budget.', photos: { trip: 'interrail-2018', count: 1 } },
      { visitedOn: '2026-12-05', notes: 'Back with Dan, same table.', photos: { trip: 'prague-2026', count: 1 } },
    ],
  },
  {
    countryCode: 'PT',
    name: 'Time Out Market',
    latitude: 38.7069,
    longitude: -9.1459,
    hidden: false,
    visits: [{ visitedOn: '2019-04-19' }],
  },
  {
    countryCode: 'JP',
    name: 'Fushimi Inari at dawn',
    latitude: 34.9671,
    longitude: 135.7727,
    hidden: false,
    visits: [{ visitedOn: '2024-04-04', notes: 'Up at five to beat the crowds.' }],
  },
  {
    countryCode: 'FR',
    name: 'The flat in Le Marais',
    latitude: 48.859,
    longitude: 2.362,
    hidden: true,
    visits: [{ visitedOn: '2026-05-30' }],
  },
];

// The places on her country maps
export const ECONOMY_STATES = {
  US: ['US-NY', 'US-PA', 'US-CA', 'US-NV', 'US-AZ'],
  JP: ['JP-09', 'JP-14', 'JP-26', 'JP-29', 'JP-30', 'JP-34'],
};

export const ECONOMY_GOALS = [
  { kind: 'COUNTRY_COUNT', title: '20 countries by 35', target: 20, deadline: '2028-06-02' },
  { kind: 'COUNTRY_LIST', title: 'Next up', countryCodes: ['NO', 'VN', 'PE', 'CA'] },
  { kind: 'REGION', region: 'iberia' },
  { kind: 'LANDMARK_COUNT', target: 50 },
];

// Friends challenges (docs/API.md "Friends challenges") with the dev seed's other accounts,
// by email (each left out when that account isn't there). `members`: who joined besides the
// one who started it, each counting their default map. `proofs` (CHECKLIST, OWN_RESULTS): her
// photos of `landmark`, the first not yet used. `settle`: finished, its results fixed by the seed
export const ECONOMY_CHALLENGES = [
  {
    title: 'Most countries in 2026',
    measure: 'COUNTRIES',
    startsOn: '2026-01-01',
    endsOn: '2026-12-31',
    startedBy: 'economy@gmail.com',
    members: ['user@gmail.com', 'traveller@gmail.com'],
  },
  {
    title: 'World Heritage race',
    measure: 'WORLD_HERITAGE',
    startedBy: 'traveller@gmail.com',
    members: ['economy@gmail.com', 'tom@gmail.com'],
  },
  {
    title: 'Old towns of Europe',
    measure: 'CHECKLIST',
    startedBy: 'economy@gmail.com',
    members: ['user@gmail.com'],
    items: [
      { title: 'Prague’s Old Town', proof: { landmark: 'historic-centre-of-prague', note: 'Interrail, 2018' } },
      { title: 'Dubrovnik’s city walls', proof: { landmark: 'old-city-of-dubrovnik' } },
      { title: 'The Colosseum', proof: { landmark: 'colosseum', note: 'Thirtieth birthday trip' } },
      { title: 'The Belém Tower', proof: { landmark: 'tower-of-belem' } },
      { title: 'Amsterdam’s canals', proof: { landmark: 'amsterdam-canal-ring' } },
      { title: 'The Acropolis', proof: { landmark: 'acropolis-of-athens' } },
      { title: 'Edinburgh’s Royal Mile', proof: { landmark: 'old-and-new-towns-of-edinburgh' } },
      { title: 'The Alcázar of Seville', proof: { landmark: 'seville-cathedral-and-alcazar' } },
      { title: 'Bruges by boat' },
      { title: 'Vienna’s coffee houses' },
    ],
  },
  {
    title: 'Most sunsets photographed',
    measure: 'OWN_RESULTS',
    resultName: 'sunsets',
    startedBy: 'economy@gmail.com',
    members: ['tom@gmail.com'],
    proofs: [
      { landmark: 'santorini', amount: 2, note: 'Oia, the famous one' },
      { landmark: 'amalfi-coast', amount: 1 },
      { landmark: 'golden-gate-bridge', amount: 1, note: 'Fog rolled in two minutes later' },
      { landmark: 'old-city-of-dubrovnik', amount: 3 },
      { landmark: 'grand-canyon-national-park', amount: 2 },
    ],
  },
  {
    title: 'Most flights in 2025',
    measure: 'FLIGHTS',
    startsOn: '2025-01-01',
    endsOn: '2025-12-31',
    startedBy: 'user@gmail.com',
    members: ['economy@gmail.com', 'tom@gmail.com'],
    settle: true,
  },
];

// Vs mode: friends compared on everything, each with the map that counts for them
export const ECONOMY_VS_GROUP = {
  title: 'The travel crew',
  startedBy: 'economy@gmail.com',
  members: ['user@gmail.com', 'traveller@gmail.com'],
};
