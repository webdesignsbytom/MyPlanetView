// The two city stamps on a country guide's top (22 Dec 2026, the user's wish: "the country pages
// only have stamps for that country and custom ones. we need at least 3 stamps. 1 circle one and
// 2 city stamps"): the circle is the page's own "Safe travels" postmark; these two are the map
// loading screen's kind of stamp (components/common/passportStampArt.jsx), each naming a city of
// the guide's country. Where the loading screen has a stamp for the country, it is one of the two.
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import { countryName } from '@/utils/map/countries';
import { LOCAL_NAMES } from '@/utils/map/countryLocalNames';

// Two places for every country with a guide (src/content/countries/<code>.json): the capital or
// the main city first, then one travellers know; for a city-state, a district or a second town.
// In capitals without accents, as the stamps' lettering has them ("SAO PAULO")
export const CITY_STAMP_PLACES = {
  AD: ['ANDORRA LA VELLA', 'ENCAMP'],
  AE: ['ABU DHABI', 'DUBAI'],
  AF: ['KABUL', 'HERAT'],
  AG: ["ST JOHN'S", 'ENGLISH HARBOUR'],
  AI: ['THE VALLEY', 'SANDY GROUND'],
  AL: ['TIRANA', 'BERAT'],
  AM: ['YEREVAN', 'GYUMRI'],
  AO: ['LUANDA', 'BENGUELA'],
  // No cities: the British base and post office most ships call at, and the largest station
  AQ: ['PORT LOCKROY', 'MCMURDO'],
  AR: ['BUENOS AIRES', 'MENDOZA'],
  AS: ['PAGO PAGO', 'LEONE'],
  AT: ['VIENNA', 'SALZBURG'],
  AU: ['SYDNEY', 'MELBOURNE'],
  AW: ['ORANJESTAD', 'SAN NICOLAS'],
  AZ: ['BAKU', 'SHEKI'],
  BA: ['SARAJEVO', 'MOSTAR'],
  BB: ['BRIDGETOWN', 'HOLETOWN'],
  BD: ['DHAKA', 'CHITTAGONG'],
  BE: ['BRUSSELS', 'BRUGES'],
  BF: ['OUAGADOUGOU', 'BOBO-DIOULASSO'],
  BG: ['SOFIA', 'PLOVDIV'],
  BH: ['MANAMA', 'MUHARRAQ'],
  BI: ['GITEGA', 'BUJUMBURA'],
  BJ: ['PORTO-NOVO', 'COTONOU'],
  BL: ['GUSTAVIA', 'ST-JEAN'],
  BM: ['HAMILTON', "ST GEORGE'S"],
  BN: ['BANDAR SERI BEGAWAN', 'KUALA BELAIT'],
  BO: ['LA PAZ', 'SUCRE'],
  BQ: ['KRALENDIJK', 'RINCON'],
  BR: ['RIO DE JANEIRO', 'BRASILIA'],
  BS: ['NASSAU', 'FREEPORT'],
  BT: ['THIMPHU', 'PARO'],
  BW: ['GABORONE', 'MAUN'],
  BY: ['MINSK', 'BREST'],
  BZ: ['BELMOPAN', 'SAN IGNACIO'],
  CA: ['OTTAWA', 'VANCOUVER'],
  CD: ['KINSHASA', 'GOMA'],
  CF: ['BANGUI', 'BERBERATI'],
  CG: ['BRAZZAVILLE', 'POINTE-NOIRE'],
  CH: ['BERN', 'ZURICH'],
  CI: ['YAMOUSSOUKRO', 'ABIDJAN'],
  CL: ['SANTIAGO', 'VALPARAISO'],
  CM: ['YAOUNDE', 'DOUALA'],
  CN: ['BEIJING', 'SHANGHAI'],
  CO: ['BOGOTA', 'CARTAGENA'],
  CR: ['SAN JOSE', 'LIBERIA'],
  CU: ['HAVANA', 'TRINIDAD'],
  CV: ['PRAIA', 'MINDELO'],
  CW: ['WILLEMSTAD', 'WESTPUNT'],
  CY: ['NICOSIA', 'PAPHOS'],
  CZ: ['PRAGUE', 'BRNO'],
  DE: ['BERLIN', 'MUNICH'],
  DJ: ['DJIBOUTI', 'TADJOURA'],
  DK: ['COPENHAGEN', 'AARHUS'],
  DM: ['ROSEAU', 'PORTSMOUTH'],
  DO: ['SANTO DOMINGO', 'PUNTA CANA'],
  DZ: ['ALGIERS', 'ORAN'],
  EC: ['QUITO', 'CUENCA'],
  EE: ['TALLINN', 'TARTU'],
  EG: ['CAIRO', 'LUXOR'],
  EH: ['LAAYOUNE', 'DAKHLA'],
  ER: ['ASMARA', 'MASSAWA'],
  ES: ['MADRID', 'BARCELONA'],
  ET: ['ADDIS ABABA', 'LALIBELA'],
  FI: ['HELSINKI', 'ROVANIEMI'],
  FJ: ['SUVA', 'NADI'],
  FK: ['STANLEY', 'GOOSE GREEN'],
  FM: ['PALIKIR', 'KOLONIA'],
  FO: ['TORSHAVN', 'KLAKSVIK'],
  FR: ['PARIS', 'NICE'],
  GA: ['LIBREVILLE', 'PORT-GENTIL'],
  GB: ['LONDON', 'EDINBURGH'],
  GD: ["ST GEORGE'S", 'GRENVILLE'],
  GE: ['TBILISI', 'BATUMI'],
  GF: ['CAYENNE', 'KOUROU'],
  GH: ['ACCRA', 'KUMASI'],
  GI: ['GIBRALTAR', 'CATALAN BAY'],
  GL: ['NUUK', 'ILULISSAT'],
  GM: ['BANJUL', 'SEREKUNDA'],
  GN: ['CONAKRY', 'KANKAN'],
  GP: ['BASSE-TERRE', 'POINTE-A-PITRE'],
  GQ: ['MALABO', 'BATA'],
  GR: ['ATHENS', 'THESSALONIKI'],
  GT: ['GUATEMALA CITY', 'ANTIGUA'],
  GU: ['HAGATNA', 'TUMON'],
  GW: ['BISSAU', 'BUBAQUE'],
  GY: ['GEORGETOWN', 'LETHEM'],
  HN: ['TEGUCIGALPA', 'COPAN RUINAS'],
  HR: ['ZAGREB', 'DUBROVNIK'],
  HT: ['PORT-AU-PRINCE', 'CAP-HAITIEN'],
  HU: ['BUDAPEST', 'EGER'],
  IC: ['LAS PALMAS', 'SANTA CRUZ'],
  ID: ['JAKARTA', 'DENPASAR'],
  IE: ['DUBLIN', 'GALWAY'],
  IL: ['JERUSALEM', 'TEL AVIV'],
  IN: ['DELHI', 'MUMBAI'],
  IQ: ['BAGHDAD', 'ERBIL'],
  IR: ['TEHRAN', 'ISFAHAN'],
  IS: ['REYKJAVIK', 'AKUREYRI'],
  IT: ['ROME', 'VENICE'],
  JM: ['KINGSTON', 'MONTEGO BAY'],
  JO: ['AMMAN', 'AQABA'],
  JP: ['TOKYO', 'KYOTO'],
  KE: ['NAIROBI', 'MOMBASA'],
  KG: ['BISHKEK', 'KARAKOL'],
  KH: ['PHNOM PENH', 'SIEM REAP'],
  KI: ['TARAWA', 'KIRITIMATI'],
  KM: ['MORONI', 'MUTSAMUDU'],
  KN: ['BASSETERRE', 'CHARLESTOWN'],
  KP: ['PYONGYANG', 'KAESONG'],
  KR: ['SEOUL', 'BUSAN'],
  KW: ['KUWAIT CITY', 'JAHRA'],
  KY: ['GEORGE TOWN', 'WEST BAY'],
  KZ: ['ASTANA', 'ALMATY'],
  LA: ['VIENTIANE', 'LUANG PRABANG'],
  LB: ['BEIRUT', 'BYBLOS'],
  LC: ['CASTRIES', 'SOUFRIERE'],
  LI: ['VADUZ', 'SCHAAN'],
  LK: ['COLOMBO', 'KANDY'],
  LR: ['MONROVIA', 'BUCHANAN'],
  LS: ['MASERU', 'SEMONKONG'],
  LT: ['VILNIUS', 'KAUNAS'],
  LU: ['LUXEMBOURG', 'VIANDEN'],
  LV: ['RIGA', 'JURMALA'],
  LY: ['TRIPOLI', 'BENGHAZI'],
  MA: ['RABAT', 'MARRAKESH'],
  MC: ['MONACO', 'MONTE CARLO'],
  MD: ['CHISINAU', 'BALTI'],
  ME: ['PODGORICA', 'KOTOR'],
  MF: ['MARIGOT', 'GRAND CASE'],
  MG: ['ANTANANARIVO', 'MORONDAVA'],
  MH: ['MAJURO', 'EBEYE'],
  MK: ['SKOPJE', 'OHRID'],
  ML: ['BAMAKO', 'DJENNE'],
  MM: ['YANGON', 'MANDALAY'],
  MN: ['ULAANBAATAR', 'KHARKHORIN'],
  MP: ['SAIPAN', 'TINIAN'],
  MQ: ['FORT-DE-FRANCE', 'SAINT-PIERRE'],
  MR: ['NOUAKCHOTT', 'CHINGUETTI'],
  MS: ['BRADES', 'LITTLE BAY'],
  MT: ['VALLETTA', 'MDINA'],
  MU: ['PORT LOUIS', 'GRAND BAIE'],
  MV: ['MALE', 'MAAFUSHI'],
  MW: ['LILONGWE', 'BLANTYRE'],
  MX: ['MEXICO CITY', 'OAXACA'],
  MY: ['KUALA LUMPUR', 'GEORGE TOWN'],
  MZ: ['MAPUTO', 'INHAMBANE'],
  NA: ['WINDHOEK', 'SWAKOPMUND'],
  NE: ['NIAMEY', 'AGADEZ'],
  NG: ['ABUJA', 'LAGOS'],
  NI: ['MANAGUA', 'GRANADA'],
  NL: ['AMSTERDAM', 'ROTTERDAM'],
  NO: ['OSLO', 'BERGEN'],
  NP: ['KATHMANDU', 'POKHARA'],
  NR: ['YAREN', 'AIWO'],
  NZ: ['WELLINGTON', 'QUEENSTOWN'],
  OM: ['MUSCAT', 'NIZWA'],
  PA: ['PANAMA CITY', 'BOCAS DEL TORO'],
  PE: ['LIMA', 'CUSCO'],
  PF: ['PAPEETE', 'BORA BORA'],
  PG: ['PORT MORESBY', 'MOUNT HAGEN'],
  PH: ['MANILA', 'CEBU'],
  PK: ['ISLAMABAD', 'LAHORE'],
  PL: ['WARSAW', 'KRAKOW'],
  PR: ['SAN JUAN', 'PONCE'],
  PS: ['RAMALLAH', 'BETHLEHEM'],
  PT: ['LISBON', 'PORTO'],
  PW: ['NGERULMUD', 'KOROR'],
  PY: ['ASUNCION', 'ENCARNACION'],
  QA: ['DOHA', 'AL WAKRAH'],
  RE: ['SAINT-DENIS', 'SAINT-PIERRE'],
  RO: ['BUCHAREST', 'BRASOV'],
  RS: ['BELGRADE', 'NOVI SAD'],
  RU: ['MOSCOW', 'ST PETERSBURG'],
  RW: ['KIGALI', 'MUSANZE'],
  SA: ['RIYADH', 'JEDDAH'],
  SB: ['HONIARA', 'GIZO'],
  SC: ['VICTORIA', 'PRASLIN'],
  SD: ['KHARTOUM', 'PORT SUDAN'],
  SE: ['STOCKHOLM', 'GOTHENBURG'],
  SG: ['SINGAPORE', 'CHANGI'],
  SI: ['LJUBLJANA', 'PIRAN'],
  SK: ['BRATISLAVA', 'KOSICE'],
  SL: ['FREETOWN', 'BO'],
  SM: ['SAN MARINO', 'BORGO MAGGIORE'],
  SN: ['DAKAR', 'SAINT-LOUIS'],
  SO: ['MOGADISHU', 'KISMAYO'],
  SR: ['PARAMARIBO', 'NIEUW NICKERIE'],
  SS: ['JUBA', 'WAU'],
  ST: ['SAO TOME', 'SANTO ANTONIO'],
  SV: ['SAN SALVADOR', 'SANTA ANA'],
  SX: ['PHILIPSBURG', 'SIMPSON BAY'],
  SY: ['DAMASCUS', 'ALEPPO'],
  SZ: ['MBABANE', 'MANZINI'],
  TC: ['COCKBURN TOWN', 'PROVIDENCIALES'],
  TD: ["N'DJAMENA", 'ABECHE'],
  TG: ['LOME', 'KPALIME'],
  TH: ['BANGKOK', 'CHIANG MAI'],
  TJ: ['DUSHANBE', 'KHUJAND'],
  TL: ['DILI', 'BAUCAU'],
  TM: ['ASHGABAT', 'MARY'],
  TN: ['TUNIS', 'SOUSSE'],
  TO: ["NUKU'ALOFA", 'NEIAFU'],
  TR: ['ISTANBUL', 'ANKARA'],
  TT: ['PORT OF SPAIN', 'SCARBOROUGH'],
  TV: ['FUNAFUTI', 'VAIAKU'],
  TW: ['TAIPEI', 'TAINAN'],
  TZ: ['DAR ES SALAAM', 'ARUSHA'],
  UA: ['KYIV', 'LVIV'],
  UG: ['KAMPALA', 'ENTEBBE'],
  US: ['NEW YORK', 'WASHINGTON'],
  UY: ['MONTEVIDEO', 'COLONIA'],
  UZ: ['TASHKENT', 'SAMARKAND'],
  VA: ['VATICAN CITY', 'CASTEL GANDOLFO'],
  VC: ['KINGSTOWN', 'PORT ELIZABETH'],
  VE: ['CARACAS', 'MERIDA'],
  VG: ['ROAD TOWN', 'SPANISH TOWN'],
  VI: ['CHARLOTTE AMALIE', 'CHRISTIANSTED'],
  VN: ['HANOI', 'HO CHI MINH CITY'],
  VU: ['PORT VILA', 'LUGANVILLE'],
  WS: ['APIA', 'SALELOLOGA'],
  XK: ['PRISTINA', 'PRIZREN'],
  YE: ['SANAA', 'ADEN'],
  YT: ['MAMOUDZOU', 'DZAOUDZI'],
  ZA: ['PRETORIA', 'CAPE TOWN'],
  ZM: ['LUSAKA', 'LIVINGSTONE'],
  ZW: ['HARARE', 'VICTORIA FALLS'],
};

// The shapes the city stamps are pressed in, a country's two always different; not the rosette,
// whose words draw too small at a guide's size
const CITY_SHAPES = ['hexagon', 'oval', 'rectangle', 'pill', 'ring', 'octagon', 'diamond', 'band', 'anchors', 'square', 'triangle'];

// A number from a word, the same every time (so the stamps match the pre-rendered page)
const seedOf = (text) => [...text].reduce((hash, letter) => (Math.imul(hash, 31) + letter.charCodeAt(0)) >>> 0, 7);
const pad = (n) => String(n).padStart(2, '0');
// A stamp's day, as the loading screen's print it ("12.03.2019"): made up, from the city's name
const dayOf = (seed) => `${pad((seed % 28) + 1)}.${pad(((seed >>> 5) % 12) + 1)}.${2015 + ((seed >>> 9) % 11)}`;

// A name without its accents, as the stamps' lettering has it ("Côte d'Ivoire" -> "Cote d'Ivoire")
const unmarked = (text) =>
  String(text || '')
    .normalize('NFD')
    .replace(/\p{M}/gu, '');
const plain = (text) => unmarked(text).toLowerCase();

// The country's own name for the stamp, where it isn't the English ("JAPAN • 日本"), else none
function ownName(code, english) {
  const [first] = LOCAL_NAMES[code] || [];
  return first && plain(first[1]) !== plain(english) ? first : undefined;
}

const LOADING_BY_CODE = new Map(LOADING_STAMPS.map((stamp) => [stamp.code, stamp]));

/**
 * The guide's two city stamps for a country `code`, as stamp data for components/common/CountryStamp
 * (`stamp`): the loading screen's own stamp first where it has one, then the table's cities, no
 * city twice, each in its own shape. None for a code with no places.
 */
export function cityStampsFor(code) {
  const places = CITY_STAMP_PLACES[code];
  if (!places) return [];
  const english = countryName(code) || code;
  const loading = LOADING_BY_CODE.get(code);
  const stamps = loading ? [loading] : [];
  const seed = seedOf(code);
  for (const place of places) {
    if (stamps.length === 2) break;
    if (stamps.some((stamp) => stamp.place === place)) continue;
    const taken = new Set(stamps.map((stamp) => stamp.shape));
    let turn = (seed + 5 * stamps.length) % CITY_SHAPES.length;
    while (taken.has(CITY_SHAPES[turn])) turn = (turn + 1) % CITY_SHAPES.length;
    const own = stamps.length === 0 ? ownName(code, english) : undefined;
    stamps.push({ code, shape: CITY_SHAPES[turn], country: unmarked(english).toUpperCase(), place, date: dayOf(seedOf(place)), ...(own ? { own } : {}) });
  }
  return stamps;
}
