import React from 'react';
import useSelectBox from '@/hooks/useSelectBox';

// Dropdown of plain text options, styled by styles/select.css.
// options: strings, or { value, label, disabled }
function PlainOptionSelect({
  refProp,
  id,
  name,
  value,
  onChange,
  onBlur,
  onFocus,
  options = [],
  placeholder,
  required = false,
  disabled = false,
  ariaInvalid = false,
  ariaDescribedBy,
  ariaLabel,
  className = '',
}) {
  // The closed box, put in by hand once the select is in the page (useSelectBox)
  const selectRef = useSelectBox(refProp);
  const items = options.map((option) => (typeof option === 'string' ? { value: option, label: option } : option));
  const chosen = items.find((item) => String(item.value) === String(value));

  return (
    <select
      ref={selectRef}
      id={id}
      name={name}
      value={value}
      onChange={onChange}
      onBlur={onBlur}
      onFocus={onFocus}
      required={required}
      disabled={disabled}
      aria-invalid={ariaInvalid ? 'true' : 'false'}
      aria-describedby={ariaDescribedBy}
      aria-label={ariaLabel}
      title={chosen?.label || undefined}
      className={`app-select ${className}`}
    >

      {placeholder ? (
        <option value='' disabled hidden>
          {placeholder}
        </option>
      ) : null}

      {items.map((item) => (
        <option key={item.value} value={item.value} disabled={item.disabled}>
          {item.label}
        </option>
      ))}
    </select>
  );
}

export default PlainOptionSelect;
