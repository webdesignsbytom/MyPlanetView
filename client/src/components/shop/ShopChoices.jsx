import React, { useId } from 'react';
// Utils
import { FRAME_WORDS, LAYOUT_WORDS, NOT_AVAILABLE, ORIENTATION_WORDS, PRODUCT_WORDS, qualityWords } from '@/utils/shop/shopWords';
import { canTurn, formatPence, isAvailable, variantFit } from '@/utils/shop/shopRules';

// A radio card: the choice, its price or words, and a note under it
function ChoiceCard({ name, value, checked, disabled, onChange, title, detail, note, data }) {
  return (
    <label
      {...data}
      className={`relative grid gap-0.5 rounded-md p-3 has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-offset-2 has-[:focus-visible:not([data-pointer-focus])]:outline-atlas-gold ${
        disabled ? 'cursor-not-allowed border border-dashed border-atlas-gold-muted/50 opacity-60' : 'cursor-pointer'
      } ${checked ? 'border-2 border-atlas-gold bg-atlas-raised' : 'border border-atlas-gold-muted/60'}`}
    >
      <input type='radio' name={name} value={value} checked={checked} disabled={disabled} onChange={onChange} className='sr-only' />
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2 font-semibold'>
        {title}
        {checked ? (
          <span aria-hidden='true' className='text-atlas-gold'>
            ✓
          </span>
        ) : null}
      </span>
      {detail ? <span className='text-sm'>{detail}</span> : null}
      {note ? <span className='text-xs opacity-85'>{note}</span> : null}
    </label>
  );
}

// One group of radio cards with its legend
function ChoiceGroup({ legend, children, hint }) {
  return (
    <fieldset className='grid gap-2'>
      <legend className='pb-1 font-medium'>{legend}</legend>
      {hint ? <p className='text-sm opacity-85'>{hint}</p> : null}
      <div className='grid gap-2 sm:grid-cols-2'>{children}</div>
    </fieldset>
  );
}

/**
 * A product's choices (docs/API.md "The print shop"): its size with each one's price, a framed
 * poster's frame, a mug's layout, and which way round a print goes. With a photo chosen, each
 * size says how sharp it will print; one the photo has too few pixels for can't be chosen
 * (the user's wish, 11 Dec 2026: "limit the products available ... so they dont get something bad"),
 * nor one Printful no longer makes.
 */
function ShopChoices({ product, catalogueProduct, picture, choice, onChange, currency }) {
  const uid = useId();
  const priced = (variantId) => catalogueProduct?.variants?.find((v) => v.id === variantId) ?? null;
  const printFileOf = (variantId) => priced(variantId)?.printFile ?? null;
  const fitOf = (variant) => {
    const printFile = printFileOf(variant.id);
    if (!picture || !printFile) return null;
    return variantFit(product, printFile, picture, { orientation: choice.orientation, layout: choice.layout });
  };

  // A framed poster's sizes are shared by its frames: the size's variant in the chosen frame
  const sizes = [];
  for (const variant of product.variants) {
    if (product.frames && variant.frame !== choice.frame) continue;
    sizes.push(variant);
  }
  const chosenVariant = product.variants.find((v) => v.id === choice.variantId) ?? null;
  const chosenPrintFile = chosenVariant ? printFileOf(chosenVariant.id) : null;

  return (
    <div className='grid gap-5'>
      {product.layouts ? (
        <ChoiceGroup legend='Where the photo goes'>
          {product.layouts.map((layout) => (
            <ChoiceCard
              key={layout}
              name={`${uid}-layout`}
              value={layout}
              checked={choice.layout === layout}
              onChange={() => onChange({ layout })}
              title={LAYOUT_WORDS[layout].label}
              note={LAYOUT_WORDS[layout].hint}
              data={{ 'data-shop-layout': layout }}
            />
          ))}
        </ChoiceGroup>
      ) : null}

      {product.frames ? (
        <ChoiceGroup legend='Frame'>
          {product.frames.map((frame) => (
            <ChoiceCard
              key={frame}
              name={`${uid}-frame`}
              value={frame}
              checked={choice.frame === frame}
              onChange={() => {
                const size = chosenVariant?.size;
                const same = product.variants.find((v) => v.frame === frame && v.size === size);
                onChange({ frame, ...(same ? { variantId: same.id } : {}) });
              }}
              title={FRAME_WORDS[frame]}
              data={{ 'data-shop-frame': frame }}
            />
          ))}
        </ChoiceGroup>
      ) : null}

      <ChoiceGroup legend='Size' hint={PRODUCT_WORDS[product.key]?.sizesNote}>
        {sizes.map((variant) => {
          const available = isAvailable(priced(variant.id));
          const fit = available ? fitOf(variant) : null;
          const price = priced(variant.id)?.pricePence;
          return (
            <ChoiceCard
              key={variant.id}
              name={`${uid}-size`}
              value={variant.id}
              checked={choice.variantId === variant.id}
              disabled={!available || fit?.quality === 'poor'}
              onChange={() => onChange({ variantId: variant.id })}
              title={variant.size}
              detail={available && Number.isFinite(price) ? formatPence(price, currency) : null}
              note={available ? (fit ? qualityWords(fit.quality) : null) : NOT_AVAILABLE}
              data={{ 'data-shop-size': variant.id, 'data-shop-quality': available ? (fit?.quality ?? 'unknown') : 'unavailable' }}
            />
          );
        })}
      </ChoiceGroup>

      {chosenPrintFile && canTurn(product, chosenPrintFile) ? (
        <ChoiceGroup legend='Which way round'>
          {['portrait', 'landscape'].map((orientation) => (
            <ChoiceCard
              key={orientation}
              name={`${uid}-orientation`}
              value={orientation}
              checked={choice.orientation === orientation}
              onChange={() => onChange({ orientation })}
              title={ORIENTATION_WORDS[orientation]}
              data={{ 'data-shop-orientation': orientation }}
            />
          ))}
        </ChoiceGroup>
      ) : null}
    </div>
  );
}

export default ShopChoices;
