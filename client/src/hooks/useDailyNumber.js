import { useSyncExternalStore } from 'react';
// Utils
import { dailyNumber, msUntilNextDay } from '@/utils/daily/dailyRules';

// The daily landmark's number today (by the UTC date), and a new one at midnight. Null in the
// first render: the build's pre-render and hydration must draw the same, whatever the day.
const subscribe = (onChange) => {
  let timer;
  const arm = () => {
    timer = setTimeout(() => {
      onChange();
      arm();
    }, msUntilNextDay() + 500);
  };
  arm();
  return () => clearTimeout(timer);
};

export default function useDailyNumber() {
  return useSyncExternalStore(
    subscribe,
    () => dailyNumber(),
    () => null,
  );
}

// The time left to the next one, in whole seconds, read again each second
const everySecond = (onChange) => {
  const timer = setInterval(onChange, 1000);
  return () => clearInterval(timer);
};

/** Milliseconds to the next landmark, updated each second; null in the first render. */
export function useTimeToNextDaily() {
  const seconds = useSyncExternalStore(
    everySecond,
    () => Math.ceil(msUntilNextDay() / 1000),
    () => null,
  );
  return seconds === null ? null : seconds * 1000;
}
