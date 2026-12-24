import React from 'react';

/**
 * A strip of washi tape, its ends torn (styles/scrapbook.css .scrap-tape): `tone` one of
 * utils/scrapbook/scrapbook.js TAPE_TONES, `pattern` one of TAPE_PATTERNS. Decorative; `className`
 * places and sizes it, `style` can tilt it (`--turn`).
 */
function Tape({ tone = 'mustard', pattern = 'plain', className = '', style }) {
  return <span aria-hidden='true' className={`scrap-tape ${className}`} data-tone={tone} data-pattern={pattern} style={style} />;
}

export default Tape;
