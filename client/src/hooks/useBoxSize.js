import { useLayoutEffect, useState } from 'react';

/**
 * The element `node`'s size, `{ width, height }` in whole CSS pixels, measured as it's laid out and
 * whenever it changes (null until then): our own adverts' box (HouseTicketFill) and the room a shop
 * advert's product is fitted to (HouseShopArt's HouseShopFill).
 */
export default function useBoxSize(node) {
  const [size, setSize] = useState(null);
  useLayoutEffect(() => {
    if (!node) return undefined;
    const read = () => {
      const rect = node.getBoundingClientRect();
      const next = { width: Math.round(rect.width), height: Math.round(rect.height) };
      setSize((prev) => (prev && prev.width === next.width && prev.height === next.height ? prev : next));
    };
    read();
    if (typeof ResizeObserver === 'undefined') return undefined;
    const observer = new ResizeObserver(read);
    observer.observe(node);
    return () => observer.disconnect();
  }, [node]);
  return size;
}
