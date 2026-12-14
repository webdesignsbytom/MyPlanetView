import React from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import MomentForm from '@/components/moments/MomentForm';

/**
 * Ticking a bucket list item off (10 Dec 2026, the user's wish: "on the map you can fill in when
 * you complete something"; no automatic "Done it?", the user: people will enjoy ticking it off),
 * over the panel (portalled): the moment form with the item's title fixed and its place filled
 * in. When, where (a country, a landmark or a town, and a pin on its exact spot), the trip, who
 * did it, photos (the map's own, or new ones uploaded here with `uploader`), the story, and
 * whether viewers see it. A country with no status on the map is offered as visited
 * (`visitStatusOf`, `onMarkVisit(status, code)`). `onTick(itemId, body)` saves it (the bucket
 * list's tick), and `onTicked(answer)` hears `{ moment, item, progress }`. A press on the dimmed
 * page round it never closes it, only its close stamp, Escape or Cancel (14 Dec 2026, the user's
 * wish: reaching for the scrollbar, a press just outside lost what was filled in).
 */
function BucketTickDialog({ item, mapId, travellers = [], trips = null, photoSource, uploader = null, visitStatusOf, onMarkVisit, onTick, onTicked, onClose }) {
  // The form names the item ("Bucket list: …"), and starts at its place
  return createPortal(
    <Modal title='Tick it off' onClose={onClose} closeOutside={false}>
      <div className='grid' data-bucket-tick={item.id}>
        <MomentForm
          mapId={mapId}
          bucketItem={item}
          create={(body) => onTick(item.id, body)}
          trips={trips}
          travellers={travellers}
          photoSource={photoSource}
          uploader={uploader}
          visitStatusOf={visitStatusOf}
          onMarkVisit={onMarkVisit}
          submitLabel='Tick it off'
          onSaved={(moment, answer) => onTicked(answer)}
          onCancel={onClose}
        />
      </div>
    </Modal>,
    document.body,
  );
}

export default BucketTickDialog;
