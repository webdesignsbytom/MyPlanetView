import React, { useEffect, useId, useState } from 'react';
// Icons
import { FiSend } from 'react-icons/fi';
// Api
import { deleteTripOffer, getTripOffers, sendTripOffer } from '@/api/tripOffersApi';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
// Utils
import { copyContents } from '@/utils/travelCopies/travelCopyWords';
import { OFFER_STATE_WORDS, TRIP_OFFER_STATES } from '@/utils/trips/tripOffers';

/**
 * Sending a copy of a trip to someone who was there (docs/API.md "Sending a trip"; 25 Dec 2026,
 * the user's wish: "They just have to login and press accept and get a copy saved on their
 * account"), for the trip's map's owner and co-owners. Who it's for (the trip's companions as
 * choices, which fill in the name), their email, Send; then who it's gone to, each waiting, saved
 * to their map or not accepted (declining is never told apart), with "Take back" for a waiting one.
 */
function SendTripCopyDialog({ trip, onClose }) {
  const nameId = useId();
  const emailId = useId();
  const [sent, setSent] = useState(null);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const [done, setDone] = useState(null);
  const companions = trip.companions || [];

  useEffect(() => {
    let live = true;
    getTripOffers(trip.id)
      .then((reply) => live && setSent(reply))
      .catch((err) => live && setError(err.friendlyMessage || 'Who it’s been sent to could not be loaded.'));
    return () => {
      live = false;
    };
  }, [trip.id]);

  const send = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    setDone(null);
    try {
      const { offer } = await sendTripOffer(trip.id, { email, name: name.trim() || null });
      setSent((prev) => ({ ...prev, offers: [offer, ...(prev?.offers || []).filter((o) => o.email !== offer.email || o.state !== TRIP_OFFER_STATES.waiting)] }));
      setDone(`Sent to ${offer.email}. They’ll get an email with a link to save it to their map.`);
      setEmail('');
      setName('');
    } catch (err) {
      setError(err.friendlyMessage || 'The trip could not be sent.');
    } finally {
      setBusy(false);
    }
  };

  const takeBack = async (offer) => {
    setError(null);
    try {
      await deleteTripOffer(trip.id, offer.id);
      setSent((prev) => ({ ...prev, offers: prev.offers.filter((o) => o.id !== offer.id) }));
    } catch (err) {
      setError(err.friendlyMessage || 'That could not be changed.');
    }
  };

  const contents = sent ? copyContents({ trips: 1, photos: sent.photos, moments: sent.moments }) : null;

  return (
    <Modal title='Send a copy' onClose={onClose}>
      <div className='grid gap-4' data-send-trip-copy=''>
        <p className='leading-relaxed'>
          Send someone who was there a copy of “{trip.title}” for their own map
          {contents ? `: ${contents}` : ''}. Hidden photos and videos stay here. They sign in, or make a free account, and
          press save.
        </p>

        <form className='grid gap-3' onSubmit={send}>
          {companions.length ? (
            <fieldset className='grid gap-2'>
              <legend className='pb-2 text-sm font-semibold'>Who is it for?</legend>
              <div className='grid grid-cols-[repeat(auto-fill,minmax(8rem,1fr))] gap-2' data-send-trip-companions=''>
                {companions.map((companion) => (
                  <Button key={companion} small quiet={name !== companion} onClick={() => setName(name === companion ? '' : companion)}>
                    {companion}
                  </Button>
                ))}
              </div>
            </fieldset>
          ) : null}
          <FormField id={nameId} label='Their name (for the email)' align='start'>
            <TextInput value={name} onChange={(e) => setName(e.target.value)} maxLength={60} autoComplete='off' data-send-trip-name='' />
          </FormField>
          <FormField id={emailId} label='Their email' required align='start'>
            <TextInput
              type='email'
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoComplete='email'
              inputMode='email'
              data-send-trip-email=''
            />
          </FormField>
          <InlineAlert>{error}</InlineAlert>
          <InlineAlert tone='good'>{done}</InlineAlert>
          <div className='grid gap-2 sm:grid-row sm:justify-end'>
            <Button quiet onClick={onClose}>
              Close
            </Button>
            <Button type='submit' busy={busy} disabled={!email.trim()}>
              <FiSend aria-hidden='true' />
              Send
            </Button>
          </div>
        </form>

        {!sent && !error ? <PanelEmptyState busy shape='row' icon={<FiSend />} title='Loading who it’s been sent to…' /> : null}
        {sent?.offers?.length ? (
          <section className='grid gap-2' aria-labelledby={`${nameId}-sent`}>
            <h3 id={`${nameId}-sent`} className='text-sm font-semibold uppercase tracking-wide'>
              Sent to
            </h3>
            <ul className='grid gap-2' data-send-trip-list=''>
              {sent.offers.map((offer) => (
                <li key={offer.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3' data-send-trip-offer={offer.state}>
                  <span className='grid min-w-0'>
                    <span className='truncate font-medium'>{offer.name ? `${offer.name} (${offer.email})` : offer.email}</span>
                    <span className='text-sm opacity-80'>{OFFER_STATE_WORDS[offer.state]}</span>
                  </span>
                  {offer.state === TRIP_OFFER_STATES.waiting ? (
                    <Button small quiet onClick={() => takeBack(offer)} ariaLabel={`Take back the copy sent to ${offer.email}`}>
                      Take back
                    </Button>
                  ) : null}
                </li>
              ))}
            </ul>
          </section>
        ) : null}
      </div>
    </Modal>
  );
}

export default SendTripCopyDialog;
