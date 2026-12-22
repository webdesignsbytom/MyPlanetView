// How big a JSON body each route may send (audit 2, 22 Dec 2026, S5). Every route used to take
// 2 MB, the open ones too (the contact form, the guess game, /api/offers/seen), and a body is
// read and parsed before the route can refuse it. Photos and videos go straight to storage, so
// only the two imports send long lists: a Polarsteps import (up to 100 trips of up to 1,000
// stops each) and the admin's offers import. Pure, so tested on its own (tests/bodyLimits.test.js).

export const BODY_LIMIT = '100kb';
export const LARGE_BODY_LIMIT = '2000kb';

const LARGE_BODY_PATHS = [
  /^\/api\/maps\/[^/]+\/imports\/polarsteps\/?$/,
  /^\/api\/users\/admin\/offers\/import\/?$/,
];

/** True for an address (req.path, no query) whose route takes the larger body. */
export function takesLargeBody(path) {
  return typeof path === 'string' && LARGE_BODY_PATHS.some((pattern) => pattern.test(path));
}
