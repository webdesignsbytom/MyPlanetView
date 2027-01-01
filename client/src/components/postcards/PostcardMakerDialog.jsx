import React, { useEffect, useId, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FaEnvelope, FaFont, FaImage, FaPalette, FaPenFancy, FaQuoteLeft } from 'react-icons/fa';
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
import PostcardPartTicket from './PostcardPartTicket';
import ShareLinkBox from '@/components/common/ShareLinkBox';
// Utils
import {
  POSTCARD_DEFAULT_FRONT_FONT,
  POSTCARD_DEFAULT_MESSAGE_FONT,
  POSTCARD_DEFAULT_STYLE,
  POSTCARD_FRONT_FONT_CHOICES,
  POSTCARD_LIMITS,
  POSTCARD_MESSAGE_FONT_CHOICES,
  POSTCARD_STYLE_CHOICES,
  isTicketStyle,
  postcardLink,
} from '@/utils/postcards/postcardRules';
import { postcardShare } from '@/utils/sharing/shareLinks';
import { photoItems } from '@/utils/postcards/postcardPhotoItems';
import { trackKeepsakeMade } from '@/utils/analytics/siteActions';
import { toDateOnly } from '@/utils/functions/dates';

// The preview waits this long after the last key before it's drawn again
const PREVIEW_DELAY_MS = 400;

const firstName = (name) => String(name || '').trim().split(/\s+/)[0] || '';

// The maker's parts, each a folding ticket, in order, with the side of the card each is for
const PARTS = Object.freeze([
  { id: 'photo', name: 'Photo', icon: FaImage, side: 'front' },
  { id: 'style', name: 'Style', icon: FaPalette, side: 'front' },
  { id: 'lettering', name: 'Lettering', icon: FaFont, side: 'front' },
  { id: 'words', name: 'Front words', icon: FaQuoteLeft, side: 'front' },
  { id: 'writing', name: 'Handwriting', icon: FaPenFancy, side: 'back' },
  { id: 'message', name: 'Message', icon: FaEnvelope, side: 'back' },
]);
const labelOf = (choices, value) => choices.find((c) => c.value === value)?.label || '';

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
  // The part open, one at a time (the photo to start with)
  const [openPart, setOpenPart] = useState('photo');
  // A ticket style has its own lettering (ticketPostcard.js): no Lettering part for it
  const parts = isTicketStyle(style) ? PARTS.filter((part) => part.id !== 'lettering') : PARTS;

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
      sentAt: toDateOnly(new Date()),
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
    const refuse = (part, words) => {
      setOpenPart(part);
      setSide(part === 'message' ? 'back' : 'front');
      setError(words);
    };
    if (kind === 'LANDMARK' && !choice.landmarkId) return refuse('photo', 'Choose the photo for the front.');
    if (kind === 'PHOTO' && !picture?.key) return refuse('photo', 'Choose the photo for the front.');
    if (!message.trim()) return refuse('message', 'Write a message on the back of your postcard.');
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
    setOpenPart('photo');
    setMessage('');
    setToName('');
    setPicture(null);
    setOwnLines(null);
    setSide('front');
  };
  const cardName = made?.toName ? `your postcard to ${made.toName}` : 'your postcard';
  // A part pressed: open it, showing the side it's for, or fold it away
  const togglePart = (part) => {
    if (openPart === part.id) return setOpenPart(null);
    setOpenPart(part.id);
    setSide(part.side);
    return undefined;
  };
  // What each ticket says is chosen, under its name
  const trimmedTo = toName.trim();
  const summaries = {
    photo: kind === 'PHOTO' ? (picture ? 'Your own photo' : 'Your own photo: choose one') : choice.landmark?.name || 'Its travel poster',
    style: labelOf(POSTCARD_STYLE_CHOICES, style),
    lettering: labelOf(POSTCARD_FRONT_FONT_CHOICES, frontFont),
    words: frontLines.filter((line) => line.trim()).join(' · ') || 'No words on the front',
    writing: labelOf(POSTCARD_MESSAGE_FONT_CHOICES, messageFont),
    message: message.trim() ? `${trimmedTo ? `To ${trimmedTo}: ` : ''}${message.trim()}` : 'Not written yet',
  };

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
        <form
          onSubmit={send}
          className='grid items-start gap-5 [overflow-anchor:none] lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)] lg:grid-rows-[auto_minmax(0,1fr)]'
          noValidate
          aria-label='New postcard'
        >
          {/* The card as it will look: first on a phone, on the right from lg */}
          <div className='grid gap-4 lg:col-start-2 lg:row-start-1'>
            <PostcardView card={draft} side={side} onTurn={() => setSide((s) => (s === 'front' ? 'back' : 'front'))} />
          </div>
          {/* Its parts as folding tickets (22 Dec 2026, the user's pick of the design lab's
              "Folding tickets"), each saying what's chosen, one open at a time; opening one shows
              the side it's for */}
          <ul className='grid gap-2 lg:col-start-1 lg:row-span-2 lg:row-start-1' aria-label='The postcard’s parts' data-postcard-parts=''>
            {parts.map((part) => (
              <PostcardPartTicket
                key={part.id}
                id={part.id}
                name={part.name}
                icon={part.icon}
                summary={summaries[part.id]}
                open={openPart === part.id}
                onToggle={() => togglePart(part)}
              >
                {part.id === 'photo' ? (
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
                ) : null}
                {part.id === 'style' ? <PostcardStylePicker value={style} onChange={setStyle} disabled={busy} /> : null}
                {part.id === 'lettering' ? (
                  <PostcardFontPicker group='front' value={frontFont} onChange={(v) => { setFrontFont(v); setSide('front'); }} disabled={busy} />
                ) : null}
                {part.id === 'words' ? (
                  <PostcardFrontText lines={frontLines} place={placeName} landmark={kind === 'PHOTO' ? '' : choice.landmark?.name} onChange={changeFrontLines} disabled={busy} />
                ) : null}
                {part.id === 'writing' ? (
                  <PostcardFontPicker group='message' value={messageFont} onChange={(v) => { setMessageFont(v); setSide('back'); }} disabled={busy} />
                ) : null}
                {part.id === 'message' ? (
                  <>
                    <div className='grid grid-cols-2 gap-3'>
                      <FormField id={`${uid}-to`} label='To' align='start'>
                        <TextInput value={toName} onChange={(e) => { setToName(e.target.value); setSide('back'); }} maxLength={POSTCARD_LIMITS.toName} placeholder='Gran' />
                      </FormField>
                      <FormField id={`${uid}-from`} label='From' align='start'>
                        <TextInput value={fromName} onChange={(e) => { setFromName(e.target.value); setSide('back'); }} maxLength={POSTCARD_LIMITS.fromName} />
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
                ) : null}
              </PostcardPartTicket>
            ))}
          </ul>
          <div className='grid gap-3 lg:col-start-2 lg:row-start-2'>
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
