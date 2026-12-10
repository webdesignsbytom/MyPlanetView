// The bucket list's words (10 Dec 2026, the user's wish): how far the list is, when and where
// an item was ticked off, and what its next reward is.
import { formatMomentDate } from '@/utils/moments/momentDates';
import { countryName } from '@/utils/map/countries';

export const BUCKET_LIST_NAME = 'Bucket list';

const word = (n, one, many) => (n === 1 ? one : many);

/** "3 of 12 done", "All 12 done", or "Nothing on the list yet". */
export function bucketProgressWords({ items, done }) {
  if (!items) return 'Nothing on the list yet';
  if (done >= items) return items === 1 ? 'The one thing on it, done' : `All ${items} done`;
  return `${done} of ${items} done`;
}

/** Where an item is (its landmark, else its country), or "". */
export function bucketPlaceWords(item) {
  if (item?.landmark?.name) return item.countryCode ? `${item.landmark.name}, ${countryName(item.countryCode)}` : item.landmark.name;
  return item?.countryCode ? countryName(item.countryCode) : '';
}

/** When and where a tick was: "March 2024 · Kenya", "14 Apr 2019 · Eiffel Tower, France", "Kenya", or "". */
export function bucketDoneWords(moment) {
  if (!moment) return '';
  const when = moment.happenedOn ? formatMomentDate(moment) : '';
  const place = moment.landmark?.name || moment.placeName || '';
  const where = [place, moment.countryCode ? countryName(moment.countryCode) : ''].filter(Boolean).join(', ');
  return [when, where].filter(Boolean).join(' · ');
}

const REWARD_NAMES = Object.freeze({ 'bucket-half': 'Half way', 'bucket-all': 'All done' });

/** The next reward as words: "2 more for the next badge", "1 more for Half way". */
export function bucketRewardWords(reward) {
  if (!reward) return '';
  const name = REWARD_NAMES[reward.key];
  const more = `${reward.left} more`;
  return name ? `${more} for ${name}` : `${more} for the next badge`;
}

/** The words that go with a ticked item's picture when it's shared. */
export function bucketShareText(item, { items, done } = {}) {
  const count = items ? ` That’s ${done} of ${items} ${word(items, 'thing', 'things')} on my list.` : '';
  return `Ticked off my bucket list: ${item.title}!${count}`;
}
