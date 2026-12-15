import { Router } from 'express';
import {
  getSharedBadgesHandler,
  getSharedBadgeStoryHandler,
  getSharedBadgeStoriesHandler,
  getSharedOneShotsHandler,
  getSharedCountryListsHandler,
  getSharedGoalsHandler,
  getSharedHandler,
  getSharedMomentsHandler,
  getSharedPassportHandler,
  getSharedPhotoHandler,
  getSharedPhotosHandler,
  getSharedPhotoGroupsHandler,
  getSharedPhotoSearchHandler,
  getSharedPhotoTagsHandler,
  getSharedTripSeenHandler,
  getSharedThemeAlbumHandler,
  getSharedPinHandler,
  getSharedPinDetailsHandler,
  getSharedPinsHandler,
  getSharedSubdivisionsHandler,
  getSharedThemesHandler,
} from '../controllers/shared.js';
import { attachUserIfPresent } from '../middleware/auth.js';
import { photoThemesOnly } from '../middleware/photoThemes.js';
import { createDbRateLimiter } from '../middleware/dbRateLimit.js';
import { shareCodeMatchesNothing } from '../middleware/shareLookup.js';
import {
  SHARE_BROWSE_RATE_LIMIT,
  SHARE_LOOKUP_RATE_LIMIT,
} from '../utils/constants/rateLimitConstants.js';

// Mounted at /api/shared. Anyone may open a share link; a signed-in member keeps their role.
// Every route is under the lookup limit, where codes would be guessed: opening a link
// always counts, a photo or moment request only when its code matches nothing (one
// count for both). Browsing an open link has its own, looser count.
const router = Router();
const shareLookupLimiter = createDbRateLimiter(SHARE_LOOKUP_RATE_LIMIT);
const failedLookupLimiter = createDbRateLimiter({
  ...SHARE_LOOKUP_RATE_LIMIT,
  when: (req) => shareCodeMatchesNothing(req.params.code),
});
const shareBrowseLimiter = createDbRateLimiter(SHARE_BROWSE_RATE_LIMIT);

router.use(attachUserIfPresent);

router.get('/:code', shareLookupLimiter, getSharedHandler);
router.get('/:code/photos', failedLookupLimiter, shareBrowseLimiter, getSharedPhotosHandler);
router.get('/:code/photos/:photoId', failedLookupLimiter, shareBrowseLimiter, getSharedPhotoHandler);
// A map link's photo folders, a trip link's landmarks and One Shots seen (docs/API.md "Photo folders", "Seen on a trip")
router.get('/:code/photo-groups', failedLookupLimiter, shareBrowseLimiter, getSharedPhotoGroupsHandler);
// A map link's photo tags and search (docs/API.md "Photo tags and search"): reads only
router.get('/:code/tags', failedLookupLimiter, shareBrowseLimiter, getSharedPhotoTagsHandler);
router.get('/:code/photo-search', failedLookupLimiter, shareBrowseLimiter, getSharedPhotoSearchHandler);
router.get('/:code/seen', failedLookupLimiter, shareBrowseLimiter, getSharedTripSeenHandler);
router.get('/:code/moments', failedLookupLimiter, shareBrowseLimiter, getSharedMomentsHandler);
router.get('/:code/country-lists', failedLookupLimiter, shareBrowseLimiter, getSharedCountryListsHandler);
router.get('/:code/passport', failedLookupLimiter, shareBrowseLimiter, getSharedPassportHandler);
router.get('/:code/badges', failedLookupLimiter, shareBrowseLimiter, getSharedBadgesHandler);
router.get('/:code/badges/:badgeKey', failedLookupLimiter, shareBrowseLimiter, getSharedBadgeStoryHandler);
router.get('/:code/badge-stories', failedLookupLimiter, shareBrowseLimiter, getSharedBadgeStoriesHandler);
router.get('/:code/one-shots', failedLookupLimiter, shareBrowseLimiter, getSharedOneShotsHandler);
router.get('/:code/goals', failedLookupLimiter, shareBrowseLimiter, getSharedGoalsHandler);
router.get('/:code/themes', photoThemesOnly, failedLookupLimiter, shareBrowseLimiter, getSharedThemesHandler);
router.get('/:code/themes/:themeId/photos', photoThemesOnly, failedLookupLimiter, shareBrowseLimiter, getSharedThemeAlbumHandler);
// Country maps: one country's states visited and pins (?country=US), and one pin
router.get('/:code/subdivisions', failedLookupLimiter, shareBrowseLimiter, getSharedSubdivisionsHandler);
router.get('/:code/pins', failedLookupLimiter, shareBrowseLimiter, getSharedPinsHandler);
router.get('/:code/pins/:pinId', failedLookupLimiter, shareBrowseLimiter, getSharedPinHandler);
router.get('/:code/pin-details', failedLookupLimiter, shareBrowseLimiter, getSharedPinDetailsHandler);

export default router;
