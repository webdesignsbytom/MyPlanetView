// The challenges advert drawn as a challenge's own ticket, filling any box (components/plans/
// HouseChallengeFill.jsx; 31 Dec 2026, the user's wish: each set of adverts in its own look): its
// boarding pass's fields, its sample race on the leaderboard, its podium, and the parts it leaves
// out where they don't fit.
import { CHALLENGE_LIMITS } from '@/utils/challenges/challengeRules';
import { STATUS_WORDS, countParts, measureLabel, ordinal, podiumMedal } from '@/utils/challenges/challengeWords';

// The status stamped beside a running challenge's title, as the list's tickets stamp it
// (components/challenges/ChallengeListCard.jsx STATUS_LOOK.RUNNING: filled faintly while it's on)
export const CHALLENGE_STATUS = STATUS_WORDS.RUNNING;
export const CHALLENGE_STATUS_LOOK = 'border-atlas-gold bg-atlas-gold/15 text-atlas-gold';

/**
 * The ticket's fields, as a challenge's ticket has them (a small gold label over each value): what
 * it counts (`measure`, the page's own name for it), when (`when`), and how many can be in one (the
 * server's cap, the same for every plan).
 */
export function challengeFields({ measure = 'COUNTRIES', when = 'This year' } = {}) {
  return [
    { key: 'counts', label: 'Counts', value: measureLabel(measure) },
    { key: 'when', label: 'When', value: when },
    { key: 'people', label: 'People', value: `Up to ${CHALLENGE_LIMITS.members}` },
  ];
}

/**
 * The sample race's leaderboard rows, as the challenge's page draws them (ChallengeLeaderboard):
 * `board` (`{ name, count, isYou?, gain? }`, the most first) with each one's place, medal (a race
 * still on: the podium's, for a score above nought), number and its words, and their gain since you
 * last looked. Equal counts share a place, as the page's do.
 */
export function challengeBoard({ measure = 'COUNTRIES', board = [] } = {}) {
  return board.map((member) => {
    const rank = board.findIndex((other) => other.count === member.count) + 1;
    const { number, words } = countParts(measure, member.count);
    return {
      name: member.name,
      isYou: Boolean(member.isYou),
      rank,
      place: ordinal(rank),
      medal: podiumMedal({ rank, count: member.count }),
      number,
      words,
      gain: member.gain ? countParts(measure, member.gain).number : null,
    };
  });
}

/**
 * The parts each layout leaves out, in turn, while the words don't fit: in a column or a row the
 * gain since you last looked, the leaderboard's third row, the small title, the status stamp, the
 * ticket's fields, the leaderboard, then a column's stub along its top, and last the line of what
 * it is. In a strip or a slim one (one row), the small title, the status stamp, the podium's medals,
 * then the line of what it is. The hook and the button always stay.
 */
export const CHALLENGE_DROPS = Object.freeze({
  column: Object.freeze(['gain', 'third', 'kicker', 'stamp', 'fields', 'board', 'stub', 'info']),
  row: Object.freeze(['gain', 'third', 'kicker', 'stamp', 'fields', 'board', 'info']),
  strip: Object.freeze(['kicker', 'stamp', 'podium', 'info']),
  slim: Object.freeze(['kicker', 'podium', 'info']),
});

/** Whether `part` shows in `layout` after `level` parts have been left out. */
export function challengeShows(layout, level, part) {
  const at = (CHALLENGE_DROPS[layout] ?? []).indexOf(part);
  return at < 0 || at >= level;
}

// The room round the ticket (the ground's padding, its edge) and round the podium, at --fill-s 1
const GROUND_PAD = { strip: 12, slim: 4.8 };
const PODIUM_PAD = { strip: 20, slim: 6.4 };

/**
 * The podium's medals in a strip or a slim one, in CSS pixels for a box `width` × `height` at
 * `scale`: the winner's (`gold`) and the others' (`other`); in a strip as big as the ticket's height
 * leaves room for (never past their size at --fill-s 1, scaled), in a slim one as tall as the row
 * leaves under their places (never past a list photo's size). Null in a column or a row (they show
 * the leaderboard).
 */
export function challengePodium(layout, height, scale) {
  if (!(layout === 'strip' || layout === 'slim') || !(height > 0) || !(scale > 0)) return null;
  const inner = height - 2 * GROUND_PAD[layout] * scale - 2;
  const room = inner - 2 * PODIUM_PAD[layout] * scale;
  // Its place under it: the label's line and the gap over it
  const label = Math.max(10, 11 * scale) + 3;
  const gold = Math.round(Math.max(24, layout === 'slim' ? Math.min(room - label, 48) : Math.min(room * 0.42, 56 * scale)));
  return { gold, other: Math.round(gold * 0.84) };
}
