import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '@/auth/AuthContext';
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { homeHero } from '@/utils/data/homeData';
import HomeFeatures from './HomeFeatures';
import HomeMembersSay from './HomeMembersSay';

/**
 * The home page's left-hand side: the title, the tagline, the features and the button to start,
 * which signs up, or opens your map once you're signed in; then, once there are any, a member's
 * quote and how many countries members have coloured in.
 * The words since 21 Dec 2026 (the user's message, docs/business/SELLING-POINTS.md): the h1 says
 * what the site is for search, "Your travel photo album on your own world map", in three lines,
 * the middle one large; the button stresses the free map.
 */
export default function HomeIntro() {
  const { user } = useAuth();

  return (
    <section className='intro'>
      <h1 id='home-heading'>
        <span>{homeHero.titleTop}</span> <strong>{homeHero.titleMain}</strong> <span className='h1-under'>{homeHero.titleBottom}</span>
      </h1>
      <p className='tagline'>{homeHero.tagline}</p>
      <p className='lede'>{homeHero.lede}</p>
      <HomeFeatures />
      <Link to={user ? MAP_PAGE_URL : SIGN_UP_PAGE_URL} className='cta'>
        {user ? homeHero.ctaSignedIn : homeHero.cta} <span aria-hidden='true'>→</span>
      </Link>
      <HomeMembersSay />
    </section>
  );
}
