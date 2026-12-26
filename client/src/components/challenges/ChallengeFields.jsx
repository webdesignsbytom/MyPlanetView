import React from 'react';
// Icons
import { FaTimes } from 'react-icons/fa';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import GroupedOptionSelect from '@/components/ui/GroupedOptionSelect';
import RadioGroup from '@/components/ui/RadioGroup';
import CheckboxInput from '@/components/ui/CheckboxInput';
import Button from '@/components/common/Button';
import MapIconButton from '@/components/map/MapIconButton';
// Utils
import { CHALLENGE_KINDS, CHALLENGE_MEASURES, measureLabel } from '@/utils/challenges/challengeWords';
import { CHALLENGE_LIMITS, MAP_MEASURES } from '@/utils/challenges/challengeRules';
import { CHALLENGE_TITLE_MAX, emptyThing } from '@/utils/challenges/challengeForm';
import { ONE_SHOTS, ONE_SHOT_LISTS } from '@/utils/oneShots/oneShotItems';
import { ONE_SHOT_LIST_LABELS } from '@/utils/oneShots/oneShotWords';

const MEASURE_OPTIONS = MAP_MEASURES.map((measure) => ({ value: measure, label: CHALLENGE_MEASURES[measure].label }));
const LIST_OPTIONS = [{ value: '', label: 'All of them' }, ...ONE_SHOT_LISTS.map((list) => ({ value: list, label: ONE_SHOT_LIST_LABELS[list] }))];
const ONE_SHOT_GROUPS = ONE_SHOT_LISTS.map((list) => ({
  label: ONE_SHOT_LIST_LABELS[list],
  options: ONE_SHOTS.filter((shot) => shot.list === list).map((shot) => ({ value: shot.key, label: shot.name })),
}));
const ONE_SHOT_NAME = new Map(ONE_SHOTS.map((shot) => [shot.key, shot.name]));

// A choice's label: its name in bold over its line
const choiceLabel = (label, text) => (
  <span className='grid gap-0.5'>
    <span className='font-semibold'>{label}</span>
    <span className='text-xs opacity-80'>{text}</span>
  </span>
);

const KIND_OPTIONS = CHALLENGE_KINDS.map((kind) => ({ value: kind.id, label: choiceLabel(kind.label, kind.text) }));
const WHEN_OPTIONS = [
  { value: 'dates', label: choiceLabel('Between two dates', 'Counts what happens between its first and last day, then finishes.') },
  { value: 'allTime', label: choiceLabel('All time', 'Counts everything on your map, travels so far included. No end date.') },
];

// A list's things to do: a line each, a One Shot's line ticking itself from the map
function ThingsFields({ idPrefix, things, error, onChange, locked }) {
  const set = (index, value) => onChange(things.map((thing, i) => (i === index ? { ...thing, title: value } : thing)));
  const remove = (index) => onChange(things.filter((_, i) => i !== index));
  const full = things.length >= CHALLENGE_LIMITS.items;
  return (
    <fieldset className='grid gap-2' aria-describedby={error ? `${idPrefix}-things-error` : undefined} data-challenge-things=''>
      <legend className='block pb-1 text-left text-sm font-medium'>Things to do</legend>
      {locked ? <p className='text-sm opacity-80'>Someone has ticked off a thing, so the list stays as it is.</p> : null}
      <ol className='grid gap-2'>
        {things.map((thing, index) => (
          <li key={index} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2' data-challenge-thing=''>
            <span className='grid gap-0.5'>
              <label htmlFor={`${idPrefix}-thing-${index}`} className='sr-only'>
                {`Thing ${index + 1}`}
              </label>
              <TextInput
                id={`${idPrefix}-thing-${index}`}
                value={thing.title}
                maxLength={CHALLENGE_LIMITS.itemTitle}
                onChange={(e) => set(index, e.target.value)}
                placeholder={thing.oneShotKey ? ONE_SHOT_NAME.get(thing.oneShotKey) : 'The Mongol Rally, a zipline…'}
                disabled={locked}
                autoComplete='off'
              />
              {thing.oneShotKey ? <span className='text-xs opacity-80'>One of Life’s One Shots: it ticks itself when you tick it on your map with a photo.</span> : null}
            </span>
            {locked ? null : (
              <MapIconButton label={`Take thing ${index + 1} off the list`} onClick={() => remove(index)} danger small>
                <FaTimes aria-hidden='true' />
              </MapIconButton>
            )}
          </li>
        ))}
      </ol>
      {locked ? null : (
        <div className='grid gap-2 sm:grid-cols-2'>
          <Button type='button' onClick={() => onChange([...things, emptyThing()])} disabled={full} quiet small>
            Add a thing
          </Button>
          <GroupedOptionSelect
            value=''
            onChange={(e) => e.target.value && onChange([...things, { title: '', oneShotKey: e.target.value }])}
            groups={ONE_SHOT_GROUPS}
            placeholder='Add one of Life’s One Shots'
            ariaLabel='Add one of Life’s One Shots'
            disabled={full}
          />
        </div>
      )}
      {error ? (
        <p id={`${idPrefix}-things-error`} className='text-sm text-status-critical' role='alert'>
          {error}
        </p>
      ) : null}
    </fieldset>
  );
}

// A challenge's fields, shared by "Start a challenge" and the starter's changes (docs/history/HISTORY.md job
// 23): the title, what kind it is and what it counts (fixed once made: `existing`), its dates or
// all time (fixed too), an optional target (a distance in the viewer's `unit`), whether only what
// has a photo counts, a list's things (`thingsLocked` once someone has ticked one), and for a new
// one the map that counts (`mapOptions`; null hides it). `form` holds the inputs' strings
// (utils/challenges/challengeForm.js); `onChange(field, value)`.
function ChallengeFields({ idPrefix, form, errors = {}, onChange, existing = null, mapOptions = null, unit = 'km', thingsLocked = false }) {
  const set = (field) => (e) => onChange(field, e.target.value);
  const measure = form.kind === 'MAP' ? form.measure : form.kind;
  const distance = measure === 'DISTANCE';

  return (
    <>
      <FormField id={`${idPrefix}-title`} label='Title' hint='“Most new countries in 2027”, “Do it before we’re 40”.' error={errors.title} required align='start'>
        <TextInput value={form.title} maxLength={CHALLENGE_TITLE_MAX} onChange={set('title')} autoComplete='off' />
      </FormField>

      {existing ? (
        <p className='text-sm' data-challenge-counts-fixed=''>
          <span className='font-semibold'>Counts:</span> {measureLabel(existing)}, {existing.allTime ? 'all time' : 'between two dates'}. This stays as it was made.
        </p>
      ) : (
        <>
          <RadioGroup
            legend='What kind of challenge?'
            name={`${idPrefix}-kind`}
            value={form.kind}
            onChange={set('kind')}
            options={KIND_OPTIONS}
            className='grid gap-y-2 [&>legend]:text-left'
            optionsClassName='grid gap-2'
          />
          {form.kind === 'MAP' ? (
            <FormField id={`${idPrefix}-measure`} label='What it counts' hint={CHALLENGE_MEASURES[form.measure]?.[form.when === 'allTime' ? 'allTime' : 'description']} error={errors.measure} required align='start'>
              <PlainOptionSelect value={form.measure} onChange={set('measure')} options={MEASURE_OPTIONS} />
            </FormField>
          ) : null}
          {form.kind === 'MAP' && form.measure === 'ONE_SHOTS' ? (
            <FormField id={`${idPrefix}-one-shot-list`} label='Which of Life’s One Shots' align='start'>
              <PlainOptionSelect value={form.oneShotList} onChange={set('oneShotList')} options={LIST_OPTIONS} />
            </FormField>
          ) : null}
        </>
      )}

      {measure === 'OWN_RESULTS' ? (
        <FormField id={`${idPrefix}-result-name`} label='What’s counted' hint='“dives”, “km cycled”, “festivals”: each person adds theirs with a photo.' error={errors.resultName} required align='start'>
          <TextInput value={form.resultName} maxLength={CHALLENGE_LIMITS.resultName} onChange={set('resultName')} autoComplete='off' />
        </FormField>
      ) : null}
      {measure === 'CHECKLIST' ? (
        <ThingsFields idPrefix={idPrefix} things={form.things} error={errors.things} onChange={(things) => onChange('things', things)} locked={thingsLocked} />
      ) : null}

      {existing ? null : (
        <RadioGroup
          legend='When'
          name={`${idPrefix}-when`}
          value={form.when}
          onChange={set('when')}
          options={WHEN_OPTIONS.map((option) => ({ ...option, disabled: option.value === 'allTime' && measure === 'NEW_COUNTRIES' }))}
          className='grid gap-y-2 [&>legend]:text-left'
          optionsClassName='grid gap-2 sm:grid-cols-2'
        />
      )}
      {errors.when ? (
        <p className='text-sm text-status-critical' role='alert'>
          {errors.when}
        </p>
      ) : null}
      {(existing ? !existing.allTime : form.when === 'dates') ? (
        // Not stretched to one height: the field without a hint grew, and its input sat about
        // 12px off its neighbour's (19 Nov 2026, the audit)
        <div className='grid items-start gap-3 sm:grid-cols-2'>
          <FormField id={`${idPrefix}-starts`} label='First day' error={errors.startsOn} required align='start'>
            <TextInput type='date' value={form.startsOn} onChange={set('startsOn')} />
          </FormField>
          <FormField id={`${idPrefix}-ends`} label='Last day' hint='Up to two years after the first.' error={errors.endsOn} required align='start'>
            <TextInput type='date' value={form.endsOn} onChange={set('endsOn')} />
          </FormField>
        </div>
      ) : null}

      <FormField
        id={`${idPrefix}-target`}
        label={distance ? `First to… (${unit === 'miles' ? 'miles' : 'km'}, optional)` : 'First to… (optional)'}
        hint={
          measure === 'CHECKLIST'
            ? 'Empty: the first to do every thing on the list wins.'
            : (existing ? existing.allTime : form.when === 'allTime')
              ? 'An all-time challenge with a target ends when someone reaches it. Empty: it runs until you finish it.'
              : 'A target makes it a race: “first to 5”. Empty: the most by the end wins.'
        }
        error={errors.target}
        align='start'
      >
        <TextInput type='number' inputMode='numeric' min={1} step={1} value={form.target} onChange={set('target')} />
      </FormField>

      {measure !== 'OWN_RESULTS' && measure !== 'CHECKLIST' ? (
        <CheckboxInput
          id={`${idPrefix}-photos-only`}
          checked={Boolean(form.photosOnly)}
          onChange={(e) => onChange('photosOnly', e.target.checked)}
          label={choiceLabel('Only count what has a photo', 'Off: places and landmarks ticked by hand count too, and the challenge asks for a photo of each.')}
        />
      ) : null}

      {mapOptions ? (
        <FormField id={`${idPrefix}-map`} label='Your map that counts' hint='One you own or edit. You can change it later.' error={errors.mapId} required align='start'>
          <PlainOptionSelect value={form.mapId} onChange={set('mapId')} options={mapOptions} placeholder='Choose a map' />
        </FormField>
      ) : null}
    </>
  );
}

export default ChallengeFields;
