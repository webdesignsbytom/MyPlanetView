// The print shop's address form (components/shop/ShopAddressFields.jsx): its countries, the
// words for a state, and its problems before it's sent (the server checks it again).
import { PLAIN_COUNTRIES } from '@/utils/map/countries';
import { isPostalCountry, needsState } from './shopAddresses';

// Every country Printful posts to (the user's decision, 11 Dec 2026), A to Z
export const SHOP_COUNTRY_OPTIONS = PLAIN_COUNTRIES.filter((country) => isPostalCountry(country.code))
  .map((country) => ({ value: country.code, label: country.name }))
  .sort((a, b) => a.label.localeCompare(b.label, 'en'));

export const STATE_WORDS = { US: 'State', CA: 'Province or territory', AU: 'State or territory' };

export const EMPTY_ADDRESS = Object.freeze({ name: '', address1: '', address2: '', city: '', countryCode: '', stateCode: '', zip: '', phone: '' });

/** The address's problems before it's sent: `{ field: words }` (the server checks it again) */
export function addressProblems(address) {
  const problems = {};
  if (!address.name.trim()) problems.name = 'Who is it for?';
  if (!address.address1.trim()) problems.address1 = 'The first line of the address, please.';
  if (!address.city.trim()) problems.city = 'The town or city, please.';
  if (!address.countryCode) problems.countryCode = 'Which country, please?';
  else if (needsState(address.countryCode) && !address.stateCode) problems.stateCode = `${STATE_WORDS[address.countryCode]}, please.`;
  return problems;
}

/** The server's word on a field it refused, as the form says it */
export const FIELD_WORDS = {
  name: 'Check the name.',
  address1: 'Check the first line of the address.',
  address2: 'Check the second line of the address.',
  city: 'Check the town or city.',
  countryCode: 'Choose a country from the list.',
  stateCode: 'Choose one from the list.',
  zip: 'Check the postcode: letters, numbers, spaces and hyphens.',
  phone: 'Check the phone number: numbers, spaces, + ( ) and hyphens.',
};
