import React, { useEffect, useId, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
// Api
import { getMyPostcards, sendPostcard } from '@/api/postcardsApi';
// Hooks
import { useAuth } from '@/auth/AuthContext';
import useLandmarks from '@/hooks/useLandmarks';
import useUpgradeDialog from '@/hooks/useUpgradeDialog';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PostcardPictureFields from './PostcardPictureFields';
import PostcardStylePicker from './PostcardStylePicker';
import PostcardFontPicker from './PostcardFontPicker';
import PostcardFrontText from './PostcardFrontText';
import PostcardView from './PostcardView';
import ShareLinkBox from '@/components/common/ShareLinkBox';
// Utils
import { POSTCARD_DEFAULT_FRONT_FONT, POSTCARD_DEFAULT_MESSAGE_FONT, POSTCARD_DEFAULT_STYLE, POSTCARD_LIMITS, postcardLink } from '@/utils/postcards/postcardRules';
import { postcardShare } from '@/utils/sharing/shareLinks';
import { photoItems } from '@/utils/postcards/postcardPhotoItems';
import { trackKeepsakeMade } from '@/utils/analytics/siteActions';

// The preview waits this long after the last key before it's drawn again
const PREVIEW_DELAY_MS = 400;

const firstName = (name) => String(name || '').trim().split(/\s+/)[0] || '';

/** `value`, once it has stopped changing for `ms`. */
function useSettled(value, ms) {
  const [settled, setSettled] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setSettled(value), ms);
    return () => clearTimeout(timer);
  }, [value, ms]);
  return settled;
}

/**
 * "Send a postcard" (26 Nov 2026, the user's wish: "while you're on a trip you can send a post
 * card. With a message, selection of images, and a selection of styles. Or upload your own photo.
 * Cool stamps and address area. You send them with a share link. They are not part of the map";
 * docs/API.md "Postcards"). From a place's ticket (`countryCode`, `placeName`): the photo across
 * the front (PostcardPictureFields: a city's or the wilderness's on every plan, a landmark's or
 * your own on a paid one, `paidCards` from the server; the first city photo, else wilderness, to
 * start with), the style, the message, who it's to and from, and the card itself as it will
 * look, turned over to see the back. Sending makes its link (ShareLinkBox). Nothing of it goes
 * on the map. Portalled, so it sits over the whole page.
 */
function PostcardMakerDialog({ countryCode, placeName, photoFilters = null, onClose }) {
  const uid = useId();
  const { user } = useAuth();
  const { landmarks } = useLandmarks(countryCode);
  // What the sender's plan gives: null until the server says (the paid tabs wait meanwhile)
  const [paidCards, setPaidCards] = useState(null);
  // What's on the front: `{ kind, landmarkId, landmark }` (a country's card with no landmark is
  // the place's poster); `picked` once the sender has chosen, so the first photo isn't put back
  const [choice, setChoice] = useState({ kind: 'COUNTRY', landmarkId: null, landmark: null, picked: false });
  const [picture, setPicture] = useState(null);
  const [style, setStyle] = useState(POSTCARD_DEFAULT_STYLE);
  const [frontFont, setFrontFont] = useState(POSTCARD_DEFAULT_FRONT_FONT);
  const [messageFont, setMessageFont] = useState(POSTCARD_DEFAULT_MESSAGE_FONT);
  // The front's three rows once the sender has changed them; until then the place's own
  const [ownLines, setOwnLines] = useState(null);
  const [message, setMessage] = useState('');
  const [toName, setToName] = useState('');
  const [fromName, setFromName] = useState(() => firstName(user?.name));
  const [side, setSide] = useState('front');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  // A front the sender's plan doesn't give: the upgrade dialog (the account's own limit)
  const upgrade = useUpgradeDialog();
  const [made, setMade] = useState(null);

  useEffect(() => {
    let alive = true;
    getMyPostcards()
      .then((mine) => alive && setPaidCards(Boolean(mine.paidCards)))
      .catch(() => alive && setPaidCards(false));
    return () => {
      alive = false;
    };
  }, []);

  const items = useMemo(() => photoItems(landmarks, countryCode), [landmarks, countryCode]);
  // The first city photo (else the wilderness's) to start with, once the place's are here
  useEffect(() => {
    if (choice.picked || choice.landmarkId) return;
    const first = items.find((item) => item.group === 'c') || items.find((item) => item.group === 'w');
    if (first) setChoice({ kind: 'COUNTRY', landmarkId: first.landmark.id, landmark: first.landmark, picked: false });
  }, [items, choice.picked, choice.landmarkId]);
  const { kind } = choice;
  const landmarkName = kind === 'PHOTO' ? '' : choice.landmark?.name || '';
  const frontLines = ownLines ?? ['Greetings from', placeName, landmarkName];
  const changeFrontLines = (next) => {
    setOwnLines(next);
    setSide('front');
  };
  // Each its own value, so a settled one stays the same between renders
  const words = {
    message: useSettled(message, PREVIEW_DELAY_MS),
    toName: useSettled(toName, PREVIEW_DELAY_MS),
    fromName: useSettled(fromName, PREVIEW_DELAY_MS),
  };
  const draft = useMemo(
    () => ({
      kind,
      countryCode,
      landmark: kind === 'PHOTO' ? null : choice.landmark,
      pictureUrl: kind === 'PHOTO' ? picture?.previewUrl || null : null,
      style,
      frontFont,
      messageFont,
      frontLines: ownLines ?? [],
      message: words.message.trim() || 'Your message goes here.',
      toName: words.toName.trim() || null,
      fromName: words.fromName.trim() || null,
      sentAt: new Date().toISOString().slice(0, 10),
    }),
    [kind, countryCode, choice.landmark, picture, style, frontFont, messageFont, ownLines, words.message, words.toName, words.fromName],
  );

  const choose = (next) => {
    setChoice({ ...next, picked: true });
    setError('');
  };
  const choosePicture = (sent) => {
    setPicture(sent);
    setChoice({ kind: 'PHOTO', landmarkId: null, landmark: null, picked: true });
    setError('');
  };
  const send = async (e) => {
    e.preventDefault();
    if (kind === 'LANDMARK' && !choice.landmarkId) return setError('Choose the photo for the front.');
    if (kind === 'PHOTO' && !picture?.key) return setError('Choose the photo for the front.');
    if (!message.trim()) return setError('Write a message on the back of your postcard.');
    setBusy(true);
    setError('');
    try {
      const { postcard } = await sendPostcard({
        kind,
        countryCode,
        landmarkId: kind !== 'PHOTO' && choice.landmarkId ? choice.landmarkId : undefined,
        pictureKey: kind === 'PHOTO' ? picture.key : undefined,
        style,
        frontFont,
        messageFont,
        frontLines: ownLines ?? undefined,
        message,
        toName: toName.trim() || undefined,
        fromName: fromName.trim() || undefined,
      });
      setMade(postcard);
      trackKeepsakeMade('postcard');
    } catch (err) {
      upgrade.fromError(err, { account: true });
      setError(err?.friendlyMessage || 'The postcard couldn’t be sent.');
    } finally {
      setBusy(false);
    }
    return undefined;
  };
  const again = () => {
    setMade(null);
    setMessage('');
    setToName('');
    setPicture(null);
    setOwnLines(null);
    setSide('front');
  };
  const cardName = made?.toName ? `your postcard to ${made.toName}` : 'your postcard';

  return createPortal(
    <Modal wide title={`Send a postcard from ${placeName}`} onClose={onClose}>
      {made ? (
        <div className='grid gap-4' data-postcard-made={made.code}>
          <p role='status' className='font-semibold'>
            Your postcard is ready. Send its link to {made.toName || 'whoever it’s for'}: they’ll see the card, turn it over and can keep it forever.
          </p>
          <PostcardView card={made} />
          <ShareLinkBox {...postcardShare({ link: postcardLink(window.location.origin, made.code), name: cardName, place: placeName })} />
          <p className='text-sm'>It isn’t part of your map. Your postcards are listed on your account page, where you can give one a new link or delete it.</p>
          <div className='grid gap-2 sm:grid-cols-2'>
            <Button quiet onClick={again}>
              Send another
            </Button>
            <Button onClick={onClose}>Done</Button>
          </div>
        </div>
      ) : (
        // No scroll anchoring: on a phone, with the message box focused, Chrome held it as the
        // anchor after the dialog was scrolled down to the card, and the next restyle (a button's
        // hover) scrolled back to it, so a press on "Turn it over" landed in the message (every
        // photo tile and the card keep their shape, so nothing here needs anchoring)
        <form onSubmit={send} className='grid gap-5 [overflow-anchor:none] lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)] lg:items-start' noValidate aria-label='New postcard'>
          <div className='grid gap-5'>
            <PostcardPictureFields
              items={items}
              choice={choice}
              onChoose={choose}
              picture={kind === 'PHOTO' ? picture : null}
              onPicture={choosePicture}
              paidCards={paidCards}
              photoFilters={photoFilters}
              disabled={busy}
            />
            <PostcardStylePicker value={style} onChange={setStyle} disabled={busy} />
            <PostcardFontPicker group='front' value={frontFont} onChange={(v) => { setFrontFont(v); setSide('front'); }} disabled={busy} />
            <PostcardFontPicker group='message' value={messageFont} onChange={(v) => { setMessageFont(v); setSide('back'); }} disabled={busy} />
          </div>
          <div className='grid gap-4'>
            <PostcardView card={draft} side={side} onTurn={() => setSide((s) => (s === 'front' ? 'back' : 'front'))} />
            {/* The words of the side showing: the front's, or the back's (who it's to and from, the message) */}
            {side === 'front' ? (
              <PostcardFrontText lines={frontLines} place={placeName} landmark={kind === 'PHOTO' ? '' : choice.landmark?.name} onChange={changeFrontLines} disabled={busy} />
            ) : (
              <>
                <div className='grid gap-4 sm:grid-cols-2'>
                  <FormField id={`${uid}-to`} label='To' align='start'>
                    <TextInput value={toName} onChange={(e) => setToName(e.target.value)} maxLength={POSTCARD_LIMITS.toName} placeholder='Gran' />
                  </FormField>
                  <FormField id={`${uid}-from`} label='From' align='start'>
                    <TextInput value={fromName} onChange={(e) => setFromName(e.target.value)} maxLength={POSTCARD_LIMITS.fromName} />
                  </FormField>
                </div>
                <p className='text-xs'>The address lines are only for show: just a name, never an address. Whoever has the link can see the card.</p>
                <FormField id={`${uid}-message`} label='Your message' align='start'>
                  <TextAreaInput
                    value={message}
                    onChange={(e) => {
                      setMessage(e.target.value);
                      setSide('back');
                    }}
                    maxLength={POSTCARD_LIMITS.message}
                    rows={5}
                    placeholder='Wish you were here!'
                  />
                </FormField>
                <p className='text-xs' aria-live='polite' data-postcard-count={message.length}>
                  {message.length} of {POSTCARD_LIMITS.message} characters
                </p>
              </>
            )}
            <InlineAlert>{error}</InlineAlert>
            <div className='grid gap-2 sm:grid-cols-2'>
              <Button quiet onClick={onClose}>
                Cancel
              </Button>
              <Button type='submit' busy={busy}>
                Send the postcard
              </Button>
            </div>
          </div>
        </form>
      )}
    </Modal>,
    document.body,
  );
}

export default PostcardMakerDialog;
