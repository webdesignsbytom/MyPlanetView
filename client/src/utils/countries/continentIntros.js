// Each continent's page's own introduction, /travel/<continent> (2 Jan 2027, the user's wish after
// the SEO check: the playbook's C10, a list page earns its place in search with words of its own;
// the rest of the page is its guides' cards). Written from the continent's checked guides, their
// best months and their own words (the hurricane, cyclone and harmattan lines are theirs), for the
// user to read. A paragraph each, the first with the drop cap. Antarctica has none: its guide is
// its continent's page. Free of the @ alias: routes.js dates the pages by `CONTINENT_INTROS_WRITTEN`.

/** The day the introductions' words last changed (the continents' pages' sitemap date). */
export const CONTINENT_INTROS_WRITTEN = '2027-01-02';

export const CONTINENT_INTROS = Object.freeze({
  europe: Object.freeze([
    'Europe fits a great deal into a small space: the fjords and midnight sun of Norway and Iceland, the old capitals of the middle, and the beaches and islands of the Mediterranean, often only a train ride or a short flight apart.',
    'For most of it the best months are May, June and September: warm days, with fewer crowds and lower prices than July and August, when the south is at its hottest. Around the Mediterranean the season is longer, and Spain, Italy, Malta and Cyprus are at their best in April and October too.',
    'The far north is the other way round. Norway, Sweden, Finland, Iceland and the Baltic states are best in summer, when the days are longest. In winter the Alps and the Pyrenees turn to skiing, and in December Christmas markets fill the squares of Germany, Austria and Czechia.',
  ]),
  asia: Object.freeze([
    'Asia stretches from the deserts of Arabia to the islands of Japan and Indonesia, and its seasons vary as much as its places, so no single month suits all of it.',
    'In the south the monsoon decides it. India, Bangladesh, Thailand, Cambodia, Laos and Myanmar are at their best in the dry, cooler months from November to February, before the heat of spring and the summer rains. The Gulf, from the United Arab Emirates and Qatar to Oman, is best from November to March, as its summers are fiercely hot.',
    "Further north, spring and autumn are the seasons. Japan, South Korea, China and Taiwan are at their best then, with Japan's cherry blossom opening in late March and early April, and so are Turkey, the Caucasus, the Silk Road cities of Uzbekistan and the treks of Nepal and Bhutan. Mongolia, Kyrgyzstan and Tajikistan are summer trips, from June to September, and Indonesia's dry season, from May to September, is the time for Bali and the other islands.",
  ]),
  africa: Object.freeze([
    'Africa is the second-largest continent, and its guides run from the Sahara to the Cape, and out to the islands of the Atlantic and Indian Oceans. Across much of it, the rains set the seasons more than the temperature does.',
    'West Africa and the Sahel, from Senegal and Ghana to Nigeria and Chad, are best in the dry months from November to February, though the harmattan, a dry wind off the Sahara, can haze the sky with dust. In the north, Morocco, Tunisia and Algeria are at their best in spring and autumn, and Egypt in the cooler months from November to March.',
    'For a safari, go in the dry season, when the animals gather at the water. Botswana, Namibia, Zambia and Zimbabwe are best from May to September, in the southern winter. Kenya and Tanzania have two dry seasons, from June to October and in January and February, and the great wildebeest migration circles between the Serengeti and the Maasai Mara. South Africa is best in spring and autumn, and Madagascar and Réunion in their drier months, from about May to October.',
  ]),
  'north-america': Object.freeze([
    'North America runs from Greenland and the Canadian Arctic through the United States and Mexico to Central America and the islands of the Caribbean, so its best months depend on how far south you go.',
    'The Caribbean, from Cuba and Jamaica to Barbados and Trinidad, is at its best in the dry season, from about December to April, and Mexico and Central America, from Guatemala to Costa Rica and Panama, share much the same dry months. The hurricane season runs from June to November, with storms most likely from August to October.',
    'Further north, summer is the season. Canada is best from June to September and Greenland from June to August. The United States is at its best in spring and autumn, from April to June and in September and October, between the heat of summer and the cold of winter across much of the country.',
  ]),
  'south-america': Object.freeze([
    'South America runs from the Caribbean coast of Colombia and Venezuela to the glaciers of Patagonia and the Falkland Islands, with the Andes along its whole western side and the Amazon across much of the north.',
    "In the south the seasons are the reverse of the northern hemisphere's. Chile, Uruguay and the Falklands are best in their summer, from about November to February, and Argentina in spring and autumn, in October and November and in March and April.",
    'In the Andes the dry season decides it: Peru and Bolivia are best from about April to October, the months for the Inca Trail to Machu Picchu, and Ecuador from June to September. Colombia has two dry spells, from December to March and in July and August. Brazil is best in the late dry season, from August to October, and Suriname and French Guiana from about September to November.',
  ]),
  oceania: Object.freeze([
    'Oceania is Australia, New Zealand and the islands scattered across the Pacific, the largest of the oceans, from Papua New Guinea to French Polynesia.',
    "Most of it lies south of the equator, where the seasons are the reverse of the northern hemisphere's. Australia is at its best in spring and autumn, from September to November and from March to May, and New Zealand in its summer, from December to March.",
    'The islands of the South Pacific, from Fiji, Samoa and Tonga to Vanuatu and French Polynesia, share a dry season from about May to October, the cooler months outside the cyclone season, which runs from November to April. North of the equator, Guam, Palau and the Marshall Islands are best from about January to April.',
  ]),
});

/** A continent's introduction, its paragraphs (none for a continent without one). */
export const continentIntro = (continent) => CONTINENT_INTROS[continent] ?? [];

/** The heading over a continent's introduction. */
export const continentIntroTitle = (name) => `${name} through the year`;
