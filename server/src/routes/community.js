import { Router } from 'express';
import { getCommunityHandler } from '../controllers/community.js';

// What members have done on the site, for the public pages (docs/API.md "Community counts"),
// mounted at /api/community (checked against the ad blockers' lists: nothing blocks it)
const router = Router();

router.get('/', getCommunityHandler);

export default router;
