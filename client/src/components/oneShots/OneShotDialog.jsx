import React, { useState } from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import TravelDesk from '@/components/offers/TravelDesk';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import OneShotHero from './OneShotHero';
import OneShotForm from './OneShotForm';
import OneShotTickDetails from './OneShotTickDetails';
// Utils
import { ONE_SHOT_LIST_LABELS, ONE_SHOT_NOT_YET_WORDS, ONE_SHOT_TICK_WORDS, oneShotGroupLabel, seenWords } from '@/utils/oneShots/oneShotWords';
import { othersOnMap } from '@/utils/map/mapPeople';

/**
 * One item of Life's One Shots, over the panel (portalled). Laid out as the user drew it (18 Dec
 * 2026): its picture across the top with its name, list and group and whether it's ticked over it
 * (OneShotHero: the map's own photos of it once its tick has some, 26 Nov 2026, else its Commons
 * photo with the credit its licence asks for; a gold line along its foot), then the map's tick.
 * The owner and editors (`canEdit`) tick it (OneShotForm, `uploader` for new photos). A tick is
 * written out (OneShotTickDetails: when, where, who, its note and its photos, each a press away
 * from the top), and theirs has "Edit", which
 * swaps the form in, Cancel going back, and "Take it off" (18 Dec 2026, the user's wish: "hide all
 * the inputs. print the info and have a edit button"). One whose email isn't verified yet
 * (`locked`) is told why. Not ticked, the Travel Desk offers trips to where it's usually seen.
 * `onShare` (the map's editors, never a share link) gives a tick "Share", a picture of it.
 */
function OneShotDialog({ item, photo, tick = null, start = null, canEdit = false, locked = false, travellers = [], photoSource = null, uploader = null, onSave, onRemove, onShare = null, onClose }) {
  const [shown, setShown] = useState(0);
  // A tick's form, from its "Edit"; `back` once Cancel has brought it back to the words
  const [changing, setChanging] = useState(false);
  const [back, setBack] = useState(false);
  // Who else was there: never the map's own people, whose map it is (15 Dec 2026, the user's wish)
  const others = othersOnMap(travellers);
  const travellerNames = (tick?.travellerIds || []).map((id) => others.find((t) => t.id === id)?.name).filter(Boolean);
  const when = tick ? seenWords(tick) : '';
  const own = tick?.photos?.length ? tick.photos : tick?.photo ? [tick.photo] : [];
  const current = Math.min(shown, Math.max(own.length - 1, 0));
  const editing = canEdit && !locked;
  // Not ticked, the Travel Desk offers trips to where it's usually seen
  const desk = !tick && item.countries.length ? item.countries.slice(0, 3) : null;
  return createPortal(
    <Modal
      title={item.name}
      onClose={onClose}
      // On a phone the panel's own box, so it covers the One Shots panel exactly (18 Dec 2026,
      // the user's report: a little smaller, it looked bad)
      fill
      hero={(titleId) => (
        <OneShotHero
          titleId={titleId}
          name={item.name}
          kicker={`${ONE_SHOT_LIST_LABELS[item.list]} · ${oneShotGroupLabel(item.list, item.group)}`}
          ticked={Boolean(tick)}
          tickText={`${ONE_SHOT_TICK_WORDS[item.list]}${when ? `: ${when}` : ''}`}
          notYetText={ONE_SHOT_NOT_YET_WORDS[item.list]}
          photo={photo}
          ownPhoto={own[current] || null}
          ownAlt={`Photo ${current + 1} of ${own.length}: ${item.name}`}
          ownCount={own.length}
        />
      )}
    >
      {tick && !(editing && changing) ? (
        <OneShotTickDetails
          list={item.list}
          tick={tick}
          travellerNames={travellerNames}
          photos={own}
          shown={current}
          onShow={setShown}
          onEdit={editing ? () => setChanging(true) : null}
          onRemove={editing ? onRemove : null}
          onShare={onShare}
          focusEdit={back}
        />
      ) : null}

      {editing && (!tick || changing) ? (
        <OneShotForm
          item={item}
          tick={tick}
          start={start}
          travellers={travellers}
          photoSource={photoSource}
          uploader={uploader}
          onSave={onSave}
          onCancel={
            tick
              ? () => {
                  setChanging(false);
                  setBack(true);
                }
              : null
          }
          // Beside "Tick it" where there's room (9 Dec 2026, the user's wish), under it on a phone
          besideSave={desk ? <TravelDesk countryCodes={desk} fill /> : null}
        />
      ) : null}
      {canEdit && locked ? <VerifyFirstNote action='tick Life’s One Shots' /> : null}

      {desk && !editing ? <TravelDesk countryCodes={desk} /> : null}
    </Modal>,
    document.body,
  );
}

export default OneShotDialog;
