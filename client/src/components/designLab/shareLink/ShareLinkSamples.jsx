import React, { useId, useState } from 'react';
// Icons
import { FaRegCopy } from 'react-icons/fa';
import { FiCheck, FiChevronDown, FiChevronRight, FiEdit2, FiLink } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import LinedKicker from '@/components/common/LinedKicker';
import ShareDialogHeading from '@/components/shareCard/ShareDialogHeading';
import ShareLinkChoices from '@/components/shareCard/ShareLinkChoices';
import ShareMapPicture from '@/components/sharing/ShareMapPicture';
import TextAreaInput from '@/components/ui/TextAreaInput';
import TextInput from '@/components/ui/TextInput';
import { LabDialogFrame } from '@/components/designLab/shareDialog/labParts';
import { WAY_ICONS, WAY_LINES, SAMPLE_MAP_NAME, sampleLink, useLinkSending } from './linkLabParts';
import { SAMPLE_PICTURE } from '@/components/designLab/shareDialog/shareSample';

// The "Share the link" dialog is Modal's usual width (32rem)
const WIDTH = 'max-w-lg';
const TITLE = 'Share the link';
const INTRO = 'Choose how to send it. You can change the message first.';
const heading = (intro) => (titleId) => <ShareDialogHeading titleId={titleId} title={TITLE} intro={intro} />;
// The site's buttons at their usual size, for buttons drawn by hand
const BUTTON_SIZE = '[--btn-leading:1.5rem] [--btn-pad-x:1rem] [--btn-pad-y:0.5rem] [--btn-size:1.125rem]';

/** As it is now: the dialog drawn by its own parts (ShareCardDialog's `link`), so always the site's. */
export function ShareLinkNowSample() {
  const link = sampleLink();
  return (
    <LabDialogFrame title={TITLE} width={WIDTH} hero={heading(INTRO)} data-lab-share-link='now'>
      <ShareLinkChoices url={link.url} message={link.message} subject={link.subject} contentType={link.contentType} />
    </LabDialogFrame>
  );
}

/**
 * A chat preview: what they'll get, as a message in a chat, the words then the link's card (the
 * map's picture, its name, the site), with "Change the words" to write your own. Then one burgundy
 * button to copy it all, and "Or send it with" over the apps as the site's blue buttons, each with
 * its mark and its name, three to a row.
 */
export function ShareLinkChatSample() {
  const uid = useId();
  const link = sampleLink();
  const send = useLinkSending(link);
  const [editing, setEditing] = useState(false);
  return (
    <LabDialogFrame title={TITLE} width={WIDTH} hero={heading('This is what they’ll get. Change the words if you like.')} data-lab-share-link='chat'>
      <div className='grid gap-2'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-3'>
          <p id={`${uid}-preview`} className='text-sm font-semibold'>
            Your message
          </p>
          <button type='button' onClick={() => setEditing((was) => !was)} aria-expanded={editing} className='grid grid-flow-col items-center gap-1.5 text-sm underline underline-offset-2'>
            <FiEdit2 aria-hidden='true' />
            {editing ? 'Done' : 'Change the words'}
          </button>
        </div>
        {/* A chat bubble, its tail at the bottom right, as a sent message */}
        <div aria-labelledby={`${uid}-preview`} role='group' className='grid gap-3 justify-self-end rounded-2xl rounded-br-sm border border-atlas-gold-muted/70 bg-atlas-deep/70 p-3 shadow-sm sm:max-w-[88%]'>
          {editing ? (
            <TextAreaInput id={`${uid}-words`} aria-label='Your words' value={send.words} onChange={(e) => send.setWords(e.target.value)} rows={3} maxLength={500} />
          ) : (
            <p className='whitespace-pre-wrap'>{send.words || <span className='text-atlas-muted'>No words, just the link</span>}</p>
          )}
          {/* The link's card, as chat apps show it */}
          <div className='grid grid-cols-[5.5rem_minmax(0,1fr)] items-center gap-3 overflow-hidden rounded-lg border border-atlas-gold-muted/50 bg-atlas-panel'>
            <div className='grid self-stretch bg-atlas-deep p-1.5'>
              <ShareMapPicture codes={SAMPLE_PICTURE.codes} />
            </div>
            <div className='grid min-w-0 gap-0.5 py-2 pr-3'>
              <span className='truncate font-semibold'>{SAMPLE_MAP_NAME}</span>
              <span className='truncate text-xs text-atlas-muted'>A travel map on My Planet View</span>
              <span className='truncate text-xs text-atlas-gold underline underline-offset-2'>{link.url}</span>
            </div>
          </div>
        </div>
      </div>
      <button type='button' onClick={() => send.copy('message')} className={`btn-poster grid-row justify-center gap-2 ${BUTTON_SIZE}`}>
        {send.copied === 'message' ? <FiCheck aria-hidden='true' className='self-center' /> : <FaRegCopy aria-hidden='true' className='self-center' />}
        <span>{send.copied === 'message' ? 'Copied' : 'Copy the message and link'}</span>
      </button>
      <div className='grid gap-3'>
        <LinedKicker size='small'>Or send it with</LinedKicker>
        <ul className='grid grid-cols-2 gap-2 sm:grid-cols-3'>
          {send.ways.map(({ id, name, press }) => {
            const Icon = WAY_ICONS[id];
            return (
              <li key={id} className='grid'>
                <button type='button' onClick={press} className={`btn-paper grid-row justify-start gap-2 ${BUTTON_SIZE} [--btn-size:1rem]`}>
                  <Icon aria-hidden='true' className='self-center text-atlas-gold' />
                  <span>{name}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </div>
    </LabDialogFrame>
  );
}

/**
 * Copy first: most people copy the link, so the top is the link in its field and one big
 * burgundy "Copy the link" under it. Then "Or send it with" over the apps as a list, each its mark in
 * a gold ring, its name, what it does and an arrow, two to a row from sm. The words come before the
 * link and are folded away under "Change the message".
 */
export function ShareLinkListSample() {
  const uid = useId();
  const link = sampleLink();
  const send = useLinkSending(link);
  const [wordsOpen, setWordsOpen] = useState(false);
  return (
    <LabDialogFrame title={TITLE} width={WIDTH} hero={heading('Copy it, or send it straight from here.')} data-lab-share-link='list'>
      <div className='grid gap-2'>
        <label htmlFor={`${uid}-link`} className='text-sm font-semibold'>
          Share link
        </label>
        <span className='relative grid'>
          <FiLink aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' />
          <TextInput id={`${uid}-link`} readOnly value={link.url} onFocus={(e) => e.target.select()} className='truncate pl-10!' />
        </span>
        <Button onClick={() => send.copy('link')}>
          {send.copied === 'link' ? <FiCheck aria-hidden='true' className='self-center' /> : <FaRegCopy aria-hidden='true' className='self-center' />}
          <span>{send.copied === 'link' ? 'Copied' : 'Copy the link'}</span>
        </Button>
      </div>
      <div className='grid gap-3'>
        <LinedKicker size='small'>Or send it with</LinedKicker>
        <ul className='grid gap-2 sm:grid-cols-2'>
          {send.ways.map(({ id, name, press }) => {
            const Icon = WAY_ICONS[id];
            return (
              <li key={id} className='grid'>
                <button
                  type='button'
                  onClick={press}
                  className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 rounded-lg border border-atlas-gold-muted/60 bg-atlas-deep/50 px-3 py-2 text-left transition hover:border-atlas-gold hover:bg-atlas-deep'
                >
                  <span aria-hidden='true' className='grid size-9 place-items-center rounded-full border border-atlas-gold text-lg text-atlas-gold'>
                    <Icon />
                  </span>
                  <span className='grid min-w-0'>
                    <span className='truncate font-semibold'>{name}</span>
                    <span className='truncate text-xs text-atlas-muted'>{WAY_LINES[id]}</span>
                  </span>
                  <FiChevronRight aria-hidden='true' className='text-atlas-gold' />
                </button>
              </li>
            );
          })}
        </ul>
      </div>
      <div className='grid gap-2 border-t border-dashed border-atlas-gold-muted/60 pt-3'>
        <button
          type='button'
          aria-expanded={wordsOpen}
          aria-controls={`${uid}-words-part`}
          onClick={() => setWordsOpen((was) => !was)}
          className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 text-left text-sm font-semibold'
        >
          <span>Change the message</span>
          <FiChevronDown aria-hidden='true' className={`text-lg text-atlas-gold transition-transform motion-reduce:transition-none ${wordsOpen ? 'rotate-180' : ''}`} />
        </button>
        <div id={`${uid}-words-part`} hidden={!wordsOpen} className='grid gap-1.5'>
          <label htmlFor={`${uid}-words`} className='text-xs text-atlas-muted'>
            These go before the link in the apps and email above.
          </label>
          <TextAreaInput id={`${uid}-words`} value={send.words} onChange={(e) => send.setWords(e.target.value)} rows={3} maxLength={500} />
        </div>
      </div>
    </LabDialogFrame>
  );
}
