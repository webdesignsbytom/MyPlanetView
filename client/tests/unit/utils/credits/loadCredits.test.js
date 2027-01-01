// The credits pages' data (src/utils/credits/loadCredits.js): the photo credits and the landmarks'
// names, the page still whole when the names can't be fetched; each card's random photo; kept for
// the visit once the names are here (1 Jan 2027, when the credits became a page per section).
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { forgetCredits, keptCredits, loadCredits } from '@/utils/credits/loadCredits';
import { loadLandmarks } from '@/hooks/useLandmarks';

vi.mock('@/hooks/useLandmarks', () => ({ loadLandmarks: vi.fn() }));

const landmarkNamed = (sections, slug) =>
  sections
    .find((section) => section.id === 'landmarks')
    .groups.flatMap((group) => group.entries)
    .find((item) => item.id === `landmark:${slug}`);

const NAMED = { all: [{ slug: 'angkor-wat', name: 'Angkor Wat', countryCode: 'KH' }], inPlace: () => [] };

beforeEach(() => {
  vi.clearAllMocks();
  forgetCredits();
});

describe('loadCredits', () => {
  it('names the landmarks as the landmark list does', async () => {
    loadLandmarks.mockResolvedValue(NAMED);
    const sections = await loadCredits();
    expect(sections.map((section) => section.id)).toEqual(['home', 'pages', 'landmarks', 'festivals', 'one-shots']);
    expect(landmarkNamed(sections, 'angkor-wat').name).toBe('Angkor Wat');
    const cambodia = sections.find((section) => section.id === 'landmarks').groups.find((group) => group.id === 'landmarks-kh');
    expect(cambodia.title).toBe('Cambodia');
    expect(cambodia.key).toBe('cambodia');
  });

  it('puts one of its own photos on each section and each country, for their cards', async () => {
    loadLandmarks.mockResolvedValue(NAMED);
    const sections = await loadCredits();
    for (const section of sections) {
      const ids = section.groups.flatMap((group) => group.entries.map((item) => item.id));
      expect(ids).toContain(section.cover.id);
      for (const group of section.groups) expect(group.entries).toContain(group.cover);
    }
  });

  it('keeps the credits for the visit, so the next page draws at once with the same photos', async () => {
    loadLandmarks.mockResolvedValue(NAMED);
    expect(keptCredits()).toBeNull();
    const first = await loadCredits();
    expect(keptCredits()).toBe(first);
    expect(await loadCredits()).toBe(first);
    expect(loadLandmarks).toHaveBeenCalledTimes(1);
  });

  it('names them from their slugs when the list can’t be fetched, and tries the names again next time', async () => {
    loadLandmarks.mockRejectedValue(new Error('offline'));
    const sections = await loadCredits();
    expect(landmarkNamed(sections, 'angkor-wat').name).toBe('Angkor wat');
    expect(keptCredits()).toBeNull();
    loadLandmarks.mockResolvedValue(NAMED);
    expect(landmarkNamed(await loadCredits(), 'angkor-wat').name).toBe('Angkor Wat');
  });
});
