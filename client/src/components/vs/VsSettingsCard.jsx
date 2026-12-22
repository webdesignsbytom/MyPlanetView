import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
// Api
import { deleteVsGroup, renameVsGroup } from '@/api/vsApi';
// Constants
import { VS_PAGE_URL } from '@/utils/constants/routes';
// Components
import BoardingPass from '@/components/auth/BoardingPass';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
// Utils
import { VS_LIMITS } from '@/utils/vs/vsRules';
import { EDIT_VS } from '@/utils/vs/vsWords';

/**
 * The starter's changes (26 Nov 2026): the title, and deleting it, which takes everyone out with
 * it. On the site's boarding pass, as a challenge's "Edit the challenge" (21 Dec 2026, the user's
 * wish: "now this page need style updates"): delete at one end and save at the other, each the whole
 * width on a phone, save over delete; deleting asks first in that row's place.
 */
function VsSettingsCard({ group, onChanged }) {
  const navigate = useNavigate();
  const [title, setTitle] = useState(group.title);
  const [busy, setBusy] = useState(null);
  const [error, setError] = useState(null);
  const [saved, setSaved] = useState('');
  const [confirming, setConfirming] = useState(false);

  const save = async (e) => {
    e.preventDefault();
    setBusy('save');
    setError(null);
    setSaved('');
    try {
      const { group: updated } = await renameVsGroup(group.id, title);
      onChanged(updated);
      setSaved('Saved.');
    } catch (err) {
      setError(err.friendlyMessage || 'The title couldn’t be saved.');
    } finally {
      setBusy(null);
    }
  };
  const remove = async () => {
    setBusy('delete');
    setError(null);
    try {
      await deleteVsGroup(group.id);
      navigate(VS_PAGE_URL);
    } catch (err) {
      setError(err.friendlyMessage || 'The comparison couldn’t be deleted.');
      setBusy(null);
    }
  };

  return (
    <section aria-labelledby='vs-settings-heading' data-vs-settings=''>
      <BoardingPass
        kicker={EDIT_VS.kicker}
        title={EDIT_VS.title}
        headingId='vs-settings-heading'
        headingLevel={2}
        subtitle={EDIT_VS.subtitle}
        stub={EDIT_VS.stub}
        stamp={EDIT_VS.stamp}
        widthClassName=''
      >
        <form className='grid gap-3' onSubmit={save} noValidate>
          <FormField id='vs-title' label='Title' align='start'>
            <TextInput value={title} onChange={(e) => setTitle(e.target.value)} maxLength={VS_LIMITS.title} />
          </FormField>
          <InlineAlert>{error}</InlineAlert>
          <InlineAlert tone='good'>{saved}</InlineAlert>
          {confirming ? (
            <div className='grid gap-2 rounded-lg border px-3 py-2 text-sm tone-danger' data-vs-delete-question=''>
              <p>Delete “{group.title}” for everyone in it? It can’t be undone. Nobody’s maps change.</p>
              <div className='grid grid-row gap-2'>
                <Button danger busy={busy === 'delete'} onClick={remove}>
                  Delete it
                </Button>
                <Button quiet onClick={() => setConfirming(false)}>
                  Keep it
                </Button>
              </div>
            </div>
          ) : (
            <div className='grid gap-3 sm:grid-cols-[auto_minmax(0,1fr)_auto] sm:items-center' data-vs-settings-buttons=''>
              <Button danger className='order-2 sm:order-none sm:justify-self-start' onClick={() => setConfirming(true)}>
                Delete the comparison
              </Button>
              <span aria-hidden='true' className='hidden sm:block' />
              <Button type='submit' className='order-1 sm:order-none sm:justify-self-end' busy={busy === 'save'} disabled={!title.trim()}>
                Save changes
              </Button>
            </div>
          )}
        </form>
      </BoardingPass>
    </section>
  );
}

export default VsSettingsCard;
