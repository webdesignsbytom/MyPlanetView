import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARD_FORMAT_KEY, FORMAT_CHOICES, keepCardFormat, keptCardFormat, storyCardFileName } from '@/utils/shareCard/cardFormatChoice';
import { CARD_FORMATS } from '@/utils/shareCard/drawShareCard';

// The share picture's shape (10 Dec 2026, job 7): a post or a story, kept for the visit

afterEach(() => {
  window.sessionStorage.clear();
  vi.restoreAllMocks();
});

describe('cardFormatChoice', () => {
  it('offers a post, then a story: the shapes the card is drawn in', () => {
    expect(FORMAT_CHOICES.map((choice) => choice.id)).toEqual(['post', 'story']);
    for (const choice of FORMAT_CHOICES) expect(CARD_FORMATS[choice.id], choice.id).toBeDefined();
    expect(FORMAT_CHOICES.map((choice) => choice.label)).toEqual(['Post', 'Story']);
  });

  it('starts as a post, and keeps the shape chosen for the visit', () => {
    expect(keptCardFormat()).toBe('post');
    keepCardFormat('story');
    expect(window.sessionStorage.getItem(CARD_FORMAT_KEY)).toBe('story');
    expect(keptCardFormat()).toBe('story');
    keepCardFormat('poster');
    expect(keptCardFormat()).toBe('post');
    window.sessionStorage.setItem(CARD_FORMAT_KEY, 'reel');
    expect(keptCardFormat()).toBe('post');
  });

  it('carries on with storage off', () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new Error('off');
    });
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('off');
    });
    expect(() => keepCardFormat('story')).not.toThrow();
    expect(keptCardFormat()).toBe('post');
  });

  it('names a story’s file after the card’s', () => {
    expect(storyCardFileName('my-planet-view-map.png')).toBe('my-planet-view-map-story.png');
    expect(storyCardFileName('my-planet-view-2025.PNG')).toBe('my-planet-view-2025-story.png');
    expect(storyCardFileName('')).toBe('my-planet-view-story.png');
  });
});
