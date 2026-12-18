// The credits page's data (src/utils/credits/loadCredits.js): the photo credits and the landmarks'
// names, the page still whole when the names can't be fetched.
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { loadCredits } from '@/utils/credits/loadCredits';
import { loadLandmarks } from '@/hooks/useLandmarks';

vi.mock('@/hooks/useLandmarks', () => ({ loadLandmarks: vi.fn() }));

const landmarkNamed = (sections, slug) =>
  sections
    .find((section) => section.id === 'landmarks')
    .groups.flatMap((group) => group.entries)
    .find((item) => item.id === `landmark:${slug}`);

beforeEach(() => {
  vi.clearAllMocks();
});

describe('loadCredits', () => {
  it('names the landmarks as the landmark list does', async () => {
    loadLandmarks.mockResolvedValue({ all: [{ slug: 'angkor-wat', name: 'Angkor Wat', countryCode: 'KH' }], inPlace: () => [] });
    const sections = await loadCredits();
    expect(sections.map((section) => section.id)).toEqual(['home', 'pages', 'landmarks', 'festivals', 'one-shots']);
    expect(landmarkNamed(sections, 'angkor-wat').name).toBe('Angkor Wat');
    const cambodia = sections.find((section) => section.id === 'landmarks').groups.find((group) => group.id === 'landmarks-kh');
    expect(cambodia.title).toBe('Cambodia');
  });

  it('names them from their slugs when the list can’t be fetched', async () => {
    loadLandmarks.mockRejectedValue(new Error('offline'));
    const sections = await loadCredits();
    expect(landmarkNamed(sections, 'angkor-wat').name).toBe('Angkor wat');
  });
});
