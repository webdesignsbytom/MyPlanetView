import React, { useId, useMemo, useState } from 'react';
import { FaMagic, FaMapPin, FaTrashAlt } from 'react-icons/fa';
// Components
import HelpButton from './HelpButton';
import MapActionButton from './MapActionButton';
import MapIconButton from './MapIconButton';
import PlaneArrow from '@/components/common/PlaneArrow';
import PanelFoldSection from './PanelFoldSection';
import VerifyFirstNote from './VerifyFirstNote';
import StringColourFields from './design/StringColourFields';
import FormField from '@/components/ui/FormField';
import GroupedOptionSelect from '@/components/ui/GroupedOptionSelect';
import CheckboxInput from '@/components/ui/CheckboxInput';
import ConfirmModal from '@/components/modals/ConfirmModal';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';
import useConfirmAction from '@/hooks/useConfirmAction';
// Utils
import { countryName, countryOptionGroupsFor } from '@/utils/map/countries';
import { stringEnds, stringLabel, stringsInTravelOrder, travelEnds, travelRanks } from '@/utils/map/mapStrings';
import { STRING_COLOUR_HELP, STRING_WORDS, STRINGS_LIST_CLOSED_KEYS } from '@/utils/map/stringWords';
import { plural } from '@/utils/functions/plural';

const failed = (err, fallback) => err?.friendlyMessage || fallback;

// The thin gold line over each part after the first, as the user's picture draws them
const PART = 'grid gap-3 border-t border-atlas-gold/25 pt-4';
// The list's heading: gold capitals, a size smaller than a panel's
const LIST_HEADING = 'text-base uppercase leading-tight tracking-wide text-atlas-gold';
const NO_VISITS = Object.freeze([]);

/**
 * One kind of string in the Strings panel (StringsPanel, which picks the kind), laid out as the
 * user drew it (19 Dec 2026): its own switch on the map (`shown`, the viewer's setting), string
 * mode for it (`onStringMode`) and the automatic ones side by side; its colours in the map's
 * design (`colours`: StringColourFields' props and the editor's `status`, for the owner and
 * co-owners; null for anyone else), with a "?" saying whose they are; two places to tie from
 * the keyboard; and the list, a red delete button on each, then "Remove all …". What an action
 * did is said under it. `locked` while the email isn't verified. `visits`, the map's, put the
 * list in travel order (2 Jan 2027, the browser test run's finding 10: it was in code order).
 */
function StringsTab({ kind, strings, visits = NO_VISITS, shown, onShow, locked = false, colours = null, onTie, onTieAuto, onUntie, onUntieAll, onStringMode }) {
  const uid = useId();
  const splitUk = useSplitUk();
  const words = STRING_WORDS[kind];
  // Each string from the place reached first to the one after, in the order travelled; the
  // string itself (code order, as the map keeps it) is what's untied
  const ranks = useMemo(() => travelRanks(visits, { splitUk }), [visits, splitUk]);
  const listed = useMemo(() => stringsInTravelOrder(strings, visits, { splitUk }), [strings, visits, splitUk]);
  const travelLabel = (string) => stringLabel(travelEnds(string, ranks));
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [busy, setBusy] = useState(false);
  // What the last action did, said under its part: the buttons, the form or the list
  const [note, setNote] = useState({ text: '', error: false, at: null });
  const [colourHelp, setColourHelp] = useState(false);

  const run = async (at, work, done) => {
    setBusy(true);
    setNote({ text: '', error: false, at: null });
    try {
      const answer = await work();
      setNote({ text: done(answer), error: false, at });
    } catch (err) {
      setNote({ text: failed(err, 'That didn’t save. Please try again.'), error: true, at });
    } finally {
      setBusy(false);
    }
  };
  const noteAt = (at) =>
    note.text && note.at === at ? (
      <p role={note.error ? 'alert' : 'status'} className={`text-sm ${note.error ? 'font-medium text-status-critical' : ''}`}>
        {note.text}
      </p>
    ) : null;

  const tie = (e) => {
    e.preventDefault();
    if (!stringEnds(from, to)) {
      setNote({ text: 'Choose two different places.', error: true, at: 'form' });
      return;
    }
    run(
      'form',
      () => onTie(from, to, kind),
      (string) => `Tied: ${travelLabel(string)}.`,
    );
  };
  const tieAuto = () =>
    run(
      'buttons',
      () => onTieAuto(kind),
      ({ added, full }) =>
        full ? `Added ${added} — the map holds no more of these strings.` : added ? `Added ${plural(added, 'string')} from ${words.from}.` : words.nothingNew,
    );
  const { confirmAction, modalOpen, modalContent, handleModalConfirm, setModalOpen } = useConfirmAction();
  const untieAll = () =>
    confirmAction({
      header: words.removeAsk,
      message: `All ${strings.length} ${words.plural} on this map come off. You can tie them again any time.`,
      action: () => run('list', () => onUntieAll(kind), () => words.removed),
    });

  const groups = countryOptionGroupsFor(splitUk);
  const colourHelpId = `${uid}-colour-help`;
  return (
    <div className='grid gap-4' data-strings-tab={kind}>
      <div className='grid gap-3' data-strings-actions>
        <CheckboxInput id={`${uid}-show`} checked={shown} onChange={(e) => onShow(e.target.checked)} label='Show on map' />
        {locked ? <VerifyFirstNote action='tie strings' /> : null}
        <div className='grid grid-cols-2 gap-2'>
          <MapActionButton small iconStart bigIcon onClick={() => onStringMode(kind)} disabled={locked || busy}>
            <FaMapPin aria-hidden='true' />
            <span>Tie strings on the map</span>
          </MapActionButton>
          <MapActionButton small iconStart bigIcon quiet onClick={tieAuto} disabled={locked} busy={busy}>
            <FaMagic aria-hidden='true' />
            <span>Add strings automatically</span>
          </MapActionButton>
        </div>
        {noteAt('buttons')}
      </div>

      {/* Their colours, here with the strings (25 Nov 2026, the user's wish: "all in one place") */}
      <section className={PART} aria-label='String colours' data-strings-colours>
        {colours ? (
          <>
            <StringColourFields
              id={`${uid}-design`}
              kind={kind}
              design={colours.design}
              usual={colours.usual}
              onChange={colours.onChange}
              help={
                <HelpButton
                  label='About the string colours'
                  open={colourHelp}
                  controls={colourHelpId}
                  onToggle={() => setColourHelp((open) => !open)}
                  data-strings-help='colour'
                />
              }
            />
            <p id={colourHelpId} hidden={!colourHelp} className='rounded-md bg-atlas-raised/70 px-3 py-2 text-sm' data-strings-help-note='colour'>
              {STRING_COLOUR_HELP}
            </p>
            {/* Only a failure is said (25 Nov 2026, the user's wish: no "Saved."): a change shows
                on the map and in the picture at once */}
            {colours.status.error ? (
              <p role='alert' className='text-sm font-medium text-status-critical'>
                {colours.status.error}
              </p>
            ) : null}
          </>
        ) : (
          <p className='text-sm' data-string-colour-note>
            Their colours are the map owner’s choice.
          </p>
        )}
      </section>

      <form onSubmit={tie} className={PART} aria-label='Tie a string'>
        {/* Side by side on a phone too, as the picture drew them */}
        <div className='grid grid-cols-2 gap-3'>
          <FormField id={`${uid}-from`} label='From' align='start'>
            <GroupedOptionSelect value={from} onChange={(e) => setFrom(e.target.value)} groups={groups} placeholder='Choose a place' disabled={locked} />
          </FormField>
          <FormField id={`${uid}-to`} label='To' align='start'>
            <GroupedOptionSelect value={to} onChange={(e) => setTo(e.target.value)} groups={groups} placeholder='Choose a place' disabled={locked} />
          </FormField>
        </div>
        <MapActionButton small type='submit' disabled={locked || !from || !to} busy={busy}>
          Tie this string
        </MapActionButton>
        {noteAt('form')}
      </form>

      {strings.length ? (
        // The list folds away under its heading, the arrow on its right (19 Dec 2026, the user's wish)
        <PanelFoldSection
          title={
            <>
              {words.list} <span aria-hidden='true'>·</span> {strings.length}
            </>
          }
          storageKey={STRINGS_LIST_CLOSED_KEYS[kind]}
          ruled={false}
          className={PART}
          bodyClassName='grid gap-3'
          headingClassName={LIST_HEADING}
          data-strings-list-section=''
        >
          <ul className='grid divide-y divide-atlas-gold/20' data-strings-list>
            {listed.map(({ string, ...ends }) => (
              <li key={string.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 py-1.5 text-sm' data-string-item={`${ends.from}-${ends.to}`}>
                <span>
                  {countryName(ends.from)} <PlaneArrow className='inline align-middle' />
                  <span className='sr-only'>to</span> {countryName(ends.to)}
                </span>
                {/* A small red delete button, as a moment's (15 Dec 2026, the user's wish) */}
                <MapIconButton
                  danger
                  small
                  label={`Take off the string from ${stringLabel(ends)}`}
                  onClick={() => run('list', () => onUntie(string), () => `Taken off: ${stringLabel(ends)}.`)}
                  disabled={locked}
                  data-string-untie=''
                >
                  <FaTrashAlt aria-hidden='true' />
                </MapIconButton>
              </li>
            ))}
          </ul>
          {noteAt('list')}
          <div className='grid pt-1' data-strings-untie-all>
            <MapActionButton small danger onClick={untieAll} disabled={locked} busy={busy}>
              <FaTrashAlt aria-hidden='true' />
              <span>{words.removeAll}</span>
            </MapActionButton>
          </div>
        </PanelFoldSection>
      ) : (
        <section className={PART} aria-labelledby={`${uid}-list`}>
          <h3 id={`${uid}-list`} className={LIST_HEADING}>
            {words.none}
          </h3>
          {noteAt('list')}
        </section>
      )}
      {modalOpen ? (
        <ConfirmModal header={modalContent.header} message={modalContent.message} onConfirm={handleModalConfirm} onClose={() => setModalOpen(false)} />
      ) : null}
    </div>
  );
}

export default StringsTab;
