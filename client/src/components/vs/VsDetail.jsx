import React, { Suspense, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaMedal, FaShareAlt } from 'react-icons/fa';
// Api
import { getVsGroup } from '@/api/vsApi';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Constants
import { VS_PAGE_URL } from '@/utils/constants/routes';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import ListLoading from '@/components/common/ListLoading';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import GuideSection, { GuideDivider } from '@/components/countries/GuideSection';
import { ShareCardDialog } from '@/components/map/lazyMapPanels';
import VsHero from './VsHero';
import VsMedalTable from './VsMedalTable';
import VsCategories from './VsCategories';
import VsBadges from './VsBadges';
import VsInviteCard from './VsInviteCard';
import VsMyMapCard from './VsMyMapCard';
import VsSettingsCard from './VsSettingsCard';
import VsBackToMap from './VsBackToMap';
// Styles
import '@/styles/countryGuide.css';
import '@/styles/stubTicket.css';
// Utils
import { VS_GROUP_WORDS, medalsWords, placeWords } from '@/utils/vs/vsWords';
import { vsCardOptions } from '@/utils/shareCard/cardOptions';
import { vsGroupHeroPictures } from '@/utils/vs/vsHeroPictures';

// Punched where the ticket's perforation meets its edge, showing the page's ground
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold-muted atlas-leather';

/**
 * One comparison's page (26 Nov 2026, the user's wish: "Vs mode. Connect to another account and
 * have all your stats and badges compared. Able to add multiple people. Gold silver bronze
 * ratings for top people"; docs/API.md "Vs mode"): the medal table, every category compared
 * (two people head to head), the badges only some have, the link to bring friends (8 at most),
 * your map, and the starter's changes. "Share a picture" of your medals once you have one.
 * Anyone not in it is told it doesn't exist (the server's 404).
 *
 * Its look (21 Dec 2026, the user's wish: "now this page need style updates"), as a challenge's
 * page: Vs mode's top (VsHero) with the comparison's title, where you stand and two photos of its own
 * (no page's photo is used on another: the user, the same day), then at the hero's
 * width each part on the page's ground with the guides' heading (GuideSection), a compass star
 * between them: the medal table on a ticket, each category a ticket (or the two head to head on
 * one), the badges on one; then one ticket of two halves, the link and your map, behind a punched
 * perforation (beside each other from lg); then the starter's boarding pass; then the banner back
 * to the map that counts for you (VsBackToMap; 21 Dec 2026, the user's wish). While it opens, the
 * top says so and the list's loading stamp stands in for the parts.
 */
function VsDetail({ groupId }) {
  const mustVerify = useMustVerifyEmail();
  const [state, setState] = useState({ group: null, error: null });
  const [sharing, setSharing] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setState({ group: null, error: null });
    getVsGroup(groupId)
      .then(({ group }) => {
        if (!cancelled) setState({ group, error: null });
      })
      .catch((err) => {
        if (!cancelled) setState({ group: null, error: err.friendlyMessage || 'This comparison couldn’t be opened.' });
      });
    return () => {
      cancelled = true;
    };
  }, [groupId]);

  const { group, error } = state;
  // Each person a key of their own (no one's id is sent; two may share a name)
  const members = useMemo(() => (group ? group.members.map((member, i) => ({ ...member, key: `m${i}` })) : []), [group]);
  const me = members.find((m) => m.isYou);
  const card = useMemo(() => (group && me && (me.gold || me.silver || me.bronze) ? vsCardOptions({ ...group, members }) : null), [group, members, me]);
  const replace = (updated) => setState({ group: updated, error: null });

  if (error) {
    return (
      // The page's only heading here, so its h1 (the top's, once it opens)
      <PaperCard title='Vs mode' titleId='vs-page-heading' headingLevel={1} className={UNDER_HERO_WIDTH}>
        <p role='alert' className='text-sm'>
          {error}
        </p>
        <Link to={VS_PAGE_URL} className='text-sm font-medium underline underline-offset-4'>
          Your comparisons
        </Link>
      </PaperCard>
    );
  }

  const counted = members.filter((m) => m.counting).length;
  const standing = me?.place && counted > 1 ? `You’re ${placeWords(me.place)} of ${counted}: ${medalsWords(me)}.` : 'Everyone’s travels compared: names and numbers, never a map.';
  return (
    <>
      <VsHero
        headingId='vs-page-heading'
        linesId='vs-page-standing'
        kicker={VS_GROUP_WORDS.kicker}
        title={group ? group.title : VS_GROUP_WORDS.opening}
        titleSize='own'
        lines={group ? [standing] : ['Everyone’s numbers are on their way.']}
        pictures={vsGroupHeroPictures()}
      />
      <div className={`grid gap-12 pt-4 lg:pt-8 ${UNDER_HERO_WIDTH}`} data-vs-detail-content=''>
        {group ? (
          <>
            <GuideSection id='vs-medals-heading' kicker={VS_GROUP_WORDS.medals.kicker} title={VS_GROUP_WORDS.medals.title} gap='gap-6' data-vs-medals=''>
              <div className='stub-ticket grid gap-4 px-3 py-4 sm:px-8 sm:py-6'>
                <VsMedalTable members={members} />
                {card ? (
                  <div className='grid justify-items-start border-t border-dashed border-atlas-gold-muted/60 px-2 pt-4 sm:px-0'>
                    <Button small onClick={() => setSharing(true)}>
                      <FaShareAlt aria-hidden='true' className='self-center text-sm' />
                      <span>Share a picture</span>
                    </Button>
                  </div>
                ) : null}
              </div>
            </GuideSection>
            <GuideDivider />
            <GuideSection
              id='vs-compare-heading'
              kicker={VS_GROUP_WORDS.compare.kicker}
              title={counted === 2 ? 'Head to head' : 'Everything compared'}
              gap='gap-6'
              data-vs-compare=''
            >
              {counted < 2 ? <p className='ground-inset text-base leading-relaxed'>Your numbers so far. Medals come once a friend joins.</p> : null}
              <VsCategories categories={group.categories} members={members} />
            </GuideSection>
            <GuideDivider />
            <GuideSection id='vs-badges-heading' kicker={VS_GROUP_WORDS.badges.kicker} title={VS_GROUP_WORDS.badges.title} gap='gap-6' data-vs-badges-part=''>
              <VsBadges members={members} />
            </GuideSection>
            {/* The link and your map, a ticket of two halves (the trip page's people ticket's look) */}
            <div className='stub-ticket atlas-fields relative grid overflow-hidden lg:grid-cols-[minmax(0,1.25fr)_minmax(0,1fr)]' data-vs-you-ticket=''>
              <VsInviteCard group={group} canReset={group.youStartedIt && !mustVerify} onChanged={replace} />
              <div className='relative grid border-t-2 border-dashed border-atlas-gold-muted lg:border-l-2 lg:border-t-0'>
                <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} data-ticket-notch='' />
                <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5 lg:-bottom-2.5 lg:-left-2.5 lg:right-auto lg:top-auto`} data-ticket-notch='' />
                <VsMyMapCard group={group} locked={mustVerify} onChanged={replace} />
              </div>
            </div>
            {group.youStartedIt && !mustVerify ? <VsSettingsCard group={group} onChanged={replace} /> : null}
            <VsBackToMap myMap={group.myMap} />
          </>
        ) : (
          <ListLoading icon={<FaMedal />} words='Loading the comparison…' data-list-loading='vs' />
        )}
      </div>
      {sharing && card ? (
        <Suspense fallback={null}>
          <ShareCardDialog card={card} title={card.dialogTitle} onClose={() => setSharing(false)} />
        </Suspense>
      ) : null}
    </>
  );
}

export default VsDetail;
