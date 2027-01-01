import React, { useEffect, useId, useState } from 'react';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
import Button from '@/components/common/Button';
import DesignColourField from './DesignColourField';
import DesignCountryColours from './DesignCountryColours';
import DesignPictureField from './DesignPictureField';
import SavingSpinner from './SavingSpinner';
import SettingsColumns from '@/components/map/settings/SettingsColumns';
// Hooks
import useMapDesignEditor from '@/hooks/useMapDesignEditor';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Utils
import { designFor, readStyleColours, shuffledCountryColours } from '@/utils/map/mapDesign';
import { mapStyleById } from '@/utils/map/mapStyles';
import { DASHED_ROWS, SETTINGS_HEADING, SETTINGS_NOTE, SETTINGS_SUBHEADING } from '@/components/map/settings/settingsLook';

// The map style's own colours, as the pickers start from them (22 Nov 2026, the user's wish:
// they were always the World map's, so a starry night's showed pastels): read from the tokens
// (a colour picker takes "#rrggbb" only, and the tokens are the one place colours live)
const USUAL_TOKENS = ['--map-visit-1', '--map-visit-2', '--map-visit-3', '--map-visit-4', '--map-visit-5', '--map-visit-6', '--map-visit-7', '--map-ice'];
const readUsualColours = (styleId) => {
  const read = readStyleColours(styleId, ['--map-ink', '--map-grid', '--map-hover', ...USUAL_TOKENS]);
  return { names: read['--map-ink'], grid: read['--map-grid'], hover: read['--map-hover'], places: read };
};

// A dashed line above, with room either side of it
const RULED = 'border-t-2 border-dashed border-poster-brown/50 pt-5';

// Settings' "Custom design", for the map's editors (the owner and co-owners until 2 Jan 2027, the
// user's wish: "editors and owners should have pretty much the same powers"): this map's own design (docs/API.md
// "Map designs"; 21 Nov 2026, the user's wish, free on every plan): a picture for the sea,
// the countries' colours, the names' and grid's, for when chosen colours make them hard to
// see, and the country under the pointer's (23 Nov 2026, the user's wish). One design per map
// style (22 Nov 2026, the user's wish): this is the one for the map's style (`styleId`), and
// another style keeps its own (SettingsPanel keys it by style). Everyone who opens the map sees
// it, share links too. Each change shows on the map at once and is saved a moment later
// (useMapDesignEditor). As the user drew it (18 Dec 2026): the switch, then the sea beside the
// three colours, then the country colours (a dialog) beside the strings' colours, which are the
// Strings panel's: a button opening it (`onOpenStrings`, null where this person can't open it;
// the user's wish the same day: "a proper button for the strings links").
function MapDesignSection({ map, styleId, onDesignChange, preview, onOpenStrings = null }) {
  const uid = useId();
  const mustVerify = useMustVerifyEmail();
  const [usual, setUsual] = useState(() => readUsualColours(styleId));
  // Read again when the style changes, once the page has it: Black and white's greys reach
  // <html> in the map page's own effect (useMapTheme), which runs after this one
  useEffect(() => {
    const frame = window.requestAnimationFrame(() => setUsual(readUsualColours(styleId)));
    return () => window.cancelAnimationFrame(frame);
  }, [styleId]);
  const editor = useMapDesignEditor({ mapId: map.id, style: styleId, design: designFor(map, styleId), onDesignChange, preview });
  const { design, status, picture, saving } = editor;

  const colour = (key, label) => (
    <div className='py-2'>
      <DesignColourField
        id={`${uid}-${key}`}
        label={label}
        value={design?.[key] ?? null}
        usual={usual[key]}
        onChange={(value) => editor.change({ [key]: value })}
        saving={saving.has(key)}
        labelClassName='text-base'
      />
    </div>
  );

  return (
    <section aria-labelledby={`${uid}-heading`} className='grid gap-5' data-map-design-editor data-design-status={status.state}>
      <div className='grid gap-3'>
        <div className='grid gap-1'>
          <h3 id={`${uid}-heading`} className={SETTINGS_HEADING}>
            This map’s design
          </h3>
          <p className={SETTINGS_NOTE}>Customise the {mapStyleById(styleId).label} style. Each style keeps its own design.</p>
        </div>
        {/* Off until the style has a design; switching it on makes one (as any change does) */}
        <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3' data-design-shown=''>
          <SwitchInput id={`${uid}-shown`} checked={Boolean(design?.shown)} onChange={(e) => editor.change({ shown: e.target.checked })} />
          <span className='grid grid-cols-[auto_auto] items-center justify-start gap-2'>
            <label htmlFor={`${uid}-shown`} className='cursor-pointer text-base'>
              Show this map in its own design
            </label>
            <SavingSpinner saving={saving.has('shown')} />
          </span>
        </div>
      </div>
      <div className={RULED}>
        <SettingsColumns
          left={
            <DesignPictureField
              picture={design?.picture ?? null}
              busy={picture.busy}
              progress={picture.progress}
              locked={mustVerify}
              onChoose={editor.choosePicture}
              onRemove={editor.removePicture}
            />
          }
          right={
            <div className={`grid content-start ${DASHED_ROWS}`} data-design-colours=''>
              {colour('names', 'Country names')}
              {colour('grid', 'Grid lines')}
              {colour('hover', 'Country highlight when hovered')}
            </div>
          }
        />
      </div>
      <div className={RULED}>
        <SettingsColumns
          left={
            <DesignCountryColours
              countries={design?.countries}
              usual={usual.places}
              onChange={editor.setCountryColour}
              onResetAll={() => editor.change({ countries: {} })}
              onRandomise={() => editor.change({ countries: shuffledCountryColours(usual.places, design?.countries) })}
              saving={saving.has('countries')}
            />
          }
          right={
            // The strings' colours are in the Strings panel, each kind's in its tab (25 Nov 2026,
            // the user's wish: "all in one place"); a button straight there (18 Dec 2026)
            <div className='grid content-start justify-items-start gap-2' data-string-colours=''>
              <span className={SETTINGS_SUBHEADING}>String colours</span>
              <p className='text-sm text-atlas-muted' data-string-colours-moved=''>
                {onOpenStrings ? 'Visited and planned, in the Strings panel' : 'In the Strings panel, opened from the country list'}
              </p>
              {onOpenStrings ? (
                <span className='grid justify-start pt-1'>
                  <Button small quiet onClick={onOpenStrings}>
                    Open Strings
                  </Button>
                </span>
              ) : null}
            </div>
          }
        />
      </div>
      {/* No "Saved." line (14 Dec 2026, the user's wish: it made the panel's text jump): a small
          spinner by each line's name while it saves, and words for screen readers only */}
      <p aria-live='polite' className='sr-only'>
        {status.state === 'saving' ? 'Saving…' : status.state === 'saved' ? 'Saved.' : ''}
      </p>
      {status.error ? (
        <p role='alert' className='text-sm font-medium text-status-critical'>
          {status.error}
        </p>
      ) : null}
    </section>
  );
}

export default MapDesignSection;
