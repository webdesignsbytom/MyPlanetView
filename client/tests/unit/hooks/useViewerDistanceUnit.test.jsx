// The unit the viewer reads distances in on a page with no map (the daily landmark): their map
// setting, the profile's once signed in, else the browser's language's country.
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import useViewerDistanceUnit from '@/hooks/useViewerDistanceUnit';
import { AuthContext } from '@/auth/AuthContext';
import { getMapSettings } from '@/api/travelApi';
import { MAP_SETTINGS_STORAGE_KEY } from '@/utils/map/mapSettings';
import { authValue, signedIn } from '../pages/renderPage';

vi.mock('@/api/travelApi', () => ({ getMapSettings: vi.fn(), putMapSettings: vi.fn() }));

const withAuth =
  (auth) =>
  ({ children }) => <AuthContext.Provider value={auth}>{children}</AuthContext.Provider>;
const unitWith = (auth = authValue()) => renderHook(() => useViewerDistanceUnit(), { wrapper: withAuth(auth) }).result;
const keep = (settings) => localStorage.setItem(MAP_SETTINGS_STORAGE_KEY, JSON.stringify(settings));
const speaks = (languages) => vi.spyOn(navigator, 'languages', 'get').mockReturnValue(languages);

beforeEach(() => {
  vi.resetAllMocks();
  getMapSettings.mockResolvedValue({ mapSettings: null });
  speaks(['de-DE']);
});
afterEach(() => vi.restoreAllMocks());

describe('useViewerDistanceUnit', () => {
  it('follows the unit chosen in the map’s Settings, whatever the language', () => {
    speaks(['en-US']);
    keep({ distanceUnit: 'km' });
    expect(unitWith().current).toBe('km');
    keep({ distanceUnit: 'miles' });
    speaks(['de-DE']);
    expect(unitWith().current).toBe('miles');
  });

  it('while unchosen, is miles for a browser in American or British English, else km', () => {
    expect(unitWith().current).toBe('km');
    speaks(['en-US', 'en']);
    expect(unitWith().current).toBe('miles');
    speaks(['en-GB']);
    expect(unitWith().current).toBe('miles');
  });

  it('signed in, takes the profile’s unit', async () => {
    getMapSettings.mockResolvedValue({ mapSettings: { distanceUnit: 'miles' } });
    const result = unitWith(signedIn());
    await waitFor(() => expect(result.current).toBe('miles'));
    expect(getMapSettings).toHaveBeenCalledTimes(1);
  });

  it('signed out, never asks the server', () => {
    unitWith();
    expect(getMapSettings).not.toHaveBeenCalled();
  });

  it('is km in the first render, as the build pre-renders it', () => {
    keep({ distanceUnit: 'miles' });
    function Shows() {
      return <span>{useViewerDistanceUnit()}</span>;
    }
    const html = renderToString(
      <AuthContext.Provider value={authValue()}>
        <Shows />
      </AuthContext.Provider>,
    );
    expect(html).toBe('<span>km</span>');
  });
});
