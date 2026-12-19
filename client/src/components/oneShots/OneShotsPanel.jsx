import React, { useEffect, useId, useMemo, useRef, useState } from 'react';
// Icons
import { FaBinoculars, FaChevronLeft, FaPlane, FaShareAlt } from 'react-icons/fa';
// Hooks
import { useOneShotPhotoState } from '@/hooks/useOneShotPhotos';
import useMediaQuery from '@/hooks/useMediaQuery';
// Components
import MapPanel from '@/components/map/MapPanel';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import OneShotCard from './OneShotCard';
import OneShotChapters from './OneShotChapters';
import OneShotDialog from './OneShotDialog';
// Utils
import { ONE_SHOT_BY_KEY, ONE_SHOT_GROUPS, ONE_SHOT_LISTS } from '@/utils/oneShots/oneShotItems';
import { ONE_SHOTS_NAME, listChoiceWords, oneShotGroups, oneShotProgress } from '@/utils/oneShots/oneShotWords';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { formatDay } from '@/utils/functions/dates';
import { countryName } from '@/utils/map/countries';
import { PHONE_QUERY } from '@/utils/layout/phone';
import { PERIOD_OFF, PERIOD_ON } from '@/utils/layout/tabStyles';

// The list and chapter last shown, kept for the rest of the visit, so the panel opens where it
// was left (17 Dec 2026, the user's redesign: each list's groups are chapters). Read as the
// panel first draws, so another chapter never shows for a frame first
export const ONE_SHOT_CHAPTER_KEY = 'mpv:oneShotChapter';
const firstGroup = (list) => ONE_SHOT_GROUPS[list][0];
function keptChapter() {
  try {
    const { list, group } = JSON.parse(sessionStorage.getItem(ONE_SHOT_CHAPTER_KEY) || '{}');
    if (ONE_SHOT_LISTS.includes(list)) return { list, group: ONE_SHOT_GROUPS[list].includes(group) ? group : firstGroup(list) };
  } catch {
    // Storage blocked, or not ours: the first chapter
  }
  return { list: 'WILDLIFE', group: firstGroup('WILDLIFE') };
}
function keepChapter(chapter) {
  try {
    sessionStorage.setItem(ONE_SHOT_CHAPTER_KEY, JSON.stringify(chapter));
  } catch {
    // Storage blocked: it stays as chosen while the panel is open
  }
}

// What a suggestion says it came from
function suggestionWords(suggestion) {
  if (suggestion.from === 'FLIGHT') {
    const { fromAirport, toAirport, flownOn } = suggestion.flight;
    return `Your flight from ${fromAirport} to ${toAirport}, ${formatDay(flownOn)}`;
  }
  return `You’ve been to the ${countryName(suggestion.code)}`;
}

// Where the three lists fit as a button each in the header, beside the title and Share, in
// place of the dropdown (17 Dec 2026, the user's wish: "on large containers where it will fit");
// the panel is 76% of the window there (MapPanel `wide`). Measured with the longest counts
// ("Wildlife 80/80", "Journeys and feats 43/43"): from 1280px the title keeps its one line, with room to spare
export const LIST_BUTTONS_QUERY = '(min-width: 1280px) and (min-height: 500px)';

// The header's buttons, small: Share the atlas button's burgundy pill; the lists the site's blue
// secondary buttons, the chosen one burgundy (the same day, the user's wish)
const SMALL = '[--btn-size:0.95rem] [--btn-leading:1.25rem] [--btn-pad-y:0.4rem] [--btn-pad-x:0.95rem]';
const PILL = `btn-atlas grid-flow-col gap-2 ${SMALL}`;

// What scrolls the chapter (or a phone's index): 0.75rem of room either side reaching out past
// the column's edges (-mx-3 px-3, into the panel's own padding), so what's in it keeps to the
// column while the cards' room round them (for a seal over a corner and the focus ring) lies in it
const CHAPTER_SCROLL = '-mx-3 grid min-h-0 content-start overflow-y-auto px-3';

/**
 * Life's One Shots (24 Nov 2026, the user's wish and name; docs/API.md "Life's One Shots"), a
 * wide map panel, laid out as the user drew it (17 Dec 2026): the three lists in a dropdown,
 * each with how many are ticked ("Wildlife 28/80"), or a button each where they fit
 * (`LIST_BUTTONS_QUERY`), and a list's groups as chapters, each with
 * its icon (OneShotChapters). On wide screens the index runs down the left and the chapter
 * showing fills the rest; on a phone the index is all there is until a chapter is pressed, which
 * then takes its place under a way back. A chapter's items are cards (OneShotCard), any opening
 * over the panel (OneShotDialog). For the owner and editors (`canEdit`), what the flight log and
 * the poles suggest ticking comes first, each a press away; "Share" (`onShareCard`, never on a
 * share link) makes a share card.
 * `uploader` (the map page's upload settings) lets a tick's dialog upload its photos.
 * `oneShots` is the page's useOneShots; `onSave(itemKey, body)` and `onRemove(itemKey)` are
 * its, wrapped by the map page (a first tick is celebrated). `focusKey` opens one item at once,
 * on its chapter (a country's ticket's "seen here").
 * The panel is always its whole height (MapPanel `tall`), and while anything in it is still on
 * its way (the ticks, the photos' credits) its loading page fills it: the photo album's, round
 * the panel's binoculars (17 Dec 2026, the user's wish).
 */
function OneShotsPanel({ oneShots, canEdit = false, locked = false, travellers = [], photoSource = null, uploader = null, focusKey = null, onSave, onRemove, onShareCard = null, onClose }) {
  const uid = useId();
  const onPhone = useMediaQuery(PHONE_QUERY);
  const listButtons = useMediaQuery(LIST_BUTTONS_QUERY) && !onPhone;
  const { photos, loading: photosLoading } = useOneShotPhotoState();
  const busy = oneShots.loading || photosLoading;
  const focused = focusKey ? ONE_SHOT_BY_KEY.get(focusKey) : null;
  // The list and chapter showing; on a phone also whether the chapter is open over the index
  const [chapter, setChapter] = useState(() => (focused ? { list: focused.list, group: focused.group } : keptChapter()));
  const [phoneChapter, setPhoneChapter] = useState(Boolean(focused));
  // The open item: `{ key, start }` (`start`: a suggestion's day and source)
  const [open, setOpen] = useState(focused ? { key: focused.key, start: null } : null);
  const ticks = oneShots.oneShots;
  const tickOf = useMemo(() => new Map(ticks.map((tick) => [tick.itemKey, tick])), [ticks]);
  const progress = useMemo(() => oneShotProgress(ticks), [ticks]);
  const groups = useMemo(() => oneShotGroups(chapter.list), [chapter.list]);
  const group = groups.find((g) => g.group === chapter.group) || groups[0];
  const suggestions = canEdit && !locked ? oneShots.suggestions : [];
  const openItem = open ? ONE_SHOT_BY_KEY.get(open.key) : null;
  const showChapter = !onPhone || phoneChapter;

  const buttonId = (g) => `${uid}-chapter-${g}`;
  const chapterId = `${uid}-chapter`;
  const headingId = `${uid}-heading`;
  const headingRef = useRef(null);
  const gridRef = useRef(null);
  // Where focus goes once the chapter or the phone's view has changed: its heading, or back to
  // the index's row
  const focusNext = useRef(null);
  useEffect(() => {
    if (gridRef.current) gridRef.current.scrollTop = 0;
    const next = focusNext.current;
    focusNext.current = null;
    if (next === 'heading') headingRef.current?.focus();
    else if (next) document.getElementById(next)?.focus();
  }, [chapter, phoneChapter]);

  const choose = (next) => {
    setChapter(next);
    keepChapter(next);
  };
  const chooseChapter = (g) => {
    choose({ list: chapter.list, group: g });
    if (onPhone) {
      focusNext.current = 'heading';
      setPhoneChapter(true);
    }
  };
  const chooseList = (list) => {
    choose({ list, group: firstGroup(list) });
    // A phone goes back to the index, for the new list's chapters
    setPhoneChapter(false);
  };
  const backToIndex = () => {
    focusNext.current = buttonId(chapter.group);
    setPhoneChapter(false);
  };

  // For an editor, "Tick the ones you’ve had" on a line of its own under the first (9 Dec 2026, the user's wish)
  const intro = (
    <div className='grid text-sm text-atlas-muted' data-one-shots-intro>
      <p>Things seen or done once in a lifetime: wildlife, nature’s wonders and great journeys.</p>
      {canEdit ? <p>Tick the ones you’ve had.</p> : null}
    </div>
  );

  // Where they fit, a button each: the site's blue secondary buttons, the chosen one burgundy
  // (the same day, the user's wish); elsewhere the site's own dropdown (a burgundy pill "looks
  // terrible"), wide enough for "Journeys and feats 17/43", on a phone the whole width
  const listChoices = ONE_SHOT_LISTS.map((id) => ({ value: id, label: listChoiceWords(id, progress[id]) }));
  const listPicker = listButtons ? (
    <div role='group' aria-label='Which list' className='grid grid-flow-col auto-cols-max gap-2' data-one-shots-lists=''>
      {listChoices.map(({ value, label }) => {
        const on = value === chapter.list;
        return (
          <button key={value} type='button' aria-pressed={on} onClick={() => chooseList(value)} className={`${on ? PERIOD_ON : PERIOD_OFF} ${SMALL}`} data-one-shots-list-choice={value}>
            {label}
          </button>
        );
      })}
    </div>
  ) : (
    <div className='grid w-60 max-w-full phone:w-full' data-one-shots-list=''>
      <PlainOptionSelect ariaLabel='Which list' value={chapter.list} onChange={(e) => chooseList(e.target.value)} options={listChoices} />
    </div>
  );

  const share =
    onShareCard && ticks.length ? (
      <button type='button' onClick={onShareCard} aria-label='Share a picture' title='Share a picture' className={`${PILL} phone:[--btn-pad-x:0.7rem]`} data-one-shots-share=''>
        <FaShareAlt aria-hidden='true' className='text-sm' />
        <span className='phone:hidden'>Share</span>
      </button>
    ) : null;

  const suggested = suggestions.length ? (
    <section className='grid gap-2 rounded-md border border-dashed border-atlas-gold-muted/70 bg-atlas-raised/60 px-3 py-2.5' aria-labelledby={`${uid}-suggested`} data-one-shot-suggestions=''>
      <h3 id={`${uid}-suggested`} className='text-sm font-bold uppercase tracking-wide text-atlas-title'>
        From your travels
      </h3>
      <ul className='grid gap-2'>
        {suggestions.map((suggestion) => (
          <li key={suggestion.itemKey} className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-2 text-sm'>
            <FaPlane aria-hidden='true' className='text-atlas-gold' />
            <span>
              <span className='font-semibold'>{ONE_SHOT_BY_KEY.get(suggestion.itemKey)?.name}</span>
              <span className='block text-xs opacity-80'>{suggestionWords(suggestion)}</span>
            </span>
            <Button
              small
              onClick={() =>
                setOpen({
                  key: suggestion.itemKey,
                  start: suggestion.from === 'FLIGHT' ? { seenOn: suggestion.seenOn, datePrecision: 'DAY', source: 'FLIGHT' } : null,
                })
              }
              ariaLabel={`Tick ${ONE_SHOT_BY_KEY.get(suggestion.itemKey)?.name}`}
            >
              Tick it
            </Button>
          </li>
        ))}
      </ul>
    </section>
  ) : null;

  const index = (
    <OneShotChapters list={chapter.list} groups={groups} value={group.group} onChoose={chooseChapter} buttonId={buttonId} controls={chapterId} />
  );

  // The chapter's heading: on a phone after the way back, under the list; on a wide screen for
  // screen readers only, as its row in the index says which it is (17 Dec 2026, the user's wish:
  // "i dont need it to repeat the on safari title")
  const heading = (
    <h3
      id={headingId}
      ref={headingRef}
      tabIndex={-1}
      className={onPhone ? 'min-w-0 text-xl leading-tight text-atlas-title focus:outline-none' : 'sr-only'}
      data-one-shot-chapter-heading=''
    >
      {group.label}
    </h3>
  );

  // The chapter's cards, big on a wide screen (the user's wish: "plenty of space to make the
  // images bigger"), two across on a phone; room round them for a seal over a card's corner and
  // the focus ring; the rows close together (the same day, the user's wish: the gap between them
  // 80% less, 1.25rem to 0.25rem, a phone's 1rem to 0.2rem); the pictures as far apart across as
  // the photo album's (19 Dec 2026, the user's wish): its 0.75rem (a phone's 0.625rem) less the
  // 0.25rem each card's button keeps either side (OneShotCard's p-1). The room round them reaches
  // out past the column's edges (-mx-3, into CHAPTER_SCROLL's px-3), so the pictures line up with
  // what's above them (the same day, the user's report: on a phone they sat inside the dropdown)
  const cards = (
    <ul
      id={chapterId}
      aria-labelledby={headingId}
      className='-mx-3 grid grid-cols-[repeat(auto-fill,minmax(12.5rem,1fr))] gap-x-1 gap-y-1 p-2 phone:grid-cols-2 phone:gap-x-0.5 phone:gap-y-[0.2rem]'
      data-one-shot-group={`${chapter.list}:${group.group}`}
    >
      {group.items.map((item) => (
        <OneShotCard key={item.key} item={item} photo={oneShotPhotoInfo(photos, item.key)} tick={tickOf.get(item.key)} onOpen={(key) => setOpen({ key, start: null })} />
      ))}
    </ul>
  );

  let body;
  if (busy) {
    // Still on its way: the loading page fills the room under the words
    body = (
      <div className='grid grid-rows-[auto_1fr] gap-4'>
        {intro}
        <PanelEmptyState busy icon={<FaBinoculars />} title='Opening Life’s One Shots…' />
      </div>
    );
  } else if (onPhone) {
    // A phone: the list on top, the whole width (in a chapter the way back and its name under
    // it), then the index or the chapter, scrolling under them
    body = (
      <div className='grid min-h-0 grid-rows-[auto_minmax(0,1fr)] gap-3 pt-4' data-one-shots-view={showChapter ? 'chapter' : 'index'}>
        <div className='grid gap-3'>
          {listPicker}
          {showChapter ? (
            <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2'>
              <button
                type='button'
                onClick={backToIndex}
                aria-label='Back to the chapters'
                title='Back to the chapters'
                className='grid h-8 w-8 cursor-pointer place-items-center rounded-md border border-atlas-gold-muted text-atlas-gold transition hover:border-atlas-gold-bright hover:text-atlas-gold-bright'
                data-one-shots-back=''
              >
                <FaChevronLeft aria-hidden='true' className='text-sm' />
              </button>
              {heading}
            </div>
          ) : null}
        </div>
        <div ref={gridRef} className={`${CHAPTER_SCROLL} gap-4 pb-4`}>
          <InlineAlert>{oneShots.error}</InlineAlert>
          {showChapter ? (
            cards
          ) : (
            <>
              {suggested}
              {index}
              {intro}
            </>
          )}
        </div>
      </div>
    );
  } else {
    // Wide: the index down the left, the chapter beside it, each scrolling on its own, the line
    // between them from the header's rule to the panel's foot (the user's wish)
    body = (
      <div className='grid min-h-0 grid-cols-[minmax(13rem,17rem)_minmax(0,1fr)] gap-5'>
        <div className='grid min-h-0 content-start gap-5 overflow-y-auto border-r border-atlas-gold-muted/50 py-4 pr-4' data-one-shots-index=''>
          {index}
          {intro}
        </div>
        <div ref={gridRef} className={`${CHAPTER_SCROLL} gap-3 py-4`}>
          <InlineAlert>{oneShots.error}</InlineAlert>
          {suggested}
          {heading}
          {cards}
        </div>
      </div>
    );
  }

  return (
    <MapPanel
      title={ONE_SHOTS_NAME}
      onClose={onClose}
      wide
      tall
      fill={busy}
      scroll={busy}
      actions={
        busy ? null : (
          <>
            {onPhone ? null : listPicker}
            {share}
          </>
        )
      }
    >
      {body}

      {openItem && !busy ? (
        <OneShotDialog
          key={openItem.key}
          item={openItem}
          photo={oneShotPhotoInfo(photos, openItem.key)}
          tick={tickOf.get(openItem.key) || null}
          start={open.start}
          canEdit={canEdit}
          locked={locked}
          travellers={travellers}
          photoSource={photoSource}
          uploader={uploader}
          onSave={async (body) => {
            await onSave(openItem.key, body);
            setOpen(null);
          }}
          onRemove={async () => {
            await onRemove(openItem.key);
            setOpen(null);
          }}
          onClose={() => setOpen(null)}
        />
      ) : null}
    </MapPanel>
  );
}

export default OneShotsPanel;
