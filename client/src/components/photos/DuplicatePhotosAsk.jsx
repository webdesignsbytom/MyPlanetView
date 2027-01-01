import React from 'react';
// Components
import ConfirmModal from '@/components/modals/ConfirmModal';
// Utils
import { duplicateWords } from '@/utils/photos/duplicatePhotos';

/**
 * The site's confirm box, asked once before an upload when some of the chosen photos are on the
 * map already (2 Jan 2027, the browser test run's finding 33; the user: "say are you sure you want
 * to add these duplicates?"): "3 of these 12 photos are already on this map. Add them again?", with
 * "Skip them" (Cancel's place, so focused first, and Escape) and "Add them anyway". `asking` is
 * useDuplicateAsk's. In the page's <body>, as the uploader sits in map panels and dialogs.
 */
function DuplicatePhotosAsk({ asking }) {
  if (!asking) return null;
  const words = duplicateWords(asking.count, asking.total);
  return (
    <ConfirmModal
      portal
      header={words.header}
      message={words.message}
      confirmLabel={words.addLabel}
      cancelLabel={words.skipLabel}
      onConfirm={() => asking.answer(true)}
      onClose={() => asking.answer(false)}
    >
      {words.others ? <p data-duplicates-others=''>{words.others}</p> : null}
    </ConfirmModal>
  );
}

export default DuplicatePhotosAsk;
