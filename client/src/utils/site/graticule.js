// A globe's lines of latitude and longitude seen straight on (an orthographic view from above
// the equator), for the atlas look's backdrop (components/site/GlobeBackdrop.jsx): the outline,
// the meridians every `step` degrees as ellipses (one ellipse is the meridian `step`° east and
// its twin `step`° west, the one down the middle a straight line) and the parallels every
// `step` degrees as straight lines, each as an SVG path round the centre (0, 0).

const round = (n) => Math.round(n * 10) / 10;
const RAD = Math.PI / 180;

// A full ellipse round the centre, as two arcs from its top
const ellipse = (rx, ry) => `M0 ${-ry}A${rx} ${ry} 0 1 0 0 ${ry}A${rx} ${ry} 0 1 0 0 ${-ry}`;

/**
 * The paths of a globe of radius `radius` with lines every `step` degrees:
 * `{ outline, meridians, parallels }`, each meridian and parallel a path string.
 */
export function graticule(radius = 500, step = 15) {
  const meridians = [`M0 ${-radius}V${radius}`];
  for (let lon = step; lon < 90; lon += step) meridians.push(ellipse(round(radius * Math.sin(lon * RAD)), radius));
  const parallels = [];
  for (let lat = -90 + step; lat < 90; lat += step) {
    const y = round(-radius * Math.sin(lat * RAD));
    const half = round(radius * Math.cos(lat * RAD));
    parallels.push(`M${-half} ${y}H${half}`);
  }
  return { outline: ellipse(radius, radius), meridians, parallels };
}
