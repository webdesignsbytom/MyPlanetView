import React from 'react';
// Components
import { SECTION_HEADING_CLASS } from '@/components/map/TicketFoldHeading';

// A tag, as the people met there (PeopleMetField): the field's navy, a gold edge
export const TAG_CLASS = 'grid grid-flow-col items-center gap-1.5 rounded-md border border-atlas-gold bg-atlas-field py-0.5 text-sm text-atlas-cream';

/**
 * A photo's tags, to read ("About this photo"; docs/API.md "Photos"; 15 Dec 2026, the user's wish:
 * "display any image tags and allow people to add new tags"): everyone who sees the photo sees
 * them, share links too. Nothing when there are none. An editor changes them in the edit form,
 * where Save sends them with the rest (PhotoTagFields; 19 Dec 2026, the user's wish).
 */
function PhotoTagList({ photo }) {
  const tags = photo.tags || [];
  const headingId = `photo-tags-${photo.id}`;
  if (!tags.length) return null;

  return (
    <section className='grid gap-2' aria-labelledby={headingId} data-photo-tags=''>
      <h3 id={headingId} className={SECTION_HEADING_CLASS}>
        Tags
      </h3>
      <ul className='grid grid-row-wrap gap-2' aria-label='Tags'>
        {tags.map((tag) => (
          <li key={tag} className={`${TAG_CLASS} px-3`} data-photo-tag={tag}>
            {tag}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default PhotoTagList;
