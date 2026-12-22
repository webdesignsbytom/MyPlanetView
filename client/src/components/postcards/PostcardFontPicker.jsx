import React, { useId } from 'react';
// Utils
import { FRONT_FACES, MESSAGE_FACES } from '@/utils/postcards/drawPostcard';
import { POSTCARD_FRONT_FONT_CHOICES, POSTCARD_MESSAGE_FONT_CHOICES } from '@/utils/postcards/postcardRules';

const GROUPS = Object.freeze({
  front: { legend: 'Lettering on the front', choices: POSTCARD_FRONT_FONT_CHOICES, faces: FRONT_FACES },
  message: { legend: 'Handwriting for your message', choices: POSTCARD_MESSAGE_FONT_CHOICES, faces: MESSAGE_FACES },
});

// A face's CSS: its family, and its weight and italic (the canvas's "italic 400" is two properties)
const swatchStyle = (face) => ({
  fontFamily: face.family,
  fontWeight: face.weight.replace('italic', '').trim() || undefined,
  fontStyle: face.weight.includes('italic') ? 'italic' : undefined,
});

/**
 * The postcard's fonts (22 Dec 2026, the user's wish): `group` 'front' (the big place name's
 * lettering) or 'message' (the hand the message and the names are written in). Each choice is a
 * radio card with a swatch in its own face, its name and a few words, as the style picker's are.
 */
function PostcardFontPicker({ group, value, onChange, disabled = false }) {
  const uid = useId();
  const { legend, choices, faces } = GROUPS[group];
  return (
    <fieldset className='grid gap-2' data-postcard-fonts={group}>
      <legend className='text-sm font-medium'>{legend}</legend>
      <div className={`grid grid-cols-2 gap-2 ${choices.length === 3 ? 'sm:grid-cols-3' : 'sm:grid-cols-4'}`}>
        {choices.map((choice) => {
          const chosen = value === choice.value;
          return (
            <label
              key={choice.value}
              data-postcard-font={choice.value}
              className={`relative grid min-w-0 cursor-pointer content-start gap-1 border-2 p-2 transition has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-colour6 ${
                chosen ? 'paper-aged border-poster-red shadow-paper' : 'border-dashed border-poster-brown/60 hover:border-solid hover:border-poster-brown'
              }`}
            >
              <input
                type='radio'
                name={`${uid}-${group}`}
                value={choice.value}
                checked={chosen}
                disabled={disabled}
                onChange={() => onChange(choice.value)}
                className='sr-only'
              />
              <span aria-hidden='true' className='grid min-h-10 place-items-center overflow-hidden text-2xl leading-tight' style={swatchStyle(faces[choice.value])}>
                {choice.sample}
              </span>
              <span className='min-w-0 break-words font-travel text-sm uppercase leading-tight tracking-wide'>{choice.label}</span>
              <span className='text-2xs opacity-80'>{choice.hint}</span>
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}

export default PostcardFontPicker;
