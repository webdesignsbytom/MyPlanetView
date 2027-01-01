import React from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
// Utils
import { downloadCsv } from '@/utils/admin/creatorPayouts';
import { kindLabel, offerCountryWords, placementLabel } from '@/utils/offers/offerAdmin';
import { clickRate, count, offersWithResults, resultsCsv, resultsCsvName, spanWords } from '@/utils/offers/offerResultsView';
import { pluralCount } from '@/utils/functions/plural';

const HEAD = 'px-3 py-2 text-right';
const CELL = 'px-3 py-2 text-right tabular-nums';

/** The three numbers' headings, after the first column's */
function NumberHeadings() {
  return (
    <>
      <th scope='col' className={HEAD}>
        Views
      </th>
      <th scope='col' className={HEAD}>
        Clicks
      </th>
      <th scope='col' className={HEAD}>
        Click rate
      </th>
    </>
  );
}

function NumberCells({ views, clicks }) {
  return (
    <>
      <td className={CELL}>{count(views)}</td>
      <td className={CELL}>{count(clicks)}</td>
      <td className={CELL}>{clickRate(clicks, views)}</td>
    </>
  );
}

/**
 * The results' tables: where the cards showed (every placement), then each offer seen or
 * clicked in the span, the busiest first, with its numbers per placement under its name. The
 * offers' spreadsheet has every offer, the quiet ones too.
 */
function ResultsTables({ results }) {
  const offers = offersWithResults(results.offers);
  const quiet = results.offers.length - offers.length;
  const span = spanWords(results.from, results.to);

  return (
    <>
      <PaperCard title='Where the ads showed' titleId='offer-results-placements-heading'>
        <div className='overflow-x-auto'>
          <table className='w-full border-collapse text-sm' data-results-placements=''>
            <caption className='sr-only'>Views and clicks by where the ads showed, {span}</caption>
            <thead>
              <tr className='border-b-2 border-poster-brown'>
                <th scope='col' className='px-3 py-2 text-left'>
                  Where
                </th>
                <NumberHeadings />
              </tr>
            </thead>
            <tbody>
              {results.byPlacement.map((row) => (
                <tr key={row.placement} className='border-b border-poster-brown/40' data-results-placement={row.placement}>
                  <th scope='row' className='px-3 py-2 text-left font-semibold'>
                    {placementLabel(row.placement)}
                  </th>
                  <NumberCells views={row.views} clicks={row.clicks} />
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </PaperCard>

      <PaperCard title='Each ad' titleId='offer-results-offers-heading'>
        <div className='grid gap-4'>
          {offers.length ? (
            <div className='overflow-x-auto'>
              <table className='w-full border-collapse text-sm' data-results-offers=''>
                <caption className='sr-only'>Each ad’s views and clicks, {span}</caption>
                <thead>
                  <tr className='border-b-2 border-poster-brown'>
                    <th scope='col' className='px-3 py-2 text-left'>
                      Offer
                    </th>
                    <NumberHeadings />
                  </tr>
                </thead>
                <tbody>
                  {offers.map((offer) => (
                    <tr key={offer.id} className='border-b border-poster-brown/40 align-top' data-results-offer={offer.key}>
                      <th scope='row' className='px-3 py-2 text-left font-normal'>
                        <span className='block font-semibold'>{offer.title}</span>
                        <span className='block text-xs text-colour4/80'>
                          {offer.partner} · {kindLabel(offer.kind)} · {offerCountryWords(offer.countryCode)}
                          {offer.active ? '' : ' · Off'}
                        </span>
                        <span className='block text-xs text-colour4/80'>
                          {Object.entries(offer.byPlacement)
                            .map(([placement, n]) => `${placementLabel(placement)}: ${count(n.views)} / ${count(n.clicks)}`)
                            .join(' · ')}
                        </span>
                      </th>
                      <NumberCells views={offer.views} clicks={offer.clicks} />
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className='text-sm'>No ad was seen or clicked in this time.</p>
          )}
          <p className='text-sm'>
            Under each ad, its views and clicks where it showed (views / clicks).
            {quiet ? ` ${pluralCount(quiet, 'ad')} had no views or clicks.` : ''}
          </p>
          <Button small quiet className='justify-self-start' onClick={() => downloadCsv(resultsCsv(results), resultsCsvName(results))}>
            Download every ad (CSV)
          </Button>
        </div>
      </PaperCard>
    </>
  );
}

export default ResultsTables;
