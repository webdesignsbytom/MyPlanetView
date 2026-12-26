import React, { useId } from 'react';
// Hooks
import usePhotoTags from '@/hooks/usePhotoTags';
// Components
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { photoCountWords } from '@/utils/photos/photoSearch';

const ANY = '';

/**
 * "Tagged": narrows a photo picker to one of the map's tags (docs/API.md "Photo tags and search";
 * 15 Dec 2026, docs/history/HISTORY.md job 11: making a slideshow, a postcard's own photo). `source` is the
 * picker's list (`{ mapId }` or `{ shareCode }` among its filters); `value` the tag chosen, '' for
 * any (`wide`: the whole width of its column, as in the postcard maker). Nothing shows on a map with no tags yet, nor for a list that isn't a map's (a trip's alone).
 */
function TagFilterSelect({ source, value, onChange, wide = false }) {
  const id = useId();
  const { tags } = usePhotoTags({ mapId: source?.mapId ?? null, shareCode: source?.shareCode ?? null });
  if (!tags?.length) return null;
  const options = [{ value: ANY, label: 'Any tag' }, ...tags.map(({ tag, count }) => ({ value: tag, label: `${tag} (${photoCountWords(count)})` }))];
  // A tag chosen that has since gone keeps its place, so the select never shows another
  if (value && !tags.some((t) => t.tag === value)) options.push({ value, label: value });
  return (
    <div className={wide ? 'grid' : 'grid sm:max-w-xs'} data-tag-filter=''>
      <FormField id={id} label='Tagged' align='start'>
        <PlainOptionSelect value={value} onChange={(e) => onChange(e.target.value)} options={options} />
      </FormField>
    </div>
  );
}

export default TagFilterSelect;
