import { describe, expect, it } from 'vitest';
import { backToMapWords } from '@/utils/trips/backToMap';

// 20 Dec 2026, the user's wish: a way back to the map at the foot of a trip's page
describe('backToMapWords', () => {
  it('goes back to the trip’s own map when you can open it', () => {
    expect(backToMapWords({ title: 'Italy', mapId: 'm1', mapName: 'Charlie & Alex', canOpenMap: true })).toEqual({
      title: 'Back to the map',
      text: 'See this trip among the rest of Charlie & Alex.',
      link: { to: '/maps/m1', label: 'Back to the map', description: 'Go back to Charlie & Alex' },
    });
    expect(backToMapWords({ mapId: 'm1', canOpenMap: true }).text).toBe('See this trip among the rest of the map.');
  });

  it('opens your own map when you were added to the trip alone', () => {
    const words = backToMapWords({ title: 'Stag do', mapId: 'm9', canOpenMap: false });
    expect(words.title).toBe('Back to your map');
    expect(words.link).toEqual({ to: '/map', label: 'Open your map', description: 'Go to your My Planet View map' });
  });
});
