// Words for a count. The client's copy is client/src/utils/functions/plural.js.

/** The word for a count: (1, 'photo') 'photo', (3, 'photo') 'photos', (3, 'is', 'are') 'are' */
export const pluralWord = (count, one, many = `${one}s`) => (count === 1 ? one : many);

/** A count and its word: '1 country', '3 countries' */
export const plural = (count, one, many) => `${count} ${pluralWord(count, one, many)}`;

/** The same with the number's thousands marked: '1 photo', '1,234 photos' */
export const pluralCount = (count, one, many) => `${(Number(count) || 0).toLocaleString('en-GB')} ${pluralWord(count, one, many)}`;
