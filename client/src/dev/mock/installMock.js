// Mock mode (always on with `npm run dev:mock`; with `npm run dev` only after `?api=mock`):
// the whole API answered in the browser, signed in as a test user, no server needed.
// main.jsx imports this only in development, behind a constant production builds compile
// to false, so none of it ships. `?api=real` turns it off (see main.jsx).
import axios from 'axios';
import { createElement } from 'react';
import { createRoot } from 'react-dom/client';
import { httpClient } from '@/api/client';
import { setStoredItem } from '@/utils/functions/safeStorage';
import { MOCK_MARKER, mockAdapter } from './mockAdapter';
import { installUploadInterceptor } from './mockXhr';
import { installOfferClickInterceptor } from './offerClicks';
import { loadStore, setMockRole } from './store';
import MockBadge from './MockBadge';
import { registerAccountRoutes } from './handlers/account';
import { registerMapRoutes } from './handlers/maps';
import { registerTripRoutes } from './handlers/trips';
import { registerPhotoRoutes } from './handlers/photos';
import { registerVideoRoutes } from './handlers/videos';
import { registerDataExportRoutes } from './handlers/dataExport';
import { registerMomentRoutes } from './handlers/moments';
import { registerCountryMapRoutes } from './handlers/countryMaps';
import { registerSharingRoutes } from './handlers/sharing';
import { registerAdminRoutes } from './handlers/admin';
import { registerBillingRoutes } from './handlers/billing';
import { registerPromoCodeRoutes } from './handlers/promoCodes';
import { registerCreatorPayoutRoutes } from './handlers/creatorPayouts';
import { registerOfferAdminRoutes } from './handlers/offerAdmin';
import { registerOfferRoutes } from './handlers/offers';
import { registerPassportRoutes } from './handlers/passport';
import { registerAchievementRoutes } from './handlers/achievements';
import { registerThemeRoutes } from './handlers/themes';
import { PHOTO_THEMES_ON } from '@/utils/constants/features';
import { registerChallengeRoutes } from './handlers/challenges';
import { registerVsRoutes } from './handlers/vs';
import { registerTravelCopyRoutes } from './handlers/travelCopies';
import { registerMapDesignRoutes } from './handlers/mapDesigns';
import { registerFeedbackRoutes } from './handlers/feedback';
import { registerGiftRoutes } from './handlers/gifts';
import { registerShopRoutes } from './handlers/shop';
import { registerImportRoutes } from './handlers/imports';
import { registerCollectingRoutes } from './handlers/collecting';
import { registerCapitalRoutes } from './handlers/capitals';
import { registerPhotoTagRoutes } from './handlers/photoTags';
import { registerOneShotRoutes } from './handlers/oneShots';
import { registerBucketListRoutes } from './handlers/bucketList';
import { registerMapStringRoutes } from './handlers/mapStrings';
import { registerReferralRoutes } from './handlers/referrals';
import { registerGuessGameRoutes } from './handlers/guessGames';
import { registerPhotoShowRoutes } from './handlers/photoShows';
import { registerPostcardRoutes } from './handlers/postcards';
import { registerFlightRoutes } from './handlers/flights';
import { registerCommunityRoutes } from './handlers/community';

export function installMock() {
  // ?mockRole=ADMIN or DEVELOPER switches the test user's role, and is remembered
  const role = new URLSearchParams(window.location.search).get('mockRole');
  if (role) setMockRole(role.toUpperCase());

  loadStore();
  registerAccountRoutes();
  registerMapRoutes();
  registerCountryMapRoutes();
  registerTripRoutes();
  registerPhotoRoutes();
  registerVideoRoutes();
  registerDataExportRoutes();
  registerMomentRoutes();
  registerSharingRoutes();
  registerAdminRoutes();
  registerBillingRoutes();
  registerPromoCodeRoutes();
  registerCreatorPayoutRoutes();
  registerOfferAdminRoutes();
  registerOfferRoutes();
  registerPassportRoutes();
  registerAchievementRoutes();
  // The monthly photo themes, while they're on (utils/constants/features.js): off, every theme
  // route finds no handler, a 404, as the server answers
  if (PHOTO_THEMES_ON) registerThemeRoutes();
  registerChallengeRoutes();
  registerVsRoutes();
  registerTravelCopyRoutes();
  registerMapDesignRoutes();
  registerFeedbackRoutes();
  registerGiftRoutes();
  registerShopRoutes();
  registerImportRoutes();
  registerCollectingRoutes();
  registerCapitalRoutes();
  registerPhotoTagRoutes();
  registerOneShotRoutes();
  registerBucketListRoutes();
  registerMapStringRoutes();
  registerReferralRoutes();
  registerGuessGameRoutes();
  registerPhotoShowRoutes();
  registerPostcardRoutes();
  registerFlightRoutes();
  registerCommunityRoutes();

  // Every request goes to the adapter: the API client, the global axios (media uploads)
  // and the photo upload XHR
  httpClient.defaults.adapter = mockAdapter;
  axios.defaults.adapter = mockAdapter;
  installUploadInterceptor();
  // A travel offer card's link (/go/:offerId on the API) is counted and followed here
  installOfferClickInterceptor();

  // AuthProvider only checks the session when this flag is set, so you start signed in
  setStoredItem('isLoggedIn', 'true');

  const host = document.createElement('div');
  host.id = 'mock-mode-badge';
  document.body.appendChild(host);
  createRoot(host).render(createElement(MockBadge));

  console.info(`[${MOCK_MARKER}] Mock mode: signed in as the test user; every API call is answered in the browser.`);
}
