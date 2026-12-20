import React, { useMemo, useState } from 'react';
// Icons
import { FaHistory } from 'react-icons/fa';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import DailyHistoryItem from './DailyHistoryItem';
import DailyHistoryTotals from './DailyHistoryTotals';
import DailySquareKey from './DailySquareKey';
// Utils
import { HISTORY_SHOWN, historyEntries, historyTotals } from '@/utils/daily/dailyHistory';
import { modelById } from '@/utils/daily/dailyModels';
import { gamesWords } from '@/utils/daily/dailyWords';

/**
 * The game history under the game (19 Dec 2026, the user's wish): every game kept in this
 * browser, newest first (utils/daily/dailyHistory.js), a week of them until "Show all". Since
 * 20 Dec 2026 (the user's wish: restyled, and clear whether each was won or lost, when it was
 * played, the total score and what the squares mean): the totals first (DailyHistoryTotals),
 * then the squares' key (DailySquareKey), then each game a slim ticket (DailyHistoryItem). The
 * landmarks' names wait for the models (`models`, null while they load; `failed` when they
 * couldn't, then the days alone). `today` is today's place in the order, null in the first
 * render, which shows only the note for no games yet. Distances in the viewer's `unit`.
 */
function DailyHistory({ plays, today, models, failed = false, unit = 'km' }) {
  const [showAll, setShowAll] = useState(false);
  const entries = useMemo(() => historyEntries(plays, today), [plays, today]);
  const ready = models !== null || failed;
  const shown = showAll ? entries : entries.slice(0, HISTORY_SHOWN);

  return (
    <PaperCard title='Your game history' titleId='daily-history-title' kicker='Past landmarks' data-daily-history=''>
      {!entries.length ? (
        <p data-daily-history-empty=''>Once you’ve played, your past landmarks are listed here: what each one was, and how you did.</p>
      ) : !ready ? (
        // The photo album's loading page, as today's landmark (19 Dec 2026, the user's wish): the
        // dashed ring turning round a stamp of the past
        <div className='grid' data-daily-history-loading=''>
          <PanelEmptyState busy icon={<FaHistory />} title='Opening your past landmarks…' />
        </div>
      ) : (
        <>
          <p className='text-sm text-atlas-muted' data-daily-history-count=''>
            {gamesWords(entries.length)}, newest first, kept in this browser.
          </p>
          <DailyHistoryTotals totals={historyTotals(entries)} />
          <DailySquareKey unit={unit} />
          <ol id='daily-history-games' className='grid gap-3' aria-label='Your games'>
            {shown.map((entry) => (
              <DailyHistoryItem key={entry.number} entry={entry} model={modelById(models, entry.modelId)} unit={unit} />
            ))}
          </ol>
          {entries.length > HISTORY_SHOWN ? (
            <Button quiet small className='justify-self-center' onClick={() => setShowAll((all) => !all)} ariaExpanded={showAll} ariaControls='daily-history-games'>
              {showAll ? 'Show fewer' : `Show all ${gamesWords(entries.length)}`}
            </Button>
          ) : null}
        </>
      )}
    </PaperCard>
  );
}

export default DailyHistory;
