import React, { useEffect, useRef, useState } from 'react';
// Utils
import { drawProductPreview, productPicture, seenPrint, shopPictureFor } from '@/utils/shop/shopDrawing';
import { FULL_CROP, MAX_ZOOM, MUG_SIDE_SHARE, cropBox, moveCrop, printTarget } from '@/utils/shop/shopRules';
import { clamp } from '@/utils/functions/numbers';

// A share of the window an arrow key moves it
const KEY_STEP = 0.04;

/**
 * The print shop's preview (docs/API.md "The print shop"): the buyer's photo (`source`, drawn
 * small) on Printful's photo of the product, redrawn as the choices change. With `onCropChange`,
 * the photo can be moved in its print by dragging it or with the arrow keys (+ and − zoom).
 * Without a photo it shows the blank product. With `fill` it fills the box it's in, whole and
 * centred (the shop page's cards: every product in a box of one shape, 19 Dec 2026, the user's
 * wish: "always matching ... not having stuff at different heights"). `cutout`: the address of the
 * product's photo with nothing round it (utils/shop/shopCutouts.js), drawn on nothing in place of
 * Printful's on white (the shop adverts, on their navy).
 */
function ShopPreview({ source, product, variant, printFile, orientation, layout, crop = FULL_CROP, onCropChange, label, fill = false, className = '', cutout = null }) {
  const canvasRef = useRef(null);
  const spanRef = useRef(null);
  const dragRef = useRef(null);
  const [drawn, setDrawn] = useState(false);
  const picture = shopPictureFor(product, variant);
  const size = fill ? 'absolute inset-0 h-full w-full object-contain' : 'h-auto w-full';

  useEffect(() => {
    if (!source || !picture || !printFile) return undefined;
    let live = true;
    let frame = 0;
    productPicture(cutout ?? picture.url)
      .then((base) => {
        if (!live) return;
        frame = window.requestAnimationFrame(() => {
          const canvas = canvasRef.current;
          if (!canvas) return;
          const seen = seenPrint(source, product, printFile, { orientation, layout, crop, maxEdge: 900 });
          spanRef.current = drawProductPreview(canvas, base, picture, seen, { clear: Boolean(cutout) });
          setDrawn(true);
        });
      })
      .catch(() => live && setDrawn(false));
    return () => {
      live = false;
      window.cancelAnimationFrame(frame);
    };
  }, [source, picture, product, printFile, orientation, layout, crop, cutout]);

  if (!picture) return null;
  if (!source || !printFile) {
    return <img src={cutout ?? picture.url} alt={label} width={picture.width} height={picture.height} className={`${size} ${className}`} />;
  }

  // How far a move on the screen moves the photo: the print's span on the canvas against the
  // part of the photo it shows
  const move = (dxScreen, dyScreen) => {
    const canvas = canvasRef.current;
    const span = spanRef.current;
    if (!canvas || !span || !canvas.clientWidth) return;
    const target = printTarget(product, printFile, { orientation, layout });
    const aspect = target.width / target.height;
    const size = { width: source.width, height: source.height };
    const box = cropBox(size, aspect, crop);
    const perPixel = canvas.width / canvas.clientWidth;
    const spanX = span.x * (product.layouts && layout === 'twice' ? MUG_SIDE_SHARE : 1);
    const dx = (-dxScreen * perPixel * box.sw) / (spanX * source.width);
    const dy = (-dyScreen * perPixel * box.sh) / (span.y * source.height);
    onCropChange(moveCrop(size, aspect, crop, dx, dy));
  };

  const onPointerDown = (e) => {
    if (!onCropChange) return;
    e.currentTarget.setPointerCapture?.(e.pointerId);
    dragRef.current = { x: e.clientX, y: e.clientY };
  };
  const onPointerMove = (e) => {
    const from = dragRef.current;
    if (!from) return;
    dragRef.current = { x: e.clientX, y: e.clientY };
    move(e.clientX - from.x, e.clientY - from.y);
  };
  const onPointerUp = () => {
    dragRef.current = null;
  };
  const onKeyDown = (e) => {
    if (!onCropChange) return;
    const canvas = canvasRef.current;
    const step = (canvas?.clientWidth ?? 300) * KEY_STEP;
    const moves = { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    if (moves[e.key]) {
      e.preventDefault();
      move(...moves[e.key]);
    } else if (e.key === '+' || e.key === '=' || e.key === '-') {
      e.preventDefault();
      const zoom = clamp((crop.zoom ?? 1) + (e.key === '-' ? -0.25 : 0.25), 1, MAX_ZOOM);
      onCropChange({ ...crop, zoom });
    }
  };

  const canvas = (
    <canvas
      ref={canvasRef}
      role='img'
      aria-label={label}
      data-shop-preview={drawn ? 'drawn' : 'drawing'}
      className={`${size} ${onCropChange ? 'cursor-grab touch-none active:cursor-grabbing' : ''} ${className}`}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onPointerUp={onPointerUp}
      onPointerCancel={onPointerUp}
    />
  );
  if (!onCropChange) return canvas;
  return (
    // The arrow keys move the photo while the preview has focus
    <div tabIndex={0} role='group' aria-label='Move your photo' aria-describedby='shop-preview-help' onKeyDown={onKeyDown} className='grid rounded-md focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-atlas-gold'>
      {canvas}
    </div>
  );
}

export default ShopPreview;
