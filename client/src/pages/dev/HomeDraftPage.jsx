import React from 'react';
// Constants
import { DEV_HOME_DRAFT_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { backgroundChoice } from '@/utils/homeDraft/backgroundChoices';
// Hooks
import useHeroBackground from '@/hooks/useHeroBackground';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import HomeView from '@/components/home/HomeView';
import HomeDraftBackgrounds from '@/components/homeDraft/HomeDraftBackgrounds';

/**
 * Dev server only: the home page (/) with other pictures to try behind its hero (27 Nov 2026, the
 * user's wish), picked from under the hero or with ← and → (HomeDraftBackgrounds,
 * useHeroBackground). It was the draft the home page was made from (29 Nov 2026), and shares its
 * components, so a change to the home page shows here too.
 */
function HomeDraftPage() {
  const pageHelmet = helmetData[DEV_HOME_DRAFT_PAGE_URL];
  const [backgroundId, chooseBackground] = useHeroBackground();
  const background = backgroundChoice(backgroundId);

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        canonicalPath={DEV_HOME_DRAFT_PAGE_URL}
      />
      <HomeView picture={{ id: background.id, src: background.picture }}>
        <HomeDraftBackgrounds value={background.id} onChoose={chooseBackground} />
      </HomeView>
    </>
  );
}

export default HomeDraftPage;
