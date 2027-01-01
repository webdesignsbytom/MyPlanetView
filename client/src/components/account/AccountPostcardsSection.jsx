import React, { useCallback, useEffect, useState } from 'react';
// Api
import { deletePostcard, getMyPostcards, resetPostcardLink } from '@/api/postcardsApi';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Components
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import ShareLinkBox from '@/components/common/ShareLinkBox';
import PostageStamp from '@/components/scrapbook/art/PostageStamp';
import { FORM_BUTTONS, PART_NOTE } from './accountParts';
// Icons
import { FaStamp } from 'react-icons/fa';
// Utils
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { postcardLink, postcardTitle, sentOnWords } from '@/utils/postcards/postcardRules';
import { postcardShare } from '@/utils/sharing/shareLinks';
import { sceneForPlace } from '@/utils/scrapbook/stampScenes';

const titleOf = (card) => postcardTitle(COUNTRY_BY_CODE[card.countryCode]?.name ?? card.countryCode, card.kind === 'LANDMARK' ? card.landmark?.name : null);

// One card sent, as a small ticket (20 Dec 2026, the account page in the site's style): what it is
// beside a postage stamp, its link (a copy icon inside its field, then Share and Open it), and a new link or deleting it under a dashed line, each asked
// first
function PostcardRow({ card, locked, onChanged, onDeleted }) {
  const [asking, setAsking] = useState(null); // 'reset' | 'delete'
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [note, setNote] = useState('');
  const name = card.toName ? `your postcard to ${card.toName}` : 'your postcard';

  const run = async (work, done) => {
    setBusy(true);
    setError('');
    setNote('');
    try {
      await work();
      done?.();
    } catch (err) {
      setError(err?.friendlyMessage || 'That didn’t work. Please try again.');
    } finally {
      setBusy(false);
    }
  };
  const relink = () =>
    run(
      async () => onChanged((await resetPostcardLink(card.id)).postcard),
      () => {
        setAsking(null);
        setNote('A new link is ready. The old one no longer works.');
      },
    );
  const remove = () =>
    run(async () => {
      await deletePostcard(card.id);
      onDeleted(card.id);
    });

  return (
    <li
      className='grid min-w-0 gap-3 rounded-xl border border-atlas-gold-muted bg-atlas-raised/50 p-4 shadow-[0_6px_16px_color-mix(in_srgb,var(--atlas-shadow)_35%,transparent)]'
      data-postcard-row={card.id}
    >
      <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
        {/* A decorative postage stamp, its scene and shade picked for the card's country (25 Dec
            2026, the user: "replace any stamps on the site with these"; it was an icon in a dotted
            edge) */}
        <PostageStamp code={card.countryCode} doodle={sceneForPlace(card.countryCode)} className='w-20' style={{ '--turn': '-6deg' }} />
        <p className='grid min-w-0'>
          <span className='break-words font-semibold'>{titleOf(card)}</span>
          <span className={PART_NOTE}>{[card.toName ? `To ${card.toName}` : null, `sent ${sentOnWords(card.sentAt)}`].filter(Boolean).join(' · ')}</span>
        </p>
      </div>
      {/* Its copy icon inside the field (20 Dec 2026, the user's wish: three buttons didn't fit) */}
      <ShareLinkBox
        {...postcardShare({ link: postcardLink(window.location.origin, card.code), name, place: COUNTRY_BY_CODE[card.countryCode]?.name ?? '' })}
      />
      {asking ? (
        <div
          className='grid gap-3 rounded-lg border border-atlas-gold/70 bg-atlas-panel/60 px-4 py-3 text-sm'
          role='group'
          aria-label={asking === 'reset' ? 'Make a new link?' : 'Delete this postcard?'}
        >
          <p>
            {asking === 'reset'
              ? 'Make a new link? Anyone using the old one won’t be able to open the card any more.'
              : 'Delete this postcard? Its link stops working. Anyone who downloaded it keeps their copy.'}
          </p>
          <div className={FORM_BUTTONS}>
            <Button small danger busy={busy} onClick={asking === 'reset' ? relink : remove}>
              {asking === 'reset' ? 'Make a new link' : 'Delete it'}
            </Button>
            <Button small quiet onClick={() => setAsking(null)}>
              Keep it as it is
            </Button>
          </div>
        </div>
      ) : (
        <div className='grid grid-flow-col justify-start gap-3 border-t border-dashed border-atlas-gold-muted/60 pt-3'>
          <Button small quiet disabled={locked} onClick={() => setAsking('reset')} ariaLabel={`New link for ${name}`}>
            New link
          </Button>
          <Button small danger disabled={locked} onClick={() => setAsking('delete')} ariaLabel={`Delete ${name}`}>
            Delete
          </Button>
        </div>
      )}
      <InlineAlert>{error}</InlineAlert>
      {note ? (
        <p role='status' className='text-sm'>
          {note}
        </p>
      ) : null}
    </li>
  );
}

/**
 * The account page's postcards (26 Nov 2026; docs/API.md "Postcards"): every card the person sent,
 * newest first, each with its link to copy, share or open, a new link (the old one stops working)
 * and deleting it. They're sent from a place's ticket on the map ("Send a postcard") and are never
 * part of a map. An unverified address can't change them (the server refuses).
 */
function AccountPostcardsSection() {
  const locked = useMustVerifyEmail();
  const [cards, setCards] = useState(null);
  const [error, setError] = useState('');

  const load = useCallback(() => {
    getMyPostcards()
      .then((reply) => setCards(reply.postcards || []))
      .catch((err) => setError(err?.friendlyMessage || 'Your postcards couldn’t be loaded.'));
  }, []);
  useEffect(load, [load]);

  const changed = (card) => setCards((list) => list.map((c) => (c.id === card.id ? card : c)));
  const deleted = (id) => setCards((list) => list.filter((c) => c.id !== id));

  if (error) return <InlineAlert>{error}</InlineAlert>;
  if (!cards) {
    return <PanelEmptyState busy shape='postcard' icon={<FaStamp />} title='Loading your postcards…' />;
  }
  return (
    <div className='grid gap-4' data-account-postcards={cards.length}>
      {cards.length ? (
        <ul className='grid gap-4'>
          {cards.map((card) => (
            <PostcardRow key={card.id} card={card} locked={locked} onChanged={changed} onDeleted={deleted} />
          ))}
        </ul>
      ) : (
        <p className={PART_NOTE}>
          You haven’t sent a postcard yet. Open a country on your map and press “Send a postcard”: it goes by a link of its own, and isn’t part of your map.
        </p>
      )}
    </div>
  );
}

export default AccountPostcardsSection;
