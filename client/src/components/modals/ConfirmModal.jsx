import React, { useId } from 'react';
import { createPortal } from 'react-dom';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
// Components
import Button from '@/components/common/Button';
import { useAtlasLook } from '@/components/site/siteLook';

/**
 * Asks before something is done, over the dimmed page: `header` and `message`, Cancel (focused
 * first) and the confirm button (`confirmLabel`, "Confirm" by default; `danger` for a delete
 * button's red). `portal` puts it in the page's <body>, so it's in the middle of the screen
 * whatever it was opened from (a map panel slid aside is a containing block for fixed things):
 * a moment's delete (15 Dec 2026, the user's wish: "a small confirm modal pop up over the top in
 * the center"), and a photo's, over the photo viewer. It's one of the open dialogs (useModalA11y):
 * Escape and Tab are its alone, so one opened over another dialog closes on its own, and it sits
 * above them all (z 70, over the celebration's 60). In the atlas look (every page's) it's the
 * atlas card, rounded as Modal and the map's panels are (17 Dec 2026, the user's wish: it was
 * square), its title in gold capitals over a gold rule, as PaperStripHeader's.
 * `children`, when given, go under the message as more of its description (the account page's
 * downgrade warning, 24 Dec 2026), and `cancelLabel` names Cancel where "Cancel" would read as the
 * thing being asked about ("Keep First Class" before cancelling it).
 */
function ConfirmModal({ onClose, onConfirm, header, message, confirmLabel = 'Confirm', cancelLabel = 'Cancel', danger = false, portal = false, children }) {
  const titleId = useId();
  const descId = useId();
  const detailsId = useId();

  // Locks the page, focuses Cancel (its first button), keeps Tab inside, closes on Escape and
  // hands the focus back (bodyScrollLock.js's one counted lock)
  const dialogRef = useModalA11y(onClose);
  const atlas = useAtlasLook();

  // Travel paperwork, like components/common/Modal: cream paper in the ticket edge with a
  // parchment title strip, over the dark scrim; Cancel is the quiet parchment button
  const dialog = (
    <div className='fixed inset-0 z-[70] grid place-items-center-safe overflow-y-auto bg-scrim px-4 py-6'>
      <div
        ref={dialogRef}
        role='dialog'
        aria-modal='true'
        aria-labelledby={titleId}
        aria-describedby={children ? `${descId} ${detailsId}` : descId}
        data-atlas-card={atlas ? '' : undefined}
        className={`${atlas ? 'atlas-card' : 'ticket-edge bg-paper-cream'} grid w-full max-w-md overflow-hidden text-colour4`}
      >
        {atlas ? (
          // On the lighter paper with the gold rule under it, as every panel's and dialog's title
          // (PaperStripHeader; 19 Dec 2026, the user's wish)
          <div className='grid' data-confirm-header=''>
            <div className='paper-aged px-5 py-4'>
              <h2 id={titleId} className='text-2xl uppercase leading-tight tracking-wide text-atlas-title'>
                {header}
              </h2>
            </div>
            <span aria-hidden='true' className='atlas-rule mx-5 h-px' />
          </div>
        ) : (
          <div className='paper-aged border-b-2 border-dashed border-poster-brown px-5 pb-3 pt-4'>
            <h2 id={titleId} className='font-travel text-2xl uppercase leading-tight tracking-wide text-poster-red-deep'>
              {header}
            </h2>
          </div>
        )}
        <div className='grid gap-4 px-5 pb-6 pt-5'>
          <p id={descId} className='leading-relaxed'>
            {message}
          </p>
          {children ? (
            <div id={detailsId} className='grid gap-2 text-sm leading-relaxed' data-confirm-details=''>
              {children}
            </div>
          ) : null}
          <div className='grid grid-row justify-end gap-3'>
            <Button quiet onClick={onClose}>
              {cancelLabel}
            </Button>
            <Button
              danger={danger}
              onClick={() => {
                onConfirm();
                onClose();
              }}
            >
              {confirmLabel}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
  return portal ? createPortal(dialog, document.body) : dialog;
}

export default ConfirmModal;
