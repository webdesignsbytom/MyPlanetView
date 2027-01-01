import React, { useRef, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Utils
import { mediaUrlFrom } from '@/utils/media/mediaUrl';
import { MAX_IMAGE_SIZE_MB } from '@/utils/media/mediaConstants';
// Components
import AppImage from '@/components/common/AppImage';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import { AccountAlert, FORM_BUTTONS, PART_NOTE, BUTTON_SIZE } from './accountParts';
import { MB } from '@/utils/functions/sizes';

// Raster images only (no SVG)
const AVATAR_ACCEPT = 'image/png,image/jpeg,image/webp,image/gif';
const NO_ALERT = { message: '', variant: 'error' };

// The profile (20 Dec 2026, the user's wish: the account page's sections in the site's style, not
// "lazily designed"): laid out as a passport's details page, the photo in a gold-edged print on the
// left with its buttons, the name beside it, labels and buttons from the start of the row.

function AccountProfileSection() {
  const { user, updateName, updateAvatar, removeAvatar } = useAuth();

  const [name, setName] = useState(user?.name || '');
  const [nameError, setNameError] = useState('');
  const [busy, setBusy] = useState('');
  const [alert, setAlert] = useState(NO_ALERT);

  const fileRef = useRef(null);
  const alertRef = useRef(null);

  // What the last try came to goes as soon as there's something newer: an edit to the name, a
  // field's error, or another save or picture starting (2 Jan 2027, the browser test run's
  // finding 43: "Your name has been updated." stayed beside "Enter a display name.")
  const clearAlert = () => setAlert(NO_ALERT);

  const showResult = (result, successMessage) => {
    setAlert(
      result.ok
        ? { message: successMessage, variant: 'success' }
        : { message: result.error, variant: 'error' },
    );
    requestAnimationFrame(() => alertRef.current?.focus());
  };

  const onSaveName = async (e) => {
    e.preventDefault();
    const trimmed = name.trim();
    clearAlert();
    if (!trimmed) {
      setNameError('Enter a display name.');
      return;
    }
    setBusy('name');
    showResult(await updateName(trimmed), 'Your name has been updated.');
    setBusy('');
  };

  const onPickFile = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    clearAlert();

    if (!AVATAR_ACCEPT.split(',').includes(file.type)) {
      showResult({ ok: false, error: 'Choose a PNG, JPEG, WebP or GIF image.' });
      return;
    }
    if (file.size > MAX_IMAGE_SIZE_MB * MB) {
      showResult({ ok: false, error: `Images must be ${MAX_IMAGE_SIZE_MB} MB or smaller.` });
      return;
    }

    setBusy('avatar');
    showResult(await updateAvatar(file), 'Your avatar has been updated.');
    setBusy('');
  };

  const onRemoveAvatar = async () => {
    clearAlert();
    setBusy('avatar');
    showResult(await removeAvatar(), 'Your avatar has been removed.');
    setBusy('');
  };

  const initial = (user?.name || user?.email || '?').charAt(0).toUpperCase();
  // The server refuses uploads until the address is verified (docs/API.md, Access); the
  // button stays focusable so the reason is read with it. Removing is still allowed.
  const uploadLocked = user?.emailVerified === false;

  return (
    <div className='grid gap-6'>
      <div className='grid gap-6 sm:grid-cols-[9rem_minmax(0,1fr)] sm:gap-8'>
        {/* The photo, as a passport's, with no frame (23 Dec 2026, the user's wish: "Dont want the
            border around the account photo"; it was white, before that gold-edged), its buttons and
            note beside it on a phone and under it from sm */}
        <div className='grid grid-cols-[6.5rem_minmax(0,1fr)] items-center gap-4 sm:grid-cols-1 sm:items-start' data-profile-photo=''>
          <div className='shadow-[0_6px_16px_var(--atlas-shadow)]' data-profile-photo-frame=''>
            <div className='grid aspect-[3/4] place-items-center overflow-hidden bg-atlas-field'>
              {user?.image ? (
                <AppImage
                  src={mediaUrlFrom({ objectKey: user.image })}
                  alt={`${user.name || 'Your'} avatar`}
                  ratio='3/4'
                  className='size-full'
                  imgClassName='object-cover'
                />
              ) : (
                <span className='text-5xl font-bold text-atlas-gold' aria-hidden='true'>
                  {initial}
                </span>
              )}
            </div>
          </div>

          <div className='grid content-start gap-2'>
            <input
              ref={fileRef}
              type='file'
              accept={AVATAR_ACCEPT}
              className='sr-only'
              id='avatar-file'
              // The button beside it opens it, so Tab skips it; named for anything that finds it
              tabIndex={-1}
              aria-label='Choose an avatar picture'
              onChange={onPickFile}
              disabled={busy === 'avatar' || uploadLocked}
            />
            <div className='grid justify-items-start gap-2'>
              <button
                type='button'
                className={`btn-poster ${BUTTON_SIZE} aria-disabled:cursor-not-allowed aria-disabled:opacity-60`}
                onClick={() => {
                  if (!uploadLocked) fileRef.current?.click();
                }}
                disabled={busy === 'avatar'}
                aria-disabled={uploadLocked || undefined}
                aria-describedby={uploadLocked ? 'avatar-verify-note' : undefined}
              >
                {busy === 'avatar' ? <LoadingSpinner xs /> : user?.image ? 'Change avatar' : 'Upload avatar'}
              </button>
              {user?.image ? (
                <button type='button' className={`btn-paper ${BUTTON_SIZE}`} onClick={onRemoveAvatar} disabled={busy === 'avatar'}>
                  Remove
                </button>
              ) : null}
            </div>
            {uploadLocked ? (
              <p id='avatar-verify-note' className='text-sm font-semibold'>
                Verify your email to add a photo.
              </p>
            ) : (
              <p className={PART_NOTE}>PNG, JPEG, WebP or GIF, up to {MAX_IMAGE_SIZE_MB} MB.</p>
            )}
          </div>
        </div>

        {/* Display name, and under it what the last try came to: beside the photo from sm, in the
            room under the button (21 Dec 2026, the user's wish: "why have you put it on a new row
            when we have all this space on the right") */}
        <div className='grid min-w-0 content-start gap-4' data-profile-side=''>
          <form className='grid content-start gap-4' onSubmit={onSaveName} noValidate>
            <FormField id='displayName' label='Display name' error={nameError} required align='start'>
              <TextInput
                name='displayName'
                value={name}
                onChange={(e) => {
                  setName(e.target.value);
                  setNameError('');
                  clearAlert();
                }}
                autoComplete='name'
                maxLength={80}
                required
              />
            </FormField>
            <div className={FORM_BUTTONS}>
              <button type='submit' className={`btn-poster ${BUTTON_SIZE}`} disabled={busy === 'name'}>
                {busy === 'name' ? <LoadingSpinner xs /> : 'Save name'}
              </button>
            </div>
          </form>

          <AccountAlert innerRef={alertRef} message={alert.message} variant={alert.variant} />
        </div>
      </div>
    </div>
  );
}

export default AccountProfileSection;
