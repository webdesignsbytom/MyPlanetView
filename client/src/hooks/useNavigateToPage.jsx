import { useNavigate } from 'react-router-dom';
import { preloadPage } from '@/utils/navigation/lazyPages';

// Go on to a page after a form (sign-up, sign-in, a new password…): its code first, then the
// address, so the form stays as it is until the next page can be drawn whole, and the route change
// puts that page at its top (utils/functions/scrollToTop.js). 27 Dec 2026, the user: pressing
// Register "scrolled to the top of the page and then waited" (it scrolled first, waited 300 ms,
// then the page's code downloaded under the old page)
const useNavigateToPage = () => {
  const navigate = useNavigate();

  const navigateToPage = (page, state = null) => {
    const path = typeof page === 'string' ? page.split(/[?#]/)[0] : page?.pathname;
    return (path ? preloadPage(path) : Promise.resolve()).then(() => navigate(page, { replace: false, state: { post: state } }));
  };

  return navigateToPage;
};

export default useNavigateToPage;
