import React from 'react';
// Components
import Modal from '@/components/common/Modal';
import PhotoEditForm from './PhotoEditForm';
import PhotoLandmarkList from './PhotoLandmarkList';
import PhotoTagList from './PhotoTagList';
import PhotoThemeLine from '@/components/themes/PhotoThemeLine';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import { PHOTO_THEMES_ON } from '@/utils/constants/features';
// Utils
import { countryName } from '@/utils/map/countries';
import { formatDay } from '@/utils/functions/dates';
import { formatVideoLength } from '@/utils/photos/videoLength';

// Everything about one photo, in a dialog over the photo viewer (17 Dec 2026, the user's wish: "get
// rid of all the stuff on the right hand side. have all the info open when you press the edit button
// in a new modal over the top"). An editor's ("Edit this photo"): the edit form open at once (its
// Cancel closes the dialog, its Save saves and closes it), then the landmarks and the tags, which
// save as they're changed, the themes and the bucket list. Anyone else's ("About this photo"), from
// the viewer's info button: the caption, when and where, the landmarks and the tags, nothing to
// change; an editor whose email address isn't verified yet is told why. `own` is the photo's own
// reply (its themes come only with it).
function PhotoDetailsDialog({ photo, own = false, canEdit = false, locked = false, shareCode, trips, onChanged, onSaved, onClose }) {
  const isVideo = photo.kind === 'VIDEO';
  const thing = isVideo ? 'video' : 'photo';
  const editing = canEdit && !locked;

  return (
    <Modal title={editing ? `Edit this ${thing}` : `About this ${thing}`} onClose={onClose}>
      <div className='grid min-w-0 grid-cols-[minmax(0,1fr)] content-start gap-4' data-photo-details=''>
        {!editing && photo.caption ? (
          <p className='break-words font-semibold leading-snug' data-photo-caption=''>
            {photo.caption}
          </p>
        ) : null}
        {/* The form says when and where for an editor; a video's length is no field */}
        {editing && !(isVideo && photo.durationS) ? null : (
          <dl className='grid gap-1 text-sm'>
            {!editing && photo.takenAt ? (
              <div className='grid grid-cols-reg gap-2'>
                <dt className='font-medium'>Taken</dt>
                <dd>{formatDay(photo.takenAt)}</dd>
              </div>
            ) : null}
            {isVideo && photo.durationS ? (
              <div className='grid grid-cols-reg gap-2'>
                <dt className='font-medium'>Length</dt>
                <dd>{formatVideoLength(photo.durationS)}</dd>
              </div>
            ) : null}
            {!editing && photo.countryCode ? (
              <div className='grid grid-cols-reg gap-2'>
                <dt className='font-medium'>Country</dt>
                <dd>{countryName(photo.countryCode)}</dd>
              </div>
            ) : null}
            {!editing && photo.hidden ? <p className='text-status-warning'>Hidden from viewers</p> : null}
          </dl>
        )}

        {editing ? <PhotoEditForm photo={photo} trips={trips} onCancel={onClose} onSaved={onSaved} /> : null}
        {editing ? <span aria-hidden='true' className='atlas-rule h-px' /> : null}

        {/* Landmark stamps come from photos: a video has none */}
        {isVideo ? null : <PhotoLandmarkList photo={photo} canEdit={editing} onChanged={onChanged} />}
        {/* Its tags (15 Dec 2026, the user's wish), from the photo's own reply, or its gallery's */}
        <PhotoTagList key={photo.id} photo={photo} canEdit={editing} onChanged={onChanged} />
        {/* The monthly themes it's in, and entering this month's (editors; docs/API.md "Photo
            themes"): from the photo's own reply */}
        {!PHOTO_THEMES_ON || isVideo || !own ? null : <PhotoThemeLine photo={photo} canEdit={editing && !shareCode} onChanged={onChanged} />}
        {/* The bucket list items it was ticked off with (10 Dec 2026): from the photo's own reply */}
        {photo.bucketItems?.length ? (
          <p className='text-sm' data-photo-bucket=''>
            <span className='font-semibold'>Bucket list:</span> {photo.bucketItems.map((item) => item.title).join(', ')}
          </p>
        ) : null}
        {canEdit && locked ? <VerifyFirstNote action='change or delete photos' /> : null}
      </div>
    </Modal>
  );
}

export default PhotoDetailsDialog;
