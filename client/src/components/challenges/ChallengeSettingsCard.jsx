import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
// Api
import { deleteChallenge, finishChallenge, updateChallenge } from '@/api/challengesApi';
import { challengesChanged } from '@/hooks/useMyChallenges';
import useViewerDistanceUnit from '@/hooks/useViewerDistanceUnit';
// Constants
import { CHALLENGES_PAGE_URL } from '@/utils/constants/routes';
// Components
import BoardingPass from '@/components/auth/BoardingPass';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import ChallengeFields from './ChallengeFields';
// Utils
import { challengeBodyFrom, challengeFormFrom } from '@/utils/challenges/challengeForm';
import { CHANGE_CHALLENGE, challengeName } from '@/utils/challenges/challengeWords';

// The starter's changes, on the site's boarding pass (19 Dec 2026, the user's wish): the title,
// the dates and the target (what it counts stays), and deleting it, which takes everyone out
// with it. "Edit the challenge" (the user's word), its delete button named for it ("Delete Sdacs")
// and on the save button's row, at its other end (the user: "its weird on a row on its own");
// pressed, the question whether to delete it takes that row's place. An all-time challenge also
// has "Finish the challenge" (docs/history/HISTORY.md job 23), which fixes its results; a list's things
// change only until someone has ticked one.

function ChallengeSettingsCard({ challenge, onChanged }) {
  const navigate = useNavigate();
  const unit = useViewerDistanceUnit();
  const [form, setForm] = useState(() => challengeFormFrom(challenge, { unit }));
  // A list's things change until someone has ticked one off
  const thingsLocked = (challenge.items ?? []).some((item) => item.doneCount > 0) || (challenge.proofs ?? []).length > 0;
  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(null);
  const [error, setError] = useState(null);
  const [saved, setSaved] = useState('');
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [confirmingFinish, setConfirmingFinish] = useState(false);
  const name = challengeName(challenge.title);

  const change = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    setErrors((prev) => ({ ...prev, [field]: undefined }));
    setSaved('');
  };

  const submit = async (e) => {
    e.preventDefault();
    setError(null);
    const parsed = challengeBodyFrom(form, { existing: challenge, unit, thingsChangeable: !thingsLocked });
    setErrors(parsed.ok ? {} : parsed.errors);
    if (!parsed.ok) return;
    // Only what changed is sent: saved untouched, there's nothing to send (the server refuses
    // a change naming nothing), and nothing to lose either
    if (!Object.keys(parsed.body).length) return setSaved('Saved.');
    setBusy('save');
    try {
      const { challenge: updated } = await updateChallenge(challenge.id, parsed.body);
      onChanged(updated);
      challengesChanged();
      setSaved('Saved.');
    } catch (err) {
      setError(err.friendlyMessage || 'The changes couldn’t be saved.');
    } finally {
      setBusy(null);
    }
  };

  const finish = async () => {
    setBusy('finish');
    setError(null);
    try {
      const { challenge: updated } = await finishChallenge(challenge.id);
      onChanged(updated);
      challengesChanged();
      setConfirmingFinish(false);
    } catch (err) {
      setError(err.friendlyMessage || 'The challenge couldn’t be finished.');
    } finally {
      setBusy(null);
    }
  };

  const remove = async () => {
    setBusy('delete');
    setError(null);
    try {
      await deleteChallenge(challenge.id);
      // Off the challenges page's kept list before it opens
      challengesChanged(challenge.id);
      navigate(CHALLENGES_PAGE_URL);
    } catch (err) {
      setError(err.friendlyMessage || 'The challenge couldn’t be deleted.');
      setBusy(null);
    }
  };

  return (
    // The site's boarding pass, as "Start a challenge" (19 Dec 2026, the user's wish)
    <section aria-labelledby='challenge-settings-heading' data-challenge-settings=''>
      <BoardingPass
        kicker={CHANGE_CHALLENGE.kicker}
        title={CHANGE_CHALLENGE.title}
        headingId='challenge-settings-heading'
        headingLevel={2}
        subtitle={CHANGE_CHALLENGE.subtitle}
        stub={CHANGE_CHALLENGE.stub}
        stamp={CHANGE_CHALLENGE.stamp}
        widthClassName=''
      >
        <div className='grid gap-6'>
          <form className='grid gap-3' onSubmit={submit} noValidate>
            <ChallengeFields idPrefix='edit-challenge' form={form} errors={errors} onChange={change} existing={challenge} unit={unit} thingsLocked={thingsLocked} />
            <InlineAlert>{error}</InlineAlert>
            <InlineAlert tone='good'>{saved}</InlineAlert>
            {challenge.allTime ? (
              confirmingFinish ? (
                <div className='grid gap-2 rounded-lg border px-3 py-2 text-sm' data-challenge-finish-question=''>
                  <p>Finish “{name}” now? Its results are fixed as they stand, and the winner gets their medal.</p>
                  <div className='grid grid-row gap-2'>
                    <Button busy={busy === 'finish'} onClick={finish}>
                      Finish it
                    </Button>
                    <Button quiet onClick={() => setConfirmingFinish(false)}>
                      Not yet
                    </Button>
                  </div>
                </div>
              ) : (
                <Button quiet className='justify-self-start' onClick={() => setConfirmingFinish(true)}>
                  Finish the challenge
                </Button>
              )
            ) : null}
            {confirmingDelete ? (
              <div className='grid gap-2 rounded-lg border px-3 py-2 text-sm tone-danger' data-challenge-delete-question=''>
                <p>Delete “{name}” for everyone in it? It can’t be undone.</p>
                <div className='grid grid-row gap-2'>
                  <Button danger busy={busy === 'delete'} onClick={remove}>
                    Delete it
                  </Button>
                  <Button quiet onClick={() => setConfirmingDelete(false)}>
                    Keep it
                  </Button>
                </div>
              </div>
            ) : (
              // Delete at one end, save at the other; on a phone each the whole width, save over delete
              <div className='grid gap-3 sm:grid-cols-[auto_minmax(0,1fr)_auto] sm:items-center' data-challenge-settings-buttons=''>
                <Button danger className='order-2 sm:order-none sm:justify-self-start' onClick={() => setConfirmingDelete(true)}>
                  Delete {name}
                </Button>
                <span aria-hidden='true' className='hidden sm:block' />
                <Button type='submit' className='order-1 sm:order-none sm:justify-self-end' busy={busy === 'save'}>
                  Save changes
                </Button>
              </div>
            )}
          </form>
        </div>
      </BoardingPass>
    </section>
  );
}

export default ChallengeSettingsCard;
