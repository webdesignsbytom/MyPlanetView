import React, { useId, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
// Api
import { addChallengeProof } from '@/api/challengesApi';
// Hooks
import useBucketTickMap from '@/hooks/useBucketTickMap';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { UpgradeMapContext, upgradeMapOf } from '@/hooks/useUpgradeDialog';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import MomentPhotoPicker from '@/components/moments/MomentPhotoPicker';
import PhotoUploader from '@/components/photos/PhotoUploader';
// Utils
import { CHALLENGE_LIMITS, proofPhotoDates } from '@/utils/challenges/challengeRules';
import { PROOF_WORDS, challengeName } from '@/utils/challenges/challengeWords';
import { trackChallengeProof } from '@/utils/analytics/siteActions';

/**
 * Adding a result, or ticking a list's thing off, with its photo as proof (docs/history/HISTORY.md job 23,
 * the user's wish: "they should have to have a photo as proof on their map they can link to"):
 * one photo from the map that counts for you (its albums, or one uploaded there and then, as a
 * moment's form adds them), a result's number, and a few words. It says everyone in the
 * challenge sees the photo, never where it was taken. `thing`: the list's thing it ticks (a
 * CHECKLIST), else it's a result (OWN_RESULTS). `onSaved(challenge)` hears the board as it now
 * is.
 */
function ChallengeProofDialog({ challenge, thing = null, mapId, onSaved, onClose }) {
  const uid = useId();
  const [chosen, setChosen] = useState([]);
  const [amount, setAmount] = useState('1');
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const { map } = useBucketTickMap(mapId);
  const isOwner = map?.role === 'OWNER';
  const upgradeMap = useMemo(() => (map ? upgradeMapOf(map, { isOwner, uploadRules: map.uploadRules || null }) : null), [map, isOwner]);
  // New photos go up to the map that counts, as on the map page (not a map locked by its plan)
  const uploader =
    map?.uploadRules && !map.locked
      ? { mapId, trips: null, uploadRules: map.uploadRules, photoCounts: map.photoCounts || null, videoCounts: map.videoCounts || null, isOwner, onUploaded: () => {} }
      : null;
  const title = thing ? `Tick off: ${thing.title}` : `${PROOF_WORDS.add}: ${challenge.resultName ?? 'result'}`;
  // Only photos that can count: the map that counts and, with dates, those taken in them
  const source = useMemo(() => ({ mapId, ...proofPhotoDates(challenge) }), [mapId, challenge]);

  const submit = async (e) => {
    e.preventDefault();
    setError(null);
    if (!chosen[0]) {
      setError('Choose the photo that shows it.');
      return;
    }
    const number = Number(amount);
    if (!thing && (!Number.isInteger(number) || number < 1 || number > CHALLENGE_LIMITS.amount)) {
      setError(`How many: a whole number from 1 to ${CHALLENGE_LIMITS.amount.toLocaleString('en-GB')}.`);
      return;
    }
    setBusy(true);
    try {
      const body = { photoId: chosen[0].id, note: note.trim() || null, ...(thing ? { itemId: thing.id } : { amount: number }) };
      const { challenge: updated } = await addChallengeProof(challenge.id, body);
      trackChallengeProof(challenge.measure);
      onSaved(updated);
    } catch (err) {
      setError(err.friendlyMessage || 'That couldn’t be added.');
      setBusy(false);
    }
  };

  return createPortal(
    <SplitUkProvider value={Boolean(map?.splitUk)}>
      <UpgradeMapContext.Provider value={upgradeMap}>
        <Modal title={title} onClose={onClose} narrow plainTitle>
          <form className='grid gap-4' onSubmit={submit} noValidate data-challenge-proof-form=''>
            <p className='text-sm opacity-80'>
              For “{challengeName(challenge.title)}”. {PROOF_WORDS.shown}
            </p>
            <MomentPhotoPicker
              idPrefix={`${uid}-photo`}
              source={source}
              chosen={chosen}
              onChange={setChosen}
              max={1}
              photosOnly
              compact
              legend='The photo that shows it'
              fullText='One photo is all it needs. Untick it to choose another.'
              upload={
                uploader ? (
                  <PhotoUploader
                    {...uploader}
                    countryCode=''
                    dropOnly
                    photosOnly
                    maxFiles={chosen.length ? 0 : 1}
                    previews
                    onUploaded={(photo) => {
                      if (photo && photo.kind !== 'VIDEO') setChosen((prev) => (prev.length ? prev : [{ id: photo.id, thumbUrl: photo.thumbUrl }]));
                    }}
                  />
                ) : null
              }
            />
            {thing ? null : (
              <FormField id={`${uid}-amount`} label={PROOF_WORDS.amount} hint={`How many ${challenge.resultName ?? 'of them'} this photo stands for.`} align='start' required>
                <TextInput type='number' inputMode='numeric' min={1} max={CHALLENGE_LIMITS.amount} step={1} value={amount} onChange={(e) => setAmount(e.target.value)} />
              </FormField>
            )}
            <FormField id={`${uid}-note`} label={PROOF_WORDS.note} align='start'>
              <TextInput value={note} maxLength={CHALLENGE_LIMITS.note} onChange={(e) => setNote(e.target.value)} autoComplete='off' />
            </FormField>
            <InlineAlert>{error}</InlineAlert>
            <div className='grid grid-cols-2 gap-2'>
              <Button quiet small onClick={onClose}>
                Cancel
              </Button>
              <Button type='submit' small busy={busy}>
                {thing ? PROOF_WORDS.tick : PROOF_WORDS.add}
              </Button>
            </div>
          </form>
        </Modal>
      </UpgradeMapContext.Provider>
    </SplitUkProvider>,
    document.body,
  );
}

export default ChallengeProofDialog;
