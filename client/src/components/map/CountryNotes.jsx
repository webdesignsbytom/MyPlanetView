import React, { useEffect, useRef, useState } from 'react';
// Components
import MapActionButton from './MapActionButton';
import SavingSpinner from './design/SavingSpinner';
import SavedStamp from '@/components/common/SavedStamp';
import FormField from '@/components/ui/FormField';
import TextAreaInput from '@/components/ui/TextAreaInput';
// Utils
import { NOTES_MAX, cleanNote } from '@/utils/map/visitNotes';

/**
 * The country's one note at the top of its ticket: a plan or a reminder ("I want to visit
 * here", "Cherry blossom is in early April"). Editors write it (`onSave(notes)`, which
 * saves the visit with its status, so it shows once the country has one); everyone else,
 * and an editor whose email address isn't verified yet, reads it. It's cleaned and cut as
 * the server does (utils/map/visitNotes.js), so what shows is what was kept.
 * An editor's box shows only while `open` (15 Dec 2026, the user's wish: the ticket's round pen
 * opens it, CountryPanel); closed, a note already written reads as everyone else sees it, and
 * what was typed and not saved is kept until it opens again. `formId` is the box's id, for the
 * pen's aria-controls. While it saves, a small spinner turns beside "Save note"; once saved,
 * `onSaved` (the ticket closes the box) and a green "Note saved" stamp under the note, until the
 * box opens again or another place shows (19 Dec 2026, the user's wishes: the small "Note saved."
 * beside the button was easy to miss).
 */
function CountryNotes({ code, notes, canEdit, open = true, formId, onSave, onSaved }) {
  const saved = notes || '';
  const [draft, setDraft] = useState(saved);
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(null);
  const headingId = `notes-${code}`;
  const boxRef = useRef(null);
  const writing = canEdit && open;

  // The stamp is for the save just made: gone when the box opens again or another place shows
  const [stampFor, setStampFor] = useState({ writing, code });
  if (stampFor.writing !== writing || stampFor.code !== code) {
    setStampFor({ writing, code });
    if (writing || stampFor.code !== code) setStatus(null);
  }
  const stamp = status ? <SavedStamp>{status}</SavedStamp> : null;

  // Opened by the pen to write in, so the box takes the focus
  useEffect(() => {
    if (writing) boxRef.current?.focus();
  }, [writing]);

  if (!writing) {
    if (!saved) return stamp;
    return (
      <>
        <section aria-labelledby={headingId} className='paper-aged grid gap-1 rounded-lg border-2 border-poster-brown/60 px-3 py-2 text-poster-ink shadow-paper' data-notes-card=''>
          <h3 id={headingId} className='font-travel text-base uppercase tracking-wide text-poster-brown'>
            Notes
          </h3>
          <p className='whitespace-pre-line break-words text-sm'>{saved}</p>
        </section>
        {stamp}
      </>
    );
  }

  const next = cleanNote(draft);
  const changed = (next || '') !== saved;

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setStatus(null);
    try {
      await onSave(next);
      setDraft(next || '');
      setStatus(next ? 'Note saved' : 'Note cleared');
      onSaved?.();
    } catch (err) {
      setError(err.friendlyMessage || 'The note could not be saved.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <form id={formId} onSubmit={save} className='grid gap-2' aria-busy={saving ? 'true' : undefined} data-notes-form=''>
        <FormField id={`notes-field-${code}`} label='Notes' error={error || undefined} hint='A plan or a reminder, up to 1,000 characters.'>
          <TextAreaInput
            refProp={boxRef}
            value={draft}
            onChange={(e) => {
              setDraft(e.target.value);
              setStatus(null);
            }}
            rows={2}
            maxLength={NOTES_MAX}
            placeholder='I want to visit here…'
          />
        </FormField>
        <div className='grid justify-items-end phone:justify-items-stretch'>
          <MapActionButton type='submit' quiet busy={saving} disabled={!changed}>
            {saving ? <SavingSpinner saving /> : null}
            Save note
          </MapActionButton>
        </div>
      </form>
      {stamp}
    </>
  );
}

export default CountryNotes;
