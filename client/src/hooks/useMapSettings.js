import { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { getMapSettings, putMapSettings } from '@/api/travelApi';
// Utils
import { setStoredItem } from '@/utils/functions/safeStorage';
import { MAP_SETTINGS_STORAGE_KEY, cleanMapSettings, keptMapSettings } from '@/utils/map/mapSettings';

const SAVE_DELAY_MS = 800;

// Save what's waiting in `pendingRef` to the profile, once
function savePending(pendingRef) {
  const pending = pendingRef.current;
  pendingRef.current = null;
  if (!pending) return;
  putMapSettings(pending).catch(() => {
    // Saving failed: the browser copy still holds them; try again on the next change
  });
}

/**
 * The viewer's map preferences. Always kept in this browser, which gives the first paint;
 * when `remote` (signed in) they're also loaded from the profile (and that copy kept in
 * this browser) and saved to it, a moment after the last change. `loaded`: the profile's
 * answer is in (or failed), or there's none to wait for; what's kept once per account
 * (`welcomeShown`, `countriesAsked`) is only sure after it.
 */
export default function useMapSettings({ remote = false } = {}) {
  const [settings, setSettings] = useState(keptMapSettings);
  const [answered, setAnswered] = useState(false);
  const changedRef = useRef(false);

  // Signed in: the profile's settings win over this browser's. The page draws with this
  // browser's copy first; the profile's are kept here too, so the next visit starts with
  // them rather than redrawing in another style once they arrive. A profile with none saved
  // (a new account) gets the defaults, not this browser's copy, which may be another
  // account's (2 Jan 2027, the user's report: a new account was shown "Where have you been?"
  // and not the welcome, as the copy said it had been welcomed).
  useEffect(() => {
    if (!remote) return undefined;
    let cancelled = false;
    getMapSettings()
      .then(({ mapSettings }) => {
        if (cancelled || changedRef.current) return;
        const clean = cleanMapSettings(mapSettings);
        setStoredItem(MAP_SETTINGS_STORAGE_KEY, JSON.stringify(clean));
        // Unchanged: keep the same object, so nothing re-renders
        setSettings((prev) => (JSON.stringify(prev) === JSON.stringify(clean) ? prev : clean));
      })
      .catch(() => {
        // The endpoint is unavailable: this browser's copy stands
      })
      .finally(() => {
        if (!cancelled) setAnswered(true);
      });
    return () => {
      cancelled = true;
    };
  }, [remote]);

  // Save after a change: to this browser at once, to the profile after a pause. The
  // settings waiting for that pause are kept here, so leaving the page during it still
  // saves them (otherwise the profile's older copy wins on the next visit)
  const pendingRef = useRef(null);
  useEffect(() => {
    if (!changedRef.current) return undefined;
    setStoredItem(MAP_SETTINGS_STORAGE_KEY, JSON.stringify(settings));
    if (!remote) {
      pendingRef.current = null;
      return undefined;
    }
    pendingRef.current = settings;
    const timer = setTimeout(() => savePending(pendingRef), SAVE_DELAY_MS);
    return () => clearTimeout(timer);
  }, [settings, remote]);
  useEffect(() => () => savePending(pendingRef), []);

  const updateSetting = useCallback((key, value) => {
    changedRef.current = true;
    setSettings((prev) => cleanMapSettings({ ...prev, [key]: value }));
  }, []);

  return { settings, updateSetting, loaded: !remote || answered };
}
