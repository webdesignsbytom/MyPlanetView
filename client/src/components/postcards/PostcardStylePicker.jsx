import React, { useId } from 'react';
// Utils
import { POSTCARD_STYLE_CHOICES } from '@/utils/postcards/postcardRules';
import { paletteFor } from '@/utils/postcards/drawPostcard';
import { POSTCARD_TICKET_SWATCHES } from '@/utils/constants/brandColours';
import { CHOICE_LABEL, postcardChoice } from '@/utils/postcards/postcardLook';

/**
 * The postcard's style (26 Nov 2026): Classic, Vintage, Airmail or Night, or (24 Dec 2026) one of
 * the three tickets, each a radio card with a swatch of its paper and lettering (the canvas's own
 * colours, brandColours.js POSTCARD_COLOURS and POSTCARD_TICKET_SWATCHES, as the card is drawn in
 * them), its name and a few words.
 */
function PostcardStylePicker({ value, onChange, disabled = false }) {
  const uid = useId();
  return (
    <fieldset className='grid gap-2'>
      {/* Its ticket names it (PostcardPartTicket) */}
      <legend className='sr-only'>Style</legend>
      <div className='grid grid-cols-1 gap-2 sm:grid-cols-2'>
        {POSTCARD_STYLE_CHOICES.map((choice) => {
          const p = POSTCARD_TICKET_SWATCHES[choice.value] ?? paletteFor(choice.value);
          const chosen = value === choice.value;
          return (
            <label
              key={choice.value}
              data-postcard-style={choice.value}
              className={`${postcardChoice(chosen)} ${CHOICE_LABEL} justify-start! text-left`}
            >
              <input
                type='radio'
                name={`${uid}-style`}
                value={choice.value}
                checked={chosen}
                disabled={disabled}
                onChange={() => onChange(choice.value)}
                className='sr-only'
              />
              {/* The card in small: its paper, edge and lettering */}
              <span
                aria-hidden='true'
                data-keep-colour=''
                className='grid h-6 w-9 place-items-center border-2 text-2xs'
                style={{ background: p.paper, borderColor: choice.value === 'airmail' ? p.stripes[0] : p.edge, color: p.lettering }}
              >
                Aa
              </span>
              <span className='grid leading-tight'>
                <span>{choice.label}</span>
                <span className='text-2xs font-normal opacity-80'>{choice.hint}</span>
              </span>
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}

export default PostcardStylePicker;
