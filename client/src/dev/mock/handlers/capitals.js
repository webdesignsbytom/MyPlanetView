// Mock mode only: the capital cities checklist (docs/API.md "Capital cities"), as the server's
// controllers/capitalVisits.js: a capital ticked "been here" marks its place visited; the
// photos' suggestions are an editor's.
import { deny, fail, ok, route } from '../mockAdapter';
import { getDb, me } from '../store';
import { mapRole, markVisited } from '../views';
import { capitalByKey, capitalPlace } from '@/utils/map/capitalRules';
import { capitalSuggestions, photoSquares, tickedCapitalKeys } from '../capitals';

const NOT_FOUND = 'This map could not be found.';
const findMap = (id) => getDb().maps.find((m) => m.id === id) || null;

function load(params) {
  const map = findMap(params.mapId);
  const denied = deny(mapRole(map), 'EDITOR', NOT_FOUND);
  if (denied) return { reply: denied };
  const capital = /^Q[1-9]\d{0,11}$/.test(params.capitalKey || '') ? capitalByKey(params.capitalKey) : null;
  if (!capital) return { reply: fail(404, 'That isn’t one of the capital cities.') };
  return { map, capital };
}

export function registerCapitalRoutes() {
  route('PUT', '/api/maps/:mapId/capitals/:capitalKey/been', ({ params }) => {
    const { map, capital, reply } = load(params);
    if (reply) return reply;
    const db = getDb();
    if (!db.capitalVisits.some((v) => v.mapId === map.id && v.capitalKey === capital.key)) {
      db.capitalVisits.push({ mapId: map.id, capitalKey: capital.key, createdById: me()?.id ?? null, createdAt: new Date().toISOString() });
    }
    const place = capitalPlace(capital, Boolean(map.splitUk));
    markVisited(map.id, place, 'MANUAL');
    return ok({ capitalKey: capital.key, been: true, countryCode: place });
  });

  route('DELETE', '/api/maps/:mapId/capitals/:capitalKey/been', ({ params }) => {
    const { map, capital, reply } = load(params);
    if (reply) return reply;
    const db = getDb();
    db.capitalVisits = db.capitalVisits.filter((v) => !(v.mapId === map.id && v.capitalKey === capital.key));
    return ok({ capitalKey: capital.key, been: false });
  });

  route('GET', '/api/maps/:mapId/capitals/suggestions', ({ params }) => {
    const map = findMap(params.mapId);
    const denied = deny(mapRole(map), 'EDITOR', NOT_FOUND);
    if (denied) return denied;
    return ok({ suggestions: capitalSuggestions(photoSquares(map.id), tickedCapitalKeys(map.id)) });
  });
}
