// The reasons the map page says "This map can't be opened", each on a dev page of its own (dev
// server only, /dev/map-error/<reason>; 9 Dec 2026, the user's wish: to make the screen look
// better for each), with the words the map page shows for it. Only the dev page imports this.
import { NO_RESPONSE_MESSAGE } from '@/api/client';
import {
  DEV_MAP_ERROR_NOT_FOUND_PAGE_URL,
  DEV_MAP_ERROR_OFFLINE_PAGE_URL,
  DEV_MAP_ERROR_SESSION_PAGE_URL,
} from '@/utils/constants/routes';

export const MAP_ERROR_REASONS = {
  // The session ended while the tab stayed open (the database reseeded, signed out in another
  // tab, 7 days unused): the server's EVENT_MESSAGES.noValidSession
  session: { path: DEV_MAP_ERROR_SESSION_PAGE_URL, message: 'No valid session found.' },
  // A map that isn't shared with you, was deleted, or an old link: the server's
  // EVENT_MESSAGES.mapNotFound
  notFound: { path: DEV_MAP_ERROR_NOT_FOUND_PAGE_URL, message: "That map doesn't exist, or it hasn't been shared with you." },
  // The server down, or offline: the API client's own words for a request with no answer
  offline: { path: DEV_MAP_ERROR_OFFLINE_PAGE_URL, message: NO_RESPONSE_MESSAGE },
};
