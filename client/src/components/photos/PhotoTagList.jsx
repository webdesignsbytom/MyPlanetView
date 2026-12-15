import React, { useState } from 'react';
// Icons
import { FaPlus, FaTimes } from 'react-icons/fa';
// Api
import { updatePhoto } from '@/api/travelApi';
// Components
import InlineAlert from '@/components/common/InlineAlert';
import MapIconButton from '@/components/map/MapIconButton';
import TextInput from '@/components/ui/TextInput';
import { SECTION_HEADING_CLASS } from '@/components/map/TicketFoldHeading';
// Utils
import { PHOTO_TAGS_MAX, PHOTO_TAG_MAX, addPhotoTag } from '@/utils/photos/photoTags';

// A tag, as the people met there (PeopleMetField): the field's navy, a gold edge
const TAG = 'grid grid-flow-col items-center gap-1.5 rounded-md border border-atlas-gold bg-atlas-field py-0.5 text-sm text-atlas-cream';

/**
 * A photo's tags in the photo viewer (docs/API.md "Photos"; 15 Dec 2026, the user's wish:
 * "display any image tags and allow people to add new tags"): everyone who sees the photo
 * sees them; an editor (`canEdit`) types one and adds it with the plus (or Enter), and takes
 * one off with its cross, each change saved at once as the whole list. `onChanged(photo)`
 * gets the saved photo. Nothing shows for a viewer when there are none.
 */
function PhotoTagList({ photo, canEdit = false, onChanged }) {
  const tags = photo.tags || [];
  const [draft, setDraft] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const full = tags.length >= PHOTO_TAGS_MAX;
  const headingId = `photo-tags-${photo.id}`;

  if (!canEdit && !tags.length) return null;

  const save = async (next) => {
    setSaving(true);
    setError(null);
    try {
      const { photo: saved } = await updatePhoto(photo.id, { tags: next });
      onChanged?.(saved);
      return true;
    } catch (err) {
      setError(err.friendlyMessage || 'The tags could not be saved.');
      return false;
    } finally {
      setSaving(false);
    }
  };

  const add = async () => {
    if (saving) return;
    const next = addPhotoTag(tags, draft);
    // Already there (whatever its capitals), or nothing left once cleaned: nothing to save
    if (next === tags) {
      setDraft('');
      return;
    }
    if (await save(next)) setDraft('');
  };

  return (
    <section className='grid gap-2' aria-labelledby={headingId} data-photo-tags=''>
      <h3 id={headingId} className={SECTION_HEADING_CLASS}>
        Tags
      </h3>
      {tags.length ? (
        <ul className='grid grid-row-wrap gap-2' aria-label='Tags'>
          {tags.map((tag) => (
            <li key={tag} className={`${TAG} ${canEdit ? 'ps-3 pe-1' : 'px-3'}`} data-photo-tag={tag}>
              <span>{tag}</span>
              {canEdit ? (
                <button
                  type='button'
                  onClick={() => save(tags.filter((other) => other !== tag))}
                  disabled={saving}
                  aria-label={`Take the tag ${tag} off`}
                  title={`Take ${tag} off`}
                  className='grid size-6 place-items-center rounded-full text-xs text-atlas-muted transition hover:bg-atlas-night/40 hover:text-atlas-cream disabled:opacity-50'
                >
                  <FaTimes aria-hidden='true' />
                </button>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <p className='text-sm opacity-80'>No tags yet.</p>
      )}
      {canEdit ? (
        full ? (
          <p className='text-sm opacity-80'>That’s 20, the most one photo can have.</p>
        ) : (
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
            <label htmlFor={`add-tag-${photo.id}`} className='sr-only'>
              A new tag
            </label>
            <TextInput
              id={`add-tag-${photo.id}`}
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              onKeyDown={(e) => {
                if (e.key !== 'Enter' || e.nativeEvent.isComposing) return;
                e.preventDefault();
                add();
              }}
              placeholder='Add a tag'
              maxLength={PHOTO_TAG_MAX + 2}
              autoComplete='off'
            />
            <MapIconButton quiet label='Add this tag' onClick={add} disabled={!draft.trim()} busy={saving} data-photo-tag-add=''>
              <FaPlus aria-hidden='true' />
            </MapIconButton>
          </div>
        )
      ) : null}
      <InlineAlert>{error}</InlineAlert>
    </section>
  );
}

export default PhotoTagList;
