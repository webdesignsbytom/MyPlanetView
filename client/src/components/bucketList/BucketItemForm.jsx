import React, { useId, useMemo, useState } from 'react';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import GroupedOptionSelect from '@/components/ui/GroupedOptionSelect';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { BUCKET_NOTES_MAX, BUCKET_TITLE_MAX } from '@/utils/bucketList/bucketRules';
import { countryOptionGroupsFor } from '@/utils/map/countries';
import { serverText } from '@/utils/regex/regex';

/**
 * One thing on the bucket list, new or (`item`) being changed (10 Dec 2026, the user's wish:
 * "the items dont really need to be tied to a location cos you get dolphins in lots of places.
 * if its climbing a mountain that would be different"): what it is, where (a place, or anywhere),
 * a landmark there if it's one, and a note. `onSave(body)` sends it (the caller says what went
 * wrong by throwing); a new one's form starts afresh once saved. `splitUk`: the map's places.
 */
function BucketItemForm({ item = null, splitUk = false, onSave, onCancel = null }) {
  const uid = useId();
  const blank = { title: '', countryCode: '', landmarkId: '', notes: '' };
  const [form, setForm] = useState(() =>
    item ? { title: item.title, countryCode: item.countryCode || '', landmarkId: item.landmark?.id || '', notes: item.notes || '' } : blank,
  );
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const { landmarks } = useLandmarks(form.countryCode || null, { enabled: Boolean(form.countryCode) });
  // "Anywhere" first, so a place chosen can be taken off again
  const places = useMemo(() => [{ label: 'No one place', options: [{ value: '', label: 'Anywhere' }] }, ...countryOptionGroupsFor(splitUk)], [splitUk]);

  const set = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value, ...(key === 'countryCode' ? { landmarkId: '' } : {}) }));

  const submit = async (e) => {
    e.preventDefault();
    if (!serverText(form.title)) {
      setError('Say what it is.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      await onSave({
        title: form.title.trim(),
        countryCode: form.countryCode || null,
        landmarkId: form.landmarkId || null,
        notes: form.notes.trim() || null,
      });
      if (!item) setForm(blank);
    } catch (err) {
      setError(err?.friendlyMessage || 'That couldn’t be saved. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className='grid gap-4' onSubmit={submit} noValidate aria-label={item ? `Change ${item.title}` : 'Add to the bucket list'} data-bucket-form={item ? item.id : 'new'}>
      <FormField id={`${uid}-title`} label='What is it?' required align='start'>
        <TextInput value={form.title} onChange={set('title')} maxLength={BUCKET_TITLE_MAX} required placeholder='Swim with dolphins' />
      </FormField>
      <div className='grid gap-4 sm:grid-cols-2'>
        <FormField id={`${uid}-country`} label='Where' align='start'>
          <GroupedOptionSelect value={form.countryCode} onChange={set('countryCode')} groups={places} />
        </FormField>
        <FormField id={`${uid}-landmark`} label='Landmark' align='start'>
          <PlainOptionSelect
            value={form.landmarkId}
            onChange={set('landmarkId')}
            disabled={!landmarks.length}
            options={[{ value: '', label: landmarks.length ? 'None' : 'None known' }, ...landmarks.map((l) => ({ value: l.id, label: l.name }))]}
          />
        </FormField>
      </div>
      <FormField id={`${uid}-notes`} label='A note' align='start'>
        <TextAreaInput value={form.notes} onChange={set('notes')} maxLength={BUCKET_NOTES_MAX} rows={2} />
      </FormField>
      <InlineAlert>{error}</InlineAlert>
      <div className={`grid gap-2 ${onCancel ? 'sm:grid-cols-2' : 'justify-items-start'}`}>
        <Button type='submit' busy={busy}>
          {item ? 'Save' : 'Add it'}
        </Button>
        {onCancel ? (
          <Button quiet onClick={onCancel}>
            Cancel
          </Button>
        ) : null}
      </div>
    </form>
  );
}

export default BucketItemForm;
