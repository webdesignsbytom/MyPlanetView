import React, { useEffect, useId, useMemo, useState } from 'react';
// Icons
import { FaCamera, FaCheck, FaChevronDown, FaCity, FaEnvelope, FaFont, FaImage, FaLandmark, FaMountain, FaPalette, FaPenFancy, FaQuoteLeft } from 'react-icons/fa';
// Styles: the slim tickets
import '@/styles/stubTicket.css';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
import useLandmarkPhotos from '@/hooks/useLandmarkPhotos';
// Components
import Button from '@/components/common/Button';
import CloseStamp from '@/components/common/CloseStamp';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PostcardView from '@/components/postcards/PostcardView';
// Utils
import { FRONT_FACES, MESSAGE_FACES, paletteFor } from '@/utils/postcards/drawPostcard';
import {
  POSTCARD_FRONT_FONT_CHOICES,
  POSTCARD_FRONT_PRESETS,
  POSTCARD_LIMITS,
  POSTCARD_MESSAGE_FONT_CHOICES,
  POSTCARD_PHOTO_TABS,
  POSTCARD_STYLE_CHOICES,
} from '@/utils/postcards/postcardRules';
import { photoItems } from '@/utils/postcards/postcardPhotoItems';
import { landmarkPhotoInfo } from '@/utils/map/landmarkPhotoInfo';
import { PHOTO_CHOSEN_RING, PHOTO_FRAME } from '@/utils/photos/photoTile';

// The place of the user's picture: a postcard from Russia
const CODE = 'RU';
const PLACE = 'Russia';
const NOTHING = () => {};
const TAB_ICONS = { c: FaCity, w: FaMountain, l: FaLandmark, own: FaCamera };

// A choice button, as the site's: the blue secondary one, the chosen one burgundy
const choice = (on) =>
  `${on ? 'btn-poster' : 'btn-paper'} grid grid-flow-col items-center justify-center gap-1.5 text-center [--btn-leading:1.2rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.375rem] [--btn-size:0.95rem]`;

// The canvas faces' look, for a lettering's or handwriting's sample (PostcardFontPicker's)
const faceStyle = (face) => ({
  fontFamily: face.family,
  fontWeight: face.weight.replace('italic', '').trim() || undefined,
  fontStyle: face.weight.includes('italic') ? 'italic' : undefined,
});

/** `value`, once it has stopped changing for `ms` (the maker's, so typing doesn't redraw each key). */
function useSettled(value, ms = 400) {
  const [settled, setSettled] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setSettled(value), ms);
    return () => clearTimeout(timer);
  }, [value, ms]);
  return settled;
}

/** The maker's choices for one sample, and the card they draw (the maker's own draft's shape). */
function useDraft() {
  const { landmarks } = useLandmarks(CODE);
  const items = useMemo(() => photoItems(landmarks, CODE), [landmarks]);
  const [tab, setTab] = useState('c');
  const [picked, setPicked] = useState(null);
  const [style, setStyle] = useState('classic');
  const [frontFont, setFrontFont] = useState('block');
  const [messageFont, setMessageFont] = useState('script');
  const [ownLines, setOwnLines] = useState(null);
  const [side, setSide] = useState('front');
  const [toName, setToName] = useState('Gran');
  const [fromName, setFromName] = useState('Charlie');
  const [message, setMessage] = useState('The river was frozen and the palaces looked like cake. Wish you were here!');
  const first = items.find((item) => item.group === 'c') || items.find((item) => item.group === 'w') || items[0] || null;
  const item = picked || first;
  const landmark = item?.landmark || null;
  const lines = ownLines ?? ['Greetings from', PLACE, landmark?.name || ''];
  const settled = { message: useSettled(message), toName: useSettled(toName), fromName: useSettled(fromName), lines: useSettled(ownLines) };
  const card = useMemo(
    () => ({
      kind: item?.group === 'l' ? 'LANDMARK' : 'COUNTRY',
      countryCode: CODE,
      landmark,
      pictureUrl: null,
      style,
      frontFont,
      messageFont,
      frontLines: settled.lines ?? [],
      message: settled.message.trim() || 'Your message goes here.',
      toName: settled.toName.trim() || null,
      fromName: settled.fromName.trim() || null,
      sentAt: '2026-12-22',
    }),
    [item, landmark, style, frontFont, messageFont, settled.lines, settled.message, settled.toName, settled.fromName],
  );
  const front = (fn) => (value) => {
    fn(value);
    setSide('front');
  };
  const back = (fn) => (value) => {
    fn(value);
    setSide('back');
  };
  return {
    items,
    tab,
    setTab,
    item,
    pick: front(setPicked),
    style,
    setStyle: front(setStyle),
    frontFont,
    setFrontFont: front(setFrontFont),
    messageFont,
    setMessageFont: back(setMessageFont),
    lines,
    setLines: front(setOwnLines),
    side,
    setSide,
    turn: () => setSide((s) => (s === 'front' ? 'back' : 'front')),
    toName,
    setToName: back(setToName),
    fromName,
    setFromName: back(setFromName),
    message,
    setMessage: back(setMessage),
    card,
  };
}

// ---- The parts each design arranges ------------------------------------------------------------

/** The photo's four tabs (City, Wilderness, Landmarks, Your photo), as choice buttons with counts. */
function PhotoTabs({ d, cols = 'grid-cols-2' }) {
  return (
    <div role='group' aria-label='Photos of' className={`grid gap-2 ${cols}`}>
      {POSTCARD_PHOTO_TABS.map((tab) => {
        const Icon = TAB_ICONS[tab.value];
        const count = tab.value === 'own' ? null : d.items.filter((i) => i.group === tab.value).length;
        return (
          <button key={tab.value} type='button' aria-pressed={d.tab === tab.value} onClick={() => d.setTab(tab.value)} className={choice(d.tab === tab.value)}>
            <Icon aria-hidden='true' className='text-sm' />
            <span>
              {tab.label}
              {count != null ? <span className='font-normal'> ({count})</span> : null}
            </span>
          </button>
        );
      })}
    </div>
  );
}

/** The photos of the tab chosen, each in a white frame, the chosen one with a white ring and a tick. */
function PhotoTiles({ d, cols = 'grid-cols-3', tilted = false, captions = true }) {
  const photos = useLandmarkPhotos();
  if (d.tab === 'own') {
    return (
      <div className='grid gap-2 rounded-lg border border-dashed border-atlas-gold-muted p-4 text-center text-sm'>
        <p>One of your own photos of Russia on the front.</p>
        <div className='grid grid-cols-2 gap-2'>
          <Button quiet small onClick={NOTHING}>
            From your albums
          </Button>
          <Button quiet small onClick={NOTHING}>
            Upload one
          </Button>
        </div>
      </div>
    );
  }
  const shown = d.items.filter((i) => i.group === d.tab);
  return (
    <ul className={`grid gap-3 ${cols}`}>
      {shown.map(({ landmark }, i) => {
        const info = landmarkPhotoInfo(photos, landmark.slug);
        const chosen = d.item?.landmark.id === landmark.id;
        return (
          <li key={landmark.id} className={`grid ${tilted ? (i % 2 ? 'rotate-2' : '-rotate-2') : ''}`}>
            <button type='button' aria-pressed={chosen} onClick={() => d.pick({ landmark, group: d.tab })} className='grid content-start gap-1 text-left'>
              <span className={`relative grid aspect-[3/2] overflow-hidden border-4 ${PHOTO_FRAME} ${chosen ? PHOTO_CHOSEN_RING : ''} shadow-paper`}>
                {info ? <img src={info.webp} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
                {chosen ? (
                  <span aria-hidden='true' className='absolute right-1 top-1 grid size-6 place-items-center rounded-full bg-(--atlas-red-top) text-2xs text-atlas-cream'>
                    <FaCheck />
                  </span>
                ) : null}
              </span>
              {captions ? <span className='line-clamp-2 text-2xs leading-snug'>{landmark.name}</span> : null}
            </button>
          </li>
        );
      })}
    </ul>
  );
}

/** The four styles, each a choice button with its paper in small. */
function StyleChoices({ d, cols = 'grid-cols-2' }) {
  return (
    <div role='group' aria-label='Style' className={`grid gap-2 ${cols}`}>
      {POSTCARD_STYLE_CHOICES.map((s) => {
        const p = paletteFor(s.value);
        const on = d.style === s.value;
        return (
          <button key={s.value} type='button' aria-pressed={on} onClick={() => d.setStyle(s.value)} className={`${choice(on)} justify-start! text-left`}>
            <span
              aria-hidden='true'
              data-keep-colour=''
              className='grid h-6 w-9 place-items-center border-2 text-2xs'
              style={{ background: p.paper, borderColor: s.value === 'airmail' ? p.stripes[0] : p.edge, color: p.lettering }}
            >
              Aa
            </span>
            <span className='grid leading-tight'>
              <span>{s.label}</span>
              <span className='text-2xs font-normal opacity-80'>{s.hint}</span>
            </span>
          </button>
        );
      })}
    </div>
  );
}

/** A lettering (the front's) or a handwriting (the message's), each a choice button saying it in its face. */
function FontChoices({ d, group, cols = 'grid-cols-3' }) {
  const front = group === 'front';
  const list = front ? POSTCARD_FRONT_FONT_CHOICES : POSTCARD_MESSAGE_FONT_CHOICES;
  const faces = front ? FRONT_FACES : MESSAGE_FACES;
  const value = front ? d.frontFont : d.messageFont;
  const set = front ? d.setFrontFont : d.setMessageFont;
  return (
    <div role='group' aria-label={front ? 'Lettering on the front' : 'Handwriting'} className={`grid gap-2 ${cols}`}>
      {list.map((f) => (
        <button key={f.value} type='button' aria-pressed={value === f.value} onClick={() => set(f.value)} className={`${choice(value === f.value)} grid-flow-row!`}>
          <span aria-hidden='true' className='text-xl leading-none' style={faceStyle(faces[f.value])}>
            {f.sample}
          </span>
          <span className='text-xs'>{f.label}</span>
        </button>
      ))}
    </div>
  );
}

/** The front's words: a wording to start from, then its three lines. */
function FrontWords({ d, cols = 'grid-cols-2' }) {
  const uid = useId();
  const presetLines = (p) => p.lines(PLACE, d.item?.landmark.name || '');
  const isOn = (p) => presetLines(p).every((line, i) => line === d.lines[i]);
  const setLine = (i) => (e) => d.setLines(d.lines.map((line, j) => (j === i ? e.target.value : line)));
  return (
    <div className='grid gap-3'>
      <div role='group' aria-label='Wording to start from' className={`grid gap-2 ${cols}`}>
        {POSTCARD_FRONT_PRESETS.map((p) => (
          <button key={p.value} type='button' aria-pressed={isOn(p)} onClick={() => d.setLines(presetLines(p))} className={choice(isOn(p))}>
            {p.label}
          </button>
        ))}
      </div>
      {['Ribbon', 'Big name', 'Line under it'].map((label, i) => (
        <FormField key={label} id={`${uid}-${i}`} label={label} align='start'>
          <TextInput value={d.lines[i]} onChange={setLine(i)} maxLength={POSTCARD_LIMITS.frontLine} />
        </FormField>
      ))}
    </div>
  );
}

/** The back's words: who it's to and from, then the message and its count. */
function BackWords({ d, rows = 4 }) {
  const uid = useId();
  return (
    <div className='grid gap-3'>
      <div className='grid grid-cols-2 gap-3'>
        <FormField id={`${uid}-to`} label='To' align='start'>
          <TextInput value={d.toName} onChange={(e) => d.setToName(e.target.value)} maxLength={POSTCARD_LIMITS.toName} />
        </FormField>
        <FormField id={`${uid}-from`} label='From' align='start'>
          <TextInput value={d.fromName} onChange={(e) => d.setFromName(e.target.value)} maxLength={POSTCARD_LIMITS.fromName} />
        </FormField>
      </div>
      <FormField id={`${uid}-message`} label='Your message' align='start'>
        <TextAreaInput value={d.message} onChange={(e) => d.setMessage(e.target.value)} maxLength={POSTCARD_LIMITS.message} rows={rows} />
      </FormField>
      <p className='text-xs text-atlas-muted'>
        {d.message.length} of {POSTCARD_LIMITS.message} characters · just a name on the address lines, never an address
      </p>
    </div>
  );
}

/** Cancel and "Send the postcard", side by side. */
function SendRow({ narrow }) {
  return (
    <div className={`grid gap-2 ${narrow ? '' : 'grid-cols-2'}`}>
      <Button quiet onClick={NOTHING}>
        Cancel
      </Button>
      <Button onClick={NOTHING}>Send the postcard</Button>
    </div>
  );
}

/** The card as it will look, with "Turn it over" under it (`fixed` a side, with no turning). */
function Card({ d, fixed = null }) {
  return (
    <div className={fixed ? '[&_[data-postcard-view]>div:last-child]:hidden' : ''}>
      <PostcardView card={d.card} side={fixed || d.side} onTurn={d.turn} />
    </div>
  );
}

// ---- The designs ---------------------------------------------------------------------------------

const TOOLS = [
  { id: 'photo', name: 'Photo', icon: FaImage, side: 'front' },
  { id: 'style', name: 'Style', icon: FaPalette, side: 'front' },
  { id: 'lettering', name: 'Lettering', icon: FaFont, side: 'front' },
  { id: 'words', name: 'Front words', icon: FaQuoteLeft, side: 'front' },
  { id: 'writing', name: 'Handwriting', icon: FaPenFancy, side: 'back' },
  { id: 'message', name: 'Message', icon: FaEnvelope, side: 'back' },
];

// What each tool says is chosen (the rail's and the folding tickets' second line)
function toolValue(id, d) {
  if (id === 'photo') return d.item?.landmark.name || '';
  if (id === 'style') return POSTCARD_STYLE_CHOICES.find((s) => s.value === d.style)?.label;
  if (id === 'lettering') return POSTCARD_FRONT_FONT_CHOICES.find((f) => f.value === d.frontFont)?.label;
  if (id === 'words') return d.lines.filter(Boolean).join(' · ');
  if (id === 'writing') return POSTCARD_MESSAGE_FONT_CHOICES.find((f) => f.value === d.messageFont)?.label;
  return d.toName ? `To ${d.toName}` : 'Not written yet';
}

// One tool's choices
function ToolPanel({ id, d, narrow }) {
  if (id === 'photo')
    return (
      <div className='grid gap-3'>
        <PhotoTabs d={d} cols={narrow ? 'grid-cols-2' : 'grid-cols-4'} />
        <PhotoTiles d={d} cols={narrow ? 'grid-cols-2' : 'grid-cols-5'} />
      </div>
    );
  if (id === 'style') return <StyleChoices d={d} cols={narrow ? 'grid-cols-1' : 'grid-cols-2'} />;
  if (id === 'lettering') return <FontChoices d={d} group='front' />;
  if (id === 'words') return <FrontWords d={d} />;
  if (id === 'writing') return <FontChoices d={d} group='message' cols={narrow ? 'grid-cols-2' : 'grid-cols-4'} />;
  return <BackWords d={d} />;
}

// A tool as a slim ticket: its icon on a stub behind a punched perforation, its name and what's
// chosen (Settings' list's look)
function ToolTicket({ tool, d, on, onClick, open = null }) {
  return (
    <button
      type='button'
      onClick={onClick}
      aria-pressed={open == null ? on : undefined}
      aria-expanded={open ?? undefined}
      className='grid w-full grid-cols-[3rem_minmax(0,1fr)_auto] items-center text-left'
      data-ticket-open=''
    >
      <span aria-hidden='true' className='grid h-full min-h-12 place-items-center text-xl text-atlas-gold'>
        <tool.icon />
      </span>
      <span className='grid gap-0.5 border-l border-dashed border-atlas-gold-muted px-3 py-2'>
        <span className='font-semibold leading-tight'>{tool.name}</span>
        <span className='line-clamp-1 text-xs opacity-80'>{toolValue(tool.id, d)}</span>
      </span>
      {open != null ? <FaChevronDown aria-hidden='true' className={`mr-3.5 text-xs transition-transform ${open ? 'rotate-180' : ''}`} /> : <span />}
    </button>
  );
}
const TICKET_NOTCH = 'stub-ticket-notch absolute left-[calc(3rem-1px-0.4375rem)] z-[2] size-3.5 rounded-full';

// Each part a slim ticket folding open under itself, one at a time; the card on the right
function FoldingMaker({ d, narrow }) {
  const [open, setOpen] = useState('photo');
  const toggle = (t) => {
    setOpen((o) => (o === t.id ? null : t.id));
    d.setSide(t.side);
  };
  return (
    <div className={`grid items-start gap-5 ${narrow ? '' : 'grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)]'}`}>
      <ul className={`grid gap-2 ${narrow ? 'order-2' : ''}`}>
        {TOOLS.map((t) => (
          <li key={t.id} className={`stub-ticket stub-ticket-slim relative grid overflow-hidden ${open === t.id ? 'stub-ticket-you' : 'stub-ticket-link'}`}>
            <ToolTicket tool={t} d={d} open={open === t.id} onClick={() => toggle(t)} />
            <span aria-hidden='true' className={`${TICKET_NOTCH} -top-[0.4375rem]`} />
            {open === t.id ? (
              <div className='grid gap-3 border-t border-dashed border-atlas-gold-muted px-4 pb-4 pt-3'>
                <ToolPanel id={t.id} d={d} narrow />
              </div>
            ) : (
              <span aria-hidden='true' className={`${TICKET_NOTCH} -bottom-[0.4375rem]`} />
            )}
          </li>
        ))}
      </ul>
      <div className={`grid gap-4 ${narrow ? 'order-1' : ''}`}>
        <Card d={d} />
        <SendRow narrow={narrow} />
      </div>
    </div>
  );
}

const DESIGNS = { folding: FoldingMaker };

/**
 * Dev only (the design lab): "Send a postcard" in one design (utils/designLab/
 * postcardMakerOptions.js), drawn as its dialog (the title on the lighter strip, a gold rule) with a
 * postcard from Russia, as the user's picture. Every choice works and the card follows it; Cancel,
 * Send and the close stamp do nothing here. `narrow` draws it at a phone's width.
 */
function PostcardMakerSample({ design, narrow = false }) {
  const d = useDraft();
  const Maker = DESIGNS[design] || FoldingMaker;
  return (
    <div className={`atlas-card grid w-full overflow-hidden ${narrow ? 'max-w-[23rem]' : 'max-w-[60rem]'}`} data-lab-postcard-maker={design}>
      <header className='paper-aged grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-5 pb-3 pt-5'>
        <h4 className='text-lg font-bold uppercase leading-tight tracking-wide text-atlas-gold'>Send a postcard from {PLACE}</h4>
        <CloseStamp label='Close' onClick={NOTHING} small />
      </header>
      <span aria-hidden='true' className='atlas-rule h-0.5' />
      <div className={`grid ${narrow ? 'p-4' : 'p-6'}`}>
        <Maker d={d} narrow={narrow} />
      </div>
    </div>
  );
}

export default PostcardMakerSample;
