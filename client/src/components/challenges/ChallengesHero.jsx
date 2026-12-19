import React from 'react';
// Utils
import { challengesHeroPictures } from '@/utils/challenges/challengePictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_LEFT, HERO_POSTMARK_RIGHT } from '@/components/common/PageHero';

/**
 * The challenges pages' top (19 Dec 2026, the user's wish: "a header like about"): About's
 * (PageHero), its words given, the Great Wall and Uluru on two prints, a brown postmark with the
 * site's name on the left one and a red "Race your friends" one on the right. The list's page
 * gives its own words ("Challenges" `titleSize` 'wide', to fit a phone); a challenge's page its
 * status, title, what it counts and its dates, the title smaller ('medium'), as people write
 * long ones.
 */
function ChallengesHero({ headingId, kicker, title, titleSize = 'large', tagline, intro, introId }) {
  return (
    <PageHero
      name='challenges'
      headingId={headingId}
      kicker={kicker}
      title={title}
      titleSize={titleSize}
      tagline={tagline}
      intro={intro}
      introId={introId}
      pictures={challengesHeroPictures()}
      postmarks={
        <>
          <Postmark id='challenges-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${HERO_POSTMARK_LEFT}`} data-challenges-postmark='name' />
          <Postmark id='challenges-postmark-race' top='RACE YOUR' bottom='FRIENDS' waves className={`postmark-red ${HERO_POSTMARK_RIGHT}`} data-challenges-postmark='race' />
        </>
      }
    />
  );
}

export default ChallengesHero;
