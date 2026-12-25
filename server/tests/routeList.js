// Every route the app serves, read off the app itself, with the guards in front of each, for
// the tests that check every route at once (routeGuards.test.js, integration/junkInput.test.js).
// Pass the app: the integration tests load it after their database guard.
const routers = {
  billing: await import('../src/routes/billing.js'),
  challenges: await import('../src/routes/challenges.js'),
  community: await import('../src/routes/community.js'),
  contact: await import('../src/routes/contact.js'),
  emails: await import('../src/routes/emails.js'),
  events: await import('../src/routes/events.js'),
  feedback: await import('../src/routes/feedback.js'),
  flights: await import('../src/routes/flights.js'),
  gifts: await import('../src/routes/gifts.js'),
  goals: await import('../src/routes/goals.js'),
  guessGames: await import('../src/routes/guessGames.js'),
  invites: await import('../src/routes/invites.js'),
  maps: await import('../src/routes/maps.js'),
  mediaGeneric: await import('../src/routes/mediaGeneric.js'),
  moments: await import('../src/routes/moments.js'),
  offers: await import('../src/routes/offers.js'),
  photoShows: await import('../src/routes/photoShows.js'),
  photos: await import('../src/routes/photos.js'),
  pins: await import('../src/routes/pins.js'),
  places: await import('../src/routes/places.js'),
  postcards: await import('../src/routes/postcards.js'),
  previews: await import('../src/routes/previews.js'),
  promoCodes: await import('../src/routes/promoCodes.js'),
  shared: await import('../src/routes/shared.js'),
  shop: await import('../src/routes/shop.js'),
  travelCopies: await import('../src/routes/travelCopies.js'),
  tripOffers: await import('../src/routes/tripOffers.js'),
  trips: await import('../src/routes/trips.js'),
  users: await import('../src/routes/users.js'),
  vs: await import('../src/routes/vs.js'),
};

// Where server.js mounts each router (Express 5 keeps no mount path, so it's written here and
// checked against the app below)
const MOUNTS = new Map([
  [routers.events.default, '/api/events'],
  [routers.users.default, '/api/users'],
  [routers.contact.default, '/api/contact'],
  [routers.mediaGeneric.default, '/api/media-services'],
  [routers.places.default, '/api'],
  [routers.community.default, '/api/community'],
  [routers.maps.default, '/api/maps'],
  [routers.trips.default, '/api/trips'],
  [routers.photos.default, '/api/photos'],
  [routers.moments.default, '/api/moments'],
  [routers.travelCopies.default, '/api/travel-copies'],
  [routers.pins.default, '/api/pins'],
  [routers.goals.default, '/api/goals'],
  [routers.promoCodes.default, '/api/promo-codes'],
  [routers.gifts.default, '/api/gifts'],
  [routers.emails.default, '/api/emails'],
  [routers.offers.offersRouter, '/api/offers'],
  [routers.offers.offerClickRouter, '/go'],
  [routers.challenges.default, '/api/challenges'],
  [routers.guessGames.guessRouter, '/api/guess'],
  [routers.guessGames.guessGameRouter, '/api/guess-games'],
  [routers.photoShows.showRouter, '/api/show'],
  [routers.photoShows.photoShowRouter, '/api/photo-shows'],
  [routers.vs.default, '/api/vs'],
  [routers.flights.default, '/api/flights'],
  [routers.feedback.default, '/api/feedback'],
  [routers.postcards.postcardsRouter, '/api/postcards'],
  [routers.postcards.postcardRouter, '/api/postcard'],
  [routers.shop.shopRouter, '/api/shop'],
  [routers.previews.default, '/api/previews'],
  [routers.shared.default, '/api/shared'],
  [routers.invites.default, '/api/invites'],
  [routers.tripOffers.default, '/api/trip-offers'],
  [routers.billing.default, '/api/billing'],
]);

/** Every route: `{ key: 'METHOD /full/path', method, path, guards }`, guards in the order they run. */
export function routesOf(application) {
  const out = [];
  const problems = [];
  for (const layer of application.router.stack) {
    if (layer.route) {
      const methods = Object.keys(layer.route.methods);
      const method = methods.length > 1 ? 'ALL' : methods[0].toUpperCase();
      out.push({ key: `${method} ${layer.route.path}`, method, path: layer.route.path, guards: layer.route.stack.map((l) => l.name) });
      continue;
    }
    if (!layer.handle?.stack) continue; // app-wide middleware
    const mount = MOUNTS.get(layer.handle);
    if (!mount) {
      problems.push(`a router mounted in server.js isn't in MOUNTS (its first route: ${layer.handle.stack.find((l) => l.route)?.route.path})`);
      continue;
    }
    // The mount written above is the one the app matches
    if (!layer.match(`${mount}/zz-probe`) || layer.path !== mount) problems.push(`${mount} isn't where its router is mounted`);
    const before = [];
    for (const sub of layer.handle.stack) {
      if (!sub.route) {
        if (sub.handle?.stack) problems.push(`${mount} has a router inside it, which this walk doesn't read`);
        before.push(sub.name);
        continue;
      }
      for (const m of Object.keys(sub.route.methods)) {
        const method = m.toUpperCase();
        const path = mount + (sub.route.path === '/' ? '' : sub.route.path);
        out.push({ key: `${method} ${path}`, method, path, guards: [...before, ...sub.route.stack.map((l) => l.name)] });
      }
    }
  }
  return { routes: out, problems };
}
