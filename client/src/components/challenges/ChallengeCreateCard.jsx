import React, { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
// Api
import { createChallenge } from '@/api/challengesApi';
// Hooks
import useCountableMaps from '@/hooks/useCountableMaps';
import useViewerDistanceUnit from '@/hooks/useViewerDistanceUnit';
import { challengesChanged } from '@/hooks/useMyChallenges';
// Constants
import { challengePath } from '@/utils/constants/routes';
// Components
import BoardingPass from '@/components/auth/BoardingPass';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import ChallengeFields from './ChallengeFields';
// Utils
import { challengeBodyFrom, emptyChallengeForm } from '@/utils/challenges/challengeForm';
import { START_CHALLENGE } from '@/utils/challenges/challengeWords';
import { toDateOnly } from '@/utils/functions/dates';

// "Start a challenge", on the site's boarding pass (19 Dec 2026, the user's wish): what kind it
// is and what it counts (docs/history/HISTORY.md job 23: from the maps, your own results or a list to do),
// its dates or all time, and the map that counts for the starter, who's in it from the start.
// Then its page opens, with the link to send friends. `locked`: the email address isn't
// verified yet, so it says so instead.
function ChallengeCreateCard({ locked = false }) {
  const navigate = useNavigate();
  const maps = useCountableMaps();
  const unit = useViewerDistanceUnit();
  // A client-only page: today can be read here
  const today = useMemo(() => toDateOnly(new Date()), []);
  const [form, setForm] = useState(() => emptyChallengeForm(today));
  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const mapId = form.mapId || maps.options[0]?.value || '';

  const change = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    setErrors((prev) => ({ ...prev, [field]: undefined }));
  };

  const submit = async (e) => {
    e.preventDefault();
    setError(null);
    const parsed = challengeBodyFrom({ ...form, mapId }, { unit });
    setErrors(parsed.ok ? {} : parsed.errors);
    if (!parsed.ok) return;
    setBusy(true);
    try {
      const { challenge } = await createChallenge(parsed.body);
      challengesChanged();
      navigate(challengePath(challenge.id));
    } catch (err) {
      setError(err.friendlyMessage || 'The challenge couldn’t be started.');
      setBusy(false);
    }
  };

  return (
    // The site's boarding pass, as the bucket list's add form (19 Dec 2026, the user's wish: "a
    // form like the bucket list")
    <section aria-labelledby='start-challenge-heading' data-challenge-start=''>
      <BoardingPass
        kicker={START_CHALLENGE.kicker}
        title={START_CHALLENGE.title}
        headingId='start-challenge-heading'
        headingLevel={2}
        subtitle={START_CHALLENGE.subtitle}
        route={START_CHALLENGE.route}
        stub={START_CHALLENGE.stub}
        stamp={START_CHALLENGE.stamp}
        widthClassName=''
      >
        {locked ? (
          <p className='text-sm'>Verify your email address to start a challenge. Use the link we emailed you, or send a new one from your account page.</p>
        ) : (
          <form className='grid gap-3' onSubmit={submit} noValidate>
            <ChallengeFields idPrefix='new-challenge' form={{ ...form, mapId }} errors={errors} onChange={change} mapOptions={maps.options} unit={unit} />
            <InlineAlert>{error || maps.error}</InlineAlert>
            <div className='grid justify-items-end'>
              {/* Not before the maps have loaded: the one that counts is chosen from them */}
              <Button type='submit' busy={busy} disabled={maps.loading}>
                Start it
              </Button>
            </div>
          </form>
        )}
      </BoardingPass>
    </section>
  );
}

export default ChallengeCreateCard;
