import React from 'react';
// Utils
import { challengesHeroPictures } from '@/utils/challenges/challengePictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_RIGHT } from '@/components/common/PageHero';

// Where the postmarks go, inside the prints' box (20 Dec 2026, the user's wishes):
// - the site's name: on phones in the middle, where the four prints meet, tilted ("move the my
//   planet view one on phones to the center and angle it"); from sm on the left print's foot;
// - a green "Ready, set, go" with wavy lines on every screen ("on all screen size add wavey lines
//   to ready set go"; its box half as wide again for them, so the ring keeps its size): on phones
//   on the first print's top left corner ("add one on the top left"), on large screens on the
//   balloons' top left corner ("move the green on further left, make it bigger");
// - a blue "Around the world" (20 Dec 2026, the user's wish: "make the 'around the world' stamp
//   blue and 20% bigger", round the same middle): on phones on the middle of the bottom left
//   print's foot ("on phones we need a 4th stamp on the middle to the bottom of the photo in the
//   bottom left"), on large screens small, touching the rally car's foot ("a small stamp ... below
//   the 3rd image on large screens", "move the boat one up to touch the bottom of the image"),
//   mostly on the page's paper, the blue a lighter one, laid on, in dark mode.
// Neither of the last two between sm and lg, where the row is too small for them. Each tilted a
// little, one way or the other ("give them all a little angle change so they are not perfectly
// straight and level")
const NAME_POSTMARK = 'absolute left-[41%] top-[36%] block h-auto w-[18%] -rotate-12 sm:bottom-0 sm:left-0 sm:top-auto sm:w-[12%] sm:-rotate-6';
const GO_POSTMARK = 'absolute left-0 top-[-3%] block h-auto w-[24%] -rotate-[7deg] sm:hidden lg:left-[27%] lg:top-[-6%] lg:block lg:w-[13.5%]';
const WORLD_POSTMARK = 'absolute left-[19.4%] top-[67.3%] block h-auto w-[19.2%] rotate-6 sm:hidden lg:left-[57.4%] lg:top-[60.2%] lg:block lg:w-[7.2%] lg:-rotate-[5deg]';
// About's place on the right print's top corner, tilted
const RACE_POSTMARK = `${HERO_POSTMARK_RIGHT} rotate-[8deg]`;

/**
 * The challenges pages' top (19 Dec 2026, the user's wish: "a header like about"): About's
 * (PageHero), its words given, four photos in a row (utils/challenges/challengePictures.js: the
 * Mongol Rally's cars, Cappadocia's balloons, a rally car at the Genghis Khan statue and a zipline
 * over the jungle; 20 Dec 2026), a brown postmark with the site's name on the left one and a red
 * "Race your friends" one on the right, a green "Ready, set, go" and a brown "Around the world"
 * (their places above). The list's page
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
          <Postmark id='challenges-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${NAME_POSTMARK}`} data-challenges-postmark='name' />
          <Postmark id='challenges-postmark-race' top='RACE YOUR' bottom='FRIENDS' waves className={`postmark-red ${RACE_POSTMARK}`} data-challenges-postmark='race' />
          <Postmark id='challenges-postmark-go' top='READY, SET' bottom='GO' middle='train' waves className={`postmark-green ${GO_POSTMARK}`} data-challenges-postmark='go' />
          <Postmark id='challenges-postmark-world' top='AROUND THE' bottom='WORLD' middle='ship' className={`postmark-blue ${WORLD_POSTMARK}`} data-challenges-postmark='world' />
        </>
      }
    />
  );
}

export default ChallengesHero;
