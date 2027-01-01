import { useLayoutEffect } from 'react';
import { useLocation, useNavigationType } from 'react-router-dom';

export default function useScrollToTopOnRouteChange(options = {}) {
  const { smooth = false } = options;
  const { pathname, search, hash } = useLocation();
  const navType = useNavigationType(); // 'PUSH' (Link), 'REPLACE', or 'POP' (back/forward)

  // Before the new page is painted, and at once: "auto" took the page's own smooth scrolling
  // (index.css), so a new page came up where the last one was scrolled to, then glided to its top
  // (27 Dec 2026, the user: pressing Register "scrolled to the top of the page")
  useLayoutEffect(() => {
    // keep native behavior for in-page anchors
    if (hash) return;

    // let browser restore position on back/forward
    if (navType === 'POP') {
      if ('scrollRestoration' in window.history) {
        try { window.history.scrollRestoration = 'auto'; } catch { /* unsupported */ }
      }
      return;
    }

    // for normal navigations: jump to top
    window.scrollTo({ top: 0, left: 0, behavior: smooth ? 'smooth' : 'instant' });
  }, [pathname, search, hash, navType, smooth]);
}
