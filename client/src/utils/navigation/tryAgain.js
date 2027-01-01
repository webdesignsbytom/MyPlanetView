import { HOME_PAGE_URL, MAINTENANCE_PAGE_URL } from '@/utils/constants/routes';

/**
 * The maintenance page's "Try again": on the page's own address, the home page (reloading would
 * only show the maintenance page again); drawn at another address, that page again.
 */
export function tryAgainAfterMaintenance(location = window.location) {
  if (location.pathname === MAINTENANCE_PAGE_URL) location.assign(HOME_PAGE_URL);
  else location.reload();
}
