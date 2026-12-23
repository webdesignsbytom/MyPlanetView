import React from 'react';
// Utils
import { challengesHeroPictures } from '@/utils/challenges/challengePictures';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_RIGHT } from '@/components/common/PageHero';

// Where the stamps go, inside the prints' box (20 Dec 2026, the user's wishes), two postmarks and
// two of the map loading screen's country stamps (22 Dec 2026, the user's wish: "a combination of
// these country stamps and the little stamps", in the site's name's and "Ready, set, go"'s places):
// - Mongolia's, for the Mongol Rally's cars under it: on phones in the middle, where the four
//   prints meet, tilted ("move the my planet view one on phones to the center and angle it"); from
//   sm on the left print's foot;
// - Turkey's, green, for Cappadocia's balloons: on phones on the first print's top left corner
//   ("add one on the top left"), on large screens on the balloons' top left corner ("move the green
//   on further left, make it bigger");
// - a blue "Around the world" (20 Dec 2026, the user's wish: "make the 'around the world' stamp
//   blue and 20% bigger", round the same middle): on phones on the middle of the bottom left
//   print's foot ("on phones we need a 4th stamp on the middle to the bottom of the photo in the
//   bottom left"), on large screens small, touching the rally car's foot ("a small stamp ... below
//   the 3rd image on large screens", "move the boat one up to touch the bottom of the image"),
//   mostly on the page's paper, the blue a lighter one, laid on, in dark mode.
// Neither Turkey's nor "Around the world" between sm and lg, where the row is too small for them. Each tilted a
// little, one way or the other ("give them all a little angle change so they are not perfectly
// straight and level")
const MONGOLIA_STAMP = 'absolute left-[37%] top-[33%] block h-auto w-[26%] sm:bottom-[-2%] sm:left-[-1%] sm:top-auto sm:w-[17%]';
const TURKEY_STAMP = 'absolute left-0 top-[-5%] block h-auto w-[22%] sm:hidden lg:left-[25%] lg:top-[-9%] lg:block lg:w-[15%]';
const WORLD_POSTMARK = 'absolute left-[19.4%] top-[67.3%] block h-auto w-[19.2%] rotate-6 sm:hidden lg:left-[57.4%] lg:top-[60.2%] lg:block lg:w-[7.2%] lg:-rotate-[5deg]';
// A brown "The great adventure" with mountains (23 Dec 2026, the user's wish: every page's prints
// with the daily landmark's mix of stamps), a fifth ink: on phones on the paper under the bottom
// right print's foot, on large screens under the balloons, neither between sm and lg
const ADVENTURE_POSTMARK = 'absolute bottom-[-10%] right-[2%] block h-auto w-[22%] -rotate-[4deg] sm:hidden lg:bottom-auto lg:left-[33%] lg:right-auto lg:top-[66%] lg:block lg:w-[11%]';
// About's place on the right print's top corner, tilted
const RACE_POSTMARK = `${HERO_POSTMARK_RIGHT} rotate-[8deg]`;

/**
 * The challenges pages' top (19 Dec 2026, the user's wish: "a header like about"): About's
 * (PageHero), its words given, four photos in a row (utils/challenges/challengePictures.js: the
 * Mongol Rally's cars, Cappadocia's balloons, a rally car at the Genghis Khan statue and a zipline
 * over the jungle; 20 Dec 2026), Mongolia's country stamp on the left one and a red "Race your
 * friends" postmark on the right, Turkey's stamp and a blue "Around the world" postmark (their
 * places above). The list's page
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
          <CountryStamp id='challenges-hero-stamp-mn' code='MN' ink='deep' rotate={-10} className={`stamp-cream-in-dark ${MONGOLIA_STAMP}`} data-challenges-stamp='MN' />
          <Postmark id='challenges-postmark-race' top='RACE YOUR' bottom='FRIENDS' waves className={`postmark-red ${RACE_POSTMARK}`} data-challenges-postmark='race' />
          <CountryStamp id='challenges-hero-stamp-tr' code='TR' ink='green' rotate={-7} className={`stamp-cream-in-dark ${TURKEY_STAMP}`} data-challenges-stamp='TR' />
          <Postmark id='challenges-postmark-adventure' top='THE GREAT' bottom='ADVENTURE' middle='mountains' className={`postmark-brown ${ADVENTURE_POSTMARK}`} data-challenges-postmark='adventure' />
          <Postmark id='challenges-postmark-world' top='AROUND THE' bottom='WORLD' middle='ship' className={`postmark-blue ${WORLD_POSTMARK}`} data-challenges-postmark='world' />
        </>
      }
    />
  );
}

export default ChallengesHero;
