// The challenge form (docs/API.md, "Friends challenges"; docs/history/HISTORY.md job 23): the inputs'
// strings, checked as the server checks them (server/src/utils/challenges.js
// parseChallengeInput, copied in ./challengeRules.js). Pure.
import { CHALLENGE_LIMITS, DATED_ONLY_MEASURES, MAP_MEASURES, isValidDay, targetMax } from './challengeRules';
import { kindOf, targetInKm, targetInUnit } from './challengeWords';
import { DAY_MS } from '../functions/time.js';

export const CHALLENGE_TITLE_MAX = CHALLENGE_LIMITS.title;
export const CHALLENGE_TARGET_MAX = CHALLENGE_LIMITS.target;
// The longest a challenge may run: its last day at most this many days after its first
export const CHALLENGE_MAX_DAYS = CHALLENGE_LIMITS.days;

/** A list's thing in the form: its words, and the One Shot it is (or ''). */
export const emptyThing = () => ({ title: '', oneShotKey: '' });

/** A new challenge's form: this calendar year (UTC), countries been to, from your maps. */
export function emptyChallengeForm(today) {
  const year = today.slice(0, 4);
  return {
    title: '',
    kind: 'MAP',
    measure: 'COUNTRIES',
    when: 'dates',
    startsOn: `${year}-01-01`,
    endsOn: `${year}-12-31`,
    target: '',
    photosOnly: false,
    oneShotList: '',
    resultName: '',
    things: [emptyThing(), emptyThing()],
    mapId: '',
  };
}

/** A challenge's form for its starter's changes (a distance target in the viewer's `unit`). */
export const challengeFormFrom = (challenge, { unit = 'km' } = {}) => ({
  title: challenge.title,
  kind: kindOf(challenge.measure),
  measure: challenge.measure,
  when: challenge.allTime ? 'allTime' : 'dates',
  startsOn: challenge.startsOn ?? '',
  endsOn: challenge.endsOn ?? '',
  target: challenge.target ? String(challenge.measure === 'DISTANCE' ? targetInUnit(challenge.target, unit) : challenge.target) : '',
  photosOnly: Boolean(challenge.photosOnly),
  oneShotList: challenge.oneShotList ?? '',
  resultName: challenge.resultName ?? '',
  things: (challenge.items ?? []).map((item) => ({ title: item.title, oneShotKey: item.oneShotKey ?? '' })),
  mapId: '',
});

// The measure the form's kind and choice name
const measureFrom = (form) => (form.kind === 'MAP' ? form.measure : form.kind);

/**
 * The request body, or the problems by field. A new one needs a map (`needsMap`); a change
 * (`existing`) sends only what changed, never the measure or whether it has dates. A distance
 * target is typed in `unit` and sent in km; a list's things only when `thingsChangeable`.
 * -> `{ ok: true, body }` or `{ ok: false, errors }`
 */
export function challengeBodyFrom(form, { existing = null, needsMap = !existing, unit = 'km', thingsChangeable = true } = {}) {
  const errors = {};
  const title = form.title.replace(/\s+/g, ' ').trim();
  if (!title) errors.title = 'Give it a title.';
  else if (title.length > CHALLENGE_TITLE_MAX) errors.title = `At most ${CHALLENGE_TITLE_MAX} characters.`;
  const measure = existing ? existing.measure : measureFrom(form);
  if (!existing && form.kind === 'MAP' && !MAP_MEASURES.includes(form.measure)) errors.measure = 'Choose what it counts.';
  const allTime = existing ? existing.allTime : form.when === 'allTime';
  if (!existing && allTime && DATED_ONLY_MEASURES.includes(measure)) errors.when = 'New countries need a first and last day.';

  if (!allTime) {
    if (!isValidDay(form.startsOn)) errors.startsOn = 'Choose the first day.';
    if (!isValidDay(form.endsOn)) errors.endsOn = 'Choose the last day.';
    if (!errors.startsOn && !errors.endsOn) {
      const days = Math.round((Date.parse(form.endsOn) - Date.parse(form.startsOn)) / DAY_MS);
      if (days < 0) errors.endsOn = 'The last day comes after the first.';
      else if (days > CHALLENGE_MAX_DAYS) errors.endsOn = 'A challenge can last up to two years.';
    }
  }

  // A list's things: the filled ones, a One Shot's title its name when none is typed
  const things = (form.things ?? [])
    .map((thing) => ({ title: thing.title.replace(/\s+/g, ' ').trim(), oneShotKey: thing.oneShotKey || null }))
    .filter((thing) => thing.title || thing.oneShotKey);
  if (measure === 'CHECKLIST' && thingsChangeable) {
    if (!things.length) errors.things = 'Add at least one thing to do.';
    else if (things.length > CHALLENGE_LIMITS.items) errors.things = `At most ${CHALLENGE_LIMITS.items} things.`;
    else if (things.some((thing) => thing.title.length > CHALLENGE_LIMITS.itemTitle)) errors.things = `Each thing at most ${CHALLENGE_LIMITS.itemTitle} characters.`;
  }

  const targetText = String(form.target ?? '').trim();
  const typed = targetText ? Number(targetText) : null;
  const target = typed !== null && measure === 'DISTANCE' ? targetInKm(typed, unit) : typed;
  const most = measure === 'CHECKLIST' ? (thingsChangeable ? things.length : (existing?.aim ?? CHALLENGE_LIMITS.items)) : targetMax(measure);
  if (targetText && (!Number.isInteger(typed) || typed < 1 || target < 1 || target > most)) {
    errors.target = measure === 'CHECKLIST' ? `A whole number up to the list’s ${most} things, or empty for all of them.` : 'A whole number, or empty.';
  }

  const resultName = (form.resultName ?? '').replace(/\s+/g, ' ').trim();
  if (measure === 'OWN_RESULTS' && (!resultName || resultName.length > CHALLENGE_LIMITS.resultName)) {
    errors.resultName = `Say what’s counted, in up to ${CHALLENGE_LIMITS.resultName} characters.`;
  }
  if (needsMap && !form.mapId) errors.mapId = 'Choose the map that counts for you.';
  if (Object.keys(errors).length) return { ok: false, errors };

  const body = {
    title,
    ...(allTime ? {} : { startsOn: form.startsOn, endsOn: form.endsOn }),
    target,
    ...(kindOf(measure) === 'MAP' ? { photosOnly: Boolean(form.photosOnly) } : {}),
    ...(measure === 'OWN_RESULTS' ? { resultName } : {}),
  };
  if (!existing) {
    return {
      ok: true,
      body: {
        ...body,
        measure,
        ...(allTime ? { allTime: true } : {}),
        ...(measure === 'ONE_SHOTS' && form.oneShotList ? { oneShotList: form.oneShotList } : {}),
        ...(measure === 'CHECKLIST' ? { items: things } : {}),
        mapId: form.mapId,
      },
    };
  }
  const changed = Object.fromEntries(Object.entries(body).filter(([field, value]) => value !== (existing[field] ?? null) && !(field === 'photosOnly' && value === Boolean(existing.photosOnly))));
  if (measure === 'CHECKLIST' && thingsChangeable) {
    const before = (existing.items ?? []).map((item) => `${item.title}|${item.oneShotKey ?? ''}`).join('\n');
    const after = things.map((thing) => `${thing.title}|${thing.oneShotKey ?? ''}`).join('\n');
    if (before !== after) changed.items = things;
  }
  return { ok: true, body: changed };
}
