import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  CONTENT_STATUSES,
  FACT_FIELDS,
  MONTH_NAMES,
  MONTH_SHORT,
  RATINGS,
  RATING_LABELS,
  RATING_MEANINGS,
  bestMonthsText,
  formatDay,
  formatMonthRuns,
  isCheckedContent,
  monthNumbersText,
  monthRuns,
  monthsRatedText,
} from '@/utils/countries/countryContent';
import { countryContentProblems } from '@/utils/countries/countryContentChecks';
import { guideStampFoot } from '@/utils/countries/guideStamp';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';

// A small file that passes every check, for the problems to start from
function validContent() {
  return {
    code: 'ES',
    slug: 'spain',
    status: 'draft',
    lastChecked: null,
    stamp: ['¡Hola!', 'España'],
    summary: 'Sun, cities and long evenings.',
    overview: ['A paragraph.'],
    whenToGo: {
      months: ['good', 'good', 'good', 'best', 'best', 'best', 'good', 'avoid', 'best', 'best', 'good', 'good'],
      seasons: [
        { name: 'Spring', months: [3, 4, 5], text: 'Mild.' },
        { name: 'Summer', months: [6, 7, 8], text: 'Hot.' },
      ],
      weather: 'Varied.',
      festivals: [{ name: 'La Tomatina', when: 'Usually the last Wednesday of August', months: [8], text: 'Tomatoes.' }],
    },
    culture: {
      greetings: 'Two kisses.',
      etiquette: ['Dinner is late.'],
      tipping: 'Round up.',
      dress: 'Smart casual.',
      food: [{ name: 'Paella', text: 'Rice.' }],
      phrases: { language: 'Spanish', items: [{ phrase: 'Hola', meaning: 'Hello' }] },
    },
    facts: {
      wikidata: 'Q29',
      queried: '2026-11-16',
      items: FACT_FIELDS.map((field) => ({ key: field.key, text: 'Something', sources: [{ property: field.properties[0], values: ['Q1'] }] })),
    },
  };
}

describe('the content format', () => {
  it('names the months and ratings', () => {
    expect(MONTH_NAMES).toHaveLength(12);
    expect(MONTH_SHORT.slice(0, 3)).toEqual(['Jan', 'Feb', 'Mar']);
    expect(RATINGS).toEqual(['best', 'good', 'avoid']);
    for (const rating of RATINGS) {
      expect(RATING_LABELS[rating]).toBeTruthy();
      expect(RATING_MEANINGS[rating]).toBeTruthy();
    }
    expect(CONTENT_STATUSES).toEqual(['draft', 'checked']);
  });

  it('knows a checked page', () => {
    expect(isCheckedContent({ status: 'checked' })).toBe(true);
    expect(isCheckedContent({ status: 'draft' })).toBe(false);
    expect(isCheckedContent(null)).toBe(false);
  });
});

describe('monthRuns', () => {
  const on = (months) => (_, index) => months.includes(index);

  it('finds runs of months in calendar order', () => {
    expect(monthRuns(MONTH_NAMES, on([3, 4, 5, 8, 9]))).toEqual([
      [3, 5],
      [8, 9],
    ]);
  });

  it('keeps a run over the new year as one', () => {
    expect(monthRuns(MONTH_NAMES, on([11, 0, 1, 6]))).toEqual([
      [6, 6],
      [11, 1],
    ]);
  });

  it('gives the whole year, or nothing', () => {
    expect(monthRuns(MONTH_NAMES, () => true)).toEqual([[0, 11]]);
    expect(monthRuns(MONTH_NAMES, () => false)).toEqual([]);
  });
});

describe('the months in words', () => {
  it('writes runs long and short', () => {
    expect(formatMonthRuns([[3, 5], [8, 9]])).toBe('April to June and September to October');
    expect(formatMonthRuns([[3, 5], [8, 9]], { short: true })).toBe('Apr–Jun, Sep–Oct');
    expect(formatMonthRuns([[0, 0], [4, 4], [11, 1]])).toBe('January, May and December to February');
    expect(formatMonthRuns([[0, 11]])).toBe('all year round');
    expect(formatMonthRuns([[0, 11]], { short: true })).toBe('All year');
    expect(formatMonthRuns([])).toBe('');
  });

  it('names the months with a rating', () => {
    const months = validContent().whenToGo.months;
    expect(bestMonthsText(months)).toBe('April to June and September to October');
    expect(monthsRatedText(months, 'avoid')).toBe('August');
    expect(monthsRatedText(months, 'avoid', { short: true })).toBe('Aug');
    expect(bestMonthsText(Array(12).fill('good'))).toBe('');
  });

  it('turns month numbers into words', () => {
    expect(monthNumbersText([12, 1, 2])).toBe('December to February');
    expect(monthNumbersText([3])).toBe('March');
    expect(monthNumbersText([6, 7, 8], { short: true })).toBe('Jun–Aug');
  });

  it('writes a day without Date, the same at build and in the browser', () => {
    expect(formatDay('2026-11-16')).toBe('16 November 2026');
    expect(formatDay('2026-01-05')).toBe('5 January 2026');
    expect(formatDay('2026-01-05', { us: true })).toBe('01/05/2026');
    expect(formatDay('16/11/2026', { us: true })).toBe('');
    expect(formatDay('16/11/2026')).toBe('');
    expect(formatDay(null)).toBe('');
  });
});

describe('countryContentProblems', () => {
  it('passes a good file', () => {
    expect(countryContentProblems(validContent())).toEqual([]);
  });

  it('refuses what isn’t an object', () => {
    expect(countryContentProblems(null)).toEqual(['not an object']);
    expect(countryContentProblems('spain')).toEqual(['not an object']);
  });

  it('wants a code on the map and its own slug', () => {
    expect(countryContentProblems({ ...validContent(), code: 'ZZ' })).toContain('code "ZZ" isn\'t in utils/map/countries.js');
    expect(countryContentProblems({ ...validContent(), slug: 'espana' })).toContain('slug "espana" should be "spain" (utils/map/countries.js)');
  });

  it('wants a known status, and a checked page dated', () => {
    expect(countryContentProblems({ ...validContent(), status: 'done' })).toContain('status must be one of draft, checked');
    expect(countryContentProblems({ ...validContent(), status: 'checked' })).toContain('a checked page needs lastChecked (YYYY-MM-DD)');
    expect(countryContentProblems({ ...validContent(), status: 'checked', lastChecked: '2026-11-16' })).toEqual([]);
    expect(countryContentProblems({ ...validContent(), lastChecked: 'yesterday' })).toContain('lastChecked must be null or YYYY-MM-DD');
  });

  it('names unknown fields wherever they are', () => {
    const content = validContent();
    content.extra = 1;
    content.whenToGo.bestBeach = 'yes';
    content.culture.music = 'flamenco';
    expect(countryContentProblems(content)).toEqual([
      'top level: unknown field "extra"',
      'whenToGo: unknown field "bestBeach"',
      'culture: unknown field "music"',
    ]);
  });

  it('checks the stamp and the paragraphs', () => {
    expect(countryContentProblems({ ...validContent(), stamp: ['A very long stamp line'] })).toContain('stamp: 1–3 lines of up to 14 characters');
    expect(countryContentProblems({ ...validContent(), stamp: ['a', 'b', 'c', 'd'] })).toContain('stamp: 1–3 lines of up to 14 characters');
    expect(countryContentProblems({ ...validContent(), summary: '  ' })).toContain('summary is missing');
    expect(countryContentProblems({ ...validContent(), overview: ['a', 'b', 'c', 'd', 'e'] })).toContain('overview: 1–4 paragraphs');
  });

  it('checks when to go: twelve ratings, two seasons, festivals and the regions’ own strips', () => {
    const content = validContent();
    content.whenToGo.months = content.whenToGo.months.slice(0, 11);
    content.whenToGo.seasons = [{ name: 'All', months: [13], text: 'x' }];
    content.whenToGo.festivals = [{ name: 'Fiesta', months: [], text: 'x', place: 7 }];
    content.whenToGo.regions = [{ name: 'Canaries', text: 'Warm', months: ['best'] }];
    content.whenToGo.stripLabel = '';
    expect(countryContentProblems(content)).toEqual([
      'whenToGo.stripLabel must be text',
      'whenToGo.months: 12 ratings (best, good, avoid), January first',
      'whenToGo.seasons: needs at least 2 item(s)',
      'whenToGo.festivals[0]: needs name, when and text',
      'whenToGo.festivals[0]: place must be text',
      'whenToGo.festivals[0]: months must be month numbers 1–12',
      'whenToGo.regions[0]: months must be 12 ratings',
    ]);
  });

  it('checks the culture section', () => {
    const content = validContent();
    content.culture = { greetings: 'Hi', etiquette: [], tipping: '', dress: 'Any', food: [{ name: 'Tapas' }], phrases: { items: [{ phrase: 'Hola', meaning: 'Hello', say: 3 }] } };
    expect(countryContentProblems(content)).toEqual([
      'culture.tipping is missing',
      'culture.etiquette: at least one line',
      'culture.food[0]: needs name and text',
      'culture.phrases.language is missing',
      'culture.phrases.items[0]: say must be text',
    ]);
  });

  // 28 Dec 2026, the line-by-line fact checks: phrases no source backs are taken out, and a guide
  // can end with none (the page then has no phrase book); the language is still named
  it('takes a guide with no phrases, but still wants the language named', () => {
    const content = validContent();
    content.culture.phrases = { language: 'Belizean Kriol', items: [] };
    expect(countryContentProblems(content)).toEqual([]);
    content.culture.phrases = { items: [] };
    expect(countryContentProblems(content)).toEqual(['culture.phrases.language is missing']);
  });

  it('wants one of each practical fact, resting on its own Wikidata properties', () => {
    const content = validContent();
    content.facts.wikidata = '29';
    content.facts.queried = 'today';
    content.facts.items = content.facts.items.filter((item) => item.key !== 'plugs');
    content.facts.items.push({ key: 'currency', text: 'Euro', sources: [] });
    content.facts.items.find((item) => item.key === 'driving').sources = [{ property: 'P38', values: [] }];
    content.facts.items.push({ key: 'weather', text: 'x', sources: [] });
    expect(countryContentProblems(content)).toEqual([
      "facts.wikidata: the country's Wikidata item (Q…)",
      'facts.queried: the date the Wikidata query was run (YYYY-MM-DD)',
      'facts.items: needs one "currency" (found 2)',
      'facts.items: needs one "plugs" (found 0)',
      "facts driving: property P38 isn't one of P1622",
      'facts driving: P38 needs its values',
      'facts.items: unknown key "weather"',
    ]);
  });

  it('takes a fact with no Wikidata statement only with a note saying where it comes from', () => {
    const content = validContent();
    const plugs = content.facts.items.find((item) => item.key === 'plugs');
    plugs.sources = [];
    expect(countryContentProblems(content)).toContain(
      'facts plugs: sources are missing (or, with no Wikidata statement, a note saying where it comes from)',
    );
    plugs.note = 'The territory’s own utility says so.';
    expect(countryContentProblems(content)).toEqual([]);
  });
});

describe('every country guide in src/content/countries', () => {
  const dir = path.resolve(process.cwd(), 'src/content/countries');
  const files = fs.readdirSync(dir).filter((file) => file.endsWith('.json'));

  it('is there for every country on the map', () => {
    expect(files.length).toBeGreaterThanOrEqual(226);
  });

  it('passes every check, in a file named by its code', { timeout: 20000 }, () => {
    const problems = [];
    for (const file of files) {
      const content = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
      if (file !== `${String(content.code).toLowerCase()}.json`) problems.push(`${file}: code ${content.code}`);
      for (const problem of countryContentProblems(content)) problems.push(`${file}: ${problem}`);
      if (!COUNTRY_BY_CODE[content.code]) problems.push(`${file}: not a place on the map`);
    }
    expect(problems).toEqual([]);
  });

  // The user's words (28 Dec 2026): "we dont care about advice about not visiting places. our
  // site is not about that." The facts box's notes and sources may still name where a fact came from.
  it('gives no government travel advice anywhere a reader sees it', () => {
    const strings = (value) =>
      typeof value === 'string' ? [value] : value && typeof value === 'object' ? Object.values(value).flatMap(strings) : [];
    const shown = (item) => Object.fromEntries(Object.entries(item).filter(([key]) => key !== 'note' && key !== 'sources'));
    const found = [];
    for (const file of files) {
      const { facts, ...rest } = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
      for (const s of [...strings(rest), ...strings((facts?.items ?? []).map(shown))]) {
        if (/advises? against|UK government|your (own )?government|governments? (tell|advise|warn)|travel advice|FCDO|GOV\.UK/i.test(s)) {
          found.push(`${file}: ${s}`);
        }
      }
    }
    expect(found).toEqual([]);
  });
});

// The user's words on the United Kingdom guide (26 Dec 2026): "we need to say tipping is not
// compulsory in england at the top of this", and "its called the full english breakfast .. not
// Full breakfast"
describe('the United Kingdom guide', () => {
  const uk = JSON.parse(fs.readFileSync(path.resolve(process.cwd(), 'src/content/countries/gb.json'), 'utf8'));

  it('starts its tipping by saying tipping isn’t compulsory', () => {
    expect(uk.culture.tipping).toMatch(/^Tipping isn't compulsory in England or anywhere else in the UK\. /);
  });

  it('calls its breakfast the Full English', () => {
    const dishes = uk.culture.food.map((dish) => dish.name);
    expect(dishes).toContain('Full English breakfast');
    expect(dishes).not.toContain('Full breakfast');
  });
});

// 26 Dec 2026, the user: "yes we need one for antartica": a guide for a place that isn't a country,
// so most of its practical facts have no Wikidata statement and say where they come from instead
describe('the Antarctica guide', () => {
  const antarctica = JSON.parse(fs.readFileSync(path.resolve(process.cwd(), 'src/content/countries/aq.json'), 'utf8'));

  it('is the map’s Antarctica, published once every line was checked', () => {
    expect(antarctica.code).toBe('AQ');
    expect(antarctica.slug).toBe(COUNTRY_BY_CODE.AQ.slug);
    expect(antarctica).toMatchObject({ status: 'checked', lastChecked: '2026-12-27' });
    expect(countryContentProblems(antarctica)).toEqual([]);
  });

  it('rates the southern summer, when the ships sail, and no month from April to October', () => {
    const { months } = antarctica.whenToGo;
    expect([months[11], months[0], months[1]]).toEqual(['best', 'best', 'best']);
    expect(months.slice(3, 10)).toEqual(Array(7).fill('avoid'));
  });

  it('notes where each fact without a Wikidata statement comes from', () => {
    const bare = antarctica.facts.items.filter((item) => item.sources.length === 0);
    expect(bare.map((item) => item.key)).toEqual(['currency', 'languages', 'plugs', 'driving', 'emergency']);
    for (const item of bare) expect(item.note, item.key).toMatch(/^Wikidata has no/);
  });
});

// 26 Dec 2026, the user: "check the facts on the flagged 20 items. find multiple reputatable sources
// for each fact": what the sources showed to be wrong stays put right (docs/guides/FACT-CHECKS.md)
describe('the fact checks of the twenty guides', () => {
  const guide = (code) =>
    JSON.parse(fs.readFileSync(path.resolve(process.cwd(), `src/content/countries/${code}.json`), 'utf8'));
  const festival = (code, name) => guide(code).whenToGo.festivals.find((item) => item.name.startsWith(name));
  const phrase = (code, words) => guide(code).culture.phrases.items.find((item) => item.phrase === words);

  it('leaves every corrected guide free of format problems', () => {
    for (const code of ['at', 'cz', 'pl', 'dk', 'no', 'se', 'cy', 'in', 'kr', 'cn', 'ar', 'za']) {
      expect(countryContentProblems(guide(code)), code).toEqual([]);
    }
  });

  it('dates the festivals as their organisers run them', () => {
    expect(festival('no', 'Pepperkakebyen')).toMatchObject({
      when: 'Usually from mid-November into early January',
      months: [11, 12, 1],
    });
    expect(festival('kr', 'Boryeong')).toMatchObject({ when: 'Usually from late July into early August', months: [7, 8] });
    expect(festival('ar', 'Tango BA').when).toMatch(/^Usually from late August into early September/);
    expect(festival('ar', 'Tango BA').months).toEqual([8, 9]);
    expect(festival('cn', 'Harbin').when).toBe('Usually from mid-December into February');
    expect(festival('cy', 'Limassol').when).toBe('The ten days or so before Orthodox Lent, in February or March');
  });

  it('spells the phrases as they are said', () => {
    expect(phrase('cz', 'Promiňte').say).toBe('PROH-mihny-teh');
    expect(phrase('cz', 'Děkuji').say).toBe('DYEH-koo-yih');
    expect(guide('cz').culture.phrases.intro).toContain('ň is "ny"');
    expect(phrase('se', 'Ursäkta').say).toBe('oo-SHEK-tah');
  });

  // 26 Dec 2026, the user: "say South Africa on the stamp, not Mzansi". The band already
  // carries the name, so the foot keeps the greeting alone
  it('names South Africa on its stamp, never Mzansi', () => {
    expect(guide('za').stamp).toEqual(['Sawubona', 'South Africa']);
    expect(guideStampFoot('ZA', guide('za').stamp)).toBe('SAWUBONA');
    expect(JSON.stringify(guide('za'))).not.toMatch(/mzansi/i);
  });
  it('says what the sources say', () => {
    expect(guide('at').overview[0]).toContain('around three-fifths of the country');
    expect(JSON.stringify(guide('pl'))).toContain('free at set times of day');
    expect(guide('dk').culture.food.map((dish) => dish.text).join(' ')).toContain('voted the national dish in 2014');
    expect(guide('in').whenToGo.regions[0].text).toContain('from about May to November');
    const emergency = guide('ar').facts.items.find((item) => item.key === 'emergency');
    expect(emergency.text).not.toContain('across the country');
  });

  // 26 and 27 Dec 2026, the user: "i approve all drafts", then "check all the facts with mutliple
  // sources": each guide is published once every line of it is checked
  it('publishes the twenty guides and Antarctica, dated the day each check ended', () => {
    const CHECKED = { '2026-12-26': 'gb be at cz pl hu dk no se fi mt cy in id kr cn', '2026-12-27': 'za ke br ar aq' };
    for (const [day, codes] of Object.entries(CHECKED)) {
      for (const code of codes.split(' ')) {
        expect(guide(code), code).toMatchObject({ status: 'checked', lastChecked: day });
        expect(countryContentProblems(guide(code)), code).toEqual([]);
      }
    }
  });

  // The line-by-line check's fixes, in the words FACT-CHECKS.md says each guide now has
  const FIXED = {
    gb: ['from mid-April', 'painted on the road'],
    be: ['an hour and a half or less apart', 'usually about 6 or 7°C by day', "scenes from the Bible and the city's history acted out", 'many roads', 'khoo-yuh-DAHKH', 'hoo-VAYL kost ut'],
    at: ['a vignette, a digital toll pass linked to your number plate', 'from early September to early October', 'a speciality of Tyrol and Vorarlberg'],
    cz: ['around 2–5°C', 'bought online or at a post office or petrol station'],
    pl: ['about a thousand stalls', 'into early January', 'Offer to take your shoes off', 'spread in communist times'],
    hu: ['Across Hungary'],
    se: ['Most Swedes speak good English', 'Crisp days in September bring berries and mushrooms to the', 'many island cafés and restaurants close', 'from about October to May', 'camp for a night or two', "Not expected, and no one will be offended if you don't. In", 'sold from soon after Christmas until Easter, and eaten'],
    fi: ['most trains run on time', 'in September', 'by November the days are short and dark, with little sun', 'from about November to May', 'in two to three hours', "Everyman's right, now called jokaisenoikeus (everyone's", "one of Finland's best-loved savoury pastries, eaten warm", "Finland's favourite bread and part of many meals", 'HEW-va'],
    mt: ['most of its rain falls between October and March', 'the hot, humid xlokk (sirocco) sometimes arrives from Africa', 'with masked revellers in grotesque costumes', 'with animal shows and a parade of horse-drawn carts from', 'a kiss on the cheek', 'made across the islands and best known from Gozo', 'Nearly everyone speaks English'],
    cy: ['and the sea is still warm from the summer', 'The ten days or so before Orthodox Lent, in February or', "The island's biggest carnival", 'All year, many of them in summer', 'A sweet, amber-coloured dessert wine'],
    in: ['Rain often comes in heavy downpours, and the land turns', 'floats from many of the states', 'thousands of elaborate temporary shrines', 'Not obligatory, but welcome for good service', 'which many restaurants refill until you say stop'],
    id: ['Bali, which is mostly Hindu, fills with holidaymakers from', 'where prayers mark the moment of the full moon, and', 'from about April to October, when the hills turn brown', 'Try not to step on', 'a staple source of protein, though the sambal served with'],
    kr: ['Beaches fill with holidaymakers', 'from mid-October in the northern mountains, reaching Seoul', 'biting winds from Siberia', 'several degrees milder', 'Several degrees warmer than Seoul in winter', 'Popular with foreign visitors as well as Koreans', 'and an open-air cinema at the Busan Cinema Center', 'busy with visitors all year', 'homes, temple buildings and restaurants with floor seating', 'By law, restaurant prices include tax and service', 'Younger people learn English at school and can often manage', 'Signs on trains and the subway are also in English, but'],
    cn: ["The world's longest high-speed rail network links most big", 'the classic route for a first visit', 'from about mid-June into July', 'The main season for Tibet and the far north', 'one of the two busiest travel weeks of the year', 'and trains and flights fill up fast', 'Winter is damp and chilly, and nights can dip below freezing', 'October to December is dry, mild and clear, the best', 'from about May to October', 'A handshake, often with a nod or a slight bow', 'must be reserved online in advance', 'Boiled, steamed or fried parcels of pork, vegetables or', 'with noodles pulled by hand', 'Types A (two flat pins) and I (two or three angled flat'],
    za: ['many visitors fly', 'hot inland, with afternoon thunderstorms in Johannesburg', 'December to mid-January is the main school holiday, when', 'Warm days at the Cape until the rains start in April or', 'usually in August and September', 'mild in winter and hot and humid in summer', 'for 11 days', 'as much about the fashion and the entertainment as the', "celebrating the country's many cultures and traditions", 'brings cool, wet spells, fewer visitors and the lowest', 'and quieter outside the Christmas holidays', 'The low-lying parks, Kruger included, are a malaria area', 'quieter in spring and autumn', "If you're invited, ask what to bring (guests often bring", 'About 10% in restaurants, more for very good service (check', 'Casual, in layers: early mornings and evenings on winter', 'sold in strips everywhere from butchers to supermarkets', 'Cards are widely taken, but carry some cash for markets and'],
    ke: ['parks and reserves charge daily fees', 'Hot, dry and sunny, with good game viewing, and fine beach', 'hard downpours and muddy tracks', 'and the busiest and dearest time to go', 'usually in the afternoon or evening', 'roughly late October to early December', 'December to March is hot and mostly dry, the best beach', 'over three to five days', 'Use your right hand, or both, to give and take, and your', 'On the coast, where Islam is strong, above all in Lamu and', 'In coastal towns, cover up away from the beach', 'Grilled meat, usually goat or beef, served with kachumbari', 'cooked with onion and tomato', "The coast's rice dishes, cooked with Indian-style spices", 'coconut and fresh fish', 'and chai, tea brewed with milk and sometimes spices, is a', 'cards are taken mainly in hotels and city restaurants'],
    br: ['English is limited outside hotels and tourist areas', 'at times above 35°C', 'from about early December to early February', 'and the rains begin on much of the north-east coast', 'with hot summers and cold spells in winter', 'Thousands bring flowers and other gifts for Iemanjá, the', 'take over neighbourhoods all over the city', 'Book early and expect much higher prices', 'All of June', 'Festivals for the June saints, with forró music and', "Blumenau's beer festival is one of the largest outside", 'Crowds in white fill the beach for music and fireworks at', 'with heavy storms', 'though their flow varies a lot', 'and friends often hug', 'once, twice or three times depending on the region', 'cards are widely taken, above all in the cities. Keep a', 'arriving 15 to 30 minutes late to a party is normal', 'though Brazilians take care over how they look, above all', 'collard greens', 'token', 'palm oil (dendê)', 'a favourite snack from Minas Gerais', 'Juice bars blend many tropical fruits, and açaí comes'],
    ar: ['the north-west has colourful canyons, villages with adobe', 'flying is often the quickest way between regions', 'when many Argentines head for the coast', 'red and gold beech forests in Patagonia', 'Cool in Buenos Aires, and the ski season in the Andes, at', 'Mild to warm days in Buenos Aires, where the jacaranda', 'from about June and stay into spring', 'mild to cool winters', "Gualeguaychú's comparsas parade with floats and lavish", "Humahuaca's carnival is usually in February", 'Usually from late February into early March, when the', 'parades through the city, and a vast show at which the', '(tango dances)', 'A gaucho festival in a town founded in 1730 and proud of', 'Winters are mild to cool', 'and in spring the jacarandas flower purple', 'Summer is for hiking, water sports and drives along the', 'colourful gorges', 'though their flow varies a lot', "Argentina's side, with most of the falls, has a walkway", 'at almost 7,000 m', 'and male friends often greet each other this way too. A', 'usually left in cash, even when you pay by card', "Taxi drivers don't expect a tip, though rounding up is", 'or at home, where an asado is a social event', 'Baked or fried pastries with meat, cheese or other fillings', 'A thick stew of maize, beans, potato and meat, eaten on the', "Buenos Aires' Italian heritage shows in its pizza, often", 'is best known from Salta', '¿Cuánto cuesta?', 'and many sockets also take two-pin Type C plugs'],
    aq: ['Most visitors go by ship to the Antarctic Peninsula', "There's less sea ice late in the season, and fares often", 'On the Peninsula in summer it hovers around freezing, but', 'No one lives in Antarctica for good, so there are no local', 'You eat and sleep on board your ship, or at a camp on', 'None of its own: ask your operator which currency is used', 'None official: ask your operator which language is spoken', 'None for visitors: you get about by ship, Zodiac, plane and', "None: most operators won't let you board without insurance"],
  };
  const words = (value) => (typeof value === 'string' ? [value] : Object.values(value ?? {}).flatMap(words));

  it.each(Object.entries(FIXED))('keeps the line-by-line fixes in %s', (code, snippets) => {
    const text = words(guide(code)).join('\n');
    for (const snippet of snippets) expect(text, `${code}: ${snippet}`).toContain(snippet);
  });

  it('dates, places and spells what the last five checks put right', () => {
    expect(festival('br', 'Festas Juninas')).toMatchObject({ when: 'All of June', months: [6] });
    expect(festival('ar', 'Carnaval').place).toBe('Gualeguaychú, and Humahuaca in the north-west');
    expect(festival('ar', 'Carnaval').text).toContain('lasts eight days');
    expect(festival('ar', 'Fiesta Nacional de la Vendimia').when).toContain('when the parades and the main show take place');
    expect(festival('ar', 'Independence Day').place).toBe('Across Argentina');
    expect(phrase('ar', '¿Cuánto cuesta?').say).toBe('KWAN-toh KWES-tah');
    expect(phrase('ar', 'Che').meaning).toBe('Hey (friendly, informal)');
    expect(phrase('aq', 'Katabatic wind').say).toBe('kat-uh-BAT-ik');
  });

  it('leaves out of Antarctica what fewer than two sources backed', () => {
    const text = words(guide('aq')).join('\n');
    for (const gone of ['dearest', "six days' sailing", 'own clock', "ship's doctor", 'spray from the boats', 'nights draw in']) {
      expect(text).not.toContain(gone);
    }
    expect(guide('aq').culture.phrases.intro).toBe("Antarctica has no language of its own. These are the words you'll hear on board.");
    expect(guide('aq').whenToGo.regions[0].text).toMatch(/^Where most ships go, from November to March/);
  });
});
