import React, { useLayoutEffect, useMemo, useState } from 'react';
// Utils
import { createLoadingProgress } from '@/utils/map/loadingProgress';
import { keptMapSettings } from '@/utils/map/mapSettings';
// Context
import { MapLoadingContext } from './mapLoadingContext';
// Components
import MapStatusScreen from './MapStatusScreen';

/**
 * The map's one loading screen (14 Dec 2026, the user's wish: "Those shouldnt be seperate
 * screens. Just functions lined up on one loading screen"). Opening a map waits on several
 * things in turn: the sign-in check, the map page's code, the map's details, the map's own code,
 * then everything the map shows (MapExperience's jobs). Each of them drew a loading screen of its
 * own, the next one taking the last one's place, and the stamps blinked at each swap. Now each is
 * a step (MapLoadingStep) that only says it's still waiting, and this one screen, drawn once round
 * them all (App's map routes, the share page), stays up while any is waiting: the same stamps,
 * the same bar, filled by the clock and then by the map's jobs (`progress`).
 *
 * It's up from the first frame, before any step has said so, and goes as the first frame after
 * it finds none waiting (an error, a map not found, nothing to set up: their own screens show).
 * Its style is Black and white's greys while a step before the map says the browser kept it
 * (`styleId`); once the map is drawn under it, the map sets its own (useMapTheme).
 * `inMap`: the same screen in the map's place, round a country's own map (MapExperience), whose
 * code and then its states and pins are its two steps (14 Dec 2026, the user's report: two
 * screens of their own in a row, the stamps flashing out and back, on the sea with no bar). The
 * map under it already has its style.
 */
function MapLoading({ children, inMap = false }) {
  // The steps waiting: id → { page, styleId }
  const [steps, setSteps] = useState(() => new Map());
  // Whether the steps have had their first say (after the first frame's layout effects)
  const [started, setStarted] = useState(false);
  const [progress] = useState(createLoadingProgress);
  const [keptStyle] = useState(() => keptMapSettings().style);

  const value = useMemo(
    () => ({
      progress,
      wait: (id, step) =>
        setSteps((before) => {
          const now = before.get(id);
          if (now && now.page === step.page && now.styleId === step.styleId) return before;
          return new Map(before).set(id, step);
        }),
      stop: (id) =>
        setSteps((before) => {
          if (!before.has(id)) return before;
          const after = new Map(before);
          after.delete(id);
          return after;
        }),
    }),
    [progress],
  );

  // After the steps' own layout effects (a child's run first), so all have said they're waiting
  useLayoutEffect(() => setStarted(true), []);

  const up = !started || steps.size > 0;
  // Gone: the next load (another map from the switcher) counts its jobs afresh
  useLayoutEffect(() => {
    if (!up) progress.reset();
  }, [up, progress]);

  const pageStep = [...steps.values()].find((step) => step.page);
  const styleId = inMap ? undefined : pageStep ? pageStep.styleId : steps.size ? undefined : keptStyle;

  return (
    <MapLoadingContext.Provider value={value}>
      {children}
      {up ? <MapStatusScreen loading overlay inMap={inMap} styleId={styleId} progress={progress} /> : null}
    </MapLoadingContext.Provider>
  );
}

export default MapLoading;
