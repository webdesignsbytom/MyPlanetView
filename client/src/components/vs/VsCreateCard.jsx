import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
// Api
import { createVsGroup } from '@/api/vsApi';
// Hooks
import useCountableMaps from '@/hooks/useCountableMaps';
// Constants
import { vsPath } from '@/utils/constants/routes';
// Components
import BoardingPass from '@/components/auth/BoardingPass';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { VS_DEFAULT_TITLE, VS_LIMITS } from '@/utils/vs/vsRules';
import { VS_START } from '@/utils/vs/vsWords';

/**
 * Starting a comparison (26 Nov 2026): a title and the map that counts for you, then it opens
 * with its link to send. On the site's boarding pass since 21 Dec 2026, as the challenges page's
 * (words utils/vs/vsWords.js VS_START). `locked`: an unverified email address can't start one yet.
 */
function VsCreateCard({ locked = false }) {
  const navigate = useNavigate();
  const maps = useCountableMaps();
  const [title, setTitle] = useState('');
  const [mapId, setMapId] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const chosen = mapId || maps.options[0]?.value || '';

  const start = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const { group } = await createVsGroup({ title: title.trim() || VS_DEFAULT_TITLE, mapId: chosen });
      navigate(vsPath(group.id));
    } catch (err) {
      setError(err.friendlyMessage || 'The comparison couldn’t be started.');
      setBusy(false);
    }
  };

  return (
    // The site's boarding pass, as the challenges page's start form (21 Dec 2026, the user's wish:
    // "this page needs its containers updated as well to match the style")
    <section aria-labelledby='vs-create-heading' data-vs-start=''>
      <BoardingPass
        kicker={VS_START.kicker}
        title={VS_START.title}
        headingId='vs-create-heading'
        headingLevel={2}
        subtitle={VS_START.subtitle}
        route={VS_START.route}
        stub={VS_START.stub}
        stamp={VS_START.stamp}
        widthClassName=''
      >
        {locked ? (
          <p className='text-sm'>Verify your email address to start one.</p>
        ) : (
          <form className='grid gap-3' onSubmit={start} noValidate>
            <FormField id='vs-new-title' label='Title' align='start'>
              <TextInput value={title} onChange={(e) => setTitle(e.target.value)} maxLength={VS_LIMITS.title} placeholder={VS_DEFAULT_TITLE} autoComplete='off' />
            </FormField>
            <FormField id='vs-new-map' label='The map that counts for you' hint='One you own or edit. You can change it later.' align='start'>
              <PlainOptionSelect value={chosen} onChange={(e) => setMapId(e.target.value)} options={maps.options} placeholder='Choose a map' />
            </FormField>
            <InlineAlert>{error || maps.error}</InlineAlert>
            <div className='grid justify-items-end'>
              <Button type='submit' busy={busy} disabled={maps.loading || !chosen}>
                Start the comparison
              </Button>
            </div>
          </form>
        )}
      </BoardingPass>
    </section>
  );
}

export default VsCreateCard;
