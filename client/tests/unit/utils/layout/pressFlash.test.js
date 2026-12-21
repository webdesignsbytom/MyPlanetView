// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PRESS_FLASH } from '@/utils/layout/pressFlash';

describe('PRESS_FLASH', () => {
  const classes = PRESS_FLASH.split(' ');

  it('turns burgundy with a gold edge and cream icon at once while pressed, never when switched off', () => {
    expect(classes).toEqual(
      expect.arrayContaining([
        'enabled:active:duration-0',
        'enabled:active:bg-(--atlas-red-top)',
        'enabled:active:border-(--atlas-gold-bright)',
        'enabled:active:text-(--atlas-cream)',
      ])
    );
    expect(classes.filter((name) => name.includes('active:') && !name.startsWith('enabled:active:'))).toEqual([]);
  });

  it('fades back when let go, so a quick tap still shows', () => {
    expect(classes).toContain('duration-300');
  });
});
