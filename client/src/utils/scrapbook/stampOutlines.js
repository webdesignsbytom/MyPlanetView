// The paper of a postage stamp that isn't a rectangle (25 Dec 2026, the user: "do all of them", of
// the ideas for triangle, diamond and round stamps, then "do more of the different shape ones":
// the upside-down triangle, the hexagon, the octagon and the oval too; art/PostageStamp.jsx): its
// outline on a canvas 100 wide, the perforations' holes along its edges (one at each corner, the rest evenly between),
// the clip its print is cut to and the engraved line round the inside of the print. The
// rectangular stamps (upright, wide, tall, square, the block of four) are perforated in CSS instead
// (styles/scrapbook.css .scrap-postage-face).

// The holes' spacing and size, and how far in the print and its frame line sit, on the 100-wide canvas
const GAP = 10.5;
const HOLE = 2.6;
const PRINT_INSET = 7.5;
const FRAME_INSET = 10.5;

const n = (value) => Math.round(value * 100) / 100;

// Each shape's corners on the 100-wide canvas, and its height there (the stamp's shape on the
// page); the hexagon and the octagon as tall as the scenes' own canvas (52 × 60), so none is cut
const POLYGONS = {
  triangle: { height: 96, points: [[50, 0], [100, 96], [0, 96]] },
  'triangle-down': { height: 90, points: [[0, 0], [100, 0], [50, 90]] },
  diamond: { height: 100, points: [[50, 0], [100, 50], [50, 100], [0, 50]] },
  hexagon: { height: 115.47, points: [[50, 0], [100, 28.87], [100, 86.6], [50, 115.47], [0, 86.6], [0, 28.87]] },
  octagon: { height: 115, points: [[29, 0], [71, 0], [100, 29], [100, 86], [71, 115], [29, 115], [0, 86], [0, 29]] },
};
// The round shapes: a circle, and an oval as tall as a stamp
const ELLIPSES = { round: { rx: 50, ry: 50 }, oval: { rx: 50, ry: 62.5 } };

/** Holes along each edge of `points`, the first at its corner. */
function edgeHoles(points) {
  return points.flatMap((from, i) => {
    const to = points[(i + 1) % points.length];
    const length = Math.hypot(to[0] - from[0], to[1] - from[1]);
    const count = Math.max(1, Math.round(length / GAP));
    return Array.from({ length: count }, (_, k) => [n(from[0] + ((to[0] - from[0]) * k) / count), n(from[1] + ((to[1] - from[1]) * k) / count)]);
  });
}

/** The convex polygon `points` with every edge moved `by` inwards. */
export function insetPolygon(points, by) {
  // Which way is in: the polygon's winding on the screen (y down)
  const area = points.reduce((sum, [x, y], i) => {
    const [nx, ny] = points[(i + 1) % points.length];
    return sum + (x * ny - nx * y);
  }, 0);
  const turn = area > 0 ? 1 : -1;
  const lines = points.map((from, i) => {
    const to = points[(i + 1) % points.length];
    const dx = to[0] - from[0];
    const dy = to[1] - from[1];
    const length = Math.hypot(dx, dy);
    const nx = (-dy / length) * turn;
    const ny = (dx / length) * turn;
    return { x: from[0] + nx * by, y: from[1] + ny * by, dx, dy };
  });
  return lines.map((line, i) => {
    const before = lines[(i - 1 + lines.length) % lines.length];
    // Where the edge before, moved in, meets this one
    const cross = before.dx * line.dy - before.dy * line.dx;
    const t = ((line.x - before.x) * line.dy - (line.y - before.y) * line.dx) / cross;
    return [n(before.x + before.dx * t), n(before.y + before.dy * t)];
  });
}

const percent = (points, height) => `polygon(${points.map(([x, y]) => `${n(x)}% ${n((y / height) * 100)}%`).join(', ')})`;

/**
 * A shaped stamp's paper: `height` (on a canvas 100 wide), `path` its outline (`edge` the same as
 * `points` or an `ellipse`, for a canvas), `holes` its perforations' centres and `hole` their
 * radius, `print` the CSS clip its print is cut to (`printArea` the same as `points` or an
 * `ellipse`), and `frame` the engraved line inside it. Null for a rectangular stamp.
 */
export function stampOutline(shape) {
  const ellipse = ELLIPSES[shape];
  if (ellipse) {
    const { rx, ry } = ellipse;
    const height = ry * 2;
    // About one hole every GAP round the edge (Ramanujan's length of an ellipse), evenly by angle
    const around = Math.PI * (3 * (rx + ry) - Math.sqrt((3 * rx + ry) * (rx + 3 * ry)));
    const count = Math.round(around / GAP);
    const holes = Array.from({ length: count }, (_, k) => {
      const angle = (2 * Math.PI * k) / count - Math.PI / 2;
      return [n(50 + rx * Math.cos(angle)), n(ry + ry * Math.sin(angle))];
    });
    return {
      shape,
      height,
      path: `M50 0 A${rx} ${ry} 0 1 1 50 ${height} A${rx} ${ry} 0 1 1 50 0 Z`,
      edge: { ellipse: { cx: 50, cy: ry, rx, ry } },
      holes,
      hole: HOLE,
      printArea: { ellipse: { cx: 50, cy: ry, rx: rx - PRINT_INSET, ry: ry - PRINT_INSET } },
      print: `ellipse(${n(rx - PRINT_INSET)}% ${n(((ry - PRINT_INSET) / height) * 100)}% at 50% 50%)`,
      frame: { ellipse: { cx: 50, cy: ry, rx: rx - FRAME_INSET, ry: ry - FRAME_INSET } },
    };
  }
  const polygon = POLYGONS[shape];
  if (!polygon) return null;
  const { height, points } = polygon;
  return {
    shape,
    height,
    path: `M${points.map(([x, y]) => `${x} ${y}`).join(' L')} Z`,
    edge: { points },
    holes: edgeHoles(points),
    hole: HOLE,
    printArea: { points: insetPolygon(points, PRINT_INSET) },
    print: percent(insetPolygon(points, PRINT_INSET), height),
    frame: { points: insetPolygon(points, FRAME_INSET) },
  };
}
