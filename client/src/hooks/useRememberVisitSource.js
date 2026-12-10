import { useEffect } from 'react';
// Utils
import { rememberVisitSource } from '@/utils/account/visitSource';

/**
 * Notes where the visit started (utils/account/visitSource.js), from the page the site first
 * opened on: once, as the app starts, so later pages never change it. In an effect only, so a
 * pre-rendered page's first render is untouched.
 */
export default function useRememberVisitSource() {
  useEffect(() => {
    rememberVisitSource({
      pathname: window.location.pathname,
      search: window.location.search,
      referrer: document.referrer,
      origin: window.location.origin,
    });
  }, []);
}
