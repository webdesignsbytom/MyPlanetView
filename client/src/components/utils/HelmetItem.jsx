import {
  Title,
  Meta,
  Link as HeadLink,
} from 'react-head';
// Constants
import {
  CompanyName,
  PageMediaHelper,
  SITE_LANGUAGE,
} from '../../utils/constants/constants';
import { HOME_PAGE_URL } from '../../utils/constants/routes';
import { helmetData } from '../../utils/data/helmetData';
// SEO
import getCanonical from '../../utils/seo/getCanonical';
import { metaTitle, robotsContent } from '../../utils/seo/metaText';
import { serializeJsonLd } from '@/utils/seo/jsonLd';
import { DEFAULT_SHARE_PICTURE, DEFAULT_SHARE_PICTURE_ALT, sharePictureSize } from '@/utils/seo/sharePictures';

// A page without a description of its own gets the home page's (so check-meta's duplicate
// check flags an indexed one), never the starter template's
const DEFAULT_DESC = helmetData[HOME_PAGE_URL].desc;

const keyOf = (meta) => meta.property || meta.name;

export const HelmetItem = ({
  PageName,
  title: fullTitle,
  desc = DEFAULT_DESC,
  canonicalPath = HOME_PAGE_URL,
  ogImage,
  ogImageAlt,
  additionalMeta = [],
  structuredData = null,
  indexing = 'index,follow',
}) => {
  // Full title wins (home); otherwise 'Page | Brand' within 60 characters
  const title = fullTitle || metaTitle(PageName, CompanyName);
  const url = getCanonical(canonicalPath);

  const schemaArray = [structuredData].flat().filter(Boolean);

  // A page's own og/twitter tags (additionalMeta) take the default ones' places, so the share
  // picture's size and words still come straight after it, where share previews read them
  // (utils/seo/sharePictures.js). Only a picture whose words are known gets an alt.
  const supplied = new Map(additionalMeta.map((meta) => [keyOf(meta), meta]));
  const picture =
    supplied.get('og:image')?.content ||
    ogImage ||
    PageMediaHelper?.('homePreview') ||
    DEFAULT_SHARE_PICTURE;
  const pictureAlt = ogImageAlt || (picture === DEFAULT_SHARE_PICTURE ? DEFAULT_SHARE_PICTURE_ALT : '');
  const pictureSize = sharePictureSize(picture);

  const baseSocial = [
    { property: 'og:type', content: 'website' },
    { property: 'og:site_name', content: CompanyName },
    { property: 'og:locale', content: SITE_LANGUAGE.replace('-', '_') },
    { property: 'og:title', content: title },
    { property: 'og:description', content: desc || '' },
    { property: 'og:url', content: url },
    { property: 'og:image', content: picture },
    pictureSize && { property: 'og:image:width', content: String(pictureSize.width) },
    pictureSize && { property: 'og:image:height', content: String(pictureSize.height) },
    pictureAlt && { property: 'og:image:alt', content: pictureAlt },

    { name: 'twitter:card', content: 'summary_large_image' },
    { name: 'twitter:title', content: title },
    { name: 'twitter:description', content: desc || '' },
    { name: 'twitter:image', content: picture },
    pictureAlt && { name: 'twitter:image:alt', content: pictureAlt },
  ].filter(Boolean);
  const baseKeys = new Set(baseSocial.map(keyOf));
  const socialTags = [
    ...baseSocial.map((meta) => supplied.get(keyOf(meta)) || meta),
    ...additionalMeta.filter((meta) => !baseKeys.has(keyOf(meta))),
  ];

  return (
    <>
      <Title>{title}</Title>

      <Meta name='robots' content={robotsContent(indexing)} />

      {desc && <Meta name='description' content={desc} />}

      <HeadLink rel='canonical' href={url} />

      {socialTags.map((meta, i) => (
        <Meta key={i} {...meta} />
      ))}

      {schemaArray.map((data, i) => (
        <script key={i} type='application/ld+json'>
          {serializeJsonLd(data)}
        </script>
      ))}
    </>
  );
};