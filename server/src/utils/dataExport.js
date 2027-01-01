// "Download my data" (docs/API.md "Your data"): the shape of the file, from the rows
// domain/dataExport.js reads. Pure, so it's tested without a database. The browser asks
// for the parts one at a time (the account, each map you own, its photos a page at a
// time, your photos on other people's maps) and joins them into one JSON file, as one
// answer would be too big for the host (Vercel's 4.5 MB) on a big map.
import { BusinessName } from './constants/siteConstants.js';
import { currencyOf, planOf } from './constants/plans.js';
import { effectivePlan } from './plans.js';
import { isUuid } from './travelValidation.js';
import { storedColours } from './mapDesigns.js';
import { capitalByKey } from './capitals.js';
import { DAY_MS } from './time.js';
import { formatDay, toDateOnly } from './dates.js';
import { addressBounced } from './emailBounces.js';
import { binPurgeAt } from './mapBin.js';

export const EXPORT_FORMAT = 'my-planet-view-data';
export const EXPORT_VERSION = 1;
// Photos per page, and how long each photo's download link works
export const EXPORT_PHOTO_PAGE = 500;
export const EXPORT_LINK_DAYS = 7;

const iso = (date) => (date ? new Date(date).toISOString() : null);
// A calendar date (a @db.Date column) as YYYY-MM-DD

const place = (row) => ({ landmarkId: row.landmarkId ?? null, landmarkName: row.landmark?.name ?? null, placeName: row.placeName ?? null });
const groupBy = (rows, key) => {
  const out = new Map();
  for (const row of rows) {
    const list = out.get(row[key]) ?? [];
    list.push(row);
    out.set(row[key], list);
  }
  return out;
};

// ── Maps in the bin ──────────────────────────────────────────────────────────
// (2 Jan 2027, the browser test run's finding 45: a map deleted minutes before was in the file like
// any other, with no sign it was in the bin and would go for good in 30 days; the user: "yes add the
// deleted date note to my data download".) Whatever in the file is on a map in the bin says when it
// was deleted, when the daily clean-up deletes it for good (binPurgeAt, the clean-up's own rule in
// utils/mapBin.js) and, in a line of words, what saves it. Nothing on a live map gets these. The
// fields are ISO like the file's other dates; the words' days are British ("1 Jan 2027", in UTC as
// the bin's emails are).

// Who can still save a map in the bin, as the person the file is for stands to it
const SAVED_BY = {
  owner: 'you restore it from Your maps',
  coOwner: 'they restore it or you keep it from Your maps',
  member: 'they restore it',
};

/**
 * A map in the bin: `{ deletedAt, goesForGoodAt, binNote }`, `who` being the reader ('owner',
 * 'coOwner' or 'member'); `{}` for a live map (no `deletedAt`).
 */
export function mapBinFields(deletedAt, who = 'owner') {
  if (!deletedAt) return {};
  const goes = binPurgeAt(deletedAt);
  const by = who === 'owner' ? '' : ' by its owner';
  return {
    deletedAt: iso(deletedAt),
    goesForGoodAt: iso(goes),
    binNote: `Deleted${by} on ${formatDay(deletedAt)} and in the bin. It goes for good on ${formatDay(goes)}, unless ${SAVED_BY[who] ?? SAVED_BY.member} before then.`,
  };
}

/** A trip or photo (`thing`) on a map in the bin: `{ mapDeletedAt, goesForGoodAt, binNote }`; `{}` on a live map. */
export function onBinnedMapFields(deletedAt, thing) {
  if (!deletedAt) return {};
  const goes = binPurgeAt(deletedAt);
  return {
    mapDeletedAt: iso(deletedAt),
    goesForGoodAt: iso(goes),
    binNote: `Its map was deleted on ${formatDay(deletedAt)} and is in the bin. The ${thing} goes for good with it on ${formatDay(goes)}, unless the map is restored before then.`,
  };
}

// ── Cursors: "<createdAt in ms>.<photo id>", the last photo of the page before ──

export const encodeExportCursor = (photo) => `${new Date(photo.createdAt).getTime()}.${photo.id}`;

/** -> `{ ok: true, value: null | { createdAt, id } }`, or `{ ok: false }` for a cursor that can't be one. */
export function parseExportCursor(value) {
  if (value === undefined || value === null || value === '') return { ok: true, value: null };
  if (typeof value !== 'string') return { ok: false };
  const dot = value.indexOf('.');
  const ms = Number(value.slice(0, dot));
  const id = value.slice(dot + 1);
  if (dot < 1 || !Number.isSafeInteger(ms) || ms < 0 || !isUuid(id)) return { ok: false };
  return { ok: true, value: { createdAt: new Date(ms), id } };
}

/** A page of rows read with one extra: `{ rows, nextCursor }`. */
export function pageOf(rows, take) {
  const more = rows.length > take;
  const page = more ? rows.slice(0, take) : rows;
  return { rows: page, nextCursor: more ? encodeExportCursor(page[page.length - 1]) : null };
}

// ── The account ──────────────────────────────────────────────────────────────

export function exportAccountView({
  user,
  profile,
  subscription,
  grants,
  ownedMaps,
  mapMemberships,
  tripMemberships,
  photosOnOtherMaps,
  giftsBought = [],
  referralCode = null,
  referralRewards = [],
  dealOffers = [],
  challengeEntries = [],
  challengeProofs = [],
  challengeResults = [],
  avatarUrl = null,
  now = new Date(),
}) {
  const inForce = effectivePlan({ subscription, grants, now });
  return {
    format: EXPORT_FORMAT,
    version: EXPORT_VERSION,
    site: BusinessName,
    exportedAt: iso(now),
    linksWorkUntil: iso(new Date(now.getTime() + EXPORT_LINK_DAYS * DAY_MS)),
    account: {
      id: user.id,
      name: user.name,
      email: user.email,
      emailVerified: user.emailVerified,
      createdAt: iso(user.createdAt),
      avatarUrl,
      username: profile?.username ?? null,
      homeCountryCode: profile?.homeCountryCode ?? null,
      mapSettings: profile?.mapSettings ?? null,
      // Emails people can stop (docs/API.md "Emails")
      emails: {
        onThisDay: profile?.onThisDayEmails ?? true,
        tripShare: profile?.tripShareEmails ?? true,
        // Special offers, with when and where they last said yes or no (utils/offerEmails.js)
        offers: profile?.offerEmails ?? false,
        offersAnsweredAt: iso(profile?.offerEmailsAt),
        offersAnsweredVia: profile?.offerEmailsVia ?? null,
        // When Resend said their address bounces for good, while it's still theirs (docs/API.md "Bounces")
        addressBouncedAt: addressBounced(user) ? iso(user.bouncedEmailAt) : null,
      },
      // The sign-up's terms box: when it was ticked, and the terms' version (utils/termsAgreement.js)
      agreedToTermsAt: iso(profile?.termsAgreedAt),
      agreedToTermsVersion: profile?.termsVersion ?? null,
      signedUpWithPromoCode: profile?.promoCode?.code ?? null,
      promoFreeMonthUsedAt: iso(profile?.promoTrialUsedAt),
      // Give a month, get a month: their own invite code and each month a friend brought
      inviteCode: referralCode?.code ?? null,
      friendRewards: referralRewards.map((r) => ({ kind: r.kind, amountPence: r.amountPence ?? null, currency: currencyOf(r.currency), given: iso(r.appliedAt), at: iso(r.createdAt) })),
      // The currency they see prices in until they're billed (docs/API.md "Prices in your currency")
      pricesShownIn: currencyOf(profile?.currency),
      // Special offers they were sent (HISTORY.md job 22), and the one they took
      specialOffers: dealOffers.map((d) => ({ percentOff: d.percentOff, sent: iso(d.sentAt), ends: iso(d.endsAt), taken: iso(d.takenAt), plan: d.plan ?? null })),
    },
    plan: {
      inForce: { id: inForce.plan, name: planOf(inForce.plan).name, from: inForce.source },
      subscription: subscription
        ? {
            plan: subscription.plan,
            interval: subscription.interval,
            status: subscription.status,
            extraMaps: subscription.extraMaps,
            currentPeriodEnd: iso(subscription.currentPeriodEnd),
            cancelAtPeriodEnd: subscription.cancelAtPeriodEnd,
            currency: currencyOf(subscription.currency),
            startedAt: iso(subscription.createdAt),
          }
        : null,
      complimentary: grants.map((g) => ({ plan: g.plan, startsAt: iso(g.startsAt), endsAt: iso(g.endsAt), extraMaps: g.extraMaps ?? 0, reason: g.reason ?? null })),
      // Gifts of a year of a plan they bought (docs/API.md "Gifts")
      giftsBought: giftsBought.map((g) => ({
        code: g.code,
        plan: g.plan,
        months: g.months,
        pricePence: g.amountPence,
        currency: currencyOf(g.currency),
        forName: g.toName ?? null,
        message: g.message ?? null,
        paidAt: iso(g.paidAt),
        redeemedAt: iso(g.redeemedAt),
        refundedAt: iso(g.refundedAt),
      })),
    },
    // A map in the bin says so, with the day it goes for good (mapBinFields, 2 Jan 2027)
    mapsYouOwn: ownedMaps.map((m) => ({ id: m.id, name: m.name, isDefault: m.isDefault, createdAt: iso(m.createdAt), ...mapBinFields(m.deletedAt) })),
    // A map its owner put in the bin keeps its members, so it's still listed: marked, with who can save it
    mapsSharedWithYou: mapMemberships.map((m) => ({
      id: m.map.id,
      name: m.map.name,
      owner: m.map.owner?.name ?? null,
      role: m.role,
      since: iso(m.createdAt),
      ...mapBinFields(m.map.deletedAt, m.role === 'CO_OWNER' ? 'coOwner' : 'member'),
    })),
    tripsSharedWithYou: tripMemberships.map((m) => ({
      id: m.trip.id,
      title: m.trip.title,
      map: m.trip.map?.name ?? null,
      owner: m.trip.map?.owner?.name ?? null,
      role: m.role,
      since: iso(m.createdAt),
      ...onBinnedMapFields(m.trip.map?.deletedAt, 'trip'),
    })),
    photosOnOtherMaps,
    // Friends challenges (docs/API.md "Friends challenges"): those they're in, the photos they
    // linked as proof and their places in the finished ones
    friendsChallenges: {
      in: challengeEntries.map((e) => ({
        title: e.challenge.title,
        counts: e.challenge.measure,
        from: iso(e.challenge.startsOn),
        to: iso(e.challenge.endsOn),
        youStartedIt: e.challenge.createdById === user.id,
        mapCounting: e.map?.name ?? null,
        joined: iso(e.joinedAt),
        count: e.count,
        rank: e.rank ?? null,
      })),
      proofs: challengeProofs.map((p) => ({
        challenge: p.challenge?.title ?? null,
        thing: p.item?.title ?? null,
        amount: p.amount ?? null,
        note: p.note ?? null,
        photoId: p.photoId,
        added: iso(p.createdAt),
      })),
      results: challengeResults.map((r) => ({
        title: r.title,
        counted: r.measure,
        place: r.rank,
        count: r.count,
        of: r.memberCount,
        medal: r.medal ?? null,
        ended: iso(r.endedOn),
      })),
    },
  };
}

// ── A map you own ────────────────────────────────────────────────────────────

const inviteView = (i) => ({ email: i.email, role: i.role, invitedAt: iso(i.createdAt), expiresAt: iso(i.expiresAt), acceptedAt: iso(i.acceptedAt) });
const memberView = (m) => ({ name: m.user?.name ?? null, role: m.role, since: iso(m.createdAt) });

export function exportMapView(rows, { userId }) {
  const { map } = rows;
  const stopsByTrip = groupBy(rows.stops, 'tripId');
  const travellersByTrip = groupBy(rows.tripTravellers, 'tripId');
  const membersByTrip = groupBy(rows.tripMembers, 'tripId');
  const invitesByTrip = groupBy(rows.tripInvites, 'tripId');
  const travellersByMoment = groupBy(rows.momentTravellers, 'momentId');
  const photosByMoment = groupBy(rows.momentPhotos, 'momentId');
  const visitsByPin = groupBy(rows.pinVisits ?? [], 'pinId');
  const photosByPinVisit = groupBy(rows.pinVisitPhotos ?? [], 'visitId');
  return {
    id: map.id,
    name: map.name,
    groupType: map.groupType,
    isDefault: map.isDefault,
    // In the bin: when it was deleted and the day it goes for good, near the top (mapBinFields, 2 Jan 2027)
    ...mapBinFields(map.deletedAt),
    // The UK shown as its four nations (docs/API.md "The UK's nations")
    splitUk: Boolean(map.splitUk),
    homeCountryCode: map.homeCountryCode ?? null,
    // The style chosen for it, shown to everyone who opens it (null: the owner's own)
    style: map.style ?? null,
    // A seasonal style chosen in its place, its season's last day, and the Christmas map switched
    // round (docs/API.md "Seasonal map styles")
    seasonStyle: map.seasonStyle ?? null,
    seasonStyleUntil: map.seasonStyleUntil instanceof Date ? toDateOnly(map.seasonStyleUntil) : null,
    christmasSwapped: Boolean(map.christmasSwapped),
    // Its passport's cover colour and lettering (null: the plan's own)
    passportColour: map.passportColour ?? null,
    passportLettering: map.passportLettering ?? null,
    // Its scrapbook's book (null: not chosen yet)
    scrapbookDesign: map.scrapbookDesign ?? null,
    // How the places been to show, in every style (docs/API.md "The visited look")
    visitedLook: map.visitedLook ?? 'BADGE',
    visitedColour: map.visitedColour ?? null,
    visitedFinish: map.visitedFinish ?? null,
    // Its own designs, one per map style (docs/API.md "Map designs"): a picture for the sea
    // and its colours
    designs: (map.designs ?? []).map((design) => ({
      style: design.style,
      shown: design.shown,
      countryColours: storedColours(design.countryColours),
      namesColour: design.namesColour ?? null,
      gridColour: design.gridColour ?? null,
      hoverColour: design.hoverColour ?? null,
      stringColour: design.stringColour ?? null,
      stringTwistColour: design.stringTwistColour ?? null,
      plannedStringColour: design.plannedStringColour ?? null,
      plannedStringTwistColour: design.plannedStringTwistColour ?? null,
      hasSeaPicture: Boolean(design.pictureId),
    })),
    // Landmarks ticked "been here" (docs/API.md "Collecting"), each with the day they were there
    // when known (`beenOn`, 2 Jan 2027), beside the day it was ticked (`since`)
    landmarksBeenTo: (map.landmarkVisits ?? []).map((v) => ({
      landmarkId: v.landmarkId,
      name: v.landmark?.name ?? null,
      countryCode: v.landmark?.countryCode ?? null,
      since: iso(v.createdAt),
      beenOn: toDateOnly(v.beenOn ?? null),
    })),
    // Capital cities ticked "been here" (docs/API.md "Capital cities"): the key is its Wikidata item
    capitalsBeenTo: (map.capitalVisits ?? []).map((v) => ({
      key: v.capitalKey,
      name: capitalByKey(v.capitalKey)?.name ?? null,
      countryCode: capitalByKey(v.capitalKey)?.countryCode ?? null,
      since: iso(v.createdAt),
    })),
    // Strings tied between its places (docs/API.md "Strings")
    strings: (map.strings ?? []).map((s) => ({ kind: s.kind ?? 'VISITED', from: s.fromCode, to: s.toCode, since: iso(s.createdAt) })),
    // Its flight log and "Guess where I was" games (their players' names aren't the owner's data)
    flights: (map.flights ?? []).map((f) => ({
      from: f.fromAirport,
      to: f.toAirport,
      flownOn: iso(f.flownOn)?.slice(0, 10) ?? null,
      airline: f.carrier,
      flightNumber: f.flightNumber,
      distanceKm: f.distanceKm,
      tripId: f.tripId,
      source: f.source,
    })),
    guessGames: (map.guessGames ?? []).map((g) => ({ code: g.code, title: g.title, photoIds: g.photoIds, made: iso(g.createdAt) })),
    // Slideshows shared by their own link (docs/API.md "Photo slideshows")
    photoShows: (map.photoShows ?? []).map((s) => ({ code: s.code, title: s.title, photoIds: s.photoIds, seconds: s.seconds, made: iso(s.createdAt) })),
    // Life's One Shots ticked (the item's key names it: utils/constants/oneShots.js)
    oneShots: (map.oneShots ?? []).map((o) => ({
      item: o.itemKey,
      seenOn: toDateOnly(o.seenOn),
      datePrecision: o.datePrecision,
      countryCode: o.countryCode,
      notes: o.notes,
      source: o.source,
      // Its photos in order, the first on its card
      photoIds: (o.photos ?? []).map((p) => p.photoId),
      travellerIds: (o.travellers ?? []).map((t) => t.travellerId),
      ticked: iso(o.createdAt),
    })),
    // The bucket list in its order (docs/API.md "Bucket list"): a thing done is ticked off by its
    // moment (in `moments`, with when, where and its photos)
    bucketList: (map.bucketItems ?? []).map((b) => ({
      id: b.id,
      title: b.title,
      notes: b.notes ?? null,
      countryCode: b.countryCode ?? null,
      landmark: b.landmark?.name ?? null,
      done: Boolean(b.moment),
      momentId: b.moment?.id ?? null,
      added: iso(b.createdAt),
    })),
    linkAccess: map.linkAccess,
    shareCode: map.shareCode,
    graceUntil: iso(map.graceUntil),
    createdAt: iso(map.createdAt),
    updatedAt: iso(map.updatedAt),
    travellers: rows.travellers.map((t) => ({
      id: t.id,
      name: t.name,
      lastName: t.lastName ?? null,
      nationalityCode: t.nationalityCode ?? null,
      isYou: t.userId === userId,
      linkedToAnAccount: Boolean(t.userId),
      birthCountryCode: t.birthCountryCode ?? null,
      favouriteCountryCode: t.favouriteCountryCode ?? null,
      // Where they live, their passport's Home (11 Dec 2026)
      homeCountryCode: t.homeCountryCode ?? null,
      // "YYYY-MM-DD" or null (23 Nov 2026)
      birthDate: toDateOnly(t.birthDate),
      // Their passport page (25 Nov 2026): the map photo chosen for it, or one uploaded for it alone
      // (`uploaded`, 11 Dec 2026), with its crop, and their signature
      passportPhoto:
        t.portraitPhotoId || t.portraitPictureId
          ? {
              photoId: t.portraitPhotoId ?? null,
              uploaded: Boolean(t.portraitPictureId),
              focusX: t.portraitFocusX ?? null,
              focusY: t.portraitFocusY ?? null,
              zoom: t.portraitZoom ?? null,
            }
          : null,
      signature: t.signature ?? null,
      addedAt: iso(t.createdAt),
    })),
    // Its pets on the passport (1 Jan 2027), as the travellers are
    pets: (rows.pets ?? []).map((p) => ({
      id: p.id,
      name: p.name,
      animal: p.animal,
      breed: p.breed ?? null,
      birthDate: toDateOnly(p.birthDate),
      birthCountryCode: p.birthCountryCode ?? null,
      homeCountryCode: p.homeCountryCode ?? null,
      passportPhoto:
        p.portraitPhotoId || p.portraitPictureId
          ? {
              photoId: p.portraitPhotoId ?? null,
              uploaded: Boolean(p.portraitPictureId),
              focusX: p.portraitFocusX ?? null,
              focusY: p.portraitFocusY ?? null,
              zoom: p.portraitZoom ?? null,
            }
          : null,
      addedAt: iso(p.createdAt),
    })),
    countries: rows.visits.map((v) => ({
      countryCode: v.countryCode,
      status: v.status,
      source: v.source,
      firstVisitedOn: toDateOnly(v.firstVisitedOn),
      notes: v.notes ?? null,
      addedAt: iso(v.createdAt),
      updatedAt: iso(v.updatedAt),
    })),
    sharedWith: rows.members.map(memberView),
    invites: rows.invites.map(inviteView),
    trips: rows.trips.map((t) => ({
      id: t.id,
      title: t.title,
      description: t.description ?? null,
      companions: t.companions ?? [],
      status: t.status,
      startDate: toDateOnly(t.startDate),
      endDate: toDateOnly(t.endDate),
      linkAccess: t.linkAccess,
      shareCode: t.shareCode,
      coverPhotoId: t.coverPhotoId ?? null,
      createdAt: iso(t.createdAt),
      updatedAt: iso(t.updatedAt),
      travellerIds: (travellersByTrip.get(t.id) ?? []).map((r) => r.travellerId),
      stops: (stopsByTrip.get(t.id) ?? []).map((s) => ({
        id: s.id,
        position: s.position,
        countryCode: s.countryCode,
        ...place(s),
        // Its exact spot, as a moment's (2 Jan 2027: an imported step's position)
        spot: s.latitude === null || s.latitude === undefined ? null : { latitude: s.latitude, longitude: s.longitude },
        arriveOn: toDateOnly(s.arriveOn),
        leaveOn: toDateOnly(s.leaveOn),
        notes: s.notes ?? null,
      })),
      sharedWith: (membersByTrip.get(t.id) ?? []).map(memberView),
      invites: (invitesByTrip.get(t.id) ?? []).map(inviteView),
    })),
    groupTripsAdded: rows.tripLinks.map((l) => ({ tripId: l.trip.id, title: l.trip.title, fromMap: l.trip.map?.name ?? null, addedAt: iso(l.addedAt) })),
    moments: rows.moments.map((m) => ({
      id: m.id,
      kind: m.kind,
      title: m.title,
      text: m.text ?? null,
      happenedOn: toDateOnly(m.happenedOn),
      datePrecision: m.datePrecision ?? null,
      countryCode: m.countryCode,
      ...place(m),
      spot: m.latitude === null || m.latitude === undefined ? null : { latitude: m.latitude, longitude: m.longitude, shared: m.spotShared },
      tripId: m.tripId ?? null,
      hidden: m.hidden,
      // The bucket list item it ticks off, if it does
      bucketItemId: m.bucketItemId ?? null,
      travellerIds: (travellersByMoment.get(m.id) ?? []).map((r) => r.travellerId),
      // People met there who aren't on the map, by name
      peopleMet: m.peopleMet ?? [],
      photoIds: (photosByMoment.get(m.id) ?? []).map((r) => r.photoId),
      createdAt: iso(m.createdAt),
      updatedAt: iso(m.updatedAt),
    })),
    // Country maps: the states marked, and the pins with a visit for every time
    statesVisited: (rows.subdivisionVisits ?? []).map((s) => ({
      code: s.subdivisionCode,
      countryCode: s.countryCode,
      status: s.status,
      createdAt: iso(s.createdAt),
      updatedAt: iso(s.updatedAt),
    })),
    pins: (rows.pins ?? []).map((p) => ({
      id: p.id,
      countryCode: p.countryCode,
      name: p.name,
      notes: p.notes ?? null,
      latitude: p.latitude,
      longitude: p.longitude,
      hidden: p.hidden,
      visits: (visitsByPin.get(p.id) ?? []).map((v) => ({
        id: v.id,
        visitedOn: toDateOnly(v.visitedOn),
        datePrecision: v.datePrecision ?? null,
        notes: v.notes ?? null,
        photoIds: (photosByPinVisit.get(v.id) ?? []).map((r) => r.photoId),
        createdAt: iso(v.createdAt),
      })),
      createdAt: iso(p.createdAt),
      updatedAt: iso(p.updatedAt),
    })),
    goals: rows.goals.map((g) => ({
      id: g.id,
      kind: g.kind,
      title: g.title ?? null,
      target: g.target ?? null,
      countryCodes: g.countryCodes ?? [],
      region: g.region ?? null,
      deadline: toDateOnly(g.deadline),
      achievedAt: iso(g.achievedAt),
      createdAt: iso(g.createdAt),
    })),
    badges: rows.badges.map((b) => ({ key: b.badgeKey, earnedAt: iso(b.earnedAt) })),
    passportStampPhotos: rows.stampPhotos.map((c) => ({ landmarkId: c.landmarkId, landmarkName: c.landmark?.name ?? null, photoId: c.photoId })),
    photoCount: rows.photoCount,
  };
}

// ── Photos ───────────────────────────────────────────────────────────────────

// The best copy kept: the original (Business, First Class), else the print copy (Economy)
const FILE_SIZES = ['ORIGINAL', 'PRINT', 'DISPLAY'];
const EXTENSION = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp' };

/** The copy a photo's download link is for, or null (a video: Mux keeps no file to hand back). */
export function exportFileOf(photo) {
  if (photo.kind === 'VIDEO') return null;
  for (const size of FILE_SIZES) {
    const variant = photo.variants?.find((v) => v.size === size && v.media?.key);
    if (variant) return variant;
  }
  return null;
}

/**
 * A photo file's plain name when saved: "photo-2026-05-01-1a2b3c4d.jpg" (the day taken, else
 * uploaded). The export's links and the photo viewer's download use it.
 */
export function photoFileName(photo, ext) {
  const date = toDateOnly(photo.takenAt ?? photo.createdAt) ?? 'undated';
  return `photo-${date}-${photo.id.slice(0, 8)}.${ext || 'jpg'}`;
}

/** A plain file name for the download: "photo-2026-05-01-1a2b3c4d.jpg". */
export const exportFileName = (photo, variant) => photoFileName(photo, EXTENSION[variant.media.contentType]);

/** One photo or video, with `fileUrl` the signed link to its best copy (null for a video). */
export function exportPhotoView(photo, { userId, fileUrl = null }) {
  const variant = exportFileOf(photo);
  const video = photo.kind === 'VIDEO';
  return {
    id: photo.id,
    kind: photo.kind,
    caption: photo.caption ?? null,
    tags: photo.tags ?? [],
    takenAt: iso(photo.takenAt),
    countryCode: photo.countryCode ?? null,
    tripId: photo.tripId ?? null,
    latitude: photo.latitude ?? null,
    longitude: photo.longitude ?? null,
    hidden: photo.hidden,
    width: photo.width,
    height: photo.height,
    uploadedAt: iso(photo.createdAt),
    uploadedByYou: photo.uploaderId === userId,
    uploadedBy: photo.uploader?.name ?? null,
    ...(video ? { lengthSeconds: photo.durationS ?? null, videoState: photo.videoState ?? null } : {}),
    landmarks: (photo.landmarks ?? []).map((l) => ({
      landmarkId: l.landmarkId,
      name: l.landmark?.name ?? null,
      source: l.source,
      confirmed: l.confirmed,
      confirmedAt: iso(l.confirmedAt),
      distanceM: l.distanceM ?? null,
    })),
    file:
      variant && fileUrl
        ? { copy: variant.size, contentType: variant.media.contentType, bytes: variant.media.bytes ?? null, width: variant.width, height: variant.height, url: fileUrl }
        : null,
    ...(video ? { fileNote: 'Videos are kept by Mux, which keeps no original file to download. It plays on the site.' } : {}),
  };
}

/**
 * One of your photos on someone else's map: the same, plus whose map it's on, and whether that map
 * is in its owner's bin, as it goes for good with the map (onBinnedMapFields, 2 Jan 2027).
 */
export const exportUploadView = (photo, options) => ({
  ...exportPhotoView(photo, options),
  mapId: photo.mapId,
  map: photo.map?.name ?? null,
  mapOwner: photo.map?.owner?.name ?? null,
  ...onBinnedMapFields(photo.map?.deletedAt, photo.kind === 'VIDEO' ? 'video' : 'photo'),
});
