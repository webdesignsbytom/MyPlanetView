// @vitest-environment node
// The print shop's address form's rules (src/utils/shop/shopAddressForm.js)
import { describe, expect, it } from 'vitest';
import { EMPTY_ADDRESS, FIELD_WORDS, SHOP_COUNTRY_OPTIONS, addressProblems } from '@/utils/shop/shopAddressForm';
import { NOT_POSTAL_CODES } from '@/utils/shop/shopAddresses';

const address = (extra) => ({ ...EMPTY_ADDRESS, name: 'Gran', address1: '12 Harbour Row', city: 'Whitby', countryCode: 'GB', ...extra });

describe('the address form', () => {
  it('lists every country the printer posts to, A to Z, never the map’s own places', () => {
    const codes = SHOP_COUNTRY_OPTIONS.map((option) => option.value);
    expect(codes).toContain('GB');
    expect(codes).toContain('US');
    for (const code of NOT_POSTAL_CODES) expect(codes).not.toContain(code);
    const labels = SHOP_COUNTRY_OPTIONS.map((option) => option.label);
    expect(labels).toEqual([...labels].sort((a, b) => a.localeCompare(b, 'en')));
    expect(SHOP_COUNTRY_OPTIONS.length).toBeGreaterThan(200);
  });

  it('finds nothing wrong with a whole address', () => {
    expect(addressProblems(address())).toEqual({});
    expect(addressProblems(address({ countryCode: 'US', stateCode: 'TX' }))).toEqual({});
  });

  it('asks for what’s missing, a state where the post needs one', () => {
    expect(Object.keys(addressProblems(EMPTY_ADDRESS)).sort()).toEqual(['address1', 'city', 'countryCode', 'name']);
    expect(addressProblems(address({ name: '   ' }))).toEqual({ name: 'Who is it for?' });
    expect(addressProblems(address({ countryCode: 'US' }))).toEqual({ stateCode: 'State, please.' });
    expect(addressProblems(address({ countryCode: 'CA' }))).toEqual({ stateCode: 'Province or territory, please.' });
  });

  it('has words for each field the server can refuse', () => {
    expect(Object.keys(FIELD_WORDS).sort()).toEqual(Object.keys(EMPTY_ADDRESS).sort());
  });
});
