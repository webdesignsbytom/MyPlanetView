import React, { useId, useState } from 'react';
import { createPortal } from 'react-dom';
// Api
import { tagPhotos } from '@/api/travelApi';
// Components
import Button from '@/components/common/Button';
import Modal from '@/components/common/Modal';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import ShowPhotoPicker from '@/components/shows/ShowPhotoPicker';
// Utils
import { PHOTO_TAG_MAX, TAG_PHOTOS_MAX, photoCountWords, taggedWords } from '@/utils/photos/photoSearch';

const everyPhoto = () => true;
const NO_PHOTOS = [];
// The map's tags offered to give again
const TAG_CHOICES = 12;

/**
 * "Tag photos" (docs/API.md "Photo tags and search"; docs/history/HISTORY.md job 11): a tag, new or one the
 * map has (offered as it's typed), and the photos to give it, chosen from the album's list as it
 * stands (`source`: the search's, else the whole album; hidden photos too, for the map's editors).
 * `onDone(reply)` has the map's tags as they are now. `startWith`: photos ticked to start with.
 */
function TagPhotosDialog({ mapId, source, tags = [], startWith = NO_PHOTOS, onDone, onClose }) {
  const uid = useId();
  const [tag, setTag] = useState('');
  // `startWith`: the photos chosen in the photo album ("Tag them"; 17 Dec 2026), ticked to start with
  const [chosen, setChosen] = useState(() => startWith.slice(0, TAG_PHOTOS_MAX));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const [done, setDone] = useState(null);
  const ready = tag.trim() && chosen.length;

  const submit = async (event) => {
    event.preventDefault();
    if (!ready) {
      setError(!tag.trim() ? 'Write the tag to give them.' : 'Choose the photos to tag.');
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const reply = await tagPhotos(
        mapId,
        tag.trim(),
        chosen.map((photo) => photo.id),
      );
      setDone(reply);
      onDone(reply);
    } catch (err) {
      setError(err.friendlyMessage || 'The photos couldn’t be tagged. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  return createPortal(
    <Modal wide title='Tag photos' onClose={onClose}>
      {done ? (
        <div className='grid gap-4' data-tagged={done.tagged}>
          <p role='status' className='font-semibold'>
            {taggedWords(done)}
          </p>
          <div className='grid gap-2 sm:grid-cols-2'>
            <Button
              quiet
              onClick={() => {
                setDone(null);
                setChosen([]);
                setTag('');
              }}
            >
              Tag some more
            </Button>
            <Button onClick={onClose}>Done</Button>
          </div>
        </div>
      ) : (
        <form onSubmit={submit} className='grid gap-5' noValidate aria-label='Tag photos'>
          <p className='text-sm'>Write a tag, choose the photos, and they all get it. Anyone who can see the map can find them by it.</p>
          <FormField id={`${uid}-tag`} label='Tag' align='start' hint='A word or two, like “sunset” or “street food”.'>
            <TextInput value={tag} onChange={(e) => setTag(e.target.value)} maxLength={PHOTO_TAG_MAX + 2} autoComplete='off' />
          </FormField>
          {/* The map's tags, the most used first, to give one again with a press */}
          {tags.length ? (
            <div className='grid gap-1' data-tag-choices=''>
              <p className='text-sm'>Or one the map has:</p>
              <ul className='grid grid-flow-row justify-start gap-2 sm:grid-cols-[repeat(auto-fill,minmax(7rem,max-content))]'>
                {tags.slice(0, TAG_CHOICES).map((t) => (
                  <li key={t.tag} className='grid'>
                    <button
                      type='button'
                      aria-pressed={tag.trim().toLowerCase() === t.tag.toLowerCase()}
                      onClick={() => setTag(t.tag)}
                      className='truncate rounded-full border-2 border-poster-brown/60 px-3 py-1 text-sm font-semibold hover:border-poster-red/80 aria-pressed:border-poster-red aria-pressed:text-poster-red-deep'
                    >
                      {t.tag}
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
          <ShowPhotoPicker
            source={source}
            chosen={chosen}
            onChange={setChosen}
            legend='Choose the photos to tag'
            max={TAG_PHOTOS_MAX}
            canChoose={everyPhoto}
            fullNote={`That’s the most to tag at once (${TAG_PHOTOS_MAX}). Tag these, then choose more.`}
          />
          {error ? (
            <p role='alert' className='text-sm text-status-critical'>
              {error}
            </p>
          ) : null}
          <div className='grid gap-2 sm:grid-cols-2'>
            <Button quiet onClick={onClose}>
              Cancel
            </Button>
            <Button type='submit' disabled={busy}>
              {chosen.length ? `Tag ${photoCountWords(chosen.length)}` : 'Tag the photos'}
            </Button>
          </div>
        </form>
      )}
    </Modal>,
    document.body,
  );
}

export default TagPhotosDialog;
