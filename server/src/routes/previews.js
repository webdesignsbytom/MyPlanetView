// Link previews (docs/API.md "Link previews"): for the chat apps' and social sites' preview bots,
// which the site's host sends here. Anyone; a link that opens nothing counts against a lookup
// limit per IP, as a share link's does.
import { Router } from 'express';
import { previewImageHandler, previewMatchesNothing, previewPageHandler } from '../controllers/previews.js';
import { createDbRateLimiter } from '../middleware/dbRateLimit.js';
import { LINK_PREVIEW_RATE_LIMIT } from '../utils/constants/rateLimitConstants.js';

const router = Router();
const unknownLinkLimiter = createDbRateLimiter({ ...LINK_PREVIEW_RATE_LIMIT, when: previewMatchesNothing });

router.get('/page', unknownLinkLimiter, previewPageHandler);
router.get('/image/:kind/:file', previewImageHandler);

export default router;
