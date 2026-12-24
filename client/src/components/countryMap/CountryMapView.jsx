import React, { memo, useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
// Icons
import { FiList } from 'react-icons/fi';
import { FaSuitcaseRolling } from 'react-icons/fa';
// Hooks
import useMapViewport, { useViewportZoom } from '@/hooks/useMapViewport';
import useCountryMapData from '@/hooks/useCountryMapData';
import useMapChrome from '@/hooks/useMapChrome';
import useLandmarks from '@/hooks/useLandmarks';
import useLandmarkMarks from '@/hooks/useLandmarkMarks';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import MapZoomControls from '@/components/map/MapZoomControls';
import MapRoundButton from '@/components/map/MapRoundButton';
import MapPanel from '@/components/map/MapPanel';
import MapKeyboardHint from '@/components/map/MapKeyboardHint';
import MapLoadingStep from '@/components/map/MapLoadingStep';
import SlideAway from '@/components/map/chrome/SlideAway';
import { StarBadgeSymbols } from '@/components/map/StarBadge';
import ChristmasDefs from '@/components/map/ChristmasDefs';
import { MomentSpotIcon } from '@/components/map/MomentSpotPins';
import StatePopover from './StatePopover';
import LandmarkModelCard from './LandmarkModelCard';
import CountryMapList from './CountryMapList';
import CountryOutlineIcon from './CountryOutlineIcon';
import CountryFlag from './CountryFlag';
import CountryMapTrips from './CountryMapTrips';
// Utils
import { countsAsVisited, pastelFill } from '@/utils/map/visitStatus';
import { badgeIdFor, badgeRadius } from '@/utils/map/badges';
import { countryName } from '@/utils/map/countries';
import { placeOnCountryMap, positionOnCountryMap } from '@/utils/map/countryMapGeo';
import { LANDMARK_MODELS, LANDMARK_MODEL_HEIGHTS } from '@/utils/map/landmarkModels';
import { modelBox, modelPx, modelsInDrawOrder, modelsOnMap, viewWithModels } from '@/utils/map/landmarkModelSize';
import { MAP_WIDTH, REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';
import { clearPointerFocus, markPointerFocus } from '@/utils/map/pointerFocus';
import { STAMP_INK, STAMP_INK_PRESSED, STAMP_PILL } from '@/utils/layout/stampLook';
import { trackModelCardOpened } from '@/utils/analytics/siteActions';
import { landmarksByState, stateAt, stateNear } from '@/utils/map/stateLandmarks';
import { closedForVisit, rememberFold } from '@/utils/layout/foldForVisit';

// A map pin, its tip at (0, 0) (MomentSpotPins' drop), about 3 units tall
const PIN_PATH = 'M0 0C-0.35-0.7-1-1.25-1-2A1 1 0 0 1 1-2C1-1.25 0.35-0.7 0 0Z';
const EMPTY_EXTENT = { top: 0, bottom: 2000 };
// Text at this size on screen (CSS px), and a pin this tall
const LABEL_PX = 11;
const PIN_PX = 30;
// A character's width as a share of the size, as the world map's names (CountryNameLabels)
const CHAR_WIDTH = 0.51;
// The closest zoom, set apart from the world map's so each can be tuned: 64, two of the zoom
// stamps' steps (×1.6) past the old 25 (22 Nov 2026, the user's wish: on the UK's map London's
// boroughs were as close as it went)
const COUNTRY_MAX_ZOOM = 64;
// The header's buttons in the map's stamps' look (utils/layout/stampLook.js; 8 Dec 2026, the
// user's wish, as the country ticket's "Open country"): 40px tall, and on phones 28px with a
// thinner ring and their words a size smaller, so both fit side by side on one line each
// (27 Nov 2026, the user's wish: the header a third less tall)
const HEADER_BUTTON = `${STAMP_PILL} h-10 whitespace-nowrap border-4 px-3 text-sm disabled:cursor-not-allowed disabled:opacity-50 disabled:active:scale-100 phone:h-7 phone:border-[3px] phone:px-2.5 phone:text-xs`;

// A state's look, as a country's on the world map (18 Nov 2026, the user's wish): every one
// wears one of the seven pastels (`colour`, no two neighbours alike), a visited or lived-in
// one its star (StateBadges), and a wanted one a dashed outline
function stateClass(colour, status) {
  // Antarctica's and the North Pole's last degree (their maps' one area each, with no code) wear
  // the world map's ice
  if (colour === 'ice') return 'fill-map-ice stroke-map-ice-edge';
  if (status === 'WANT_TO_GO') return `${pastelFill(colour)} stroke-map-wish stroke-[1.4] [stroke-dasharray:3_2]`;
  return `${pastelFill(colour)} stroke-map-land-edge`;
}

// The states, redrawn only when a status changes (hover is CSS). `data-been`, as a country's on
// the world map (CountryShape), takes the map's visited colour or metal (utils/map/mapDesign.js
// visitedCss; 14 Dec 2026, the user's report: "Colours of map dont change when visited country
// region": a visited state kept its pastel)
// `pressable`: a press opens the state's card, an editor's only (21 Dec 2026, the user's report:
// a viewer had nothing to do on it), so the pointing hand is theirs alone
const StateShapes = memo(function StateShapes({ areas, statuses, pressable }) {
  return areas.map((area, i) => (
    <g
      key={area.code ?? i}
      data-state={area.code ?? undefined}
      data-status={area.code ? (statuses.get(area.code) ?? 'NONE') : undefined}
      data-been={area.code ? (countsAsVisited(statuses.get(area.code)) ? 'true' : 'false') : undefined}
      className={`${stateClass(area.colour, area.code ? statuses.get(area.code) : null)} ${area.code ? `hover:fill-map-hover ${pressable ? 'cursor-pointer' : ''}` : ''}`}
    >
      {area.paths.map((d, j) => (
        <path key={j} d={d} />
      ))}
    </g>
  ));
});

// The Christmas map's papers (ChristmasDefs), in the zoom's eighths of a doubling as
// the world map's, so a pinch re-renders them a few times a doubling, never every frame
const ChristmasArt = memo(function ChristmasArt({ viewport }) {
  const zoom = useViewportZoom(viewport, (z) => 2 ** (Math.floor(Math.log2(Math.max(z, 1e-3)) * 8) / 8));
  return <ChristmasDefs zoom={zoom} />;
});

// A visited or lived-in state's star sticker at its label point, as the world map's badges: a
// map showing the places been to by colour alone hides them (`data-visit-badge`, VisitBadges)
const StateBadges = memo(function StateBadges({ areas, statuses, countryCode, viewport }) {
  const zoom = useViewportZoom(viewport);
  const r = badgeRadius(zoom);
  return (
    <g aria-hidden='true' className='pointer-events-none'>
      {areas.map((area) => {
        const id = area.code ? badgeIdFor(countryCode, statuses.get(area.code)) : null;
        return id ? (
          <use key={area.code} href={`#${id}`} x={area.at[0] - r} y={area.at[1] - r} width={r * 2} height={r * 2} data-visit-badge='fill' />
        ) : null;
      })}
    </g>
  );
});

// The states' names, each drawn once it fits inside its state at the zoom (under its star
// when it has one)
// The names that fit inside their state and don't run into a name already placed, the widest
// states first, so a small state's name never overlaps its neighbour's (France's Nord and
// Pas-de-Calais did; 19 Nov 2026, the audit). Zoomed in, the names shrink and more fit.
function placedNames(areas, statuses, size, r) {
  const boxes = [];
  const shown = [];
  const byWidth = areas.filter((area) => area.name).sort((a, b) => b.width - a.width);
  for (const area of byWidth) {
    const w = area.name.length * CHAR_WIDTH * size;
    if (w > area.width * 0.92) continue;
    const y = area.at[1] + (countsAsVisited(statuses.get(area.code)) ? r + size * 0.9 : size * 0.35);
    const box = [area.at[0] - w / 2, y - size * 0.8, area.at[0] + w / 2, y + size * 0.25];
    if (boxes.some((b) => box[0] < b[2] && b[0] < box[2] && box[1] < b[3] && b[1] < box[3])) continue;
    boxes.push(box);
    shown.push({ area, y });
  }
  return shown;
}

const StateNames = memo(function StateNames({ areas, statuses, viewport }) {
  const zoom = useViewportZoom(viewport);
  const size = LABEL_PX / (zoom * REFERENCE_PX_PER_UNIT);
  const r = badgeRadius(zoom);
  return (
    <g className='pointer-events-none fill-map-names font-medium' fontSize={size} textAnchor='middle' aria-hidden='true'>
      {placedNames(areas, statuses, size, r).map(({ area, y }, i) => (
        <text key={area.code ?? i} x={area.at[0]} y={y}>
          {area.name}
        </text>
      ))}
    </g>
  );
});

// The little 3D landmark models (22 Nov 2026, the user's wish: on the country maps for now, not
// the world map): toy models made in Blender, each standing with its grass tile's middle on its
// real spot (Big Ben at Westminster). Made by images/src/tools/landmark-models.mjs, which
// writes utils/map/landmarkModels.js. On screen 64 px tall at zoom 1, growing with the square
// root of the zoom (a thing on the map, yet never covering a city), between 40 and 150 px,
// times the model's `size` (every model at one scale: the Eiffel Tower a little taller than Big
// Ben; utils/map/landmarkModelSize.js); the smaller picture while it's sharp enough on a 2×
// screen. The ones remade in the high-quality look (`hq`, dioramas on a round base, 26 Nov 2026)
// carry `data-landmark-model-hq`. A press on one opens its card (LandmarkModelCard; 24 Nov 2026, the user's wish); the
// keyboard's and screen readers' way to them is the list, as for the states and pins. Drawn
// from the top of the map down, so a model lower down stands in front of the ones above it
// (modelsInDrawOrder; 15 Dec 2026, the user's report).
const LandmarkModels = memo(function LandmarkModels({ geo, models, viewport }) {
  const zoom = useViewportZoom(viewport);
  const placed = useMemo(() => modelsInDrawOrder(geo, models), [geo, models]);
  if (!placed.length) return null;
  return (
    <g aria-hidden='true'>
      {placed.map(({ model, at }) => {
        const tall = modelPx(model, zoom);
        const box = modelBox(model, at, zoom);
        const picture = LANDMARK_MODEL_HEIGHTS.find((height) => height >= tall * 2) ?? LANDMARK_MODEL_HEIGHTS.at(-1);
        // The group stands on the spot; the picture is moved so its tile's middle is there
        return (
          <g
            key={model.id}
            data-landmark-model={model.id}
            data-landmark-model-hq={model.hq ? '' : undefined}
            transform={`translate(${at.x} ${at.y})`}
            className='cursor-pointer'
          >
            <title>{model.name}</title>
            <image href={model.images[picture]} x={box.x - at.x} y={box.y - at.y} width={box.width} height={box.height} />
          </g>
        );
      })}
    </g>
  );
});

const Pins = memo(function Pins({ geo, pins, viewport, selectedId }) {
  const zoom = useViewportZoom(viewport);
  const scale = PIN_PX / 3 / (zoom * REFERENCE_PX_PER_UNIT);
  return pins.map((pin) => {
    const at = placeOnCountryMap(geo, pin.latitude, pin.longitude);
    const selected = pin.id === selectedId;
    return (
      <g key={pin.id} data-pin={pin.id} transform={`translate(${at.x} ${at.y}) scale(${selected ? scale * 1.25 : scale})`} className='cursor-pointer'>
        <title>{pin.name}</title>
        {/* Every pin the same: most are the editors' own now (shared ones are the exception) */}
        <path d={PIN_PATH} strokeWidth={1.5} className='fill-poster-red stroke-poster-ink' />
        <circle cy={-2} r={0.42} className='fill-poster-cream' />
      </g>
    );
  });
});

// A landmark just off the coast at the map's detail is its nearest state's within this share of
// the canvas's width (stateNear: Liberty Island, off New York)
const OFFSHORE_REACH = 0.015;
const NO_LANDMARKS = [];
const NO_TRIPS = [];
// The trips' card closed by its stamp, kept for the rest of the visit (every country's map)
const TRIPS_CLOSED_KEY = 'mpv:countryTripsClosed';

/**
 * A country opened on its own (18 Nov 2026, the user's wish; docs/API.md "Country maps"): the
 * country alone, as big as the screen allows, on its own projection, its far-off parts in
 * insets, its states or provinces drawn and coloured as the map stands with them, and its
 * pins. It takes the world map's place on the page (MapExperience), with its own pan and
 * zoom. A press on a state opens StatePopover for an editor, who marks it (a viewer's press opens
 * nothing: 21 Dec 2026, the user's report); on a landmark model,
 * LandmarkModelCard (editors tick "Been here"); on a pin, `onOpenPin(id)`.
 * "Add a pin" (editors; `locked` while the email isn't verified) waits for a press on the
 * map, then `onNewPin({ latitude, longitude, countryCode })`. `pinsVersion` going up reloads
 * the pins; `onVisitsChanged(implied)` runs after a state's change brought its country's visit
 * (`implied`: the visits it brought, as the server answers them; none after a clear).
 * `trips`: the trips that went there, `[{ trip, cover }]` (utils/map/countryMapTrips.js), shown
 * down the left on wide screens (CountryMapTrips), each opening its trip unless `noTripLinks`.
 */
function CountryMapView({
  code,
  source,
  canEdit = false,
  locked = false,
  christmas = false,
  pinsVersion = 0,
  selectedPinId = null,
  trips = NO_TRIPS,
  noTripLinks = false,
  onOpenPin,
  onNewPin,
  onVisitsChanged,
  onClose,
}) {
  const headingId = useId();
  const hintId = useId();
  const { geo, statuses, pins, error, setStatus } = useCountryMapData({ source, code, pinsVersion });
  const extent = geo ? { top: 0, bottom: geo.height } : EMPTY_EXTENT;
  // The view lives in the viewport, not here: only the layers drawn by zoom (badges, names,
  // models, pins) read it, each with useViewportZoom, so a pinch re-renders them alone, as on
  // the world map (23 Nov 2026: this whole view re-rendered on every zoom step)
  const viewport = useMapViewport({ extent, maxZoom: COUNTRY_MAX_ZOOM });
  const boxRef = useRef(null);
  const headerRef = useRef(null);
  const tripsRef = useRef(null);
  // The trips' card, closed by its stamp (15 Dec 2026, the user's wish) and back from a round
  // suitcase stamp in its place; focus goes to whichever takes the other's place
  const [tripsOpen, setTripsOpen] = useState(() => !closedForVisit(TRIPS_CLOSED_KEY));
  const tripsStampRef = useRef(null);
  const focusTripsRef = useRef(null); // 'card' | 'stamp', after a change
  const showTrips = (open) => {
    rememberFold(TRIPS_CLOSED_KEY, open);
    focusTripsRef.current = open ? 'card' : 'stamp';
    setTripsOpen(open);
  };
  useEffect(() => {
    const target = focusTripsRef.current;
    focusTripsRef.current = null;
    const box = target === 'card' ? tripsRef.current : target === 'stamp' ? tripsStampRef.current : null;
    box?.querySelector('button')?.focus({ preventScroll: true });
  }, [tripsOpen]);
  const [placing, setPlacing] = useState(false);
  const [popover, setPopover] = useState(null); // { code, name, x, y }
  const [modelCard, setModelCard] = useState(null); // { id, stateName }
  // The country's landmarks, and those in the open state's card (15 Dec 2026, the user's wish),
  // each marked when been to (a passport stamp or a "been here" tick)
  const { landmarks } = useLandmarks(code);
  const { stamped, ticked } = useLandmarkMarks();
  const landmarkStatesRef = useRef(null); // { geo, landmarks, byState }
  const [statusError, setStatusError] = useState(null);
  // The states and pins as a list: a round stamp at the top left on every screen, the list a
  // panel in the middle (19 Nov 2026, the user's wish: its button made the header look poor)
  const [listOpen, setListOpen] = useState(false);
  const name = countryName(code);
  const models = useMemo(() => modelsOnMap(LANDMARK_MODELS, code), [code]);
  const modelsById = useMemo(() => new Map(models.map((model) => [model.id, model])), [models]);
  const info = geo?.word;
  const many = info?.[1] || 'states';
  // What the list holds: the states, the landmark models drawn (every country map has one or
  // more) and the pins
  const listWhat = `${many}${models.length ? ', landmarks' : ''} and pins`;
  // The list's panel is headed by the country's outline and name, this under it (18 Dec 2026,
  // the user's design: "Regions, landmarks & pins")
  const listSubtitle = `${many[0].toUpperCase()}${many.slice(1)}${models.length ? ', landmarks' : ''} & pins`;
  // For someone who can't change the map the list holds only the places it has been (21 Dec
  // 2026, the user's report): the models of the landmarks been to, by a passport stamp or a tick
  const beenModels = useMemo(() => {
    if (canEdit) return models;
    const beenItems = new Set(landmarks.filter((landmark) => stamped.has(landmark.id) || ticked.has(landmark.id)).map((landmark) => landmark.wikidataId));
    return models.filter((model) => model.landmark && beenItems.has(model.landmark));
  }, [canEdit, models, landmarks, stamped, ticked]);
  const marked = geo ? geo.areas.filter((a) => a.code && ['VISITED', 'LIVED'].includes(statuses.get(a.code))).length : 0;
  const total = geo ? geo.areas.filter((a) => a.code).length : 0;

  // The whole country in view, as big as the screen allows below the header: from the
  // screen's left edge (the goal tag steps aside while a country is open: MapExperience), or the
  // trips' column where it shows (wide screens), to the toolbar's column on wide screens (18 Nov
  // 2026, the user's wish: no wasted room)
  const hasTrips = trips.length > 0;
  const fitCountry = useCallback(() => {
    const box = boxRef.current?.getBoundingClientRect();
    if (!geo || !box?.width) return;
    // Hidden on phones (no width), or slid away with the menus (off the left edge): the screen's edge
    const column = hasTrips ? tripsRef.current?.getBoundingClientRect() : null;
    const left = column?.width ? Math.max(16, column.right - box.left + 16) : 16;
    const right = box.width >= 768 ? 88 : 16;
    const top = (headerRef.current?.getBoundingClientRect().bottom ?? box.top) - box.top + 10;
    const free = Math.max(box.height - top - 12, box.height / 3);
    const across = box.width - left - right;
    // Map units per pixel, so a view fits the free area's width and height (the canvas is
    // MAP_WIDTH across: the generator keeps every country small enough for that)
    const fit = ([, , vw, vh]) => Math.min(Math.max(vw / across, vh / free), MAP_WIDTH / box.width);
    // The country and its landmark models whole (23 Nov 2026: Bikini Atoll stands off the
    // Marshall Islands' drawn atolls, Gorée's picture overhung Africa's westernmost point):
    // each pass grows the view by the models' pictures at the zoom the last one gave
    let view = geo.view;
    for (let pass = 0; pass < 3 && models.length; pass += 1) {
      const perPx = fit(view);
      view = viewWithModels(geo, geo.view, models, 1 / (perPx * REFERENCE_PX_PER_UNIT), 8 * perPx);
    }
    const [x, y, w, h] = view;
    const perPx = fit(view);
    // The view's centre: the free area's, not the screen's
    const centreX = x + w / 2 + (box.width / 2 - (left + across / 2)) * perPx;
    const centreY = y + h / 2 + (box.height / 2 - (top + free / 2)) * perPx;
    viewport.focusOn(centreX, centreY, box.width * perPx);
  }, [geo, models, viewport, hasTrips]);
  useEffect(() => {
    if (!geo) return undefined;
    // After the viewport has taken the new extent (its own layout effect)
    const frame = requestAnimationFrame(fitCountry);
    return () => cancelAnimationFrame(frame);
  }, [geo, fitCountry]);

  // Focus starts on the country's name: the button that opened the map went with the world
  // map, and focus was left on the page (19 Nov 2026, the audit)
  const headingRef = useRef(null);
  useEffect(() => {
    headingRef.current?.focus({ preventScroll: true });
  }, []);

  // The page's menus slid away (the toolbar's tab; useMapChrome): this map's header, list stamp
  // and zoom stamps go with them, and its cards and list close. A card opened meanwhile (a state
  // or a model pressed) brings them all back.
  const { hidden: menusHidden, show: showMenus } = useMapChrome();

  // A state's card and a landmark model's, one at a time, each giving focus back to what
  // opened it (the map, or the list's button)
  const popoverOpenerRef = useRef(null);
  const openPopover = useCallback(
    (next, opener) => {
      popoverOpenerRef.current = opener ?? null;
      setStatusError(null);
      setModelCard(null);
      setPopover(next);
      showMenus();
    },
    [showMenus],
  );
  const openModelCard = useCallback(
    (next, opener) => {
      popoverOpenerRef.current = opener ?? null;
      setPopover(null);
      setModelCard(next);
      showMenus();
      // Do the models draw people in? Never which one (utils/analytics/siteActions.js)
      trackModelCardOpened();
    },
    [showMenus],
  );
  const closePopover = useCallback(() => {
    setPopover(null);
    setModelCard(null);
    const opener = popoverOpenerRef.current;
    popoverOpenerRef.current = null;
    if (opener?.isConnected) opener.focus({ preventScroll: true });
  }, []);
  // Both cards gone, focus left where it is (a pin opening, "Add a pin", a press on the sea)
  const dropCards = useCallback(() => {
    setPopover(null);
    setModelCard(null);
  }, []);
  useEffect(() => {
    if (!menusHidden) return;
    dropCards();
    setListOpen(false);
  }, [menusHidden, dropCards]);

  // Escape: stop placing a pin, else close the card. Not when a dialog over the map took it
  // (the celebration a "Been here" tick opens: useModalA11y)
  useEffect(() => {
    const onKey = (e) => {
      if (e.key !== 'Escape' || e.defaultPrevented) return;
      if (placing) setPlacing(false);
      else if (popover || modelCard) closePopover();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [placing, popover, modelCard, closePopover]);

  // The open state's landmarks, found on the drawn shapes once for this map and its landmarks (a
  // card only opens once the map's SVG is drawn)
  const popoverLandmarks = useMemo(() => {
    if (!popover || !geo || !landmarks.length) return NO_LANDMARKS;
    let index = landmarkStatesRef.current;
    if (!index || index.geo !== geo || index.landmarks !== landmarks) {
      const svg = boxRef.current?.querySelector('svg[role="application"]');
      const reach = MAP_WIDTH * OFFSHORE_REACH;
      const stateOf = (landmark) => {
        const at = placeOnCountryMap(geo, landmark.latitude, landmark.longitude);
        return stateNear(svg, at.x, at.y, reach);
      };
      index = { geo, landmarks, byState: landmarksByState(landmarks, stateOf) };
      landmarkStatesRef.current = index;
    }
    return index.byState.get(popover.code) ?? NO_LANDMARKS;
  }, [popover, geo, landmarks]);

  // A state from the list: its card beside the list's button
  const openStateFromList = (stateCode, button) => {
    const area = geo?.areas.find((a) => a.code === stateCode);
    const rect = button.getBoundingClientRect();
    openPopover({ code: stateCode, name: area?.name ?? stateCode, x: rect.right, y: rect.top }, button);
  };

  // The name of the state a model stands in, for its card
  const modelStateName = (model) => {
    const at = placeOnCountryMap(geo, model.latitude, model.longitude);
    const stateCode = stateAt(boxRef.current?.querySelector('svg[role="application"]'), at.x, at.y);
    return stateCode ? (geo.areas.find((a) => a.code === stateCode)?.name ?? null) : null;
  };
  // A model from the list: its card, focus going back to the list's button after
  const openModelFromList = (modelId, button) => {
    const model = modelsById.get(modelId);
    if (!model || !geo) return;
    openModelCard({ id: modelId, stateName: modelStateName(model) }, button);
  };

  const svgPoint = (e) => {
    const svg = e.currentTarget.ownerSVGElement ?? e.currentTarget;
    const ctm = svg.getScreenCTM();
    if (!ctm) return null;
    const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(ctm.inverse());
    return { x: pt.x, y: pt.y };
  };

  const handleClick = (e) => {
    if (!geo) return;
    const pinId = e.target.closest?.('[data-pin]')?.getAttribute('data-pin');
    const model = modelsById.get(e.target.closest?.('[data-landmark-model]')?.getAttribute('data-landmark-model'));
    const stateCode = e.target.closest?.('[data-state]')?.getAttribute('data-state');
    const point = svgPoint(e);
    const at = { x: e.clientX, y: e.clientY };
    viewport.afterTap(() => {
      if (placing) {
        if (!point) return;
        setPlacing(false);
        onNewPin?.({ ...positionOnCountryMap(geo, point.x, point.y), countryCode: code });
        return;
      }
      if (pinId) {
        dropCards();
        onOpenPin?.(pinId);
        return;
      }
      if (model) {
        openModelCard({ id: model.id, stateName: modelStateName(model) }, document.activeElement);
        return;
      }
      // A state's card is an editor's: someone who can't change the map has nothing to do on it
      // (21 Dec 2026, the user's report), so a press there only puts the cards away
      if (stateCode && canEdit) {
        const area = geo.areas.find((a) => a.code === stateCode);
        openPopover({ code: stateCode, name: area?.name ?? stateCode, ...at }, document.activeElement);
      } else dropCards();
    });
  };

  const changeStatus = async (stateCode, status) => {
    setStatusError(null);
    try {
      const implied = await setStatus(stateCode, status);
      // The world map and the badges catch up after a change that brought visits, and after
      // a clear: a state that is a region's own visit (Hawaii's) takes that visit with it
      // (19 Nov 2026, the audit). The places it brought go with it, so a country newly visited
      // is celebrated (27 Nov 2026, the user's report: Iowa brought the US, with no celebration)
      if (implied.length || status === null) onVisitsChanged?.(implied);
    } catch (err) {
      setStatusError(err.friendlyMessage || 'That change could not be saved.');
    }
  };

  // "Add a pin" is pressed in, filled with the ring's colour, while it waits for the press
  const addPin = canEdit ? (
    <button
      type='button'
      aria-pressed={placing}
      disabled={locked || !geo}
      onClick={() => {
        dropCards();
        setPlacing((on) => !on);
      }}
      className={`${HEADER_BUTTON} ${placing ? STAMP_INK_PRESSED : STAMP_INK}`}
    >
      {/* The pin as the map draws it: red, outlined in black */}
      <MomentSpotIcon className='h-5 w-5 self-center phone:h-4 phone:w-4' />
      {placing ? 'Cancel' : 'Add a pin'}
    </button>
  ) : null;
  const backToWorld = (
    <button type='button' onClick={onClose} className={`${HEADER_BUTTON} ${STAMP_INK}`}>
      <PlaneArrow way='left' className='self-center' />
      World map
    </button>
  );

  return (
    <section ref={boxRef} aria-labelledby={headingId} data-country-map={code} className='absolute inset-0'>
      <svg
        ref={viewport.svgRef}
        preserveAspectRatio='xMidYMid meet'
        role='application'
        aria-label={`Map of ${name}${info ? `: its ${info[1]}` : ''}${placing ? '. Press where the pin goes' : ''}`}
        aria-describedby={hintId}
        tabIndex={0}
        // No focus ring, as on the world map (utils/map/pointerFocus.js): the hint below shows
        // the keyboard's focus instead. `touch-none`, as the world map's: a finger's drag and
        // pinch are the map's own, not the browser's scroll and page zoom, which held back and
        // cut off the touch moves (23 Nov 2026, the user's report: jerky, delayed panning on a phone)
        onPointerDownCapture={markPointerFocus}
        onBlur={clearPointerFocus}
        // Its drawing keeps the poster look, as the world map's (poster-look)
        className={`poster-look peer h-full w-full touch-none select-none outline-none [&_path]:[vector-effect:non-scaling-stroke] ${placing ? 'cursor-crosshair' : 'cursor-grab data-[grabbing]:cursor-grabbing'}`}
        {...viewport.handlers}
        onClick={handleClick}
      >
        <StarBadgeSymbols />
        {christmas ? <ChristmasArt viewport={viewport} /> : null}
        {geo ? (
          <>
            {/* The insets' boxes, framed like a printed atlas's */}
            {geo.frames.slice(1).map((frame, i) => (
              <rect
                key={i}
                x={frame.box[0]}
                y={frame.box[1]}
                width={frame.box[2]}
                height={frame.box[3]}
                className='fill-map-sea-ink/10 stroke-poster-brown stroke-[1.5] [stroke-dasharray:6_3]'
              />
            ))}
            {/* A polar map's grid and, on the North Pole's, the lands round it, faint, for
                bearings (images/src/tools/polar-maps.mjs; 22 Dec 2026, the user's wish) */}
            {geo.grid ? (
              <g aria-hidden='true' className='pointer-events-none fill-none stroke-map-grid stroke-[0.6] opacity-40 [stroke-dasharray:4_4]' data-polar-grid=''>
                {geo.grid.map((d, i) => (
                  <path key={i} d={d} />
                ))}
              </g>
            ) : null}
            {geo.backdrop ? (
              <g aria-hidden='true' className='pointer-events-none fill-map-land stroke-none opacity-50' data-polar-backdrop=''>
                {geo.backdrop.map((d, i) => (
                  <path key={i} d={d} />
                ))}
              </g>
            ) : null}
            <g className='stroke-[0.8]'>
              <StateShapes areas={geo.areas} statuses={statuses} pressable={canEdit} />
            </g>
            <StateBadges areas={geo.areas} statuses={statuses} countryCode={code} viewport={viewport} />
            <StateNames areas={geo.areas} statuses={statuses} viewport={viewport} />
            <LandmarkModels geo={geo} models={models} viewport={viewport} />
            <Pins geo={geo} pins={pins} viewport={viewport} selectedId={selectedPinId} />
          </>
        ) : null}
      </svg>
      <MapKeyboardHint id={hintId}>
        Drag, or use the arrow keys, to move the map. Plus and minus zoom; 0 shows all of it. {/* A map with no states (Antarctica's, the North Pole's) lists only its landmarks and pins */}
        {info ? `Every ${info[0]}${models.length ? ', landmark' : ''} and pin` : `Every ${models.length ? 'landmark and ' : ''}pin`} is also in the list, top left.
      </MapKeyboardHint>

      {/* The header, centred: back to the world, the country and how many of its states, a
          new pin; one slim row on wide screens, stacked on phones, where everything in it is
          a size smaller (27 Nov 2026, the user's wish: a third less tall, as wide) */}
      <SlideAway className='pointer-events-none absolute inset-x-16 top-3 grid justify-items-center nophone:inset-x-72' measure='[data-country-map-header]'>
        <div
          ref={headerRef}
          data-country-map-header=''
          className='ticket-edge paper-aged pointer-events-auto grid max-w-full justify-items-center rounded-xl gap-2 px-4 py-2 text-center text-poster-ink phone:gap-1.5'
        >
          <div className='grid items-center justify-items-center gap-2 phone:gap-1.5 nophone:grid-cols-[auto_auto_auto] nophone:gap-4'>
            <div className='hidden nophone:grid'>{backToWorld}</div>
            {/* The flag beside the name and the count, the two lined up on the left */}
            <div className='grid grid-flow-col items-center gap-3 phone:gap-2'>
              <CountryFlag code={code} name={name} className='h-10 w-[3.25rem] phone:h-6 phone:w-8' />
              <div className='grid justify-items-start text-left'>
                <h2 id={headingId} ref={headingRef} tabIndex={-1} className='font-travel text-2xl uppercase leading-tight tracking-wide text-colour6 outline-none phone:text-lg'>
                  {name}
                </h2>
                {geo && info ? (
                  <p className='text-sm font-medium phone:text-xs' data-state-count=''>
                    {marked} of {total} {total === 1 ? info[0] : info[1]} visited
                  </p>
                ) : null}
              </div>
            </div>
            <div className='hidden nophone:grid'>{addPin}</div>
            <div className='grid grid-flow-col justify-center gap-2 nophone:hidden'>
              {backToWorld}
              {addPin}
            </div>
          </div>
          {placing ? (
            <p role='status' className='text-sm phone:text-xs'>
              Press the map where the pin goes.
            </p>
          ) : null}
          {statusError ? (
            <p role='alert' className='rounded-lg border px-3 py-1 text-sm tone-danger phone:text-xs'>
              {statusError}
            </p>
          ) : null}
        </div>
      </SlideAway>

      {/* The list's stamp, top left on every screen (the goal tag steps aside while a country is open) */}
      {geo ? (
        <SlideAway className='absolute left-3 top-3'>
          <MapRoundButton label={`List the ${listWhat}`} pressed={listOpen} onClick={() => setListOpen((on) => !on)}>
            <FiList aria-hidden='true' />
          </MapRoundButton>
        </SlideAway>
      ) : null}

      {/* The trips that went there, at the bottom left, growing up towards the list's stamp (never
          past the header's foot): wide screens only, as phones have no room beside the map (15 Dec
          2026, the user's wishes) */}
      {geo && hasTrips && tripsOpen ? (
        <SlideAway className='pointer-events-none absolute bottom-3 left-3 top-24 hidden w-80 content-end nophone:grid' measure='[data-country-map-trips]'>
          <CountryMapTrips ref={tripsRef} name={name} trips={trips} noLinks={noTripLinks} onClose={() => showTrips(false)} />
        </SlideAway>
      ) : null}
      {geo && hasTrips && !tripsOpen ? (
        <SlideAway className='absolute bottom-3 left-3 hidden nophone:grid'>
          <div ref={tripsStampRef} data-country-map-trips-stamp=''>
            <MapRoundButton label={`Show the trips to ${name}`} onClick={() => showTrips(true)}>
              <FaSuitcaseRolling aria-hidden='true' />
            </MapRoundButton>
          </div>
        </SlideAway>
      ) : null}

      {/* The list, a panel in the middle of the screen (the whole screen less a margin on phones) */}
      {listOpen && geo ? (
        <div className='pointer-events-none absolute inset-3 z-30 grid nophone:inset-x-0 nophone:inset-y-6 nophone:place-items-center'>
          <MapPanel
            title={name}
            subtitle={listSubtitle}
            icon={<CountryOutlineIcon code={code} className='h-12 w-12 phone:h-10 phone:w-10' />}
            closeLabel={`Close the list of ${listWhat}`}
            onClose={() => setListOpen(false)}
          >
            <CountryMapList
              areas={geo.areas}
              statuses={statuses}
              pins={pins}
              word={info}
              models={beenModels}
              readOnly={!canEdit}
              onOpenState={openStateFromList}
              onOpenModel={openModelFromList}
              onOpenPin={(id) => {
                dropCards();
                setListOpen(false);
                onOpenPin?.(id);
              }}
            />
          </MapPanel>
        </div>
      ) : null}

      {geo ? (
        <SlideAway className='pointer-events-none absolute bottom-3 right-3 grid'>
          <div className='pointer-events-auto'>
            <MapZoomControls viewport={viewport} resetLabel={`Show all of ${name}`} onReset={fitCountry} />
          </div>
        </SlideAway>
      ) : error ? (
        <div className='absolute inset-0 grid place-items-center' role='alert'>
          <p className='ticket-edge paper-aged rounded-xl px-4 py-3 text-sm'>{error}</p>
        </div>
      ) : (
        // Waiting on its states and pins: a step on the map's loading screen, drawn once round
        // this and its code (MapExperience's MapLoading inMap), so the stamps go on landing
        <MapLoadingStep inMap />
      )}

      {popover ? (
        <StatePopover
          name={popover.name}
          status={statuses.get(popover.code) ?? null}
          x={popover.x}
          y={popover.y}
          canEdit={canEdit && !locked}
          landmarks={popoverLandmarks.map((landmark) => ({ id: landmark.id, name: landmark.name, been: stamped.has(landmark.id) || ticked.has(landmark.id) }))}
          onChange={(status) => changeStatus(popover.code, status)}
          onClose={closePopover}
        />
      ) : null}
      {modelCard && modelsById.has(modelCard.id) ? (
        <LandmarkModelCard
          key={modelCard.id}
          model={modelsById.get(modelCard.id)}
          stateName={modelCard.stateName}
          countryName={name}
          onClose={closePopover}
        />
      ) : null}
    </section>
  );
}

export default CountryMapView;
