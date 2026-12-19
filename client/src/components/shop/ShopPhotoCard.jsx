import React, { Suspense, lazy, useId, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
// Icons: Feather's, as the site's newer pages
import { FiImage, FiUpload } from 'react-icons/fi';
// Api
import { getPhoto } from '@/api/travelApi';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useDefaultMap from '@/hooks/useDefaultMap';
// Constants
import { LOGIN_PAGE_URL } from '@/utils/constants/routes';
// Components
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import PhotoSourceCard from '@/components/moments/PhotoSourceCard';
import ShopPreview from './ShopPreview';
// Utils
import { photoAsBlob } from '@/utils/postcards/uploadPostcardPicture';
import { MAX_ZOOM } from '@/utils/shop/shopRules';

// The map's photo album, opened over the page to choose one (loaded only then)
const AlbumPickerDialog = lazy(() => import('@/components/photos/album/AlbumPickerDialog'));

const NOT_FETCHED = 'That photo couldn’t be fetched. Please try again, or choose another.';

/**
 * One of the map's photos as a file for the shop: its best copy (an editor's `originalUrl`, the
 * original on a paid map, the 2,400 px print copy on Economy), else its display copy.
 */
async function albumPhotoFile(photoId) {
  const { photo } = await getPhoto(photoId);
  const url = photo?.originalUrl || photo?.displayUrl;
  if (!url) throw new Error(NOT_FETCHED);
  const blob = await photoAsBlob(url);
  return new File([blob], 'photo.jpg', { type: blob.type || 'image/jpeg' });
}

/**
 * The photo and how it looks on the product (docs/API.md "The print shop"). Until one is chosen
 * the product wears the shop's sample (`sample`), so its choices show on it. Two ways to choose
 * one (19 Dec 2026, the user's wish: "choose photo is supposed to open your album or open your
 * file explorer ... we want to offer both options"), drawn alike (PhotoSourceCard): "Choose from
 * your albums" opens the map's photo album to pick one (AlbumPickerDialog; signed out, it goes to
 * sign in and back), and "Upload from your device" the device's files. Either is read in the
 * browser; nothing is sent until an order's price is asked. Then it moves and zooms in the
 * preview, and `note` says how sharp it will print.
 */
function ShopPhotoCard({ product, variant, printFile, choice, onCrop, photo, sample = null, note, previewLabel }) {
  const uid = useId();
  const navigate = useNavigate();
  const location = useLocation();
  const { isAuthenticated } = useAuth();
  const yourMap = useDefaultMap(isAuthenticated);
  const [picking, setPicking] = useState(false);
  const [fetching, setFetching] = useState(false);
  const [fetchError, setFetchError] = useState('');
  const { picture, busy, error, choose } = photo;
  const reading = busy || fetching;

  const fromAlbum = async (photoId) => {
    setFetching(true);
    setFetchError('');
    try {
      await choose(await albumPhotoFile(photoId));
    } catch (err) {
      setFetchError(err?.friendlyMessage || err?.message || NOT_FETCHED);
    } finally {
      setFetching(false);
    }
  };

  const albumLine = !isAuthenticated
    ? 'Sign in to use the photos on your map'
    : yourMap.noMap
      ? 'Your map has no photos yet'
      : yourMap.mapId
        ? 'Any photo on your map'
        : 'Opening your albums…';

  return (
    <PaperCard title='Your photo' titleId={`${uid}-title`} data-shop-photo={picture ? 'chosen' : 'none'}>
      <div className='mx-auto grid w-full max-w-md overflow-hidden rounded-lg bg-photo-white shadow-lift-sm' data-shop-preview-board=''>
        <ShopPreview
          // A new photo draws afresh, so "drawn" is the photo's, never the sample's
          key={picture?.id ?? 'sample'}
          source={picture?.small ?? sample}
          product={product}
          variant={variant}
          printFile={printFile}
          orientation={choice.orientation}
          layout={choice.layout}
          crop={picture ? choice.crop : undefined}
          onCropChange={picture ? onCrop : undefined}
          label={previewLabel}
        />
      </div>
      {picture ? (
        <>
          <p id='shop-preview-help' className='text-sm'>
            Drag your photo, or use the arrow keys, to choose what shows. + and − zoom.
          </p>
          <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
            <label htmlFor={`${uid}-zoom`} className='text-sm'>
              Zoom
            </label>
            <input
              id={`${uid}-zoom`}
              type='range'
              min={1}
              max={MAX_ZOOM}
              step='0.05'
              value={choice.crop.zoom}
              aria-valuetext={`${choice.crop.zoom.toFixed(1)} times`}
              onChange={(e) => onCrop({ ...choice.crop, zoom: Number(e.target.value) })}
              data-shop-zoom=''
              className='w-full cursor-pointer accent-atlas-gold'
            />
          </div>
          {note ? (
            <p className='text-sm' data-shop-sharpness=''>
              {note}
            </p>
          ) : null}
        </>
      ) : (
        <p>
          {sample ? 'Here it’s wearing our sample. ' : ''}Try it with a photo of your own: one from your map’s albums, or one from your device. It stays private until you
          order.
        </p>
      )}
      <div className='grid gap-3 sm:grid-cols-2' data-shop-photo-sources=''>
        <PhotoSourceCard
          icon={<FiImage className='size-4' />}
          title={picture ? 'Another from your albums' : 'Choose from your albums'}
          line={fetching ? 'Fetching your photo…' : albumLine}
          live
          arrow={false}
          aria-haspopup='dialog'
          disabled={reading || (isAuthenticated && !yourMap.mapId)}
          onClick={() => (isAuthenticated ? setPicking(true) : navigate(LOGIN_PAGE_URL, { state: { from: location.pathname } }))}
          data-shop-photo-source='albums'
        />
        <PhotoSourceCard
          icon={<FiUpload className='size-4' />}
          title={picture ? 'Another from your device' : 'Upload from your device'}
          line={busy && !fetching ? 'Reading your photo…' : 'A JPEG, PNG or WebP'}
          disabled={reading}
          file={{
            accept: 'image/jpeg,image/png,image/webp',
            onChange: (e) => {
              setFetchError('');
              choose(e.target.files?.[0]);
              e.target.value = '';
            },
            'data-shop-photo-input': '',
          }}
          data-shop-photo-source='upload'
        />
      </div>
      <InlineAlert>{fetchError || error}</InlineAlert>
      {picking && yourMap.mapId ? (
        <Suspense fallback={null}>
          <AlbumPickerDialog
            title='Choose a photo'
            source={{ mapId: yourMap.mapId }}
            chosen={[]}
            max={1}
            photosOnly
            onChange={(list) => {
              if (!list[0]) return;
              setPicking(false);
              fromAlbum(list[0].id);
            }}
            onClose={() => setPicking(false)}
          />
        </Suspense>
      ) : null}
    </PaperCard>
  );
}

export default ShopPhotoCard;
