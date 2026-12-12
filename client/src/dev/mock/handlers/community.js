// Mock mode only: the community counts for the home and Pricing pages (docs/API.md "Community
// counts"), counted over the store (dev/mock/community.js)
import { ok, route } from '../mockAdapter';
import { communityView } from '../community';

export function registerCommunityRoutes() {
  route('GET', '/api/community', () => ok(communityView()));
}
