import { PHOTO_THEMES_ON } from '../utils/constants/features.js';
import { sendMessageResponse } from '../utils/responses/responses.js';

/**
 * The monthly photo themes' routes, while they're switched off (utils/constants/features.js):
 * the same 404 as an address that doesn't exist. On, it passes through. Put it before any
 * lookup or rate limit, and after the admin checks on the admin's routes (so those still
 * answer 401 and 403 first).
 */
export function photoThemesOnly(req, res, next) {
  if (PHOTO_THEMES_ON) return next();
  return sendMessageResponse(res, 404, '404 Not Found');
}
