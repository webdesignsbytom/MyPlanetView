// What the plan stamp in Settings' "Plan" says (19 Dec 2026, the user's wish: "a stamp for your
// plan level. a cool stamp like we have in the stats panel"): the map's plan as a class of
// travel, in capitals, with a star for each step up (Economy one, Business two, First Class
// three), and a line on why the map is on it. Pure, for the stamp and its tests.
import { planOf } from '@/utils/constants/plans';

// The stars on each plan's stamp
const STARS = Object.freeze({ FREE: 1, REGULAR: 2, PREMIUM: 3 });

/** The class a plan travels in: "Economy Class", "Business Class", "First Class". */
export const travelClass = (planId) => {
  const name = planOf(planId || 'FREE').name;
  return /\bClass$/.test(name) ? name : `${name} Class`;
};

/**
 * The stamp's words for a plan id (`map.plan.id`; Economy's when there's none): `name` ("Business
 * Class"), `word` its first word in capitals ("BUSINESS") over "CLASS", and `stars`, 1 to 3.
 */
export function planStampWords(planId) {
  const id = STARS[planId] ? planId : 'FREE';
  const name = travelClass(id);
  return { id, name, word: name.replace(/\s*Class$/, '').toUpperCase(), stars: STARS[id] };
}

/**
 * Why the map is on its plan, for its owner (`map.tier`, docs/API.md "Map limits"): the main map
 * on the account's plan, an extra map on it too, one of the free maps on Economy, or locked.
 * Null when the reply has no plan (never the owner's).
 */
export function mapPlanLine(map) {
  if (!map?.tier) return null;
  const account = planOf(map.accountPlan?.id || 'FREE').name;
  if (map.tier === 'LOCKED') return 'This map is locked: pay for an extra map and you can add to it again.';
  if (map.isDefault) return `Your main map, so it travels on your ${account} plan.`;
  // All of an account's maps are on its plan (25 Dec 2026): its 3 free maps and any extra ones
  if (map.tier === 'PLAN') return `Like all your maps, it travels on your ${account} plan.`;
  return 'One of your free maps, so it travels Economy.';
}
