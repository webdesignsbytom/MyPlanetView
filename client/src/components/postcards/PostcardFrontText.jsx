import React, { useId } from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
// Utils
import { POSTCARD_FRONT_PRESETS, POSTCARD_LIMITS } from '@/utils/postcards/postcardRules';
import { PHOTO_TAB, PHOTO_TABS, PHOTO_TAB_OFF, PHOTO_TAB_ON } from '@/utils/layout/tabStyles';

const ROWS = Object.freeze([
  { label: 'Ribbon', placeholder: 'Greetings from' },
  { label: 'Big name', placeholder: 'The place’s name' },
  { label: 'Line under it', placeholder: 'What the photo is of' },
]);

/**
 * The words on the front (22 Dec 2026, the user's wish: edit the text, with presets, three rows
 * at most, the card's own to start with): a few presets that fill the three rows from the place's
 * name and its photo's landmark, and the rows themselves, each free to change. `lines` are the
 * three rows as they stand; `onChange(lines)` hands back the new three.
 */
function PostcardFrontText({ lines, place, landmark, onChange, disabled = false }) {
  const uid = useId();
  const presetLines = (preset) => preset.lines(place, landmark || '');
  const isPreset = (preset) => presetLines(preset).every((line, i) => line === lines[i]);
  return (
    <fieldset className='grid gap-2' data-postcard-front-text=''>
      <legend className='text-sm font-medium'>The words on the front</legend>
      <div role='group' aria-label='Wording to start from' className={PHOTO_TABS}>
        {POSTCARD_FRONT_PRESETS.map((preset) => (
          <button
            key={preset.value}
            type='button'
            disabled={disabled}
            aria-pressed={isPreset(preset)}
            data-postcard-preset={preset.value}
            onClick={() => onChange(presetLines(preset))}
            className={`${PHOTO_TAB} ${isPreset(preset) ? PHOTO_TAB_ON : PHOTO_TAB_OFF}`}
          >
            {preset.label}
          </button>
        ))}
      </div>
      <div className='grid gap-3'>
        {ROWS.map((row, i) => (
          <FormField key={row.label} id={`${uid}-row-${i}`} label={row.label} align='start'>
            <TextInput
              value={lines[i]}
              onChange={(e) => onChange(lines.map((line, j) => (j === i ? e.target.value : line)))}
              maxLength={POSTCARD_LIMITS.frontLine}
              placeholder={row.placeholder}
              disabled={disabled}
              data-postcard-front-line={i}
            />
          </FormField>
        ))}
      </div>
    </fieldset>
  );
}

export default PostcardFrontText;
