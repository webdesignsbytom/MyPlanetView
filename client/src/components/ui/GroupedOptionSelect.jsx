import React from 'react';
import useSelectBox from '@/hooks/useSelectBox';

// Dropdown for long lists, with options under group headings, styled by styles/select.css.
// groups: [{ label, options }], each option a string or { value, label, disabled }
function GroupedOptionSelect({
  refProp,
  id,
  name,
  value,
  onChange,
  onBlur,
  onFocus,
  groups = [],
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
  const chosen = groups
    .flatMap((group) => group.options)
    .map((option) => (typeof option === 'string' ? { value: option, label: option } : option))
    .find((item) => String(item.value) === String(value));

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

      {groups.map((group) => (
        <optgroup key={group.label} label={group.label}>
          {group.options.map((option) => {
            const item = typeof option === 'string' ? { value: option, label: option } : option;
            return (
              <option key={item.value} value={item.value} disabled={item.disabled}>
                {item.label}
              </option>
            );
          })}
        </optgroup>
      ))}
    </select>
  );
}

export default GroupedOptionSelect;
