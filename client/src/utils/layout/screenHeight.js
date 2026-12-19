/**
 * The screen's height with the browser's bars showing (CSS's 100svh), so a phone's toolbar
 * sliding away as the page scrolls doesn't change it (window.innerHeight does, and a book sized
 * by it jumped as the page scrolled); window.innerHeight where the browser doesn't know svh.
 */
export function screenHeight() {
  if (typeof document === 'undefined' || !document.body) return typeof window === 'undefined' ? 0 : window.innerHeight;
  const probe = document.createElement('div');
  probe.style.cssText = 'position:absolute;top:0;left:0;width:0;height:100svh;visibility:hidden;pointer-events:none';
  document.body.appendChild(probe);
  const height = probe.offsetHeight;
  probe.remove();
  return height || window.innerHeight;
}
