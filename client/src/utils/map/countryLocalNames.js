// The name each country (and each UK nation on a split map) gives itself, in its own
// language and script, shown beside the English name on the passport's visa pages.
//
// One [language, name] pair per language, the official or national language(s) the name
// is written in at home: a country with several in wide use lists them (Switzerland four,
// Belgium three), up to the few that fit a line. `language` is a BCP 47 tag, so the browser
// picks the right font (日本 in Japanese type, not Chinese) and a screen reader the right voice.
// A name the same as the English one is listed too (so none looks forgotten); the page leaves
// it out (localNamesBeside, below). The special places (Antarctica, the poles) have none.
//
// Kept beside countries.js, not in its rows: the server's copy of those rows is written
// whole into the Country table, and the server never needs these. The passport imports this
// file, and the map's names (the viewer's setting `ownCountryNames`, 13 Dec 2026: shownName
// below), so it's in their chunks only, never the site's first code. A country guide's title
// ("Germany – Deutschland": ownNameBeside) gets its one name from scripts/country-pages.mjs at
// build, so the guides never load it.
export const LOCAL_NAMES = {
  AF: [['ps', 'افغانستان']],
  AL: [['sq', 'Shqipëria']],
  DZ: [['ar', 'الجزائر']],
  AS: [['sm', 'Amerika Sāmoa']],
  AD: [['ca', 'Andorra']],
  AO: [['pt', 'Angola']],
  AI: [['en', 'Anguilla']],
  AG: [['en', 'Antigua and Barbuda']],
  AR: [['es', 'Argentina']],
  AM: [['hy', 'Հայաստան']],
  AW: [['pap', 'Aruba']],
  AU: [['en', 'Australia']],
  AT: [['de', 'Österreich']],
  AZ: [['az', 'Azərbaycan']],
  BS: [['en', 'Bahamas']],
  BH: [['ar', 'البحرين']],
  BD: [['bn', 'বাংলাদেশ']],
  BB: [['en', 'Barbados']],
  BY: [['be', 'Беларусь']],
  BE: [
    ['nl', 'België'],
    ['fr', 'Belgique'],
    ['de', 'Belgien'],
  ],
  BZ: [['en', 'Belize']],
  BJ: [['fr', 'Bénin']],
  BM: [['en', 'Bermuda']],
  BT: [['dz', 'འབྲུག་ཡུལ་']],
  BO: [['es', 'Bolivia']],
  BA: [
    ['bs', 'Bosna i Hercegovina'],
    ['sr-Cyrl', 'Босна и Херцеговина'],
  ],
  BW: [['tn', 'Botswana']],
  BR: [['pt', 'Brasil']],
  VG: [['en', 'British Virgin Islands']],
  BN: [
    ['ms', 'Brunei'],
    ['ms-Arab', 'بروني'],
  ],
  BG: [['bg', 'България']],
  BF: [['fr', 'Burkina Faso']],
  BI: [
    ['rn', 'Uburundi'],
    ['fr', 'Burundi'],
  ],
  KH: [['km', 'កម្ពុជា']],
  CM: [
    ['fr', 'Cameroun'],
    ['en', 'Cameroon'],
  ],
  CA: [
    ['en', 'Canada'],
    ['fr', 'Canada'],
  ],
  IC: [['es', 'Islas Canarias']],
  CV: [['pt', 'Cabo Verde']],
  BQ: [['nl', 'Caribisch Nederland']],
  KY: [['en', 'Cayman Islands']],
  CF: [
    ['sg', 'Bêafrîka'],
    ['fr', 'Centrafrique'],
  ],
  TD: [
    ['fr', 'Tchad'],
    ['ar', 'تشاد'],
  ],
  CL: [['es', 'Chile']],
  CN: [['zh-Hans', '中国']],
  CO: [['es', 'Colombia']],
  KM: [
    ['fr', 'Comores'],
    ['ar', 'جزر القمر'],
  ],
  CR: [['es', 'Costa Rica']],
  CI: [['fr', "Côte d'Ivoire"]],
  HR: [['hr', 'Hrvatska']],
  CU: [['es', 'Cuba']],
  CW: [
    ['pap', 'Kòrsou'],
    ['nl', 'Curaçao'],
  ],
  CY: [
    ['el', 'Κύπρος'],
    ['tr', 'Kıbrıs'],
  ],
  CZ: [['cs', 'Česko']],
  CD: [['fr', 'République démocratique du Congo']],
  DK: [['da', 'Danmark']],
  DJ: [
    ['fr', 'Djibouti'],
    ['ar', 'جيبوتي'],
  ],
  DM: [['en', 'Dominica']],
  DO: [['es', 'República Dominicana']],
  EC: [['es', 'Ecuador']],
  EG: [['ar', 'مصر']],
  SV: [['es', 'El Salvador']],
  GQ: [['es', 'Guinea Ecuatorial']],
  ER: [
    ['ti', 'ኤርትራ'],
    ['ar', 'إريتريا'],
  ],
  EE: [['et', 'Eesti']],
  SZ: [['ss', 'eSwatini']],
  ET: [['am', 'ኢትዮጵያ']],
  FK: [['en', 'Falkland Islands']],
  FO: [['fo', 'Føroyar']],
  FJ: [['fj', 'Viti']],
  FI: [
    ['fi', 'Suomi'],
    ['sv', 'Finland'],
  ],
  FR: [['fr', 'France']],
  GF: [['fr', 'Guyane']],
  PF: [
    ['fr', 'Polynésie française'],
    ['ty', 'Pōrīnetia Farāni'],
  ],
  GA: [['fr', 'Gabon']],
  GM: [['en', 'Gambia']],
  GE: [['ka', 'საქართველო']],
  DE: [['de', 'Deutschland']],
  GH: [['en', 'Ghana']],
  GI: [['en', 'Gibraltar']],
  GR: [['el', 'Ελλάδα']],
  GL: [
    ['kl', 'Kalaallit Nunaat'],
    ['da', 'Grønland'],
  ],
  GD: [['en', 'Grenada']],
  GP: [
    ['fr', 'Guadeloupe'],
    ['gcf', 'Gwadloup'],
  ],
  GU: [['ch', 'Guåhan']],
  GT: [['es', 'Guatemala']],
  GN: [['fr', 'Guinée']],
  GW: [['pt', 'Guiné-Bissau']],
  GY: [['en', 'Guyana']],
  HT: [
    ['ht', 'Ayiti'],
    ['fr', 'Haïti'],
  ],
  HN: [['es', 'Honduras']],
  HU: [['hu', 'Magyarország']],
  IS: [['is', 'Ísland']],
  IN: [['hi', 'भारत']],
  ID: [['id', 'Indonesia']],
  IR: [['fa', 'ایران']],
  IQ: [
    ['ar', 'العراق'],
    ['ckb', 'عێراق'],
  ],
  IE: [['ga', 'Éire']],
  IL: [
    ['he', 'ישראל'],
    ['ar', 'إسرائيل'],
  ],
  IT: [['it', 'Italia']],
  JM: [['en', 'Jamaica']],
  JP: [['ja', '日本']],
  JO: [['ar', 'الأردن']],
  KZ: [
    ['kk', 'Қазақстан'],
    ['ru', 'Казахстан'],
  ],
  KE: [['sw', 'Kenya']],
  KI: [['gil', 'Kiribati']],
  XK: [
    ['sq', 'Kosova'],
    ['sr-Cyrl', 'Косово'],
  ],
  KW: [['ar', 'الكويت']],
  KG: [['ky', 'Кыргызстан']],
  LA: [['lo', 'ລາວ']],
  LV: [['lv', 'Latvija']],
  LB: [['ar', 'لبنان']],
  LS: [['st', 'Lesotho']],
  LR: [['en', 'Liberia']],
  LY: [['ar', 'ليبيا']],
  LI: [['de', 'Liechtenstein']],
  LT: [['lt', 'Lietuva']],
  LU: [
    ['lb', 'Lëtzebuerg'],
    ['fr', 'Luxembourg'],
    ['de', 'Luxemburg'],
  ],
  MG: [
    ['mg', 'Madagasikara'],
    ['fr', 'Madagascar'],
  ],
  MW: [['ny', 'Malaŵi']],
  MY: [['ms', 'Malaysia']],
  MV: [['dv', 'ދިވެހިރާއްޖެ']],
  ML: [['fr', 'Mali']],
  MT: [['mt', 'Malta']],
  MH: [['mh', 'Aolepān Aorōkin M̧ajeļ']],
  MQ: [
    ['fr', 'Martinique'],
    ['gcf', 'Matinik'],
  ],
  MR: [['ar', 'موريتانيا']],
  MU: [
    ['mfe', 'Moris'],
    ['fr', 'Maurice'],
  ],
  YT: [
    ['fr', 'Mayotte'],
    ['swb', 'Maore'],
  ],
  MX: [['es', 'México']],
  FM: [['en', 'Micronesia']],
  MD: [['ro', 'Moldova']],
  MC: [['fr', 'Monaco']],
  MN: [['mn', 'Монгол Улс']],
  // Montenegrin: browsers know it as Serbian as written in Montenegro (cnr is an alias)
  ME: [
    ['sr-Latn-ME', 'Crna Gora'],
    ['sr-Cyrl-ME', 'Црна Гора'],
  ],
  MS: [['en', 'Montserrat']],
  MA: [
    ['ar', 'المغرب'],
    ['zgh', 'ⵍⵎⵖⵔⵉⴱ'],
  ],
  MZ: [['pt', 'Moçambique']],
  MM: [['my', 'မြန်မာ']],
  NA: [['en', 'Namibia']],
  NR: [['na', 'Naoero']],
  NP: [['ne', 'नेपाल']],
  NL: [['nl', 'Nederland']],
  NC: [['fr', 'Nouvelle-Calédonie']],
  NZ: [['mi', 'Aotearoa']],
  NI: [['es', 'Nicaragua']],
  NE: [['fr', 'Niger']],
  NG: [['en', 'Nigeria']],
  KP: [['ko', '조선']],
  MK: [['mk', 'Северна Македонија']],
  MP: [['en', 'Northern Mariana Islands']],
  NO: [
    ['nb', 'Norge'],
    ['nn', 'Noreg'],
  ],
  OM: [['ar', 'عُمان']],
  PK: [['ur', 'پاکستان']],
  PW: [['pau', 'Belau']],
  PS: [['ar', 'فلسطين']],
  PA: [['es', 'Panamá']],
  PG: [['tpi', 'Papua Niugini']],
  PY: [
    ['es', 'Paraguay'],
    ['gn', 'Paraguái'],
  ],
  PE: [
    ['es', 'Perú'],
    ['qu', 'Piruw'],
  ],
  PH: [['fil', 'Pilipinas']],
  PL: [['pl', 'Polska']],
  PT: [['pt', 'Portugal']],
  PR: [['es', 'Puerto Rico']],
  QA: [['ar', 'قطر']],
  CG: [['fr', 'République du Congo']],
  RE: [['fr', 'La Réunion']],
  RO: [['ro', 'România']],
  RU: [['ru', 'Россия']],
  RW: [['rw', 'Rwanda']],
  BL: [['fr', 'Saint-Barthélemy']],
  KN: [['en', 'Saint Kitts and Nevis']],
  LC: [
    ['en', 'Saint Lucia'],
    ['acf', 'Sent Lisi'],
  ],
  MF: [['fr', 'Saint-Martin']],
  VC: [['en', 'Saint Vincent and the Grenadines']],
  WS: [['sm', 'Sāmoa']],
  SM: [['it', 'San Marino']],
  ST: [['pt', 'São Tomé e Príncipe']],
  SA: [['ar', 'السعودية']],
  SN: [
    ['fr', 'Sénégal'],
    ['wo', 'Senegaal'],
  ],
  RS: [
    ['sr-Cyrl', 'Србија'],
    ['sr-Latn', 'Srbija'],
  ],
  SC: [
    ['crs', 'Sesel'],
    ['fr', 'Seychelles'],
  ],
  SL: [['en', 'Sierra Leone']],
  SG: [
    ['ms', 'Singapura'],
    ['zh-Hans', '新加坡'],
    ['ta', 'சிங்கப்பூர்'],
  ],
  SX: [['nl', 'Sint Maarten']],
  SK: [['sk', 'Slovensko']],
  SI: [['sl', 'Slovenija']],
  SB: [['pis', 'Solomon Aelan']],
  SO: [
    ['so', 'Soomaaliya'],
    ['ar', 'الصومال'],
  ],
  ZA: [
    ['af', 'Suid-Afrika'],
    ['zu', 'iNingizimu Afrika'],
    ['xh', 'uMzantsi Afrika'],
  ],
  KR: [['ko', '대한민국']],
  SS: [['en', 'South Sudan']],
  ES: [['es', 'España']],
  LK: [
    ['si', 'ශ්‍රී ලංකාව'],
    ['ta', 'இலங்கை'],
  ],
  SD: [['ar', 'السودان']],
  SR: [['nl', 'Suriname']],
  SE: [['sv', 'Sverige']],
  CH: [
    ['de', 'Schweiz'],
    ['fr', 'Suisse'],
    ['it', 'Svizzera'],
    ['rm', 'Svizra'],
  ],
  SY: [['ar', 'سوريا']],
  TW: [['zh-Hant', '臺灣']],
  TJ: [['tg', 'Тоҷикистон']],
  TZ: [['sw', 'Tanzania']],
  TH: [['th', 'ประเทศไทย']],
  TL: [
    ['tet', "Timór Lorosa'e"],
    ['pt', 'Timor-Leste'],
  ],
  TG: [['fr', 'Togo']],
  TO: [['to', 'Tonga']],
  TT: [['en', 'Trinidad and Tobago']],
  TN: [['ar', 'تونس']],
  TR: [['tr', 'Türkiye']],
  TM: [['tk', 'Türkmenistan']],
  TC: [['en', 'Turks and Caicos Islands']],
  TV: [['tvl', 'Tuvalu']],
  UG: [['en', 'Uganda']],
  UA: [['uk', 'Україна']],
  AE: [['ar', 'الإمارات العربية المتحدة']],
  GB: [['en', 'United Kingdom']],
  US: [['en', 'United States']],
  VI: [['en', 'United States Virgin Islands']],
  UY: [['es', 'Uruguay']],
  UZ: [['uz', 'Oʻzbekiston']],
  VU: [['bi', 'Vanuatu']],
  VA: [
    ['it', 'Città del Vaticano'],
    ['la', 'Civitas Vaticana'],
  ],
  VE: [['es', 'Venezuela']],
  VN: [['vi', 'Việt Nam']],
  EH: [['ar', 'الصحراء الغربية']],
  YE: [['ar', 'اليمن']],
  ZM: [['en', 'Zambia']],
  ZW: [['en', 'Zimbabwe']],
  // The UK's four nations, on a map that splits the UK (their codes are countries.js's)
  XE: [['en', 'England']],
  XC: [['gd', 'Alba']],
  XW: [['cy', 'Cymru']],
  XI: [
    ['ga', 'Tuaisceart Éireann'],
    ['sco', 'Norlin Airlann'],
  ],
  // Regions (regionPlaces.js; New Caledonia's is NC's, above)
  XZ: [['pt', 'Açores']],
  XB: [['id', 'Bali']],
  XA: [['es', 'Islas Galápagos']],
  XH: [['haw', 'Hawaiʻi']],
  GS: [['en', 'South Georgia and the South Sandwich Islands']],
  XT: [['en', 'Tasmania']],
};

// Case aside, the same name: "eSwatini" is Eswatini; "México" isn't Mexico
const sameName = (a, b) => a.localeCompare(b, undefined, { sensitivity: 'accent' }) === 0;

/**
 * The local names to show beside a country's English name: `{ lang, name }` for each that
 * differs from it (none for Portugal; 日本 for Japan; four for Switzerland).
 */
export function localNamesBeside(code, englishName) {
  return (LOCAL_NAMES[code] || []).filter(([, name]) => !sameName(name, englishName)).map(([lang, name]) => ({ lang, name }));
}

/** A place's own name, its first (main) one: `{ lang, name }`, or null where it has none (Antarctica, the poles). */
export function ownName(code) {
  const first = LOCAL_NAMES[code]?.[0];
  return first ? { lang: first[0], name: first[1] } : null;
}

/**
 * The own name a country guide's title and its card on the guides' index give after the English
 * one (13 Dec 2026, the user's wish: "Germany - Deutschland"): its first (main) own name,
 * `{ lang, name }`, else, where that's spelt as in English, the next of its languages' that
 * isn't (19 Dec 2026, the user's wish: Brunei's بروني in Jawi, Djibouti's جيبوتي, Paraguay's
 * Paraguái, Guadeloupe's Gwadloup, Martinique's Matinik, Mayotte's Maore, Saint Lucia's Sent
 * Lisi), else null (France, Canada, Botswana: spelt as in English in every language it has), so
 * no title says a name twice. Mexico's México counts.
 */
export function ownNameBeside(code, englishName) {
  return localNamesBeside(code, englishName)[0] ?? null;
}

/**
 * The name the map shows for a place (13 Dec 2026, the user's wish: an option for "country names
 * in their own name and character set"): with `own`, its own name in its own script and the
 * language tag to set on it (日本, `ja`), so the browser picks the right type and a screen reader
 * the right voice; else, or where it has none, the English one, `lang` null (the page's own).
 * Several own names (Switzerland's four) show as the first, the main one (the user's choice).
 */
export function shownName(code, englishName, own) {
  const local = own ? ownName(code) : null;
  return local ? local : { lang: null, name: englishName };
}
