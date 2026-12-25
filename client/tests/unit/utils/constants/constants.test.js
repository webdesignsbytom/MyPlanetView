import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import * as apiRoutes from '@/utils/constants/apiRoutes';
import * as brand from '@/utils/constants/brandColours';
import * as constants from '@/utils/constants/constants';
import * as links from '@/utils/constants/links';
import * as clientPlans from '@/utils/constants/plans';
import * as clientRegions from '@/utils/constants/regions';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
// The server's copies, which the client's must match
import * as serverPlans from '../../../../../server/src/utils/constants/plans.js';
import * as serverRegions from '../../../../../server/src/utils/constants/regions.js';
import { BusinessUrl } from '../../../../../server/src/utils/constants/siteConstants.js';

const HEX = /^#[0-9a-f]{6}$/;

describe('apiRoutes', () => {
  const paths = Object.entries(apiRoutes).filter(([, value]) => typeof value === 'string');

  it('puts every endpoint under /api, but the offer cards’ /go', () => {
    for (const [name, path] of paths) {
      if (name === 'OFFER_CLICK_PATH') expect(path).toBe('/go');
      else expect(path, name).toMatch(/^\/api\/[a-z0-9/-]+$/);
    }
  });

  it('never names one endpoint twice', () => {
    const values = paths.map(([, path]) => path);
    expect(new Set(values).size).toBe(values.length);
  });

  it('uses better-auth’s own paths for the account actions', () => {
    for (const name of ['LOGIN_EMAIL_API', 'SIGNOUT_API', 'REGISTER_API', 'VERIFY_EMAIL_API', 'DELETE_ACCOUNT_API']) {
      expect(apiRoutes[name]).toMatch(/^\/api\/auth\//);
    }
  });

  it('encodes an invite token in its address', () => {
    expect(apiRoutes.inviteApi('a/b c')).toBe('/api/invites/a%2Fb%20c');
  });
});

describe('brandColours', () => {
  // Each token's light-mode value, as index.css first defines it
  const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');
  const light = (token) => {
    const match = new RegExp(`--${token}:\\s*([^;]+);`).exec(css);
    if (!match) throw new Error(`No --${token} in index.css`);
    const value = match[1].trim();
    return (/^light-dark\(\s*([^,]+),/.exec(value)?.[1] ?? value).trim().toLowerCase();
  };

  it('keeps the page colours in step with the light-mode tokens', () => {
    expect(brand.BRAND_RED).toBe(light('colour6'));
    expect(brand.BRAND_GROUND).toBe(light('colour1'));
  });

  // 25 Dec 2026, the user: "replace any stamps on the site with these": a postcard's stamp
  it('draws a postcard’s postage stamp in the stamps’ own shades, paper, ink and gold', () => {
    const stamp = brand.STAMP_COLOURS;
    for (const token of ['atlas-night', 'atlas-red-top', 'poster-gold-dark', 'atlas-ring']) expect(stamp.fields[token], token).toBe(light(token));
    const stamps = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/postageStamp.css'), 'utf8');
    const own = (name) => new RegExp(`--${name}: (#[0-9a-f]{6});`).exec(stamps)?.[1];
    expect(stamp.fields['rose-deep']).toBe(own('rose-deep'));
    expect(stamp.fields['leaf-deep']).toBe(own('leaf-deep'));
    expect(stamp.note).toBe(own('note'));
    expect(stamp.corner).toBe(own('corner'));
    expect(stamp.gold).toBe(own('washi-mustard'));
  });

  it('draws the share card in the World map’s and the poster’s light-mode colours', () => {
    const card = brand.SHARE_CARD_COLOURS;
    expect(card.frame).toBe(light('poster-red-deep'));
    expect(card.paper).toBe(light('paper-cream'));
    expect(card.strip).toBe(light('poster-paper'));
    expect(card.brown).toBe(light('poster-brown'));
    expect(card.ink).toBe(light('poster-ink'));
    expect(card.sea).toBe(light('map-sea'));
    expect(card.land).toBe(light('map-land'));
    expect(card.landEdge).toBe(light('map-land-edge'));
    expect(card.ice).toBe(light('map-ice'));
    expect(card.iceEdge).toBe(light('map-ice-edge'));
    expect(card.visits).toEqual([1, 2, 3, 4, 5, 6, 7].map((n) => light(`map-visit-${n}`)));
    // A badge's sticker (25 Nov 2026): BadgeSticker's poster colours
    expect(card.sticker).toEqual({
      ring: light('poster-red'),
      face: light('poster-paper'),
      ink: light('poster-red-deep'),
      tick: light('poster-red'),
      tickInk: light('poster-cream'),
    });
  });

  it('has only six-digit hex colours, fixed', () => {
    const all = [
      brand.BRAND_RED,
      brand.BRAND_GROUND,
      brand.BRAND_GROUND_DARK,
      // Every colour however deep it's kept (the medals' metals, the sticker's parts)
      ...[brand.SHARE_CARD_COLOURS, brand.MEDAL_ART].flatMap(function colours(value) {
        return value && typeof value === 'object' ? Object.values(value).flatMap(colours) : [value];
      }),
      ...Object.values(brand.COMPARE_COLOURS),
    ];
    for (const colour of all) expect(colour).toMatch(HEX);
    expect(Object.isFrozen(brand.SHARE_CARD_COLOURS)).toBe(true);
  });

  it('gives the compare groups three different hues', () => {
    expect(new Set(Object.values(brand.COMPARE_COLOURS)).size).toBe(3);
  });
});

describe('constants', () => {
  it('uses the same host as the server', () => {
    expect(constants.FULL_BUSINESS_URL).toBe(`https://${BusinessUrl}`);
    expect(constants.SHORT_BUSINESS_URL).toBe(BusinessUrl);
    expect(new URL(constants.FULL_BUSINESS_URL).host).toBe(constants.DISPLAY_BUSINESS_URL);
  });

  it('takes its theme colours from the brand file', () => {
    expect(constants.THEME_COLOUR).toBe(brand.BRAND_RED);
    expect(constants.THEME_COLOUR_DARK).toBe(brand.BRAND_GROUND_DARK);
    expect(constants.BACKGROUND_COLOUR).toBe(brand.BRAND_GROUND);
  });

  it('lists the address without empty lines', () => {
    expect(constants.ADDRESS_LINES).toEqual(['Tom Brockington, trading as My Planet View', '70 Monksmead', 'Tavistock', 'Devon', 'PL19 8ER', 'United Kingdom']);
    expect(constants.ADDRESS_LINES.every(Boolean)).toBe(true);
  });

  // 26 Dec 2026, the user: a sole trader trading as the site's name; Byte Toast Studio is the developer only
  it('names the sole trader as who runs the site, and Byte Toast Studio only as the developer', () => {
    expect(constants.OwnerName).toBe('Tom Brockington');
    expect(constants.OperatorName).toBe('Tom Brockington, trading as My Planet View');
    expect(constants.DEVELOPER_NAME).toBe('Byte Toast Studio');
    expect(constants.DirectorName).toBeUndefined();
  });

  it('builds the structured data ids and share images on the site’s host', () => {
    expect(constants.ORG_ID).toBe(`${constants.FULL_BUSINESS_URL}/#org`);
    expect(constants.WEBSITE_ID).toBe(`${constants.FULL_BUSINESS_URL}/#website`);
    for (const url of Object.values(constants.PAGE_MEDIA)) expect(url.startsWith(`${constants.FULL_BUSINESS_URL}/`)).toBe(true);
    expect(constants.PageMediaHelper('errorPreview')).toBe(constants.PAGE_MEDIA.errorPreview);
    expect(constants.PageMediaHelper('nothing-like-it')).toBe(`${constants.FULL_BUSINESS_URL}/brand/og-default.jpg`);
  });

  it('keeps the e-mail address on the site’s domain', () => {
    expect(constants.CompanyEmailAddress.endsWith(`@${constants.SHORT_BUSINESS_URL}`)).toBe(true);
  });
});

describe('links', () => {
  it('is an empty string or an https address for every link', () => {
    const values = Object.values(links).filter((value) => typeof value === 'string');
    expect(values.length).toBeGreaterThan(10);
    for (const value of values) expect(value === '' || /^https:\/\//.test(value)).toBe(true);
  });

  it('only puts real profile addresses in sameAs (there are none yet)', () => {
    expect(links.SOCIAL_URLS).toEqual([]);
  });
});

describe('plans', () => {
  it('is the same as the server’s copy, export for export', () => {
    const shared = Object.keys(serverPlans);
    expect(Object.keys(clientPlans).sort()).toEqual(shared.sort());
    for (const name of shared) {
      if (typeof serverPlans[name] === 'function') continue;
      expect(clientPlans[name], name).toEqual(serverPlans[name]);
    }
  });

  it('answers its helpers as the server does', () => {
    for (const id of ['FREE', 'REGULAR', 'PREMIUM', 'NOPE', undefined]) {
      expect(clientPlans.planOf(id)).toEqual(serverPlans.planOf(id));
      expect(clientPlans.planView(id)).toEqual(serverPlans.planView(id));
      expect(clientPlans.isTopPlan(id)).toBe(serverPlans.isTopPlan(id));
      expect(clientPlans.isPlanId(id)).toBe(serverPlans.isPlanId(id));
      for (const currency of [...clientPlans.CURRENCIES, 'usd', 'XYZ', undefined]) {
        expect(clientPlans.extraMapPriceText(id, currency)).toBe(serverPlans.extraMapPriceText(id, currency));
      }
    }
    for (const currency of [...clientPlans.CURRENCIES, 'eur', 'XYZ', undefined]) {
      expect(clientPlans.currencyOf(currency)).toBe(serverPlans.currencyOf(currency));
      expect(clientPlans.pricesView(currency)).toEqual(serverPlans.pricesView(currency));
      expect(clientPlans.foundingPricesView(currency)).toEqual(serverPlans.foundingPricesView(currency));
      for (const id of ['FREE', 'REGULAR', 'PREMIUM']) {
        for (const interval of ['MONTH', 'YEAR', 'WEEK']) {
          expect(clientPlans.extraMapPrice(id, interval, currency)).toBe(serverPlans.extraMapPrice(id, interval, currency));
          for (const founding of [false, true]) {
            expect(clientPlans.planPrice(id, interval, currency, { founding })).toBe(serverPlans.planPrice(id, interval, currency, { founding }));
          }
        }
      }
    }
    const choices = [
      {},
      { guess: 'EUR' },
      { saved: 'aud', guess: 'EUR' },
      { asked: 'CAD', saved: 'aud' },
      { billed: 'gbp', asked: 'CAD', saved: 'aud', guess: 'EUR' },
      { billed: 'XYZ', asked: 'nope' },
    ];
    for (const choice of choices) expect(clientPlans.chooseCurrency(choice)).toBe(serverPlans.chooseCurrency(choice));
  });

  // 19 Dec 2026, job 5 (docs/API.md "Prices in your currency")
  it('writes an amount in its currency, whole amounts without the cents', () => {
    expect(clientPlans.formatPrice(399, 'GBP')).toBe('£3.99');
    expect(clientPlans.formatPrice(3900, 'GBP')).toBe('£39.00');
    expect(clientPlans.formatPrice(0, 'GBP')).toBe('£0.00');
    expect(clientPlans.formatPrice(450, 'GBP')).toBe('£4.50');
    expect(clientPlans.formatPrice(799, 'usd')).toBe('$7.99');
    expect(clientPlans.formatPrice(4900, 'EUR')).toBe('€49.00');
    expect(clientPlans.formatPrice(129900, 'GBP')).toBe('£1,299.00');
    expect(clientPlans.formatPrice(-500, 'AUD')).toBe('-A$5.00');
    expect(clientPlans.formatPrice(1250, 'nope')).toBe('$12.50');
    expect(clientPlans.formatPrice(1049, 'CAD')).toBe('C$10.49');
    expect(clientPlans.formatPrice(11999, 'AUD')).toBe('A$119.99');
    // An unknown currency: US dollars, the default
    expect(clientPlans.formatPrice(799, 'XYZ')).toBe('$7.99');
    for (const [amount, currency] of [[399, 'GBP'], [1049, 'CAD'], [0, 'EUR']]) {
      expect(clientPlans.formatPrice(amount, currency)).toBe(serverPlans.formatPrice(amount, currency));
    }
  });

  it('ranks the plans, counts unknown ones as Economy and checks ids and intervals', () => {
    expect(clientPlans.planOf('NOPE').id).toBe('FREE');
    expect(clientPlans.isTopPlan('PREMIUM')).toBe(true);
    expect(clientPlans.isTopPlan('REGULAR')).toBe(false);
    expect(clientPlans.isPlanId('REGULAR')).toBe(true);
    expect(clientPlans.isPlanId('regular')).toBe(false);
    expect(clientPlans.isBillingInterval('YEAR')).toBe(true);
    expect(clientPlans.isBillingInterval(12)).toBe(false);
    expect(clientPlans.extraMapPriceText('PREMIUM', 'GBP')).toBe('An extra map costs £5.99 a month or £59.00 a year.');
    expect(clientPlans.extraMapPriceText('PREMIUM')).toBe('An extra map costs $7.99 a month or $79.00 a year.');
    expect(clientPlans.planView('REGULAR')).toMatchObject({ id: 'REGULAR', name: 'Business', photosPerCountry: 200, keepsOriginals: true });
  });

  it('puts all three free maps on the account’s plan, none on Economy (25 Dec 2026)', () => {
    expect(clientPlans.FREE_MAPS).toBe(3);
    expect(clientPlans.INCLUDED_MAPS).toBe(clientPlans.FREE_MAPS);
    expect(clientPlans.FREE_ECONOMY_MAPS).toBe(0);
  });
});

describe('regions', () => {
  it('is the same as the server’s copy', () => {
    expect(clientRegions.REGIONS).toEqual(serverRegions.REGIONS);
    expect(clientRegions.REGION_KEYS).toEqual(serverRegions.REGION_KEYS);
    expect(clientRegions.INHABITED_CONTINENTS).toEqual(serverRegions.INHABITED_CONTINENTS);
  });

  it('names only places on the map, each once', () => {
    for (const [key, region] of Object.entries(clientRegions.REGIONS)) {
      for (const code of [...region.codes, ...(region.splitUkCodes || [])]) expect(COUNTRY_BY_CODE[code], `${key}: ${code}`).toBeDefined();
      expect(new Set(region.codes).size, key).toBe(region.codes.length);
    }
  });

  it('gives a region’s nations only on a map that splits the UK', () => {
    expect(clientRegions.regionCodesOnMap('british-isles', true)).toEqual(['XE', 'XC', 'XW', 'XI', 'IE']);
    expect(clientRegions.regionCodesOnMap('british-isles', false)).toEqual(['GB', 'IE']);
    expect(clientRegions.regionCodesOnMap('benelux', true)).toEqual(['BE', 'LU', 'NL']);
    expect(clientRegions.regionCodesOnMap('benelux', true)).toEqual(serverRegions.regionCodesOnMap('benelux', true));
  });
});
