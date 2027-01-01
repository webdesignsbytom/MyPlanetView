import { describe, expect, it, vi } from 'vitest';
import { tryAgainAfterMaintenance } from '@/utils/navigation/tryAgain';
import { HOME_PAGE_URL, MAINTENANCE_PAGE_URL } from '@/utils/constants/routes';

const at = (pathname) => ({ pathname, assign: vi.fn(), reload: vi.fn() });

describe('tryAgainAfterMaintenance', () => {
  it('opens the home page from the maintenance page’s own address', () => {
    const location = at(MAINTENANCE_PAGE_URL);
    tryAgainAfterMaintenance(location);
    expect(location.assign).toHaveBeenCalledWith(HOME_PAGE_URL);
    expect(location.reload).not.toHaveBeenCalled();
  });

  it('reloads the page when drawn at another address', () => {
    const location = at('/pricing');
    tryAgainAfterMaintenance(location);
    expect(location.reload).toHaveBeenCalledTimes(1);
    expect(location.assign).not.toHaveBeenCalled();
  });
});
