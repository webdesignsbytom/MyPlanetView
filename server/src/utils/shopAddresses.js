// The print shop's delivery addresses (docs/API.md "The print shop"). Printful wants a state
// for the United States, Canada and Australia, by its code; anywhere else none is asked.
// Every country Printful posts to is offered (the user's decision, 11 Dec 2026): its quote
// refuses one it can't post to, with its reason. The map's own made-up places are never a
// country here. The client keeps a copy (client/src/utils/shop/shopAddresses.js; a test
// compares them).

export const SHOP_STATES = Object.freeze({
  US: Object.freeze([
    ['AL', 'Alabama'], ['AK', 'Alaska'], ['AZ', 'Arizona'], ['AR', 'Arkansas'], ['CA', 'California'],
    ['CO', 'Colorado'], ['CT', 'Connecticut'], ['DE', 'Delaware'], ['DC', 'District of Columbia'],
    ['FL', 'Florida'], ['GA', 'Georgia'], ['HI', 'Hawaii'], ['ID', 'Idaho'], ['IL', 'Illinois'],
    ['IN', 'Indiana'], ['IA', 'Iowa'], ['KS', 'Kansas'], ['KY', 'Kentucky'], ['LA', 'Louisiana'],
    ['ME', 'Maine'], ['MD', 'Maryland'], ['MA', 'Massachusetts'], ['MI', 'Michigan'], ['MN', 'Minnesota'],
    ['MS', 'Mississippi'], ['MO', 'Missouri'], ['MT', 'Montana'], ['NE', 'Nebraska'], ['NV', 'Nevada'],
    ['NH', 'New Hampshire'], ['NJ', 'New Jersey'], ['NM', 'New Mexico'], ['NY', 'New York'],
    ['NC', 'North Carolina'], ['ND', 'North Dakota'], ['OH', 'Ohio'], ['OK', 'Oklahoma'], ['OR', 'Oregon'],
    ['PA', 'Pennsylvania'], ['RI', 'Rhode Island'], ['SC', 'South Carolina'], ['SD', 'South Dakota'],
    ['TN', 'Tennessee'], ['TX', 'Texas'], ['UT', 'Utah'], ['VT', 'Vermont'], ['VA', 'Virginia'],
    ['WA', 'Washington'], ['WV', 'West Virginia'], ['WI', 'Wisconsin'], ['WY', 'Wyoming'],
  ].map(Object.freeze)),
  CA: Object.freeze([
    ['AB', 'Alberta'], ['BC', 'British Columbia'], ['MB', 'Manitoba'], ['NB', 'New Brunswick'],
    ['NL', 'Newfoundland and Labrador'], ['NS', 'Nova Scotia'], ['NT', 'Northwest Territories'],
    ['NU', 'Nunavut'], ['ON', 'Ontario'], ['PE', 'Prince Edward Island'], ['QC', 'Quebec'],
    ['SK', 'Saskatchewan'], ['YT', 'Yukon'],
  ].map(Object.freeze)),
  AU: Object.freeze([
    ['ACT', 'Australian Capital Territory'], ['NSW', 'New South Wales'], ['NT', 'Northern Territory'],
    ['QLD', 'Queensland'], ['SA', 'South Australia'], ['TAS', 'Tasmania'], ['VIC', 'Victoria'],
    ['WA', 'Western Australia'],
  ].map(Object.freeze)),
});

// The map's own codes, which are no country to post to (specialPlaces.js, ukNations.js,
// regionPlaces.js; the Canary Islands are Spain's for the post)
export const NOT_POSTAL_CODES = Object.freeze(['AQ', 'XN', 'QN', 'XS', 'QS', 'XE', 'XC', 'XW', 'XI', 'XZ', 'XB', 'XA', 'XG', 'XH', 'XT', 'IC']);

export const SHOP_ADDRESS_LIMITS = Object.freeze({
  name: 80,
  address: 100,
  city: 60,
  zip: 20,
  phone: 30,
  giftNote: 200,
});

export const needsState = (countryCode) => Object.hasOwn(SHOP_STATES, countryCode);

export const isStateOf = (countryCode, stateCode) => (SHOP_STATES[countryCode] ?? []).some(([code]) => code === stateCode);

export const isPostalCountry = (code) => typeof code === 'string' && /^[A-Z]{2}$/.test(code) && !NOT_POSTAL_CODES.includes(code);
