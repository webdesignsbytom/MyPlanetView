import React, { Suspense, lazy, useEffect, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
import { Link } from 'react-router-dom';
// Icons
import { FaPassport } from 'react-icons/fa';
// Constants
import { mapPassportPath, sharedPassportPath } from '@/utils/constants/routes';
// Components
import MapPanel from '@/components/map/MapPanel';
import MapActionButton from '@/components/map/MapActionButton';
import PanelFoldSection from '@/components/map/PanelFoldSection';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import BadgeSuitcase from './BadgeSuitcase';
import BadgeOwnerSwitch from './BadgeOwnerSwitch';
import GoalCard from './GoalCard';
import GoalForm from './GoalForm';
import ThemeSection from '@/components/themes/ThemeSection';
import { PHOTO_THEMES_ON } from '@/utils/constants/features';
// Utils
import { GOALS_PER_MAP } from '@/utils/achievements/goals';
import { preloadBadgeStories } from '@/utils/achievements/badgeStoryCache';

// A badge's own card: its code fetched as the panel opens (8 Dec 2026), so a card opens at once;
// one download however often it's asked for, tried again after a failure
let badgeStoryCode = null;
const loadBadgeStoryDialog = () => {
  badgeStoryCode ||= import('./BadgeStoryDialog').catch((err) => {
    badgeStoryCode = null;
    throw err;
  });
  return badgeStoryCode;
};
const BadgeStoryDialog = lazy(loadBadgeStoryDialog);

const NO_ONE = [];
// The goals folded away for the rest of the visit (sessionStorage; PanelFoldSection)
export const GOALS_CLOSED_KEY = 'mpv:goalsClosed';

/**
 * The map's badges and goals (docs/FEATURE-PLAN.md, "Travel challenges"), a map panel:
 * the goals first, with their progress, then the badges as stickers on a suitcase, and a
 * way to the passport. `achievements` is the page's useAchievements. The owner and
 * editors (`canEdit`) add, change and delete goals; one whose email address isn't verified
 * yet (`locked`) is told why instead. Viewers and share links read them.
 * `wantToGo`: the map's "want to go" countries, for starting a bucket list.
 * The monthly photo theme (ThemeSection) sits between the goals and the badges: entering
 * photos can earn the theme badges, so the achievements are checked again after.
 * On a family's map (`perPerson`) with two or more travellers, a switch shows one person's
 * travel badges instead, from the completed trips they were on (worked out by the server,
 * dated by those trips). A couple travels together, so a couple's map has one set (18 Nov
 * 2026, the user's wish).
 * `onShareCollection(place)`: a country collection's best medal as a share card (the map page,
 * never a share link); only on the map's own badges, not one traveller's.
 * An earned badge opens its own card (BadgeStoryDialog; 27 Nov 2026, the user's wish): the badge
 * and what earned it, one traveller's from their trips while their badges show.
 * `onShareBadge(badge)`: its "Share a picture" (9 Dec 2026, the user's wish), the badge's sticker
 * or the medal as a share card; like `onShareCollection`, only on the map's own badges.
 */
function BadgesGoalsPanel({
  achievements,
  canEdit = false,
  locked = false,
  wantToGo = [],
  mapId = null,
  shareCode = null,
  perPerson = false,
  onShareCollection = null,
  onShareBadge = null,
  onClose,
}) {
  // null, 'new', or the goal being changed
  const [editing, setEditing] = useState(null);
  const { badges, goals, loading, error, travellers: everyone = [] } = achievements;
  const travellers = perPerson ? everyone : NO_ONE;
  const [owner, setOwner] = useState(null);
  // The badge whose card is open
  const [openBadge, setOpenBadge] = useState(null);
  const person = travellers.length >= 2 ? travellers.find((t) => t.id === owner) : null;
  // A traveller's badges in the suitcase's shape: earned on the trip's day, when it has one
  const shownBadges = useMemo(
    () => (person ? person.badges.map((b) => ({ ...b, earnedAt: b.earnedOn ?? null })) : badges),
    [person, badges],
  );
  const full = (goals?.length || 0) >= GOALS_PER_MAP;
  // The badges' cards ready to open at once (8 Dec 2026, the user's wish): their code, and their
  // stories, which the map page loaded behind its loading screen, fetched again only when those
  // are more than 20 minutes old (utils/achievements/badgeStoryCache.js)
  useEffect(() => {
    if (!mapId && !shareCode) return;
    loadBadgeStoryDialog().catch(() => {});
    preloadBadgeStories(shareCode ? { shareCode } : { mapId });
  }, [mapId, shareCode]);
  const passport = shareCode ? sharedPassportPath(shareCode) : mapId ? mapPassportPath(mapId) : null;

  const footer = passport ? (
    <Link to={passport} className='mx-auto grid w-fit grid-cols-reg items-center gap-2 font-medium text-colour6 underline underline-offset-4 hover:no-underline'>
      <FaPassport aria-hidden='true' />
      <span>Open the passport</span>
    </Link>
  ) : null;

  return (
    <MapPanel title='Badges and goals' onClose={onClose} footer={footer}>
      {loading && !badges ? (
        <div className='grid place-items-center py-6' role='status'>
          <LoadingSpinner md />
          <span className='sr-only'>Loading badges and goals…</span>
        </div>
      ) : null}
      <InlineAlert>{error}</InlineAlert>

      {goals ? (
        // Folds away under an arrow on the right of its heading, kept for the visit, with no dashed
        // rule under it, as the Badges heading (15 Dec 2026, the user's wishes)
        <PanelFoldSection title='Goals' storageKey={GOALS_CLOSED_KEY} ruled={false} className='grid gap-3' bodyClassName='grid gap-3' data-goals-section=''>
          {goals.length ? (
            <ul className='grid gap-3'>
              {goals.map((goal) =>
                editing?.id === goal.id ? (
                  <li key={goal.id}>
                    <GoalForm
                      goal={goal}
                      wantToGo={wantToGo}
                      onSave={async (body) => {
                        await achievements.editGoal(goal.id, body);
                        setEditing(null);
                      }}
                      onCancel={() => setEditing(null)}
                    />
                  </li>
                ) : (
                  <GoalCard
                    key={goal.id}
                    goal={goal}
                    onEdit={canEdit ? setEditing : null}
                    onDelete={canEdit ? achievements.removeGoal : null}
                  />
                ),
              )}
            </ul>
          ) : (
            <p className='text-sm'>
              {canEdit || locked ? 'No goals yet. Set one: a number of countries, a bucket list, a whole region.' : 'No goals on this map yet.'}
            </p>
          )}
          {/* A new goal's form takes the button's place, under the list */}
          {canEdit && editing === 'new' ? (
            <GoalForm
              wantToGo={wantToGo}
              onSave={async (body) => {
                await achievements.addGoal(body);
                setEditing(null);
              }}
              onCancel={() => setEditing(null)}
            />
          ) : canEdit && editing === null ? (
            full ? (
              <p className='text-sm'>This map has {GOALS_PER_MAP} goals, the most it can hold. Delete one to add another.</p>
            ) : (
              <MapActionButton onClick={() => setEditing('new')}>Add a goal</MapActionButton>
            )
          ) : null}
          {locked ? <VerifyFirstNote action='set goals' /> : null}
        </PanelFoldSection>
      ) : null}

      {/* The monthly theme, while the themes are on (utils/constants/features.js) */}
      {PHOTO_THEMES_ON && (mapId || shareCode) ? (
        <ThemeSection mapId={mapId} shareCode={shareCode} canEdit={canEdit && !shareCode} locked={locked && !shareCode} onChanged={achievements.check} />
      ) : null}

      {/* A thin gold line, with room either side, between the goals and the badges, as between a
          country ticket's parts (15 Dec 2026, the user's wish: "Add a goal" sat right on top of
          the Badges heading) */}
      {badges && goals ? <span aria-hidden='true' className='atlas-rule my-1 h-px' data-badges-rule='' /> : null}

      {badges ? (
        <BadgeSuitcase
          badges={shownBadges}
          note={person ? `From the completed trips ${person.name} was on.` : null}
          onShareCollection={person ? null : onShareCollection}
          onOpenBadge={mapId || shareCode ? setOpenBadge : null}
        >
          {travellers.length >= 2 ? <BadgeOwnerSwitch travellers={travellers} value={person ? owner : null} onChange={setOwner} /> : null}
        </BadgeSuitcase>
      ) : null}

      {openBadge
        ? createPortal(
            <Suspense fallback={null}>
              <BadgeStoryDialog
                badge={openBadge}
                where={shareCode ? { shareCode } : { mapId }}
                traveller={person ? { id: person.id, name: person.name } : null}
                // The card closes as the picture's dialog opens, which would sit under it
                onShare={
                  onShareBadge && !person
                    ? (badge) => {
                        setOpenBadge(null);
                        onShareBadge(badge);
                      }
                    : null
                }
                onClose={() => setOpenBadge(null)}
              />
            </Suspense>,
            document.body,
          )
        : null}
    </MapPanel>
  );
}

export default BadgesGoalsPanel;
