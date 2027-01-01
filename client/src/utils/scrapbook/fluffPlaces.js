// Where more of a page's fluff can go (components/scrapbook/art/PageFluff.jsx; 25 Dec 2026, the
// user's wish: "all the pages need more of this fluff. not moving anything just adding more little
// things that look pretty around the pages"): the empty places on a page, found from what's on it,
// so nothing on it is moved or covered. Pure: PageFluff measures the page.
// Utils
import { hashOf } from '@/utils/passport/passportBook';

// Whether two boxes come within `gap` of each other
const near = (a, b, gap) => a.x < b.x + b.width + gap && b.x < a.x + a.width + gap && a.y < b.y + b.height + gap && b.y < a.y + a.height + gap;

// What's on the page is sorted into squares this wide, so each place tried is checked only
// against what's near it (the same answer, many times faster on a full page)
const SQUARE = 128;

/**
 * The free places on a page for things of `sizes` (`{ width, height }` each, tried in turn): boxes
 * inside `area` (`{ x, y, width, height }`), `gap` clear of every box in `taken` and `apart` from
 * each other, tried on a grid `step` apart in an order of the page's own (`seed`), so the same page
 * gets the same places. Each is `{ x, y, width, height, index }`, `index` the size it's for; a size
 * with no room left gets none.
 */
export function freePlaces({ area, taken, sizes, gap = 0, apart = 0, step = 16, seed = '' }) {
  const tries = [];
  for (let y = area.y; y <= area.y + area.height; y += step) {
    for (let x = area.x; x <= area.x + area.width; x += step) tries.push([hashOf(`${seed}:${Math.round(x)}:${Math.round(y)}`), x, y]);
  }
  tries.sort((a, b) => a[0] - b[0]);

  const squares = new Map();
  const squaresOf = (left, top, right, bottom, visit) => {
    for (let row = Math.floor(top / SQUARE); row <= Math.floor(bottom / SQUARE); row += 1) {
      for (let column = Math.floor(left / SQUARE); column <= Math.floor(right / SQUARE); column += 1) visit(`${column}:${row}`);
    }
  };
  for (const rect of taken) {
    squaresOf(rect.x - gap, rect.y - gap, rect.x + rect.width + gap, rect.y + rect.height + gap, (key) => {
      if (!squares.has(key)) squares.set(key, []);
      squares.get(key).push(rect);
    });
  }
  const nearTaken = (box) => {
    let found = false;
    squaresOf(box.x, box.y, box.x + box.width, box.y + box.height, (key) => {
      if (!found) found = (squares.get(key) || []).some((rect) => near(box, rect, gap));
    });
    return found;
  };

  const placed = [];
  sizes.forEach((size, index) => {
    const found = tries.find(([, x, y]) => {
      if (x + size.width > area.x + area.width || y + size.height > area.y + area.height) return false;
      const box = { x, y, width: size.width, height: size.height };
      return !placed.some((rect) => near(box, rect, apart)) && !nearTaken(box);
    });
    if (found) placed.push({ x: found[1], y: found[2], width: size.width, height: size.height, index });
  });
  return placed;
}
