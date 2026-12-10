import React from 'react';
// Utils
import { bucketProgressWords, bucketRewardWords } from '@/utils/bucketList/bucketWords';
import { nextBucketReward } from '@/utils/bucketList/bucketRules';

/**
 * How far a bucket list is (`progress`: `{ items, done }`): "3 of 12 done" over a meter, and the
 * next badge it's working towards ("2 more for Half way"). Nothing for an empty list.
 */
function BucketProgress({ progress }) {
  if (!progress?.items) return null;
  const reward = bucketRewardWords(nextBucketReward(progress));
  const share = Math.round((Math.min(progress.done, progress.items) / progress.items) * 100);
  return (
    <div className='grid gap-1.5' data-bucket-progress={progress.done}>
      <p className='text-sm font-semibold'>{bucketProgressWords(progress)}</p>
      <div
        role='meter'
        aria-label='Bucket list done'
        aria-valuemin={0}
        aria-valuemax={progress.items}
        aria-valuenow={progress.done}
        aria-valuetext={bucketProgressWords(progress)}
        className='h-2.5 overflow-hidden rounded-full border border-poster-brown/50 bg-poster-paper'
      >
        <span className='block h-full bg-poster-red-strong transition-[width] motion-reduce:transition-none' style={{ width: `${share}%` }} />
      </div>
      {reward ? <p className='text-xs opacity-80'>{reward}.</p> : null}
    </div>
  );
}

export default BucketProgress;
