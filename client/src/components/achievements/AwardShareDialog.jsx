import React, { useState } from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import ShareCardPreview from '@/components/shareCard/ShareCardPreview';
import ShareDialogHeading from '@/components/shareCard/ShareDialogHeading';
// Utils
import { awardCardOptions } from '@/utils/shareCard/cardOptions';
import { newsItemName } from '@/utils/achievements/news';
import { DASHED_CHOICE, DASHED_CHOICE_OFF, DASHED_CHOICE_ON } from '@/utils/layout/tabStyles';

const titleFor = (news) => {
  if (news.length > 1) return 'Share what you earned';
  return news[0]?.type === 'goal' ? 'Share your goal' : 'Share your badge';
};

const SEVERAL_INTRO = 'Share what you earned on Instagram, WhatsApp or anywhere.';

/**
 * A picture of what the map has just earned, to post (25 Nov 2026, the user's wish: "when you
 * earn a badge have the popup modal have a share button"), from the award pop-up's "Share a
 * picture" (AwardNews). `news` is what it announced (useAchievements' `news`): a badge's card
 * shows its sticker, a country collection's its medal, a goal's its places on the map
 * (cardOptions.js awardCardOptions). Several at once: buttons choose which, the first to start
 * with. `badges` is the badges reply (each badge's group and day), `map` and `design` the map
 * shown. Portalled, so it sits over the whole page. Its top is the share dialog's (19 Dec 2026, the
 * user's design: ShareDialogHeading), the chosen card's own line under the title.
 */
function AwardShareDialog({ news, badges = [], map, design = null, person = null, onClose }) {
  const [chosen, setChosen] = useState(0);
  // One card object per item, made as the dialog opens and kept: a new object draws the
  // picture again, and the map changing underneath (a refresh) shouldn't redraw it
  const [cards] = useState(() => news.map((item) => awardCardOptions(item, { badges, map, design, person })));
  const card = cards[chosen] || cards[0];
  const title = titleFor(news);
  const intro = news.length > 1 ? SEVERAL_INTRO : card?.dialogIntro || '';

  return createPortal(
    <Modal title={title} narrow onClose={onClose} hero={(titleId) => <ShareDialogHeading titleId={titleId} title={title} intro={intro} />}>
      {news.length > 1 ? (
        <div role='group' aria-label='Which one to share' className='grid grid-cols-2 gap-2 sm:grid-cols-3'>
          {news.map((item, i) => {
            const on = i === chosen;
            return (
              <button
                key={item.type === 'goal' ? `goal-${item.goal.id ?? i}` : item.key}
                type='button'
                aria-pressed={on}
                onClick={() => setChosen(i)}
                className={`${DASHED_CHOICE} ${on ? DASHED_CHOICE_ON : DASHED_CHOICE_OFF}`}
              >
                {newsItemName(item)}
              </button>
            );
          })}
        </div>
      ) : null}
      {card ? <ShareCardPreview key={chosen} card={card} /> : null}
    </Modal>,
    document.body,
  );
}

export default AwardShareDialog;
