import React, { useEffect, useId, useState } from 'react';
// Components
import DesignColourField from './DesignColourField';
import VisitedFinishPicker from './VisitedFinishPicker';
import VisitedLookPreview from './VisitedLookPreview';
import { PICTURE_CARD, PICTURE_CARD_OFF, PICTURE_CARD_ON } from '@/components/map/MapStylePicker';
// Hooks
import useVisitedLookEditor from '@/hooks/useVisitedLookEditor';
// Utils
import { VISITED_FINISHES, VISITED_LOOKS, readStyleColours, visitedLookOf } from '@/utils/map/mapDesign';
import { SETTINGS_HEADING, SETTINGS_NOTE, SETTINGS_SUBHEADING } from '@/components/map/settings/settingsLook';

// The map style's own visited colour, which the picker starts from (read from the tokens, as
// MapDesignSection's colours are)
const usualVisited = (styleId) => readStyleColours(styleId, ['--map-visited'])['--map-visited'];

/**
 * Settings' "Visited places", for the map's editors (the owner and co-owners until 2 Jan 2027, the
 * user's wish: "editors and owners should have pretty much the same powers"): how the map shows the places visited or
 * lived in (docs/API.md "The visited look"; 25 Nov 2026, the user's wish): a badge on each, as
 * always, one colour over each one's own, or both, the colour, or gold, silver or bronze in its
 * place. The map's own, in every map style. Everyone who opens the map sees it, share links too.
 * As the user drew it (18 Dec 2026): the three choices as cards, each France as it would show,
 * then the colour and the metals, each under its name, side by side with a dashed line between
 * them where the part is wide enough for both (from xl), else one under the other (19 Dec 2026,
 * the user's report: squeezed beside the colour, "Bronze" ran out of the part). Each change shows at
 * once and is saved a moment later (useVisitedLookEditor), with no "Saved.": only a failure is said.
 */
function VisitedLookSection({ map, styleId, onSave, preview }) {
  const uid = useId();
  const [usual, setUsual] = useState(() => usualVisited(styleId));
  // Read again when the style changes, once the page has it (Black and white's greys reach <html>
  // in the map page's own effect)
  useEffect(() => {
    const frame = window.requestAnimationFrame(() => setUsual(usualVisited(styleId)));
    return () => window.cancelAnimationFrame(frame);
  }, [styleId]);
  const { look, error, change } = useVisitedLookEditor({ map, onSave, preview });
  const shownAs = visitedLookOf(look);
  const finish = VISITED_FINISHES.find((metal) => metal.id === look.visitedFinish);
  // What the cards colour France in: the metal's colour, else the colour chosen, else the style's
  const shownColour = finish ? `var(${finish.colour})` : look.visitedColour || usual || 'var(--map-visited)';

  return (
    <section aria-labelledby={`${uid}-heading`} className='grid gap-5' data-visited-look-editor>
      <div className='grid gap-1'>
        <h3 id={`${uid}-heading`} className={SETTINGS_HEADING}>
          Places you’ve been
        </h3>
        <p className={SETTINGS_NOTE}>Visible to everyone you share this map with.</p>
      </div>
      <fieldset className='grid' data-visited-look>
        <legend className='sr-only'>Places you’ve been show as</legend>
        <div className='grid grid-cols-3 gap-3'>
          {VISITED_LOOKS.map((option) => (
            <label
              key={option.id}
              data-visited-look-card={option.id}
              className={`${PICTURE_CARD} min-w-0 justify-items-center gap-2 px-1 py-3 sm:px-2 ${shownAs === option.id ? PICTURE_CARD_ON : PICTURE_CARD_OFF}`}
            >
              <input
                type='radio'
                id={`${uid}-look-${option.id}`}
                name={`${uid}-look`}
                value={option.id}
                checked={shownAs === option.id}
                onChange={() => change({ visitedLook: option.id })}
                className='sr-only'
              />
              <VisitedLookPreview look={option.id} colour={shownColour} />
              <span className='text-center text-sm leading-snug sm:text-base'>{option.label}</span>
            </label>
          ))}
        </div>
      </fieldset>
      {/* A colour of their choosing, or a metallic finish beside it (25 Nov 2026, the user's
          wish: gold, silver, bronze); choosing a colour leaves the metal */}
      {shownAs !== 'BADGE' ? (
        <div
          className='grid gap-4 border-t-2 border-dashed border-poster-brown/50 pt-5 xl:grid-cols-[auto_auto_minmax(0,1fr)] xl:gap-6'
          data-visited-colours=''
        >
          <div className='grid justify-start'>
            <DesignColourField
              id={`${uid}-colour`}
              label='Visited country colour'
              labelClassName={SETTINGS_SUBHEADING}
              stacked
              value={look.visitedColour}
              usual={usual}
              onChange={(visitedColour) => change({ visitedColour, visitedFinish: null })}
            />
          </div>
          <span aria-hidden='true' className='hidden border-l-2 border-dashed border-poster-brown/50 xl:block' />
          <VisitedFinishPicker id={`${uid}-finish`} value={look.visitedFinish} onChange={(visitedFinish) => change({ visitedFinish })} />
        </div>
      ) : null}
      {error ? (
        <p role='alert' className='text-sm font-medium text-status-critical'>
          {error}
        </p>
      ) : null}
    </section>
  );
}

export default VisitedLookSection;
