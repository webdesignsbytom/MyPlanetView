import React from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FiCheckCircle } from 'react-icons/fi';
// Components
import Modal from '@/components/common/Modal';
import BucketTickForm from './BucketTickForm';

/**
 * Ticking a bucket list item off (10 Dec 2026, the user's wish: "on the map you can fill in when
 * you complete something"; no automatic "Done it?", the user: people will enjoy ticking it off),
 * over the panel (portalled). Its own form since 18 Dec 2026 (the user's design: two columns,
 * BucketTickForm), as wide as the widest dialogs, the whole screen but a margin on a phone. Its
 * title row: a check in a ring, "Tick it off", a line, then the item's name in italics (on a
 * phone under it), all one heading, read "Tick it off: <name>". `onTick(itemId, body)` saves it
 * (the bucket list's tick), and `onTicked(answer)` hears `{ moment, item, progress }`. A press on
 * the dimmed page round it never closes it, only its close stamp, Escape or Cancel (14 Dec 2026,
 * the user's wish: reaching for the scrollbar, a press just outside lost what was filled in).
 */
function BucketTickDialog({ item, travellers = [], trips = null, photoSource, uploader = null, visitStatusOf, onMarkVisit, onTick, onTicked, onClose }) {
  // Read out as one line (the parts drawn are hidden from screen readers: how the spaces between
  // them are read differs from browser to browser)
  const title = (
    <>
      <span className='sr-only'>{`Tick it off: ${item.title}`}</span>
      <span
        aria-hidden='true'
        className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-3 gap-y-1 sm:grid-cols-[auto_auto_auto_minmax(0,1fr)] sm:gap-x-4'
        data-tick-title=''
      >
        <FiCheckCircle className='text-atlas-gold' />
        <span>Tick it off</span>
        <span className='hidden h-8 w-px self-center bg-atlas-gold-muted sm:block' />
        <span className='col-span-full break-words italic sm:col-span-1 phone:text-xl' data-tick-item=''>
          {item.title}
        </span>
      </span>
    </>
  );

  return createPortal(
    <Modal title={title} onClose={onClose} closeOutside={false} widest fill plainTitle>
      <BucketTickForm
        item={item}
        create={(body) => onTick(item.id, body)}
        trips={trips}
        travellers={travellers}
        photoSource={photoSource}
        uploader={uploader}
        visitStatusOf={visitStatusOf}
        onMarkVisit={onMarkVisit}
        onSaved={(answer) => onTicked(answer)}
        onCancel={onClose}
      />
    </Modal>,
    document.body,
  );
}

export default BucketTickDialog;
