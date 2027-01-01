import React, { useEffect, useState } from 'react';
// Icons
import { FaQrcode } from 'react-icons/fa';
// Utils
import { qrPathOf } from '@/utils/account/twoStep';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';

/**
 * The authenticator app's link as a QR code to scan (31 Dec 2026, two-step sign-in's set-up). The
 * `qrcode` library loads only now, and the code is drawn as one SVG path from its squares: no
 * image file, no data address (the CSP's img-src has none) and no innerHTML. Black on the photos'
 * white in both modes, as every app reads that. Until it's drawn, the stamp loader in its square.
 * The squares are `photo-ink`, never `poster-ink` (1 Jan 2027, the browser test run's finding 44:
 * the atlas cards repoint poster-ink, so inside the navy card the code came out cream on white
 * and a phone might not scan it; photo-ink stays black in every card and mode).
 */
function TwoStepQrCode({ uri }) {
  const [drawn, setDrawn] = useState({ uri: null, path: null });

  useEffect(() => {
    let live = true;
    import('qrcode')
      .then((lib) => {
        const create = lib.create ?? lib.default?.create;
        const { modules } = create(uri, { errorCorrectionLevel: 'M' });
        if (live) setDrawn({ uri, path: qrPathOf(modules) });
      })
      .catch(() => {
        if (live) setDrawn({ uri, path: null });
      });
    return () => {
      live = false;
    };
  }, [uri]);

  if (drawn.uri !== uri) {
    return (
      <div className='w-48 max-w-full'>
        <PanelEmptyState busy shape='card' icon={<FaQrcode />} title='Drawing the code…' />
      </div>
    );
  }

  if (!drawn.path) {
    return <p className='text-sm'>The code couldn’t be drawn here. Type the key below into your app instead.</p>;
  }

  return (
    <svg
      viewBox={`0 0 ${drawn.path.side} ${drawn.path.side}`}
      className='size-48 max-w-full rounded-sm bg-photo-white text-photo-ink'
      role='img'
      aria-label='QR code to scan with your authenticator app'
      shapeRendering='crispEdges'
      data-two-step-qr=''
    >
      <path d={drawn.path.d} fill='currentColor' />
    </svg>
  );
}

export default TwoStepQrCode;
