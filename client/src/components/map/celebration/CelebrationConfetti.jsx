import React, { useMemo } from 'react';
// Styles: the confetti's fall
import '@/styles/celebration.css';
// Utils
import { confettiPieces } from '@/utils/map/celebrations';

/**
 * Paper confetti falling over the whole screen from `start` seconds, when the plane lands, or the
 * other celebrations' picture arrives (utils/map/celebrations.js CELEBRATION_TIMING) (24 Dec 2026, the
 * user's pick from the celebration lab: "adding the confetti from number 2"): each paper from its
 * own place along the top, fluttering and turning as it falls, in the site's gold and cream and
 * the map's colours (utils/map/celebrations.js confettiPieces, the same each time for `seed`).
 * Fills the celebration's screen behind its picture and ticket; decorative, and hidden with
 * reduced motion.
 */
function CelebrationConfetti({ seed, start }) {
  const pieces = useMemo(() => confettiPieces(seed), [seed]);
  return (
    <div aria-hidden='true' className='pointer-events-none absolute inset-0 overflow-hidden [perspective:40rem]' data-celebration-confetti=''>
      {pieces.map((piece) => (
        <span
          key={piece.id}
          className='celebration-confetti absolute top-[-1.5rem] grid'
          style={{
            left: `${piece.left}%`,
            '--confetti-delay': `${Math.round(start * 1000) + piece.delay}ms`,
            '--confetti-duration': `${piece.duration}ms`,
            '--confetti-drift': `${piece.drift}rem`,
            '--confetti-spin': `${piece.spin}deg`,
            '--confetti-flutter': `${piece.flutter}ms`,
          }}
        >
          <span
            className={`celebration-flutter block ${piece.ink} ${piece.round ? 'rounded-full' : 'rounded-[1px]'}`}
            style={{ width: `${piece.width}rem`, height: `${piece.round ? piece.width : piece.width * 0.5}rem` }}
          />
        </span>
      ))}
    </div>
  );
}

export default CelebrationConfetti;
