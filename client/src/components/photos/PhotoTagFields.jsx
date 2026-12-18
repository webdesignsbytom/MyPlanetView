import React from 'react';
// Icons
import { FaTimes } from 'react-icons/fa';
// Components
import TextInput from '@/components/ui/TextInput';
import { SECTION_HEADING_CLASS } from '@/components/map/TicketFoldHeading';
import { TAG_CLASS } from './PhotoTagList';
// Utils
import { PHOTO_TAG_MAX } from '@/utils/photos/photoTags';
import { addTypedTags, splitTyping, tagsFull } from '@/utils/photos/photoEditDraft';

/**
 * A photo's tags in its edit form (PhotoEditForm; 19 Dec 2026, the user's wishes): nothing here
 * saves, the form's Save sends the whole list. Several are typed at once, parted by commas ("tags
 * should be able to be made all at once with comma seperation for each tag"): each comma turns
 * what's before it into a tag, and so does Enter (which never sends the form); what's still being
 * typed (`typing`, `onTyping`) goes in with Save too. A tag comes off with its cross. `tags`,
 * `onTags`: the list as it stands. With none, "No tags yet." on the heading's row, at its right.
 */
function PhotoTagFields({ photoId, tags, onTags, typing, onTyping }) {
  const headingId = `photo-tags-${photoId}`;
  const inputId = `add-tags-${photoId}`;
  const full = tagsFull(tags);

  const type = (value) => {
    const { done, rest, separated } = splitTyping(value);
    // Never a space at the start: "sunset, beach" types its space after the comma
    if (!separated) {
      onTyping(value.trimStart());
      return;
    }
    onTags(addTypedTags(tags, done));
    onTyping(rest.trimStart());
  };

  return (
    <section className='grid gap-2' aria-labelledby={headingId} data-photo-tags='' data-photo-tag-fields=''>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2'>
        <h3 id={headingId} className={SECTION_HEADING_CLASS}>
          Tags
        </h3>
        {tags.length ? null : (
          <p className='text-right text-sm opacity-80' data-no-photo-tags=''>
            No tags yet.
          </p>
        )}
      </div>
      {tags.length ? (
        <ul className='grid grid-row-wrap gap-2' aria-label='Tags'>
          {tags.map((tag) => (
            <li key={tag} className={`${TAG_CLASS} ps-3 pe-1`} data-photo-tag={tag}>
              <span>{tag}</span>
              <button
                type='button'
                onClick={() => onTags(tags.filter((other) => other !== tag))}
                aria-label={`Take the tag ${tag} off`}
                title={`Take ${tag} off`}
                className='grid size-6 place-items-center rounded-full text-xs text-atlas-muted transition hover:bg-atlas-night/40 hover:text-atlas-cream'
              >
                <FaTimes aria-hidden='true' />
              </button>
            </li>
          ))}
        </ul>
      ) : null}
      {full ? (
        <p className='text-sm opacity-80'>That’s 20, the most one photo can have.</p>
      ) : (
        <>
          <label htmlFor={inputId} className='sr-only'>
            Add tags, separated by commas
          </label>
          <TextInput
            id={inputId}
            value={typing}
            onChange={(e) => type(e.target.value)}
            onKeyDown={(e) => {
              if (e.key !== 'Enter' || e.nativeEvent.isComposing) return;
              // A tag, never the form sent
              e.preventDefault();
              onTags(addTypedTags(tags, typing));
              onTyping('');
            }}
            placeholder='Add tags, separated by commas'
            // Room for a few at once; each is cut to PHOTO_TAG_MAX as it's made
            maxLength={PHOTO_TAG_MAX * 10}
            autoComplete='off'
          />
        </>
      )}
    </section>
  );
}

export default PhotoTagFields;
