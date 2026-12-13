import { useLayoutEffect, useRef } from 'react';
// Utils
import { focusIsLoose, isTypingTarget, modalOpen, movesMap, shortcutFor } from '@/utils/map/mapShortcuts';

/**
 * The map's keyboard shortcuts (utils/map/mapShortcuts.js; 13 Dec 2026, the user's idea). While
 * `enabled` (the viewer's setting, the map drawn), a key from the list calls `onShortcut(id)`,
 * unless it's typed in a box, a dialog that keeps the keys is open, or Ctrl, Alt or Cmd is held.
 * The arrows, + − and 0 move the map whenever focus is nowhere in particular and no panel is
 * open (`canMove`): the map's SVG takes the focus and the key, as if it had been focused already
 * (its keyboard hint shows then), so a key held down carries on moving it.
 *
 * Layout effects, not effects: the listener is there in the same step as the render that enables
 * it (the map's loading screen lifting), so a key pressed straight after isn't lost, as it was
 * to the e2e tests now and then in the moment before an effect ran.
 */
export default function useMapShortcuts({ enabled, canMove = true, onShortcut }) {
  const onShortcutRef = useRef(onShortcut);
  const canMoveRef = useRef(canMove);
  useLayoutEffect(() => {
    onShortcutRef.current = onShortcut;
    canMoveRef.current = canMove;
  }, [onShortcut, canMove]);

  useLayoutEffect(() => {
    if (!enabled) return undefined;
    const onKeyDown = (e) => {
      if (e.defaultPrevented || e.repeat || isTypingTarget(e.target) || modalOpen()) return;
      const id = shortcutFor(e);
      if (id) {
        e.preventDefault();
        onShortcutRef.current?.(id);
        return;
      }
      if (!movesMap(e) || !canMoveRef.current || !focusIsLoose(e.target)) return;
      const map = document.querySelector('#main-content svg[role="application"]');
      if (!map) return;
      e.preventDefault();
      map.focus({ preventScroll: true });
      map.dispatchEvent(new KeyboardEvent('keydown', { key: e.key, code: e.code, shiftKey: e.shiftKey, bubbles: true, cancelable: true }));
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [enabled]);
}
