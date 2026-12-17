// Context
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useHydrated from '@/hooks/useHydrated';
import useMapSettings from '@/hooks/useMapSettings';
// Utils
import { distanceUnitFor, languageCountry } from '@/utils/map/distanceUnits';

/**
 * The unit the viewer reads distances in on a page with no map (the daily landmark; 17 Dec 2026,
 * the user's wish: never both, as the map's Settings chooses the unit): their map setting
 * `distanceUnit` (this browser's copy, then the profile's once signed in), and while it's 'auto'
 * the browser's language's country stands for a map's home. 'km' in the first render, which a
 * pre-rendered page draws as the build did. -> 'km' | 'miles'
 */
export default function useViewerDistanceUnit() {
  const { user } = useAuth();
  const { settings } = useMapSettings({ remote: Boolean(user) });
  const hydrated = useHydrated();
  if (!hydrated) return 'km';
  const languages = typeof navigator === 'undefined' ? [] : navigator.languages?.length ? navigator.languages : [navigator.language];
  return distanceUnitFor(settings.distanceUnit, languageCountry(languages));
}
