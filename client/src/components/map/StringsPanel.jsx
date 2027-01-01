import React, { useEffect, useId, useMemo, useState } from 'react';
// Components
import HelpButton from './HelpButton';
import MapPanel from './MapPanel';
import StringsPicture from './StringsPicture';
import StringsTab from './StringsTab';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Hooks
import useMapDesignEditor from '@/hooks/useMapDesignEditor';
// Utils
import { designFor, readStyleColours } from '@/utils/map/mapDesign';
import { STRING_KINDS, stringsOfKind } from '@/utils/map/mapStrings';
import { STRING_WORDS, stringChoiceLabel } from '@/utils/map/stringWords';

// The map style's own string colours, as the pickers start from them (the tokens are the one
// place colours live; a colour picker takes "#rrggbb" only)
const readUsualColours = (styleId) => {
  const read = readStyleColours(styleId, ['--map-string', '--map-string-2', '--map-plan-string', '--map-plan-string-2']);
  return {
    VISITED: { colour: read['--map-string'], twist: read['--map-string-2'] },
    PLANNED: { colour: read['--map-plan-string'], twist: read['--map-plan-string-2'] },
  };
};

/**
 * The Strings tool (docs/API.md "Strings"; 23 Nov 2026, the user's wish): thread between places,
 * as on a corkboard, of two kinds (25 Nov 2026, the user's wish): "Visited", between the places
 * been to, and "Planned", between the places planned, in a colour of its own. Laid out as the
 * user drew it (19 Dec 2026): a picture of a few countries joined by strings beside the controls,
 * in the chosen kind's colours (StringsPicture, MapPanel `aside`; a strip under the title on a
 * phone held upright), the kind
 * a dropdown with its count ("Planned · 3", the tabs until then), what they are and how they work
 * behind its "?", then that kind's controls (StringsTab): its switch on the map (`shown[kind]`,
 * `onShowStrings(kind, on)`: the viewer's own settings), string mode for it (`onStringMode(kind)`),
 * the automatic ones, and its colours in the map's design for the map's style (`styleId`), here so
 * they're "all in one place": the owner and co-owners (`onDesignChange`, useTravelMap's
 * setDesign) change them as Settings' "Custom design" changes the rest, shown at once on the map
 * and in the picture through `designPreview` (its "Open Strings" comes here, and closing goes
 * back there). Editors only; `locked` while the email isn't verified (the server refuses).
 */
function StringsPanel({
  map,
  strings = [],
  shown = { VISITED: true, PLANNED: true },
  onShowStrings,
  locked = false,
  styleId,
  onDesignChange = null,
  designPreview,
  onTie,
  onTieAuto,
  onUntie,
  onUntieAll,
  onStringMode,
  onClose,
}) {
  const uid = useId();
  const [kind, setKind] = useState('VISITED');
  const [help, setHelp] = useState(false);

  // One editor for both kinds' colours, as Settings has one for the rest of the design
  const editor = useMapDesignEditor({ mapId: map.id, style: styleId, design: designFor(map, styleId), onDesignChange, preview: designPreview });
  const [usual, setUsual] = useState(() => readUsualColours(styleId));
  // Read again once the page has the style (Black and white's greys reach <html> in an effect)
  useEffect(() => {
    const frame = window.requestAnimationFrame(() => setUsual(readUsualColours(styleId)));
    return () => window.cancelAnimationFrame(frame);
  }, [styleId]);
  const byKind = useMemo(() => Object.fromEntries(STRING_KINDS.map((k) => [k, stringsOfKind(strings, k)])), [strings]);
  const choices = STRING_KINDS.map((k) => ({ value: k, label: stringChoiceLabel(k, byKind[k].length) }));
  const helpId = `${uid}-help`;
  const words = STRING_WORDS[kind];

  return (
    <MapPanel title='Strings' fixedHeight aside={<StringsPicture kind={kind} />} onClose={onClose}>
      <div className='grid gap-4' data-strings-panel>
        {/* Which strings, and what they are behind the "?" (both stay put as the kind changes,
            so the dropdown keeps the focus) */}
        <div className='grid gap-3' data-strings-kind>
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
            <PlainOptionSelect id={`${uid}-kind`} ariaLabel='Which strings' value={kind} onChange={(e) => setKind(e.target.value)} options={choices} />
            <HelpButton label='How strings work' open={help} controls={helpId} onToggle={() => setHelp((open) => !open)} data-strings-help='how' />
          </div>
          <div id={helpId} hidden={!help} className='grid gap-2 rounded-md bg-atlas-raised/70 px-3 py-2 text-sm' data-strings-help-note='how'>
            <p>{words.intro}</p>
            <p>{words.how}</p>
          </div>
        </div>
        {/* A kind's own controls, afresh for each kind (the places chosen, what was said) */}
        <StringsTab
          key={kind}
          kind={kind}
          strings={byKind[kind]}
          // The map's visits put the list in travel order (2 Jan 2027, the browser test run's finding 10)
          visits={map.visits ?? undefined}
          shown={shown[kind] !== false}
          onShow={(on) => onShowStrings(kind, on)}
          locked={locked}
          colours={onDesignChange ? { design: editor.design, usual: usual[kind], onChange: editor.change, status: editor.status } : null}
          onTie={onTie}
          onTieAuto={onTieAuto}
          onUntie={onUntie}
          onUntieAll={onUntieAll}
          onStringMode={onStringMode}
        />
      </div>
    </MapPanel>
  );
}

export default StringsPanel;
