import React from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';

/**
 * A form's upload, in a dialog of its own over it (18 Dec 2026, the user's wish: "when i click
 * upload instead of opening it below. can we have a new container over the top, where you can
 * upload 1 or 5 images at once … and they have a very small preview below"; Life's One Shots'
 * "Upload"): how many photos the form has of its `max` ("2 of 5 chosen"), then `children`, the
 * form's PhotoUploader (its drop box, taking only as many as fit, and small previews of what goes
 * up), then `fullText` once it has them all, and "Done". Done, its close stamp or Escape closes it
 * (`onClose`); photos still on their way carry on and join the form as they're saved.
 */
function PhotoUploadDialog({ count, max, fullText, onClose, children }) {
  return createPortal(
    <Modal title='Upload photos' onClose={onClose}>
      <div className='grid gap-4' data-photo-upload-dialog=''>
        <p className='text-center text-sm font-medium' role='status' data-upload-count=''>
          {`${count} of ${max} chosen`}
        </p>
        {children}
        {count >= max ? <p className='text-center text-xs'>{fullText}</p> : null}
        <div className='grid justify-items-end'>
          <Button small onClick={onClose}>
            Done
          </Button>
        </div>
      </div>
    </Modal>,
    document.body,
  );
}

export default PhotoUploadDialog;
