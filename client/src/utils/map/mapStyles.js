// The map's looks, from the old site. Each sets data-map-style on the map page, which
// switches the --map-* tokens in styles/index.css. `background` is an image set in
// src/assets/images/map-styles/ (null: the animated sea). Jupiter clouds and Galaxy were
// taken out on 16 Nov 2026 (the user's wish); a saved one opens as the animated sea
// (cleanMapSettings falls back to the first). The starry night (19 Nov 2026, the user's
// wish, after a travel brand's world map on deep space): every country the same pale blue,
// a little see-through, on a night sky that stays still while the map pans. The first is
// the standard world map (its sea animated when the viewer's setting says so: 'World map',
// 19 Nov 2026, the user's wish, was 'Animated sea'), and Black and white is that map in
// greys, every feature the same (19 Nov 2026, the user's wish: a style, not a switch).
// `preview` is the picture on a style's card in Settings when it isn't its background: the
// World map's is the Regular map type's screenshot, and Black and white's the same in greys
// (`previewGrey`; 22 Nov 2026, the user's wish: they were plain blocks of sea).
// The engraved ocean (25 Nov 2026, the user's wish and artwork, "Engraved Ocean of Endless
// Swirls"): the World map's countries on an engraving of swirling waves.
import { CHRISTMAS_STYLE, SEASON_STYLE_IDS, localDay, seasonStyleOf } from './seasonStyles.js';

export const MAP_STYLES = [
  { id: 'animated', label: 'World map', background: null, preview: 'regular' },
  { id: 'mono', label: 'Black and white', background: null, preview: 'regular', previewGrey: true },
  { id: 'old-map', label: 'Old map', background: 'old-map' },
  { id: 'starry', label: 'Starry night', background: 'starry-night' },
  { id: 'engraved', label: 'Engraved ocean', background: 'engraved-ocean' },
];

export const MAP_STYLE_IDS = MAP_STYLES.map((style) => style.id);

// The seasonal styles (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish): a map's
// own for one season, never anyone's own setting, offered in Settings only in their season, to
// the map's owner and co-owners (utils/map/seasonStyles.js). Christmas: every country snow on a
// winter night's sea, the places been to wrapped in Christmas paper (index.css, ChristmasDefs),
// snow falling while the sea's animation is on (FallingFlakes). `preview` is its picture in Settings
// and the December pop-up.
export const SEASON_STYLES = [{ id: CHRISTMAS_STYLE, label: 'Christmas', background: null, preview: 'christmas', seasonal: true }];

export const mapStyleById = (id) => MAP_STYLES.find((style) => style.id === id) || SEASON_STYLES.find((style) => style.id === id) || MAP_STYLES[0];

/**
 * The style a map is drawn in (docs/API.md "Map styles"; 22 Nov 2026, the user's wish: the
 * owner's choice is what everyone sees, share links too): a seasonal style the map's owner chose
 * for this season (seasonStyles.js seasonStyleOf, on the viewer's `day`), else the map's own
 * (`map.style`, which the server fills with the owner's own style when the map has none), else
 * the viewer's. A map's design is drawn on it too (never on a seasonal one).
 */
export const shownStyle = (map, viewerStyle, day = localDay()) =>
  seasonStyleOf(map, day) ?? (MAP_STYLE_IDS.includes(map?.style) ? map.style : viewerStyle);

/** Is this one of the seasonal styles? */
export const isSeasonStyle = (id) => SEASON_STYLE_IDS.includes(id);

// Black and white: the world map in greys (MapExperience's greyscale filter, the grey
// tokens on <html>: useMapTheme)
export const MONO_STYLE = 'mono';
export const isMonoStyle = (id) => mapStyleById(id).id === MONO_STYLE;
